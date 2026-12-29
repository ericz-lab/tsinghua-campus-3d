"""Zone sem: 经管学院 new building, 舜德楼 + 伟伦楼, 廖凯原楼 (law library), 公共管理学院, 微电子所, 纳米科技楼, 西配楼.
Evidence: research/bld_axis.md sections 1.4, 2, 3, 5, 6, 7 and the photos named there. Everything is in the building frame of context.Bld."""
from zkit import *
PLAIN.update(z_sem_terra=((.345,.075,.032),.78,0),z_sem_terra_j=((.235,.047,.02),.8,0),z_sem_glass=((.30,.42,.55),.05,.35),z_sem_glass2=((.19,.285,.40),.05,.35),z_sem_glassd=((.075,.10,.125),.05,.15),z_sem_truss=((.42,.50,.58),.35,.2),
  z_sem_fr=((.040,.044,.052),.4,.3),z_sem_fin=((.050,.056,.066),.45,.3),z_sem_soffit=((.50,.47,.42),.45,.15),z_sem_edge=((.42,.44,.46),.35,.4),z_sem_pave=((.72,.68,.60),.85,0),z_sem_joint=((.40,.37,.32),.9,0),z_sem_duct=((.33,.345,.35),.5,.4),
  z_sem_slab=((.56,.485,.39),.7,0),z_sem_slab_j=((.44,.38,.305),.8,0),z_sem_lawglass=((.055,.115,.20),.05,.35),z_sem_lawglass2=((.10,.18,.27),.05,.35),z_sem_lawroof=((.70,.64,.53),.85,0),z_sem_lawrib=((.56,.51,.42),.85,0),
  z_sem_tan=((.355,.248,.142),.75,0),z_sem_tan_j=((.19,.13,.075),.85,0),z_sem_cream=((.60,.55,.455),.5,.05),z_sem_louv=((.115,.068,.038),.55,0),z_sem_roof=((.115,.12,.11),.9,0),z_sem_terrace=((.62,.53,.44),.85,0),z_sem_glassg=((.30,.42,.39),.12,.1),
  z_sem_ivory=((.62,.605,.545),.4,0),z_sem_ivory_j=((.42,.41,.37),.6,0),z_sem_pink=((.46,.355,.325),.5,0),z_sem_strip=((.70,.70,.68),.4,0),z_sem_marble=((.085,.042,.032),.22,0),z_sem_col=((.36,.36,.35),.4,0),z_sem_blue=((.040,.115,.26),.05,.35),
  z_sem_fascia=((.55,.52,.445),.7,0),z_sem_granite=((.155,.165,.168),.6,0),z_sem_granite_j=((.085,.09,.093),.7,0),z_sem_greige=((.44,.39,.325),.7,0),z_sem_greyband=((.36,.34,.315),.7,0),z_sem_green=((.27,.46,.36),.8,0),z_sem_whitep=((.74,.76,.72),.8,0),z_sem_concroof=((.30,.295,.27),.9,0),
  z_sem_beige=((.62,.535,.405),.75,0),z_sem_beige_b=((.40,.35,.28),.8,0),z_sem_felt=((.145,.14,.125),.9,0),z_sem_wfr=((.024,.040,.036),.45,0),z_sem_skyl=((.55,.52,.50),.4,0),
  z_sem_panel=((.52,.43,.355),.85,0),z_sem_dgran=((.022,.024,.026),.18,0),z_sem_ggran=((.20,.20,.195),.55,0),z_sem_metal=((.52,.55,.56),.45,.3),z_sem_red=((.40,.03,.035),.5,0),z_sem_letter=((.62,.60,.54),.3,.6),z_sem_dletter=((.045,.042,.038),.5,.2))
HEI='/System/Library/Fonts/STHeiti Medium.ttc';ARI='/System/Library/Fonts/Supplemental/Arial Bold.ttf';KAI='/System/Library/Fonts/Supplemental/Songti.ttc'
T='z_sem_terra';FR='z_sem_fr'
# ------------------------------------------------------------------ helpers: x along the wall, -y outside
def Q(b,x0,x1,z0,z1,y,m):
    if x1-x0>1e-4 and z1-z0>1e-4:b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def W(b,x0,x1,z0,z1,m,ops=(),rev=.25,y=0,rm=None,sm=None,cont=()):
    """wall with rectangular openings (a,c,e,g), reveals included; few faces; cont = ends (x) where a ribbon runs on round the corner, no reveal there"""
    rm=rm or m;Z=sorted({z0,z1,*[min(max(o[k],z0),z1) for o in ops for k in(2,3)]});run={}
    def flush(k,z):
        for (a,c),zs in list(run.items()):
            if (a,c) not in k:Q(b,a,c,zs,z,y,m);del run[(a,c)]
    for e,g in zip(Z,Z[1:]):
        x=x0;S=set()
        for o in sorted(o for o in ops if o[2]<=e+1e-6 and o[3]>=g-1e-6):
            if o[0]>x+1e-4:S.add((x,o[0]))
            x=max(x,o[1])
        if x1>x+1e-4:S.add((x,x1))
        flush(S,e)
        for k in S:run.setdefault(k,e)
    flush(set(),z1)
    if rev and LV>=0:
        for a,c,e,g,*_ in ops:
            r=y+rev;a in cont or b.face([(a,y,e),(a,r,e),(a,r,g),(a,y,g)],rm);c in cont or b.face([(c,r,e),(c,y,e),(c,y,g),(c,r,g)],rm);b.face([(a,y,g),(a,r,g),(c,r,g),(c,y,g)],rm);b.face([(a,y,e),(c,y,e),(c,r,e),(a,r,e)],sm or rm)
def G(b,x0,x1,z0,z1,y,nx=2,nz=2,g='glass',fr=FR,t=.06,edge_=1,zs=None,d=.05):
    """glass with frame and bars at depth y"""
    if LV<0:Q(b,x0,x1,z0,z1,y-(.0 if y<=.02 else .001),g);return
    Q(b,x0,x1,z0,z1,y,g);xs=[x0+(x1-x0)*i/nx for i in range(1,nx)];zz=zs if zs is not None else [z0+(z1-z0)*i/nz for i in range(1,nz)]
    if edge_:xs=[x0+t/2]+xs+[x1-t/2];zz=[z0+t/2]+list(zz)+[z1-t/2]
    for x in xs:
        if LV>1:b.box(x-t/2,x+t/2,y-d,y,z0,z1,fr,'nbt')
        else:Q(b,x-t/2,x+t/2,z0,z1,y-.02,fr)
    for z in zz:
        if LV>1:b.box(x0,x1,y-d*.8,y,z-t/2,z+t/2,fr,'nwe')
        else:Q(b,x0,x1,z-t/2,z+t/2,y-.025,fr)
def winrow(b,L,z0,z1,m,rows,rev=.22,nx=2,nz=2,g=None,fr=FR,x0=0,rng=None,t=.06,zs=None,sm=None):
    """rows = [(a,c,e,g)...] punched windows with glazing"""
    W(b,x0,L,z0,z1,m,rows,rev if LV>=0 else 0,sm=sm)
    for o in rows:
        n=o[4] if len(o)>4 else nx;k=o[5] if len(o)>5 else nz;gg=(g if g else 'glass_c' if (rng or random).random()<.2 else 'glass' if (rng or random).random()<.75 else 'glass_b')
        G(b,o[0],o[1],o[2],o[3],rev-.03 if LV>=0 else 0,n,k,gg,fr,t,zs=[o[2]+(o[3]-o[2])*q for q in zs] if zs else None)
def feet(b,x0,x1,y0,y1,z0,z1,m='steel',t=.05):
    """two cross feet under a duct or tray that runs along its longer side"""
    for f in(.12,.88):
        if y1-y0>x1-x0:y=y0+(y1-y0)*f;b.box(x0+.02,x1-.02,y-t,y+t,z0,z1,m,'tb')
        else:x=x0+(x1-x0)*f;b.box(x-t,x+t,y0+.02,y1-.02,z0,z1,m,'tb')
def cols(L,bay,w,mg=1.):
    n=max(1,round((L-2*mg)/bay));k=(L-2*mg)/n;return [(mg+k*(i+.5)-w/2,mg+k*(i+.5)+w/2) for i in range(n)]
def joints(b,L,z0,z1,dz,m,x0=0,dx=0,ops=(),t=.025,y=0,off=0):
    """joint lines on a wall, interrupted by openings"""
    if LV<1:return
    def cut(a,c,test):
        P=[(a,c)]
        for o in ops:
            r=test(o)
            if r:P=[q for p in P for q in((p[0],min(p[1],r[0])),(max(p[0],r[1]),p[1])) if q[1]-q[0]>.03]
        return P
    z=z0+dz-off
    while z<z1-.05:
        for a,c in cut(x0,L,lambda o:(o[0],o[1]) if o[2]-.02<z<o[3]+.02 else None):Q(b,a,c,z-t/2,z+t/2,y-.006,m)
        z+=dz
    if dx:
        n=max(1,round((L-x0)/dx))
        for i in range(1,n):
            x=x0+(L-x0)*i/n
            for a,c in cut(z0,z1,lambda o:(o[2],o[3]) if o[0]-.02<x<o[1]+.02 else None):Q(b,x-t/2,x+t/2,a,c,y-.0065,m)
def top(b,q,z,ph,m,rm,t=.3,out=0):
    """flat roof at z with parapet ph and coping"""
    b.fill([(x,y,z) for x,y in q],rm)
    if ph:b.sweep(q,[(0,z),(0,z+ph)]+([(out,z+ph),(out,z+ph+.12),(-t,z+ph+.12)] if out else [(-t,z+ph)])+[(-t,z)],m,True)
def grid(b,x0,x1,y0,y1,z,dx,dy,m,t=.09):
    if LV<1:return
    n=max(1,round((x1-x0)/dx));k=max(1,round((y1-y0)/dy))
    for i in range(1,n):x=x0+(x1-x0)*i/n;b.face([(x-t/2,y0,z),(x+t/2,y0,z),(x+t/2,y1,z),(x-t/2,y1,z)],m)
    for i in range(1,k):y=y0+(y1-y0)*i/k;b.face([(x0,y-t/2,z+.002),(x1,y-t/2,z+.002),(x1,y+t/2,z+.002),(x0,y+t/2,z+.002)],m)
def rail(b,p,q,z,h=1.05,step=1.6,m='steel',g='z_sem_glassg'):
    """glass balustrade between two points"""
    if LV<0:return
    with edge(b,p,q):
        L=math.dist(p,q);b.box(0,L,-.025,.025,z+h-.05,z+h,m);n=max(1,round(L/step))
        for u in(z+.09,z+h-.13):b.box(0,L,-.008,.008,u,u+.03,g,'we' if LV>0 else 'webt')      # clear glass: only its edges are drawn, one looks through it
        if LV>0:
            for i in range(n):
                for x in(L*(i+.0)/n+.07,L*(i+1)/n-.07):b.box(x-.008,x+.008,-.008,.008,z+.1,z+h-.1,g,'bt')
        for i in range(n+1):x=L*i/n;b.box(x-.025,x+.025,-.03,.03,z,z+h-.05,m,'tb')
def chars(b,s,x0,x1,y,z,h,m,font=HEI,dep=.08):
    for i,c in enumerate(s):text(b,c,x0+(x1-x0)*(i+.5)/len(s),y,z,h,m,font,dep)
def disc(b,x,y,z,r,m,n=20,r0=0):
    if r0:
        for i in range(n):
            a,c=[2*math.pi*k/n for k in(i,i+1)];b.face([(x+r0*math.cos(a),y,z+r0*math.sin(a)),(x+r*math.cos(a),y,z+r*math.sin(a)),(x+r*math.cos(c),y,z+r*math.sin(c)),(x+r0*math.cos(c),y,z+r0*math.sin(c))],m)
    else:b.fill([(x+r*math.cos(2*math.pi*k/n),y,z+r*math.sin(2*math.pi*k/n)) for k in range(n)],m)
def fan_box(b,x0,x1,y0,y1,z,h=1.6,m='acbox'):
    b.box(x0,x1,y0,y1,z,z+h,m,'b')
    if LV<1:return
    nx,ny=max(1,round((x1-x0)/1.5)),max(1,round((y1-y0)/1.5))
    for i in range(nx):
        for j in range(ny):b.lathe([(.5,z+h+.02),(0,z+h+.02)],'grille',8,x0+(x1-x0)*(i+.5)/nx,y0+(y1-y0)*(j+.5)/ny)
# ------------------------------------------------------------------ 经管新楼 (建华楼 / 李华楼): a glass bar over terracotta blocks
SOF,BT,PT,WT=13.0,29.0,19.0,20.4   # soffit, bar top, podium top, wing top
def bar_face(b,L,shift=0,truss=True,z_from=0):
    """3 storeys of curtain wall, dark storey-high fins staggered row by row"""
    n=round(L/1.32);k=L/n;z=SOF+.55;H=4.72
    for r in range(3):
        a=z+H*r;v=a+3.62;c=a+H
        if c<=z_from:continue
        Q(b,0,L,a,v,0,'z_sem_glass');Q(b,0,L,v,c,0,'z_sem_glass2')
        if LV>=0:
            for zz in(a,v):b.box(0,L,-.09,0,zz-.05,zz+.05,FR,'nwe') if LV>0 else Q(b,0,L,zz-.05,zz+.05,-.02,FR)
        for i in range(n+1):
            x=k*i;f=(i+shift+(3 if r%2 else 0))%6==4
            if f and i<n:b.box(x+.33,x+1.0,-.12 if LV>0 else -.04,0,a+.05,v-.05,'z_sem_fin','n' if LV>0 else 'nbt')
            if LV>=0:b.box(x-.03,x+.03,-.10,0,a,c,FR,'nbt') if LV>1 else Q(b,x-.03,x+.03,a,c,-.022,FR)
        if r==0 and truss and LV>0:
            m=max(1,round(L/7.9));w=L/m
            for i in range(m):
                p,q=w*i,w*(i+1);lo,hi=a+.1,v-.1;d=.32
                s=[(p,-.008,lo),(p+d,-.008,lo),(q,-.008,hi),(q-d,-.008,hi)] if i%2==0 else [(q-d,-.008,lo),(q,-.008,lo),(p+d,-.008,hi),(p,-.008,hi)];b.face(s,'z_sem_truss')
    Q(b,0,L,z+3*H,BT-.5,0,'grille')
def bar_south(b,L):
    """south side of the bar over the court: pale aluminium panels with one ribbon of windows per storey (清華大學李華樓.jpg)"""
    z=SOF+.55;H=4.72;xe=(L-24.,L-24.,L-16.)
    ops=[(1.2,xe[r],z+H*r+.75,z+H*r+3.75) for r in range(3)];W(b,0,L,z,BT-.5,'z_sem_alu',ops,.16)
    for a,c,e,g in ops:
        n=round((c-a)/2.05);G(b,a,c,e,g,.14 if LV>=0 else -.01,n,1,'z_sem_glassd',FR,.07)
        if LV>1:
            for i in range(n):x=a+(c-a)*(i+.32)/n;b.box(x-.03,x+.03,.09,.14,e,g,FR,'nbt')
    joints(b,L,z,BT-.5,1.18,'z_sem_edge',0,1.35 if LV>1 else 0,ops,.02)
PLAIN['z_sem_alu']=((.43,.435,.44),.45,.25)
def strips(b,L,tiers,rng,z0=0,door=(),sp=True):
    """irregular vertical terracotta strips between storey-high glass; tiers = heights"""
    z=z0
    for t,h in enumerate(tiers):
        x=0;e=z+h;Q(b,0,L,z,e,.28,'z_sem_glassd' if LV<0 or t else 'glass_b')
        if LV>=0:
            b.box(0,L,-.05,.28,e-.16,e,FR,'n');zm=z+h*.5;s0,s1=(-.06,.06);b.box(0,L,.12 if s1>.1 else .2,.28,zm+s0,zm+s1,'z_sem_fin','nwe') if LV>0 else Q(b,0,L,zm+s0,zm+s1,.26,'z_sem_fin')
        i=0
        while x<L-.05:
            w=rng.choice((.32,.45,.62,.8));w=min(w,L-x) if i else .9
            if L-x-w<1.3:w=L-x
            if any(a<x+w and c>x for a,c in door) and t==0:x+=w+1.3;i+=1;continue
            b.box(x,x+w,0,.28,z+.02,e-.16,T,'nbt' if LV<1 else 'n')
            if LV>0 and h>5 and x+w<L:Q(b,x,x+w,zm-.02,zm+.02,-.005,'z_sem_terra_j')
            x+=w
            if x>=L-.05:break
            g=rng.choice((1.15,1.5,1.7,1.95));g=min(g,L-x)
            if LV>0:
                if rng.random()<.6:c=x+g;b.box(c-.42,c,.06,.28,z+.02,e-.16,'z_sem_fin','n' if LV>1 else 'nbt')
                elif LV>1:b.box(x+.02,x+.08,.18,.28,z,e-.28,FR,'nbt')
                for zz in(z+.95,zm+1.3):Q(b,x,x+g,zz-.025,zz+.025,.255,FR)
            x+=g;i+=1
        z=e
def redwall(b,L,z1,ops,z0=0,arches=(),joint=True):
    """terracotta wall with storey-high openings; dark floor band in the middle of the tall ones"""
    r=.45
    if arches and LV>=0:
        zc=9.2;W(b,0,L,z0,zc,T,ops,r,rm=FR);O=[arch(a,c,e,g-1.75,10 if LV>1 else 6,1.75) for a,c,e,g in arches];wall(b,0,L,zc,z1,T,O,0,r,FR)
        for o in O:
            x0,x1=o[0][0],o[1][0];z=min(p[1] for p in o);t=max(p[1] for p in o)
            window(b,o,r-.12,FR,4 if LV>0 else 2,6 if LV>0 else 2,.09,.06,.08,'z_sem_glass2');Q(b,x0+.09,x1-.09,z+2.95,z+3.95,r-.066,'z_sem_glassd')
    else:
        W(b,0,L,z0,z1,T,list(ops)+list(arches),r,rm=FR)
        for o in arches:Q(b,*o,0 if LV<0 else r-.06,'z_sem_glass2')
    for a,c,e,g in ops:
        h=g-e;tall=h>5;G(b,a,c,e,g,(r-.06) if LV>=0 else 0,max(2,round((c-a)/1.1)),5 if tall else 2,'z_sem_glassd' if e<3 else 'z_sem_glass2',FR,.09)
        if tall:Q(b,a+.09,c-.09,e+h*.5-.5,e+h*.5+.5,(r-.066) if LV>=0 else -.01,'z_sem_fr')
    if joint:joints(b,L,z0,z1,1.58,'z_sem_terra_j',0,.62 if LV>1 else 0,[(*o[:4],) for o in list(ops)+list(arches)],.016)
# ------------------------------------------------------------------ ground works of 建华楼 / 法图: sunken courts, bridge, stairs, rails (outlines and evidence in patch_jianhua.py)
import patch_jianhua as J
from a_groundtex import G_SIZE as _GS
from kit import SIZE as _KS
_KS.update(_GS)
PLAIN.update(z_sem_cgrey=((.44,.44,.43),.7,0),z_sem_cgrey_j=((.26,.26,.255),.8,0),z_sem_dwall=((.115,.12,.125),.55,0),z_sem_fair=((.25,.255,.26),.6,0),z_sem_void=((.022,.023,.025),.9,0),z_sem_louvre=((.36,.40,.43),.4,.3),z_sem_ltstone=((.56,.54,.49),.75,0),z_sem_whiter=((.70,.70,.68),.6,0))
SL,GR,GC,RUB,CG='g_slab_cool','g_granite','g_lawn_dry','g_slab_old','z_sem_cgrey';JD=J.JD
def flat(b,q,z,m,holes=()):
    if sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q)))<0:q=q[::-1]          # a floor faces up whichever way its outline runs
    b.fill([(x,y,z) for x,y in q],m,[[(x,y,z) for x,y in h] for h in holes])
def krail(b,p,q,kh=.14,h=1.0,glass_=True):
    """glass rail on a granite kerb; the court lies to the right of p->q"""
    with edge(b,p,q):
        L=math.dist(p,q)
        if kh and LV>=0:b.box(0,L,0,.3,0,kh,GR if LV>0 else CG,'b')
    if LV<0:return
    dx,dy=(q[0]-p[0])/L,(q[1]-p[1])/L;o=lambda r:(r[0]-dy*.15,r[1]+dx*.15);rail(b,o(p),o(q),kh,h,1.5 if LV>0 else 6)
def panel(b,L,z0,z1,m=CG,j='z_sem_cgrey_j',dx=1.2,y=0):
    Q(b,0,L,z0,z1,y,m)
    if LV>0 and j:joints(b,L,z0,z1,99,j,0,dx,(),.018,y=y)
def b1(b,L,z0,z1,y,w=1.8):
    """dark glazed basement front"""
    Q(b,0,L,z0,z1,y,'z_sem_glassd')
    if LV>=0:
        n=max(1,round(L/w))
        for i in range(n+1):x=min(max(L*i/n,.05),L-.05);b.box(x-.05,x+.05,y-.1,y,z0,z1,FR,'nbt') if LV>0 else Q(b,x-.05,x+.05,z0,z1,y-.02,FR)
        for z in(z0+.08,z0+2.5,z1-.08):
            if z<z1:Q(b,0,L,z-.05,z+.05,y-.105,FR)
def down(b,p,q,w,z0,z1,land=1,ll=1.4,m=GR,side='z_sem_ggran',rails=(1,1),glass_=False,ms='z_sem_fr'):
    """straight stair going down from p to q, w wide to the left of travel; closed at both sides"""
    L=math.dist(p,q);n=round((z0-z1)/.16);h=(z0-z1)/n;k=n-1;t=(L-land*ll)/(k-land);at={round((k+1)*(i+1)/(land+1))-1 for i in range(land)};x=0;S=[]
    for i in range(k):
        e=x+(ll if i in at else t);S.append((x,e,z0-h*(i+1)));x=e
    P=[(0,z0)];
    for i,(a,e,z) in enumerate(S):
        if i in at:P+=[(a,z),(e,z)]
    P.append((L,z1))
    with edge(b,p,q):
        if LV>0:
            zp=z0
            for a,e,z in S:
                b.face([(a,0,z),(e,0,z),(e,w,z),(a,w,z)],m);b.face([(a,0,z),(a,w,z),(a,w,zp),(a,0,zp)],m);Q(b,a,e,z1,z,0,side);b.face([(e,w,z1),(a,w,z1),(a,w,z),(e,w,z)],side)
                if LV>1:b.face([(a+.03,.1,z+.004),(a+.08,.1,z+.004),(a+.08,w-.1,z+.004),(a+.03,w-.1,z+.004)],'z_sem_dwall')
                zp=z
            b.face([(L,0,z1),(L,w,z1),(L,w,zp),(L,0,zp)],m)
        else:
            for (a,u),(e,v) in zip(P,P[1:]):
                b.face([(a,0,u),(e,0,v),(e,w,v),(a,w,u)],m)
                if v>z1+.01:b.face([(a,0,z1),(e,0,z1),(e,0,v),(a,0,u)],side);b.face([(e,w,z1),(a,w,z1),(a,w,u),(e,w,v)],side)
                else:b.face([(a,0,z1),(e,0,z1),(a,0,u)],side);b.face([(e,w,z1),(a,w,z1),(a,w,u)],side)
        if LV<0:return
        for on,y in zip(rails,(.07,w-.07)):
            if not on:continue
            for (a,u),(e,v) in zip(P,P[1:]):
                b.tube((a,y,u+.98),(e,y,v+.98),.032,ms,6 if LV>0 else 3)
                if glass_:
                    for d in(.12,.88):b.tube((a,y,u+d),(e,y,v+d),.012,'z_sem_glassg',4)
                elif LV>0:b.tube((a,y,u+.5),(e,y,v+.5),.014,ms,4)
                if LV>0:
                    r=max(1,round((e-a)/1.5))
                    for i in range(r+1):x_=a+(e-a)*i/r;z_=u+(v-u)*i/r;b.box(x_-.022,x_+.022,y-.022,y+.022,z_-.12,z_+.97,ms,'bt')
def bedwall(b,q,z0,z1,w,m,top_=GC,dz=.08):
    """raised bed: wall ring with soil dz below its top"""
    if LV<0:b.prism(q,z0,z1,m,mt=top_);return
    b.sweep(q,[(0,z0),(0,z1),(-w,z1),(-w,z1-dz)],m,True);n=len(q);c=[]
    for i in range(n):
        a,p,r=V((*q[i-1],0)),V((*q[i],0)),V((*q[(i+1)%n],0));u=(p-a).normalized();v=(r-p).normalized();na=V((-u.y,u.x,0));nb=V((-v.y,v.x,0));s=na+nb;s=s/max(s.length_squared,1e-6)*2;c.append((p.x+s.x*w,p.y+s.y*w))
    flat(b,c,z1-dz,top_)
def cwalk(q):q=q[::-1];return list(zip(q,q[1:]+q[:1]))        # clockwise round a hole: the hole is on the right
def works(b,rng,px0,px1):
    H=J.JH;NF=J.JNF;P=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    # ================= wells either side of the entrance bridge
    flat(b,[(-69.3,NF),(-.3,NF),(-.3,51.3),(-21,51.3),(-40.5,57.1),(-65.4,61.4),(-65.4,51.2)],JD,SL)
    with edge(b,(-.3,NF),(-69.3,NF)):                       # the terracotta goes down to the basement floor, glazed under every bay
        L=69.;f=lambda x:-.3-x;O=[]
        for i in range(12):
            a=px1-(5.1+5.5*i);c=a-4.4
            if f(c)<L-.3 and f(a)>.3:O.append((f(a),f(c),JD+.12,-1.15))
        W(b,0,L,JD,0,T,O,.4,rm=FR)
        for o in O:G(b,*o,.34 if LV>=0 else 0,4,2,'z_sem_glassd',FR,.08,zs=[JD+2.6])
        joints(b,L,-1.1,0,.55,'z_sem_terra_j',0,0,(),.016)
    for p,q in(((-69.3,NF),(-65.4,51.2)),((-65.4,51.2),(-65.4,61.4)),((-65.4,61.4),(-40.5,57.1)),((-21,51.3),(-.3,51.3)),((-.3,51.3),(-.3,NF))):
        with edge(b,p,q):panel(b,math.dist(p,q),JD,0,CG)
    # bridge 19.5 m wide: pale panels at both sides, the well runs on in the dark below it [A] [9]
    for p,q in(((-40.5,NF),(-40.5,57.1)),((-21,51.3),(-21,NF))):
        with edge(b,q,p):panel(b,math.dist(p,q),-1.75,0,'z_sem_edge','z_sem_cgrey_j',1.2)
    b.face([(-40.5,57.1,-1.75),(-21,51.3,-1.75),(-21,NF,-1.75),(-40.5,NF,-1.75)],'z_sem_dwall')
    with edge(b,(-40.5,57.1),(-21,51.3)):Q(b,0,math.dist((-40.5,57.1),(-21,51.3)),JD,-1.75,0,'z_sem_void')
    if LV>0:
        for x in(-36.,-30.7,-25.5):b.lathe([(.35,JD),(.35,-1.75)],CG,14,x,50.4)
    # planted terrace north of the stair [A] [2]
    q=[(-65.4,54.65),(-50.,54.65),(-50.,55.2),(-40.5,55.2),(-40.5,57.1),(-65.4,61.4)]
    for a,c in((q[0],q[1]),(q[1],q[2]),(q[2],q[3])):
        with edge(b,a,c):panel(b,math.dist(a,c),JD,-.78,CG,'z_sem_cgrey_j',1.2)
    flat(b,q,-.9,GC)
    if LV>=0:b.sweep(q[:4],[(0,-.78),(-.25,-.78),(-.25,-.92)],GR)
    down(b,(-65.4,51.35),(-52.4,51.35),3.1,0,JD,1,1.5)
    # planter wall with the rail on it, at the north-west corner of the house [A]
    with edge(b,(-69.3,NF),(-65.4,51.2)):b.box(0,math.dist((-69.3,NF),(-65.4,51.2)),0,.35,0,.5,GR if LV>0 else CG,'b')
    if LV>=0:rail(b,(-69.42,46.82),(-65.52,51.32),.5,.95)
    krail(b,(-65.4,59.1),(-65.4,61.4));krail(b,(-65.4,61.4),(-40.5,57.1));krail(b,(-40.5,57.1),(-40.5,NF+.05));krail(b,(-21,NF+.05),(-21,51.3));krail(b,(-21,51.3),(-.3,51.3));krail(b,(-.3,51.3),(-.3,NF+.05))
    b.box(-65.7,-65.4,54.6,57.9,0,.14,GR,'b') if LV>=0 else 0
    b.box(-66.1,-65.4,57.9,59.1,0,.62,GR if LV>0 else CG,'b')
    bedwall(b,P(-4.2,-.32,NF+.02,51.28),JD,-.5,.2,CG)        # planted east end [9]
    # ================= court under the bar, round the column [4] [7] [8]
    x0,x1,y0,y1=33.,58.3,23.3,33.2;flat(b,P(x0,x1,y0,y1),JD,SL)
    with edge(b,(x0,y1),(x1,y1)):Q(b,0,x1-x0,JD,0,0,'g_wood_deck')
    with edge(b,(x0,y0),(x0,y1)):Q(b,0,y1-y0,JD,0,0,'g_wood_deck')
    with edge(b,(x1,y1),(x1,y0)):panel(b,y1-y0,JD,0)
    with edge(b,(x1,y0),(x0,y0)):
        L=x1-x0;panel(b,L,-1.1,0);b.face([(0,0,-1.1),(L,0,-1.1),(L,1.2,-1.1),(0,1.2,-1.1)][::-1],CG);b1(b,L,JD,-1.1,1.2)
        b.face([(0,0,JD),(L,0,JD),(L,1.2,JD),(0,1.2,JD)],SL)
        b.face([(0,1.2,JD),(0,0,JD),(0,0,-1.1),(0,1.2,-1.1)][::-1],CG);b.face([(L,0,JD),(L,1.2,JD),(L,1.2,-1.1),(L,0,-1.1)][::-1],CG)
    down(b,(x1,32.95),(42.6,32.95),3.1,0,JD,2,1.5,ms='steel',glass_=True)
    krail(b,(x1,y0),(x0,y0));krail(b,(x0,y0),(x0,y1));krail(b,(x0,y1),(x1,y1));krail(b,(x1,29.7),(x1,y0))
    b.box(38.5,54.,37.12,37.62,0,.5,RUB,'b');b.box(38.45,54.05,37.07,37.67,.5,.56,GR,'') if LV>0 else 0     # ledger stone wall in front of the bed [7] [8]
    # ================= 法图东侧下沉广场
    C=H['court'];flat(b,C,JD,SL)
    zf=-1.9;xe=22.3
    # east: walk above, recessed glazed front with round columns, open to the two light wells
    with edge(b,(18.,-14.6),(18.,-74.3)):panel(b,59.7,zf,0,'z_sem_fair','z_sem_cgrey_j',1.2)
    flat(b,P(18.,xe,-74.3,-14.6),JD,SL)
    with edge(b,(xe,-14.6),(xe,-74.3)):b1(b,59.7,JD,zf,0,1.9)
    for y,p,q in((-14.6,(18.,-14.6),(xe,-14.6)),(-74.3,(xe,-74.3),(18.,-74.3))):
        with edge(b,p,q):Q(b,0,xe-18.,JD,zf,0,CG)
    ys=[(-74.3,-64.),(-56.5,-55.),(-46.4,-14.6)]
    for a,c in ys:b.face([(18.,c,zf),(xe,c,zf),(xe,a,zf),(18.,a,zf)],'z_sem_soffit')
    b.face([(18.,-46.4,zf),(20.3,-46.4,zf),(20.3,-64.,zf),(18.,-64.,zf)],'z_sem_soffit')
    for k in('well_a','well_b'):
        for p,q in cwalk(H[k]):
            with edge(b,p,q):Q(b,0,math.dist(p,q),zf,0,0,CG)
            krail(b,p,q,.14)
        if LV>0:
            (ax,ay),(cx,_),(_,cy),_=H[k]
            for i in range(1,6):y=ay+(cy-ay)*i/6;b.box(ax,cx,y-.06,y+.06,-.42,-.22,'steel','ew')
    if LV>=0:
        for i in range(9):b.lathe([(.42,JD),(.42,zf)],'z_sem_edge',18 if LV>0 else 8,18.75,-17.6-6.7*i)
    # north
    with edge(b,(.2,-14.6),(18.,-14.6)):panel(b,17.8,-1.3,0,'z_sem_fair','z_sem_cgrey_j',1.2);b1(b,17.8,JD,-1.3,0)
    # west: strip below the skylight, the deck in front of the side door of the library, the library itself
    with edge(b,(.2,-30.),(.2,-14.6)):panel(b,15.4,JD,0,'z_sem_dwall',None)
    with edge(b,(-2.9,-30.),(.2,-30.)):Q(b,0,3.1,JD,0,0,'z_sem_dwall')
    with edge(b,(-2.9,-36.5),(-2.9,-30.)):Q(b,0,6.5,JD,0,0,'z_sem_dwall')
    with edge(b,(-12.42,-36.5),(-2.9,-36.5)):panel(b,9.52,-2.4,0,'z_sem_fair','z_sem_cgrey_j',1.2);b1(b,9.52,JD,-2.4,0)
    a,c=(-12.96,-72.95),(-12.42,-36.5);L=math.dist(a,c)
    with edge(b,a,c):
        O=[(1.4+4.4*i,4.6+4.4*i,JD+.1,-1.7) for i in range(8)];W(b,0,L,JD,0,'z_sem_slab',O,.35)
        for o in O:G(b,*o,.3 if LV>=0 else 0,2,2,'z_sem_glassd',FR,.08,zs=[JD+2.6])
    with edge(b,(-12.96,-74.3),(-12.96,-72.95)):Q(b,0,1.35,JD,0,0,CG)
    # south
    with edge(b,(9.7,-74.3),(-12.96,-74.3)):Q(b,0,22.66,JD,0,0,RUB)
    with edge(b,(18.,-74.3),(14.9,-74.3)):Q(b,0,3.1,JD,0,0,RUB)
    with edge(b,(14.9,-74.3),(9.7,-74.3)):Q(b,0,5.2,JD,0,0,CG)
    down(b,(-2.9,-30.),(-2.9,-43.5),3.1,0,JD,1,1.5,side='z_sem_dwall',glass_=True,ms='steel')     # beside the deck [C]
    down(b,(14.9,-74.3),(14.9,-58.5),5.2,0,JD,3,1.5)                                        # broad south stair [B] [S]
    for x in(9.25,14.95):                                   # rubble cheeks stepping down with it
        n=6 if LV>0 else 3;D=15.8/n
        for i in range(n):z=.45+(JD+.2)*(i/n);b.box(x,x+.4,-74.3+D*i,-74.3+D*(i+1),JD,z,RUB,'b')
    for y0_,y1_,z in((-63.,-57.4,-4.2),(-68.6,-63.,-2.8),(-74.28,-68.6,-1.4)):
        bedwall(b,P(.8,9.22,y0_,y1_),JD,z,.35,RUB)
    # pavilion, dark louvred, pale flat roof
    b.box(-3.1,.3,-65.9,-55.6,JD,-2.5,'grille','bt');b.box(-3.35,.55,-66.15,-55.35,-2.5,-2.25,'z_sem_whiter','')
    # beds on the floor
    bedwall(b,P(.5,4.1,-38.,-15.2),JD,JD+.32,.25,GR,GC,.12)
    bedwall(b,[(5.4,-50.5),(17.,-50.5),(17.,-43.6),(13.2,-43.6),(13.2,-18.3),(5.4,-18.3)],JD,JD+.42,.4,GR if LV>0 else CG,'g_lawn',.12)
    if LV>0:                                                # timber benches along the lawn [3]
        for y in(-24.,-31.,-38.):b.box(13.6,14.1,y-1.1,y+1.1,JD+.36,JD+.43,'g_wood_deck','');b.box(13.7,14.,y-.9,y-.8,JD,JD+.36,'z_sem_fr','bt');b.box(13.7,14.,y+.8,y+.9,JD,JD+.36,'z_sem_fr','bt')
    # rails
    krail(b,(.2,-14.6),(18.,-14.6));krail(b,(18.,-14.6),(18.,-74.3));krail(b,(18.,-74.3),(15.35,-74.3));krail(b,(9.25,-74.3),(-12.96,-74.3))
    krail(b,(-12.35,-36.5),(-2.9,-36.5));krail(b,(-2.9,-36.5),(-2.9,-30.));krail(b,(.2,-30.),(.2,-14.6))
    # skylight in the deck: white frame, close louvres a little below the ground [C] [S]
    (ax,ay),(cx,_),(_,cy),_=H['sky']
    for p,q in cwalk(H['sky']):
        with edge(b,p,q):Q(b,0,math.dist(p,q),-.45,0,0,'z_sem_whiter')
        if LV>=0:
            with edge(b,p,q):b.box(-.25,math.dist(p,q)+.25,0,.25,0,.12,'z_sem_whiter','b')
    flat(b,P(ax,cx,ay,cy),-.45,'z_sem_glassd')
    if LV>0:
        n=34
        for i in range(n):y=ay+(cy-ay)*(i+.5)/n;b.box(ax,cx,y-.05,y+.05,-.44,-.14,'z_sem_louvre','ewb')
        for i in range(1,3):x=ax+(cx-ax)*i/3;b.box(x-.08,x+.08,ay,cy,-.3,-.1,'z_sem_whiter','snb')
    b.box(-.5,-.2,ay,cy,0,1.05,'z_sem_dwall','b')
    # car ramp beside the library, white flat roof [C] [S] (its length is an inference)
    (ax,ay),(cx,_),(_,cy),_=H['ramp'];z=-2.4
    b.face([(ax,ay,0),(cx,ay,z),(cx,cy,z),(ax,cy,0)],'g_concrete')
    b.face([(ax,ay,0),(cx,ay,0),(cx,ay,z)][::-1],CG);b.face([(ax,cy,0),(cx,cy,z),(cx,cy,0)][::-1],CG)
    with edge(b,(cx,cy),(cx,ay)):Q(b,0,cy-ay,z,2.5,0,'z_sem_void')
    b.box(cx,-27.,ay-.3,cy+.3,0,2.5,'z_sem_whiter','wbt');b.box(-61.,-26.6,ay-.7,cy+.7,2.5,2.85,'z_sem_whiter','')
    for y0_,y1_ in((ay-.3,ay),(cy,cy+.3)):b.box(-64.6,cx,y0_,y1_,0,.9,CG,'b')
    if LV>=0:
        for x in(-60.,-56.,-52.):
            for y in(ay-.15,cy+.15):b.box(x-.12,x+.12,y-.12,y+.12,.9,2.5,'z_sem_whiter','bt')
    # ================= curved seat wall north of the plaza [B], west side of the wing
    E=[p for p in J.JNEDGE if -20<p[0]<37]
    b.sweep(E[::-1],[(0,0),(0,.46),(-.45,.46),(-.45,0)],'z_sem_ltstone')
    for y,dx in((-36.5,1.9),(-69.4,1.5)):
        b.box(31.5-dx-.6,31.5,y-dx-.4,y+dx+.4,3.2,3.45,'z_sem_fr','e')
        if LV>0:
            with edge(b,(31.35,y+dx),(31.35,y-dx)):G(b,0,2*dx,.02,3.2,0,4,1,'glass',FR,.08);b.box(0,.12,-.0,.15,0,3.2,FR,'nbt')
    # access ramp and platform along the wing, south of the door [B] [S]
    b.box(29.2,31.45,-61.5,-40.2,0,.42,GR if LV>0 else CG,'b')
    if LV>=0:rail(b,(29.3,-40.3),(29.3,-61.4),.42,.95)
def sem_new(s):
    b=s.b;rng=s.rng
    X0,X1,Y0,Y1=-74.5,65.5,-3.6,35.7            # glass bar
    px0,px1,py0,py1=-70.,9.5,-2.6,46.7          # podium
    wx0,wx1,wy0,wy1=31.5,64.1,-75.5,19.5        # east wing
    # --- bar
    q=R(X0,X1,Y0,Y1)
    for (p,r,L),sh in zip(edges(q),(0,2,1,3)):
        with edge(b,p,r):bar_south(b,L) if sh==0 else bar_face(b,L,sh)
    b.sweep(q,[(-.05,SOF+.02),(.16,SOF+.02),(.16,SOF+.5),(0,SOF+.55)],'z_sem_edge',True)
    b.sweep(q,[(0,BT-.62),(.75,BT-.5),(.75,BT-.12),(.0,BT),(-.35,BT),(-.35,BT-1.1)],'z_sem_edge',True)
    b.fill([(x,y,BT-1.1) for x,y in q],'z_sem_pave');grid(b,X0+.4,X1-.4,Y0+.4,Y1-.4,BT-1.092,5,5,'z_sem_joint')
    # soffit: visible outside the blocks below
    for a,c,d,e in((X0,px0,Y0,Y1),(px0,px1,Y0,py0),(px1,wx0,Y0,Y1),(wx0,X1,wy1,Y1),(wx1,X1,Y0,wy1)):
        z=SOF+.02;b.face([(a,e,z),(c,e,z),(c,d,z),(a,d,z)],'z_sem_soffit')
        if LV>0:
            n=max(1,round((c-a)/3.3));k=max(1,round((e-d)/1.65))
            for i in range(1,n):x=a+(c-a)*i/n;b.face([(x-.015,e,z-.004),(x+.015,e,z-.004),(x+.015,d,z-.004),(x-.015,d,z-.004)],'z_sem_duct')
            for i in range(1,k):y=d+(e-d)*i/k;b.face([(a,y+.015,z-.005),(c,y+.015,z-.005),(c,y-.015,z-.005),(a,y-.015,z-.005)],'z_sem_duct')
    # --- podium north box, 19 m high, sides
    n0=py1;OPW=[(8.4,11.6),(12.5,16.9),(17.9,21.4),(22.4,26.4),(27.2,30.4),(33.0,38.6),(40.6,44.4)]
    with edge(b,(px0,py1),(px0,py0)):   # west front to 学堂路
        ops=[(a,c,.5 if i not in(2,4) else .15,8.6) for i,(a,c) in enumerate(OPW)]+[(a,c,9.95,12.3) for a,c in OPW[3:]];L=py1-py0
        redwall(b,Y1 and L,SOF,ops);Q(b,0,py1-Y1,SOF,PT,0,T);joints(b,py1-Y1,SOF,PT,1.58,'z_sem_terra_j',0,1.2 if LV>1 else 0,(),.022,off=.36)
        for a,c in(OPW[2],OPW[4]):
            if LV>0:
                b.box(a+.05,c-.05,-1.5,.4,3.05,3.2,FR);n=4
                for i in range(n+1):x=a+(c-a)*i/n;b.box(x-.05,x+.05,.22,.4,.15,3.05,'steel','nb')
                b.box(a-.3,c+.3,-1.2,.4,0,.15,'granite','b')
    NW=[(5.1+5.5*i,9.5+5.5*i,.6,8.5) for i in range(4)];AR=[(6.0+5.5*i,10.4+5.5*i,9.85,17.15) for i in range(4)]
    LN=px1-px0;ga,gc=32.,48.
    with edge(b,(px1,py1),(px0,py1)):   # north front, seen from the lawn: arches - glass hall - arches
        redwall(b,ga,PT,NW,0,AR)
        with b.at(gc):
            Ls=LN-gc;f=lambda O:[(Ls-c,Ls-a,e,g) for a,c,e,g in O][::-1];redwall(b,Ls,PT,f(NW),0,f(AR))
        Q(b,ga,gc,0,PT-1.2,.9,'z_sem_glass');b.box(ga,gc,0,.9,PT-1.2,PT,T,'n');b.face([(ga,0,0),(ga,.9,0),(ga,.9,PT-1.2),(ga,0,PT-1.2)][::1],T);b.face([(gc,.9,0),(gc,0,0),(gc,0,PT-1.2),(gc,.9,PT-1.2)],T)
        if LV>=0:
            for i in range(9):x=ga+2*i;b.box(max(ga,x-.05),min(gc,x+.05),.72,.9,0,PT-1.2,FR,'nbt')
            for i in range(1,12):z=i*1.49;b.box(ga,gc,.78,.9,z-.04,z+.04,FR,'nwe')
            b.box(ga+4,gc-4,-1.8,.9,3.4,3.62,FR)
        if LV>0:
            for i,c_ in enumerate('建华楼'):text(b,c_,LN-4.3,0,PT-3.3-1.35*i,1.45,T,KAI,.09)
            text(b,'清华大学经济管理学院',gc-6.6,0,PT-1.0,1.25,'gold',KAI,.1,1.0)
    with edge(b,(px1,py0),(px1,py1)):   # passage side; the northern part is blank and carries the name
        L=py1-py0;ops=[(3+6.6*i,7.6+6.6*i,.4,7.2) for i in range(4)]+[(3+6.6*i,7.6+6.6*i,8.6,12.1) for i in range(4)]
        redwall(b,L,SOF,ops);Q(b,L-(py1-Y1),L,SOF,PT,0,T);joints(b,L,SOF,PT,1.58,'z_sem_terra_j',L-(py1-Y1),1.2 if LV>1 else 0,(),.022,off=.36)
        if LV>0:chars(b,'清华大学',40.5,45.5,-.03,5.3,.75,'z_sem_dletter',KAI,.05);chars(b,'经济管理学院',38.9,47.1,-.03,3.9,.95,'z_sem_dletter',KAI,.05)
    with edge(b,(px0,py0),(px1,py0)):   # south side to the sunken court
        c=cols(LN,5.6,4.2,1.5);redwall(b,LN,SOF,[(a,d,.5,7.8) for a,d in c]+[(a,d,9.1,12.2) for a,d in c])
    q2=R(px0,px1,Y1,py1);b.fill([(x,y,PT-1.1) for x,y in q2],'z_sem_pave');b.sweep([(px1,Y1),(px1,py1),(px0,py1),(px0,Y1)],[(0,PT-.0),(-.4,PT),(-.4,PT-1.1)],T)
    b.box(px0+.5,px0+.9,Y1,py1-.5,PT-1.1,PT-1.0,'z_sem_joint','b') if LV>1 else 0
    gx0,gx1=px1-gc+.5,px1-ga-.5
    b.box(gx0,gx1,Y1+.3,py1-1,PT-1.1,PT-.55,'z_sem_fr','bt');b.face([(gx0,Y1+.3,PT-.55),(gx1,Y1+.3,PT-.55),(gx1,py1-1,PT-.55),(gx0,py1-1,PT-.55)],'z_sem_blue');grid(b,gx0,gx1,Y1+.3,py1-1,PT-.54,2,2.4,'z_sem_fr')
    # --- east wing: strips; three double storeys, metal roof edge, the bar rides on its north part
    t3=[6.4,6.5,WT-.42-12.9]      # up to the metal edge
    with edge(b,(wx1,wy1),(wx0,wy1)):strips(b,wx1-wx0,[6.4,SOF-6.4],rng,0,((12,16),))
    for (p,r) in(((wx0,Y0),(wx0,wy0)),((wx0,wy0),(wx1,wy0)),((wx1,wy0),(wx1,Y0))):
        with edge(b,p,r):strips(b,math.dist(p,r),t3,rng,sp=False)
    with edge(b,(wx1,Y0),(wx1,wy1)):strips(b,wy1-Y0,[6.4,SOF-6.4],rng)
    with edge(b,(wx0,wy1),(wx0,Y0)):strips(b,wy1-Y0,[6.4,SOF-6.4],rng)
    path=[(wx0,Y0),(wx0,wy0),(wx1,wy0),(wx1,Y0)];b.sweep(path,[(0,WT-.42),(.12,WT-.40),(.12,WT-.02),(-.4,WT),(-.4,WT-.9)],'z_sem_edge')
    b.fill([(x,y,WT-.9) for x,y in R(wx0+.35,wx1-.35,wy0+.35,Y0)],'z_sem_pave');grid(b,wx0+.5,wx1-.5,wy0+.5,Y0,WT-.892,5,5,'z_sem_joint')
    # column, entrance glazing under the bar, low granite edge of the court
    b.lathe([(1.25,JD),(1.25,SOF)],'z_sem_edge',28 if LV>0 else 10,47.7,28.2)
    if LV>0:
        for i in range(-2,5):b.lathe([(1.262,i*2.6-.02),(1.262,i*2.6+.02)],'z_sem_duct',28,47.7,28.2)
    works(b,rng,px0,px1)
    # roof plant (satellite)
    z=BT-1.1;zw=WT-.9
    if LV>=0:
        for x,y0,y1,w in((-43,13,34,1.1),(-41,13,34,1.1),(-36,16,34,.9),(-33,16,34,.9),(-28,4,34,1.),(-24.5,18,33,.8),(11,20,29,1.),(24,18,24,.9),(26.5,18,24,.9)):b.box(x-w/2,x+w/2,y0,y1,z+.5,z+1.5,'z_sem_duct','');feet(b,x-w/2,x+w/2,y0,y1,z,z+.5)
        for x0,x1,y0,y1 in((-64,-52,31,32.2),(14,25,26,29),(-20,-14,18,31),(-46,-40,3,14),(26,37,1,3),(38,48,4,8),(-66,-61,18,22),(-35,-28,10,16)):fan_box(b,x0,x1,y0,y1,z,1.7,'z_sem_duct')
        for x0,x1,y0,y1 in((-60,-54,18,30),(-35,-24,-2.5,9)):b.box(x0,x1,y0,y1,z,z+1.2,'z_sem_edge','bt');b.face([(x0,y0,z+1.2),(x1,y0,z+1.2),(x1,y1,z+1.2),(x0,y1,z+1.2)],'grille')
        b.box(-55,30,16.3,16.7,z,z+.6,'z_sem_duct','b')
        for x0,x1,y0,y1,h in((38,53,-9,-5,1.6),(36,41,-33,-14,1.8),(41.5,43,-33,-14,1.2),(53,60,-24,-14,1.4)):fan_box(b,x0,x1,y0,y1,zw,h,'z_sem_duct')
    for x0,x1,y0,y1,h in((37,46,-44,-36,3.4),(37,56,-64,-53,3.)):b.box(x0,x1,y0,y1,zw,zw+h,'z_sem_pave','b')
    # glass footbridge to 舜德楼: from the wing under the bar's east end, supported by a forked concrete pier (web_sem8)
    x0,x1,yc=wx1,84.2,1.6;zb,zt=9.0,12.4;b.box(x0,x1,yc-1.7,yc+1.7,zb-.5,zb,'z_sem_fr','we');b.box(x0,x1,yc-1.8,yc+1.8,zt,zt+.3,'alu_white','we')
    for y,r in((yc-1.65,0),(yc+1.65,180)):
        with b.at((x0 if r==0 else x1),y,0,r):G(b,0,x1-x0,zb,zt,0,10,1,'z_sem_glass2',FR,.08)
    for sgn in(-1,1):b.box(79.6,81.0,yc+sgn*1.15-.35,yc+sgn*1.15+.35,0,zb-1.3,'z_sem_edge','bt')
    b.box(79.4,81.2,yc-1.7,yc+1.7,zb-1.3,zb-.5,'z_sem_edge','')
# ------------------------------------------------------------------ 廖凯原楼 (法律图书馆), traced from the frontal photo web_lawlib.jpg, 30.6 px per metre
LA=[(291,313),(377,410),(463,484),(516,534),(594,623),(652,687),(758,789),(861,890),(928,965),(1030,1059),(1113,1142),(1212,1241),(1303,1327)]
LB=[(318,345),(396,423),(465,481),(513,532),(558,588),(655,685),(769,805),(875,905),(949,979),(1020,1050),(1130,1159),(1243,1279)]
LC=[(303,329),(378,405),(454,481),(512,560),(607,636),(685,713),(762,791),(839,868),(916,945),(994,1024),(1072,1102),(1150,1179),(1229,1258),(1308,1336)]
LD=[(280,312),(357,387),(433,463),(512,560),(587,615),(663,692),(740,770),(817,846),(895,923),(973,1001),(1051,1080),(1129,1158),(1207,1236),(1286,1315)]
RA=[(1464,1494),(1539,1561),(1608,1637)];RB=[(1449,1479),(1550,1572),(1626,1652)];RC=[(1491,1522),(1592,1615)];RD=[(1465,1495),(1545,1572),(1622,1650)];RE=[(1443,1475),(1521,1549),(1598,1630)]
LTOP=25.45;pz=lambda p:(860-p)/30.6;px=lambda p:(p-240)/30.6
def law(s):
    b=s.b;rng=s.rng;x0,x1,y0,y1=-21.3,31.9,-28.6,19.1;D=.62;q=R(x0,x1,y0,y1)
    N=[(pz(212),LTOP-.3),(pz(338),pz(212)),(pz(613),pz(408)),(pz(743),pz(613)),(.45,pz(743))]        # slab rows, left part
    S=[(pz(212),LTOP-.3),(pz(310),pz(212)),(pz(436),pz(310)),(pz(723),pz(514)),(.45,pz(723))]        # shifted rows, right part
    LO=[(pz(212),LTOP-.3),(pz(310),pz(212)),(14.4,pz(310)),(10.9,14.4),(4.6,8.3),(.45,4.6)]          # lowest version: four rows over the ribbon
    def slabs(a,c,zz,slots,L,dy=0):
        """stone slabs between slots; corners belong to the start of each wall"""
        x=a;z,t=zz
        for p,r in list(slots)+[(c,c)]:
            if p-x>.05:
                e0,e1=x<.01,p>L-.01;xe=p-D if e1 else p;Q(b,x,p,z,t,dy,'z_sem_slab')
                if LV>=0:
                    b.face([(x,dy,t),(p,dy,t),(xe,D,t),(x,D,t)],'z_sem_slab');b.face([(x,D,z),(xe,D,z),(p,dy,z),(x,dy,z)],'z_sem_slab')
                    if not e0:b.face([(x,D,z),(x,dy,z),(x,dy,t),(x,D,t)],'z_sem_slab')
                    if not e1:b.face([(p,dy,z),(p,D,z),(p,D,t),(p,dy,t)],'z_sem_slab')
                if LV>1:
                    k=max(1,round((t-z)/.98))
                    for i in range(1,k):zc=z+(t-z)*i/k;Q(b,x,p,zc-.011,zc+.011,dy-.004,'z_sem_slab_j')
                    k=max(1,round((p-x)/.75))
                    for i in range(1,k):xc=x+(p-x)*i/k;Q(b,xc-.009,xc+.009,z,t,dy-.0045,'z_sem_slab_j')
            x=r
        if LV>=0:
            for p,r in slots:
                h=t-z
                for zz_ in ([z+h*f for f in(.17,.34,.52,.7,.86)] if LV>0 else [z+h*.5]):Q(b,p,r,zz_-.03,zz_+.03,D-.03,FR)
                for xx in(p+.035,r-.035):Q(b,xx-.035,xx+.035,z,t,D-.032,FR)
    def ribbon(a,c,z,t,nz=3):
        n=max(1,round((c-a)/2.68))
        for i in range(n+1):x=a+(c-a)*i/n;Q(b,x-.04,x+.04,z,t,D-.03,FR)
        for i in range(nz+1):zc=z+(t-z)*i/nz;Q(b,a,c,zc-.04,zc+.04,D-.028,FR)
    def auto(L,rows,a,c):
        """same pattern for the walls without a frontal photo"""
        for k,zz in enumerate(rows):
            x=a+rng.uniform(1.2,2.0);sl=[]
            while x<c-1.6:w=rng.choice((.72,.85,.95,1.1));sl.append((x,x+w));x+=w+rng.choice((1.6,1.9,2.4,2.8,3.1) if k<len(rows)-2 else (1.55,1.65,1.75))
            slabs(a,c,zz,sl,L)
    for k,(p,r,L) in enumerate(edges(q)):   # 0 south 1 east 2 north 3 west
        with edge(b,p,r):
            Q(b,D,L-D,0,LTOP-.3,D,'z_sem_lawglass')
            if LV>0:   # varied reflections
                for _ in range(26):xc=rng.uniform(1,L-3);zc=rng.uniform(1,22);Q(b,xc,min(xc+rng.uniform(1,4),L-.7),zc,zc+rng.uniform(.8,3),D-.004-_*.0004,'z_sem_lawglass2')
            if k==3:
                xs=px(1366);xt=px(1416)
                for zz,sl in zip(N[:4],(LA,LB,LC,LD)):slabs(0,xs,zz,[(px(a),px(c)) for a,c in sl],L)
                slabs(0,px(512),N[4],[(px(a),px(c)) for a,c in LD[:3]],L)
                for zz,sl in zip(S,(RA,RB,RC,RD,RE)):slabs(xt,L,zz,[(px(a),px(c)) for a,c in sl],L)
                if LV>=0:
                    ribbon(D,xs,pz(408),pz(340));ribbon(xs,L-D,pz(514),pz(436))
                    for i in range(26):zc=.9+.93*i;Q(b,xs,xt,zc-.03,zc+.03,D-.03,FR)
                    for x in(xs+.04,xt-.04):Q(b,x-.04,x+.04,0,24.4,D-.031,FR)
                    ribbon(px(512),px(680),0,pz(745),2);ribbon(px(1240),px(1410),0,pz(745),2)
                # entrance: dark flat canopy, stone cheek walls, glass doors, three steps
                a,c=px(740),px(1180);b.box(a,c,-4.2,.5,pz(742),pz(722),'z_sem_fin','n')
                for u,v in((px(680),px(846)),(px(1075),px(1238))):b.box(u,v,-1.9,.55,.0,pz(752),'z_sem_slab','bn')
                u,v=px(846),px(1075);G(b,u,v,.4,pz(752),.2,9,2,'glass',FR,.1,zs=[2.75]);b.box(u,v,-2.6,.55,0,.4,'granite','bn');b.box(u-.3,v+.3,-2.95,-2.6,0,.27,'granite','bn');b.box(u-.6,v+.6,-3.3,-2.95,0,.135,'granite','bn')
                if LV>0:
                    for i in range(1,3):xx=u+(v-u)*i/3;b.box(xx-.28,xx+.28,-.05,.2,.4,3.5,FR,'nb')
                    b.box(px(512),px(660),-1.2,.6,pz(745),pz(738),'z_sem_fin','n');b.box(px(1238),px(1410),-1.2,.6,pz(750),pz(743),'z_sem_fin','n')
                b.box(px(240),px(680),-2.4,-2.2,0,.35,'z_sem_slab','b');rail(b,(px(258),-2.3),(px(640),-2.3),.35,.95);b.box(px(1240),px(1690),-2.4,-2.2,0,.35,'z_sem_slab','b');rail(b,(px(1250),-2.3),(px(1690),-2.3),.35,.95)
                if LV>0:chars(b,'廖凯原楼',px(262),px(432),-.3,pz(108),.70,'alu_grey',HEI,.12);text(b,'Leo KoGuan Law Building',px(348),-.3,pz(129),.45,'alu_grey',ARI,.10,1.0)
                if LV>0: # rails that carry the letters
                    for z,u,v in((pz(108)+.12,262,432),(pz(129)+.08,262,434)):
                        b.box(px(u),px(v),-.30,-.26,z,z+.04,'z_sem_fin','')
                        for f in(.06,.5,.94):x=px(u)+(px(v)-px(u))*f;b.box(x-.02,x+.02,-.26,D,z,z+.04,'z_sem_fin','ns')
            else:
                # the ribbon steps down round the house (清華大學法圖.jpg shows east and north): west part of the north side high, rest and NE corner middle, east side low behind a glass strip
                def strip(t):
                    if LV<0:return
                    for i in range(26):zc=.9+.93*i;Q(b,t,t+1.63,zc-.03,zc+.03,D-.03,FR)
                    for x in(t+.04,t+1.59):Q(b,x-.04,x+.04,0,24.4,D-.031,FR)
                rib=lambda a,c,u,v:ribbon(a,c,u,v) if LV>=0 else 0
                if k==0:t=px(1700)-px(1416);auto(L,S,0,t);auto(L,LO,t+1.63,L);strip(t);rib(D,t,pz(514),pz(436));rib(t+1.63,L-D,LO[4][1],LO[3][0])
                elif k==1:t=L-11.2-1.63;auto(L,LO,0,t);auto(L,S,t+1.63,L);strip(t);rib(D,t,LO[4][1],LO[3][0]);rib(t+1.63,L-D,pz(514),pz(436))
                else:t=L-9.5;auto(L,S,0,t);auto(L,N,t,L);rib(D,t,pz(514),pz(436));rib(t,L-D,pz(408),pz(340))
    b.sweep(q,[(.0,0),(.0,.45),(-D,.45)],'z_sem_ggran',True) if LV>=0 else 0
    bedwall(b,[(-34.,-21.),(-26.,-21.),(-26.,-17.),(-34.,-17.)],0,.45,.3,GR if LV>0 else CG,GC)     # raised bed south of the forecourt (清華大學法律圖書館.jpg)
    b.sweep(q,[(-D,LTOP-.3),(0,LTOP-.3),(0,LTOP),(-.9,LTOP),(-.9,LTOP-1.3)],'z_sem_slab',True)
    # roof with ribs, dark light well, plant around it
    zr=LTOP-1.3;wx,wy=5.6,-2.8;h=7.2;hole=[(wx-h,wy-h),(wx+h,wy-h),(wx+h,wy+h),(wx-h,wy+h)];b.fill([(x,y,zr) for x,y in R(x0+.75,x1-.75,y0+.75,y1-.75)],'z_sem_lawroof',[[(x,y,zr) for x,y in hole[::-1]]])
    if LV>0:
        for i in range(1,26):
            x=x0+(x1-x0)*i/26
            for a,c in(((y0+1,wy-h-.3),(wy+h+.3,y1-1)) if wx-h-.3<x<wx+h+.3 else ((y0+1,y1-1),)):b.box(x-.22,x+.22,a,c,zr,zr+.12,'z_sem_lawrib','b')
    for p,r,L in edges(hole[::-1]):   # clockwise ring: walls look into the well
        with edge(b,p,r):
            G(b,0,L,zr-9,zr+.0,0,8,3,'z_sem_glassd',FR,.08);b.box(0,L,-.0,.3,zr-.02,zr+.9,'z_sem_edge','b')
    b.lathe([(8,zr-9),(7,zr-7.2),(4,zr-5.8),(0,zr-5.2)],'z_sem_glassg',16 if LV>0 else 8,wx,wy);b.fill([(x,y,zr-9) for x,y in hole],'z_sem_fin')
    for a,c,d,e,hh in((14.5,21.5,5,11,3.2),(-6.5,-1,4.5,11,2.6),(15,21,-18,-12,2.8),(-6,3,-17,-12.5,2.2),(8,12,5.5,9,3)):b.box(a,c,d,e,zr,zr+hh,'z_sem_edge','b')
    if LV>=0:
        for i in range(4):
            for j in range(6 if LV>0 else 1):b.box(14.4+2.2*i,15.6+2.2*i,-10.5+2.3*j,-9+2.3*j if LV>0 else 3,zr,zr+1.5,'acbox','b')
        for i in range(4):fan_box(b,1+2.6*i,3+2.6*i,-17,-11.5,zr,1.6)
        
        for a,c,d,e in((-2,6,12,12.8),(20,29,-23,-22.2)):b.box(a,c,d,e,zr+.6,zr+1.4,'z_sem_duct','');feet(b,a,c,d,e,zr,zr+.6)
        for x,y in((-17,14),(-15,-22),(24,-18),(-10,17)):b.box(x-.15,x+.15,y-2.5,y+2.5,zr+.5,zr+.9,'steel','');feet(b,x-.15,x+.15,y-2.5,y+2.5,zr,zr+.5)
# ------------------------------------------------------------------ 纳米科技楼 (清华-富士康): sandstone box, cream frame grid on the west
def nano(s):
    b=s.b;rng=s.rng;x0,x1,y0,y1=-20.7,31.1,-29.8,19.9;q=R(x0,x1,y0,y1);TN='z_sem_tan';CR='z_sem_cream';zp=1.7;F=[zp,6.1,10.6,15.1,19.5,23.2];TOP=24.0;L=y1-y0
    def course(b,L,ops=(),a=0,z0=0,z1=TOP):
        joints(b,L,z0,z1,.62 if LV>1 else 1.24,'z_sem_tan_j',a,0,ops,.03)
        if LV>0:
            for z in F[1:5]:
                for u,v in [(a,L)]:Q(b,u,v,z-.05,z+.05,-.008,'z_sem_tan_j') if not ops else 0
    # west front: 0 = north corner. grid of 6.2 m bays, blank wall with the signs at the south end
    fx,sx=1.6,L-9.3;nb=6;bw=(sx-fx)/nb
    with edge(b,(x0,y1),(x0,y0)):
        Q(b,0,fx,0,TOP,0,TN);course(b,fx);Q(b,sx,L,0,TOP,0,TN);course(b,L,a=sx);b.box(fx,sx,-.05,1.62,0,zp,'z_sem_ggran','n')
        g=1.6      # glass line behind the frame
        for f,(za,zb) in enumerate(zip(F,F[1:])):
            if f<4:
                Q(b,fx,sx,za,zb,g,'glass_b' if f else 'glass');n=nb*4
                if LV>=0:
                    for i in range(n+1):x=fx+(sx-fx)*i/n;Q(b,x-.05,x+.05,za,zb,g-.03,'frame_al')
                    b.box(fx,sx,.02,g,zb-.55,zb+(.5 if f==3 else -.1),'z_sem_fin','n')
            if LV>=0:b.face([(fx,0,za+.0),(fx,g,za),(fx,g,zb),(fx,0,zb)],TN);b.face([(sx,g,za),(sx,0,za),(sx,0,zb),(sx,g,zb)],TN)
            if f==0:continue
            for i in range(nb):
                if i==nb-1 and f in(1,2):continue            # the entrance bay is open glass, two storeys
                a,c=fx+bw*i,fx+bw*(i+1)
                if f==4:continue
                k=11 if LV>0 else 5
                if LV>=0:
                    u,v=za+.45,zb-.45
                    for j in range(k):
                        z=u+(v-u)*(j+.5)/k;w=.075 if LV>0 else .2;b.box(a+.25,c-.25,.29,.43,z-w,z+w,'z_sem_louv','nwe')
        if LV>=0:   # the two wall ends that stand above the roof terrace are bodies, not sheets
            b.box(fx-.3,fx,.3,g,F[4],TOP,TN,'bs');b.box(.5,fx,.02,.3,F[4],TOP,TN,'bsew');b.box(sx,sx+.3,.3,g,F[4],TOP,TN,'bs')
        for f,z in enumerate(F[1:]):b.box(fx-.1,sx+.1,-.35,.35,z-.32,z+.32,CR,'')      # storey beams
        for i in range(nb+1):
            x=fx+bw*i;b.box(x-.3,x+.3,-.3,.3,F[1]-.3,F[5],CR,'bt')
            if i<nb:
                m=x+bw/2
                for f in(1,2,3,4):w=.09 if f<3 else .2;b.box(m-w,m+w,-.2 if f>2 else .1,.25,F[f],F[f+1],CR if f>2 else 'frame_al','bt') if not(i==nb-1 and f<3) else 0
        for i in range(nb+1):x=fx+bw*i;b.cyl(.28,zp,F[1]-.3,CR,x+(0 if 0<i<nb else .4 if i==0 else -.4),.9,10,False)
        # entrance bay: glass box, steel canopy, broad stair (Commons 清華—富士康納米科技研究中心)
        a,c=sx-bw,sx;G(b,a+.3,c-.3,F[1]+.3,F[3]-.35,.5,6,6,'z_sem_glassg','frame_al',.07);G(b,a+.4,c-.2,zp,F[1]-.9,1.0,5,1,'glass','steel',.12,zs=[zp+2.6]);b.box(a+.4,c-.2,.5,1.0,F[1]-.9,F[1]-.3,TN,'n')
        if LV>=0:
            za=F[1]+.6;b.box(a-.2,c+.4,-3.0,-.35,za,za+.05,'z_sem_glassg','')
            for i in range(5):
                x=a+.3+(c-a-.5)*i/4;b.fill([(x+.05,-3.0,za+.05),(x+.05,-.35,za+.05),(x+.05,-.35,za+.45)],'steel');b.fill([(x,-.35,za+.45),(x,-.35,za+.05),(x,-3.0,za+.05)],'steel');b.face([(x,-3.,za+.05),(x+.05,-3.,za+.05),(x+.05,-.35,za+.45),(x,-.35,za+.45)],'steel')
                if LV>0:b.tube((x,-2.7,za+.1),(x,-.3,F[2]+2.6),.03,'steel',5)
        n=11
        for i in range(n):b.box(a-.6,c+.6,-(1.2+(n-1-i)*.36),.0,zp/n*i,zp/n*(i+1),'granite','nb')
        for x in(a-.95,c+.6):
            for j in range(3 if LV>0 else 1):b.box(x,x+.4,-(5.3-1.7*j),-(5.3-1.7*(j+1)) if LV>0 else 0,0,.6+.65*j if LV>0 else 1.8,'granite','b')
        if LV>0:
            text(b,'TFNRC',sx+5.6,-.03,F[4]+1.5,1.25,'steel','/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf',.08);chars(b,'清华-富士康纳米科技研究中心',sx+1.0,sx+8.4,-.03,4.55,.52,'steel',HEI,.06);text(b,'TSINGHUA-FOXCONN NANOTECHNOLOGY RESEARCH CENTER',sx+4.7,-.03,4.1,.20,'steel',ARI,.04)
            for zc,sc,xc in((F[4]+2.0,1.,sx+2.2),(6.0,.8,sx+4.9)):    # the N of little beads
                for i in range(5):
                    for dx in(-.55,0,.55):b.box(xc+dx*sc+(i-2)*.12*sc-.09,xc+dx*sc+(i-2)*.12*sc+.09,-.1,0,zc+(i-2)*.24*sc-.08+dx*-.6*sc,zc+(i-2)*.24*sc+.08+dx*-.6*sc,'steel','n')
    # north: louvred stair shaft at the west corner, body with pairs of small windows, ground floor set back
    LN=x1-x0;sh=(LN-7.0,LN-2.0)
    with edge(b,(x1,y1),(x0,y1)):
        zc=6.0;P=[LN-10.2,LN-13.6,LN-18.6,LN-23.0,LN-28.4,LN-31.8,LN-37.0,LN-42.4,LN-46.];ops=[]
        for f in range(1,5):
            for j,p in enumerate(P):
                if (j*3+f*2)%5==0:continue
                z=F[f]+1.15;ops.append((p-.7,p+.7,z-.1,z+1.95))
        ops=[o for o in ops if o[3]<21.6];SO=[(sh[0]+.6,sh[1]-.2,F[f]+.9,F[f]+3.7) for f in(1,2,3)];b.box(0,LN-8,-.0,1.8,zc-.25,zc,TN,'nwet') if LV>=0 else 0
        W(b,0,LN-8,zc,TOP,TN,ops,.22);W(b,LN-8,LN,zc,TOP,TN,SO+[(sh[0]+.6,sh[1]-.2,21.0,23.1)],.3)
        for o in ops:G(b,*o,.18 if LV>=0 else 0,2,2,'glass','frame_al',.06,zs=[o[2]+1.25])
        for a,c,e,g in SO:
            Q(b,a,c,e,g,.28 if LV>=0 else 0,'grille')
            if LV>=0:
                for i in range(8 if LV>0 else 4):z=e+(g-e)*(i+.5)/(8 if LV>0 else 4);b.box(a,c,.02,.25,z-.09,z+.09,'z_sem_louv','nwe')
        if LV<0:Q(b,sh[0]+.6,sh[1]-.2,21,23.1,0,'z_sem_glass')
        course(b,LN,ops+SO+[(sh[0]+.6,sh[1]-.2,21.0,23.1)],0,zc,TOP)
        GO=[(4+7*i,8.6+7*i,1.9,4.5) for i in range(6)]
        with b.at(0,1.8 if LV>=0 else 0):
            winrow(b,LN-8,0,zc-.25 if LV>=0 else zc,TN,GO,nx=3,nz=2)
        with b.at(LN-8):W(b,0,8,0,zc,TN,[(1.6,5.8,1.7,4.6)],.3);G(b,1.6,5.8,1.7,4.6,.25 if LV>=0 else 0,4,3,'glass',FR);b.box(1.2,6.2,-1.1,0,4.9,5.05,'frame_al','n') if LV>=0 else 0;b.face([(0,1.8,0),(0,0,0),(0,0,zc),(0,1.8,zc)],TN)
        if LV>=0:b.face([(.004,0,0),(.004,1.8,0),(.004,1.8,zc),(.004,0,zc)],TN)
        course(b,LN,[(LN-6.4,LN-2.2,1.7,4.6)],LN-8,0,zc)
    # east and south: same stone, regular windows (inferred)
    with edge(b,(x1,y0),(x1,y1)):
        c=cols(L,5.0,1.3,2);ops=[(a+d,e+d,F[f]+1.1,F[f]+2.9) for a,e in c for f in range(4) for d in(-.9,.9)];winrow(b,L,0,TOP,TN,ops,nx=2,nz=2,fr='frame_al',rng=rng);course(b,L,ops)
    with edge(b,(x0,y0),(x1,y0)):
        c=cols(LN-10,6.2,5.0,.4);ops=[(9+a,9+e,F[f]+.6,F[f]+3.6) for a,e in c for f in range(4)];winrow(b,LN,0,TOP,TN,ops,nx=4,nz=2,fr='frame_al',rng=rng);course(b,LN,ops)
        b.box(9,LN-7,-1.6,0,F[4]+.2,F[4]+.5,CR,'n')
    # roof: terraces, L-shaped glass, frame grid, round-ended hall (satellite, shifted back from its lean)
    zr=F[4]+.5;b.fill([(x,y,zr) for x,y in q],'z_sem_terrace');b.sweep([(x0,y0+9.3),(x0,y0),(x1,y0),(x1,y1),(x0+7.4,y1)],[(0,TOP),(-.5,TOP),(-.5,zr)],CR)
    with b.at(x0,y1-.5):   # back of the open top storey of the corner shaft
        W(b,0,7.4,zr,TOP,CR,[(2.2,6.4,21.0,23.1)],0);b.face([(0,0,TOP),(7.4,0,TOP),(7.4,.5,TOP),(0,.5,TOP)],CR);b.face([(2.2,0,21),(6.4,0,21),(6.4,.5,21),(2.2,.5,21)],CR)
        b.face([(2.2,0,21),(2.2,.2,21),(2.2,.2,23.1),(2.2,0,23.1)],CR);b.face([(6.4,.2,21),(6.4,0,21),(6.4,0,23.1),(6.4,.2,23.1)],CR);b.face([(2.2,.2,23.1),(6.4,.2,23.1),(6.4,0,23.1),(2.2,0,23.1)],CR)
    for a,c,d,e in((-20,-13,12.5,19.3),(6,14,12.5,19.3),(-20,-12.5,-29,-17),(-3,12,-17,-12.6)):b.box(a,c,d,e,zr,zr+.25,'z_sem_roof','b')
    for a,c,d,e in((-13,-5.5,-22,9.5),(-5.5,12,-22,-17.5)):
        b.box(a,c,d,e,zr,zr+1.4,'z_sem_cream','bt');b.face([(a,d,zr+1.4),(c,d,zr+1.4),(c,e,zr+1.4),(a,e,zr+1.4)],'z_sem_glassg');grid(b,a,c,d,e,zr+1.41,1.5,1.5,'z_sem_cream',.08)
    zt=TOP-.55
    for x in(-13.2,-5.3,2.8,12,20):b.box(x-.22,x+.22,y0+.5,(y1-.5) if x<5 else (-15.5 if x>12 else y1-.5),zt,zt+.5,CR,'')
    for y in(-23.5,-17,-10,-3,4.5,11):b.box(x0+.5,x1-.5 if y<-16 else 5.5,y-.22,y+.22,zt+.01,zt+.49,CR,'')
    cx,cy,r=14.8,2.2,8.8;arcp=[(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))) for a in range(90,271,15)];poly=[(cx,cy-r),(cx+5,cy-r-2.5),(x1-.6,cy-r-2.5),(x1-.6,y1-.6),(cx,y1-.6)]+arcp[:-1]
    P=poly;b.prism(P,zr,TOP+.3,TN,top=False);top(b,P,TOP+.3,.45,CR,'z_sem_roof',.35)
    if LV>=0:fan_box(b,22,26,-20,-16,zr,1.8);b.box(22,29,-28,-25,zr,zr+.8,'z_sem_edge','b');b.box(-19.5,-15.5,3,10,zr,TOP-.8,'z_sem_roof','b')
# ------------------------------------------------------------------ 舜德楼 + 伟伦楼
IV='z_sem_ivory';FA='z_sem_fascia'
def shunde(b,L,n=6,h=3.6,bay=4.0,rng=None,z0=0,x0=0,skip=(),simple=False,ground=True):
    """ivory tiled grid: wide piers with a recessed white strip, double windows, dusty pink spandrels; skip = (a,c,z) openings without bays below z"""
    k=max(1,round((L-x0)/bay));w=(L-x0)/k;P=1.25;zt=z0+n*h
    for i in range(k):
        a=x0+w*i;c=a+w;hid=[u for u in skip if a+w/2>u[0] and a+w/2<u[1]]
        for f in range(n):
            z=z0+f*h
            if hid and z<hid[0][2]-.1:continue
            if simple or LV<0:
                e,g=z+1.1,z+3.0;W(b,a,c,z,z+h,IV,[(a+P/2,c-P/2,e,g)],0);Q(b,a+P/2,c-P/2,e,g,0,'glass_b' if (i+f)%3 else 'glass')
                if LV>=0:Q(b,a+P/2,c-P/2,z+.15,e,-.01,'z_sem_pink')
                continue
            r=.3;p,q=a+P/2,c-P/2;e,g=z+1.05,z+3.02
            Q(b,p,q,z,e,r*.6,'z_sem_pink');b.box(p,q,0,r,g,z+h,IV,'nwet');b.box(p,q,0,r,z,z+.12,IV,'nweb') if f else 0
            G(b,p,(p+q)/2-.05,e,g,r-.02,2,2,'glass_b' if rng.random()<.4 else 'glass_c' if rng.random()<.3 else 'glass','frame_white',.07,zs=[g-.55]);G(b,(p+q)/2+.05,q,e,g,r-.02,2,2,'glass','frame_white',.07,zs=[g-.55]);b.box((p+q)/2-.05,(p+q)/2+.05,r*.5,r,e,g,IV,'nbt')
            b.box(p,q,.05,r,e-.08,e,'z_sem_strip','nwe')
    if simple or LV<0:return
    for i in range(k+1):
        x=x0+w*i;a,c=max(x0,x-P/2),min(L,x+P/2);h0=[u for u in skip if u[0]+.1<x<u[1]-.1];z=h0[0][2] if h0 else z0
        Q(b,a,c,z,zt,0,IV)
        for xx,d in((a,1),(c,-1)):
            if x0<xx<L:b.face([(xx,.3,z),(xx,0,z),(xx,0,zt),(xx,.3,zt)] if d>0 else [(xx,0,z),(xx,.3,z),(xx,.3,zt),(xx,0,zt)],IV)
        if c-a>1:
            for f in range(n):
                zz=z0+f*h
                if zz>=z:
                    Q(b,x-.09,x+.09,zz+.75,zz+h-.35,-.012,'z_sem_strip')
                    if LV>1:Q(b,a,c,zz-.02,zz+.02,-.008,'z_sem_ivory_j')
def cream(b,L,H,ops,rng,m=FA,j='z_sem_ivory_j',dz=1.2,nx=2,fr='frame_green',z0=0,x0=0):
    winrow(b,L,z0,H,m,ops,nx=nx,nz=2,fr=fr,rng=rng,x0=x0,zs=[.68]);joints(b,L,z0,H,dz,j,x0,0,ops,.02)
def pairs(L,bay,F,w=.75,h=1.9,sill=1.1,mg=1.2,gap=.35):
    return [(a+d,a+d+w,z+sill,z+sill+h) for a,c in cols(L,bay,w*2+gap,mg) for z in F for d in(0,w+gap)]
def sem_old(s):
    b=s.b;rng=s.rng;H=21.6
    # ===== 舜德楼 =====
    n0,n1=29.,13.6            # entrance recess in the north front
    wb=[(-66,-43),(-47,-43),(-47,13.6),(-52,13.6)]
    with edge(b,(5.7,n0),(-66,n0)):              # north front, x runs west
        w=71.7/18;a,c=9*w+.625,13*w-.625;shunde(b,71.7,6,3.6,3.98,rng,.0,0,((a,c,14.4),))
        zt=14.4;d=4.8
        Q(b,a,c,0,zt,d,'z_sem_blue');b.face([(a,0,0),(a,d,0),(a,d,zt),(a,0,zt)],IV);b.face([(c,d,0),(c,0,0),(c,0,zt),(c,d,zt)],IV);b.face([(a,0,zt),(a,d,zt),(c,d,zt),(c,0,zt)],IV)
        if LV>=0:
            G(b,a,c,1.2,zt,d,8,6,'z_sem_blue','z_sem_fr',.09);b.box(a,c,-.02,.4,zt-.05,zt+1.0,IV,'n')
            m=(a+c)/2
            for sx in(-1,1):   # giant ringed granite columns
                x=m+sx*4.6;b.box(x-.85,x+.85,.25,1.95,1.2,1.6,'z_sem_col','b');b.lathe([(.78,1.6),(.78,1.95),(.62,2.05),(.60,zt-1.0),(.80,zt-.75),(.80,zt)],'z_sem_col',18 if LV>0 else 10,x,1.1)
                for z in(4.4,8.6):b.lathe([(.635,z),(.635,z+.14)],'steel',18,x,1.1) if LV>0 else 0
            for i in range(8):b.box(a-1.5,c+1.5,-(1.6+(7-i)*.36),.0 if i<7 else d,.15*i,.15*(i+1),'granite','nb')
            # free-standing brown marble frame with the vertical plaque
            u,v,y=m-3.0,m+3.0,1.0;b.box(u,u+.75,y,y+.9,1.2,9.6,'z_sem_marble','b');b.box(v-.75,v,y,y+.9,1.2,9.6,'z_sem_marble','b');b.box(u+.75,v-.75,y,y+.9,7.5,9.6,'z_sem_marble','we')
            b.box(u+.75,v-.75,y+.15,y+.75,4.0,4.65,'steel','');G(b,u+.75,v-.75,1.2,4.0,y+.45,6,1,'glass','frame_al',.09);b.box(m-.42,m+.42,y-.1,y,7.75,9.25,'z_sem_marble','n');b.box(m-.33,m+.33,y-.13,y-.1,7.85,9.15,'z_sem_dletter','n')
            if LV>0:
                for i,ch in enumerate('舜德楼'):text(b,ch,m,y-.13,8.72-.42*i,.36,'gold',KAI,.04)
                text(b,'SCHOOL OF ECONOMICS AND MANAGEMENT',m,y+.15,4.22,.24,'z_sem_dletter',ARI,.03,1.0)
            for x in(a-1.1,c+1.1):b.cyl(.42,.0,3.4,'white',x,-.45,14)
    with edge(b,(-66,n0),(-66,-43)):shunde(b,72,6,3.6,4.0,rng)
    with edge(b,(-66,-43),(-47,-43)):shunde(b,19,6,3.6,3.8,rng)
    with edge(b,(-47,-43),(-47,-24)):Q(b,0,19,18.5,H,0,IV)
    with edge(b,(-47,-24),(-47,13.6)):shunde(b,37.6,3,3.6,3.76,rng,10.8,0,(),True)
    with edge(b,(-47,13.6),(5.7,13.6)):shunde(b,52.7,6,3.6,4.0,rng,0,0,(),True)
    with edge(b,(5.7,13.6),(5.7,n0)):shunde(b,n0-n1,6,3.6,3.85,rng)
    o=[(-66,-43),(-47,-43),(-47,13.6),(5.7,13.6),(5.7,29),(-66,29)];top(b,o,H,1.0,IV,'z_sem_concroof',.3)
    zr=H
    for y0,y1 in((-34,-8.5),(1.5,18)):b.box(-65.5,-57,y0,y1,zr,zr+3.2,IV,'bt');b.box(-65.7,-56.8,y0-.2,y1+.2,zr+3.2,zr+3.5,'conc','')
    for y0,y1 in((-42,-35),(-8,.8)):    # dark open light wells between the attic boxes
        b.box(-65.5,-57,y0,y1,zr,zr+.5,'conc','bt');b.face([(-65.5,y0,zr+.5),(-57,y0,zr+.5),(-57,y1,zr+.5),(-65.5,y1,zr+.5)],'grille')
    if LV>=0:   # open concrete pergola frames
        for x in(-55,-48):b.box(x-.2,x+.2,-24,24,zr+2.7,zr+3.2,'conc','')
        for i in range(12):
            y=-24+48*i/11;b.box(-55,-48,y-.18,y+.18,zr+2.72,zr+3.18,'conc','we')
            for x in(-55,-48):b.box(x-.18,x+.18,y-.18,y+.18,zr,zr+2.7,'conc','bt')
        for x0 in(-46,-27):
            for i in range(3):b.box(x0+4*i-.18,x0+4*i+.18,15,28,zr+2.7,zr+3.1,'conc','')
            for y in(15,21,28):b.box(x0,x0+8,y-.18,y+.18,zr+2.72,zr+3.08,'conc','')
            for x in(x0,x0+8):
                for y in(15,28):b.box(x-.18,x+.18,y-.18,y+.18,zr,zr+2.7,'conc','bt')
        s.ac(-40,18,zr,3);s.ac(-33,18,zr,2);s.ac(-20,20,zr,4);s.ac(-15,24,zr,3)
    # curved lecture wing on the west side of the court, white metal roof
    cv=[(-47,-25.2),(-44.3,-25.2),(-43.8,-18.2),(-40.8,-8.6),(-34,1.8),(-30.7,13.6),(-47,13.6)];b.prism(cv,0,10.6,IV,top=False);top(b,cv,10.6,.4,'conc','z_sem_whitep',.35)
    if LV>=0:
        for p,r,L in edges(cv)[1:5]:
            with edge(b,p,r):Q(b,.4,L-.4,1.2,3.4,-.02,'glass_b');Q(b,.4,L-.4,6.2,7.6,-.02,'glass_b')
    # oval hall
    ov=lambda a,c,n=28:[(-3.6+a*math.cos(2*math.pi*i/n),8.6+c*math.sin(2*math.pi*i/n)) for i in range(n)]
    n=28 if LV>0 else 16;E=ov(13.4,10.3,n);b.prism(E,0,12.6,'z_sem_greyband',top=False);top(b,E,12.6,.7,'conc','z_sem_felt',.35);b.prism(ov(11.6,8.2,n),12.6,14.2,'conc',mt='z_sem_concroof')
    if LV>=0:b.sweep(E,[(0,3.6),(.12,3.65),(.12,4.0),(0,4.05)],'conc',True);b.sweep(E,[(.02,4.05),(.02,6.4)],'z_sem_blue',True)
    # ===== south bar =====
    HS=18.4;F5=[.6+3.55*i for i in range(5)]
    for p,r in(((-47,-43),(69,-41.4)),((52.7,-24),(-47,-24))):
        with edge(b,p,r):L=math.dist(p,r);cream(b,L,HS,[(a,c,z+1,z+2.95) for a,c in cols(L,4.0,2.4,1.2) for z in F5],rng,IV,nx=3,fr='frame_white')
    o=[(-47,-43),(69,-41.4),(69,-24),(-47,-24)];top(b,o,HS,.8,FA,'z_sem_green',.3)
    for x0,x1,m in((-45,-18,'z_sem_whitep'),(-15,3.5,'z_sem_concroof'),(17,24,'z_sem_concroof'),(29,48,'z_sem_whitep')):b.box(x0,x1,-41 if m!='z_sem_whitep' else -36,-26,HS,HS+(1.8 if x0<-20 else 2.8),FA,'bt');z=HS+(1.8 if x0<-20 else 2.8);y=-41 if m!='z_sem_whitep' else -36;b.face([(x0,y,z),(x1,y,z),(x1,-26,z),(x0,-26,z)],m)
    # ===== 伟伦楼 =====
    T0=21.5;FB=17.5;ax=69.;fx=85.;F4=[.7+4.05*i for i in range(4)]
    # north arm and east block
    with edge(b,(fx,27.2),(25.7,27.2)):L=fx-25.7;cream(b,L,T0,pairs(L,4.6,[.6+4.05*i for i in range(5)][:5],.85,1.9,1.),rng)
    with edge(b,(25.7,27.2),(25.7,10.8)):L=16.4;cream(b,L,T0,pairs(L,5.2,F4,.85,1.9,1.),rng)
    with edge(b,(25.7,10.8),(52.7,10.8)):cream(b,27,T0,pairs(27,4.6,F4,.85,1.9,1.),rng)
    with edge(b,(52.7,10.8),(52.7,-24)):cream(b,34.8,T0,pairs(34.8,4.6,F4,.85,1.9,1.),rng)
    with edge(b,(52.7,-24),(52.7,-41.6)):Q(b,0,17.6,HS,T0,0,FA)
    with edge(b,(52.7,-41.6),(ax,-41.4)):Q(b,0,ax-52.7,HS,T0,0,FA)
    with edge(b,(ax,-41.4),(ax,-21.5)):Q(b,0,19.9,12.6,T0,0,FA);joints(b,19.9,12.6,T0,1.2,'z_sem_ivory_j')
    q=[(25.7,10.8),(52.7,10.8),(52.7,-41.6),(ax,-41.4),(ax,10.8),(fx,10.8),(fx,27.2),(25.7,27.2)];b.fill([(x,y,T0-.9) for x,y in q],'z_sem_green');b.sweep(q,[(0,T0),(-.4,T0),(-.4,T0-.9)],FA,True)
    for x,y,a,c in((31,20,3.5,4.5),(45,17,5,3.6),(68,20,9,4.6),(79,20,3.4,4.4),(61,-35,4,3.4),(57,-3,2.2,8.5)):b.fill([(x+a*math.cos(t*.5236),y+c*math.sin(t*.5236)*(1 if t%2 else .82),T0-.88) for t in range(12)],'z_sem_whitep')
    b.box(52,59,13,24,T0-.9,T0+2.6,FA,'bt');b.face([(52,13,T0+2.6),(59,13,T0+2.6),(59,24,T0+2.6),(52,24,T0+2.6)],'z_sem_whitep');b.box(54,58.5,-20,-3,T0-.9,T0+1.4,FA,'b')
    # east gable of the north arm: blank cream, continuous with the fascia; glass slot next to the granite wall
    ys,yn=8.6,11.6
    with edge(b,(fx,yn),(fx,27.2)):cream(b,27.2-yn,T0,[],rng,dz=.9)
    b.face([(fx,yn,0),(fx-3,yn,0),(fx-3,yn,FB),(fx,yn,FB)][::-1],FA)
    with edge(b,(fx-3,-2),(fx-3,yn)):G(b,0,yn+2,0,FB,0,5,9,'z_sem_blue','frame_al',.08)
    with edge(b,(fx-3.12,yn),(fx-3.12,-2)):G(b,0,yn+2,0,FB,0,5,9,'z_sem_blue','frame_al',.08)      # its side towards the forecourt
    with edge(b,(fx-3.12,-2),(fx-3,-2)):Q(b,0,.12,0,FB,0,'frame_al')
    # granite wall with emblem and name
    gy0=-2.6;b.box(fx-1.1,fx+.3,gy0,ys,0,FB+.9,'z_sem_granite','b')
    with edge(b,(fx+.3,gy0),(fx+.3,ys)):
        L=ys-gy0;joints(b,L,0,FB+.9,1.5,'z_sem_granite_j',0,2.2,(),.03)
        if LV>0:
            disc(b,L/2,-.02,11.4,.95,'z_sem_dletter',24,.78);disc(b,L/2,-.02,11.4,.6,'z_sem_dletter',24,.5);text(b,'★',L/2,-.03,11.05,.8,'z_sem_dletter',HEI,.04)
            chars(b,'经济管理学院',L/2-4.1,L/2+4.1,0,8.5,1.25,'z_sem_dletter',KAI,.08);text(b,'SCHOOL OF ECONOMICS AND MANAGEMENT',L/2,0,7.55,.36,'z_sem_dletter',ARI,.05,1.0);text(b,'TSINGHUA UNIVERSITY',L/2,0,6.95,.36,'z_sem_dletter',ARI,.05,1.0)
    # canopy: fascia box with a triangulated grid open to the sky, one round column at the south-east corner
    cs=-33.
    with edge(b,(fx,cs),(fx,yn)):
        L=yn-cs;Q(b,0,L,FB,T0,0,FA);joints(b,L,FB,T0,1.0,'z_sem_ivory_j',0,0,(),.018);
        e=10.8-cs;b.face([(1.1,1.1,FB),(e,1.1,FB),(L,1.1,FB),(L,0,FB),(0,0,FB)],FA);b.face([(0,0,T0),(e,0,T0),(e,1.1,T0),(1.1,1.1,T0)],FA);b.face([(e,1.1,FB),(1.1,1.1,FB),(1.1,1.1,T0),(e,1.1,T0)],FA)
    with edge(b,(ax,cs),(fx,cs)):L=fx-ax;Q(b,0,L,FB,T0,0,FA);b.face([(0,1.1,FB),(L-1.1,1.1,FB),(L,0,FB),(0,0,FB)],FA);b.face([(0,0,T0),(L,0,T0),(L-1.1,1.1,T0),(0,1.1,T0)],FA);b.face([(L-1.1,1.1,FB),(0,1.1,FB),(0,1.1,T0),(L-1.1,1.1,T0)],FA);joints(b,L,FB,T0,1.0,'z_sem_ivory_j',0,0,(),.018)
    with edge(b,(ax,cs+1.1),(ax,10.8)):L=10.8-cs-1.1;Q(b,0,L,FB,T0,-.9,FA);b.face([(0,-.9,FB),(L,-.9,FB),(L,0,FB),(0,0,FB)][::-1],FA);b.face([(0,-.9,T0),(L,-.9,T0),(L,0,T0),(0,0,T0)],FA);joints(b,L,FB,T0,1.2,'z_sem_ivory_j',y=-.9)
    with edge(b,(ax,10.8),(fx-1.1,10.8)):Q(b,.9,fx-1.1-ax,FB,T0-.001,0,FA);Q(b,0,fx-3-ax,0,FB,0,FA)
    x0,x1,y0,y1=ax+.9,fx-1.1,cs+1.1,10.8;nx,ny=4,10;dx,dy=(x1-x0)/nx,(y1-y0)/ny;zg0,zg1=FB+.55,FB+2.3
    def beam(p,r,w=.36,e=0):
        L=math.dist(p,r)
        with edge(b,p,r):
            Q(b,0,L,zg0+e,zg1-e,-w/2,FA);b.face([(L,w/2,zg0+e),(0,w/2,zg0+e),(0,w/2,zg1-e),(L,w/2,zg1-e)],FA);b.face([(0,-w/2,zg1-e),(L,-w/2,zg1-e),(L,w/2,zg1-e),(0,w/2,zg1-e)],FA);b.face([(0,w/2,zg0+e),(L,w/2,zg0+e),(L,-w/2,zg0+e),(0,-w/2,zg0+e)],FA)
    for i in range(1,nx):beam((x0+dx*i,y0),(x0+dx*i,y1))
    for j in range(1,ny):beam((x0,y0+dy*j),(x1,y0+dy*j),.36,.01)
    for j in range(ny):
        for i in range(nx):p=(x0+dx*i,y0+dy*j);r=(p[0]+dx,p[1]+dy);beam(*((p,r) if (i+j)%2==0 else ((r[0],p[1]),(p[0],r[1]))),.34,.02+.01*((i+j)%2))
    b.lathe([(.74,0),(.74,FB)],FA,24 if LV>0 else 10,83.3,-29.6)
    if LV>0:
        for i in range(1,34):b.lathe([(.746,i*.52-.01),(.746,i*.52+.01)],'z_sem_ivory_j',16,83.3,-29.6)
    # entrance facade: x runs north from the southern pier
    with edge(b,(ax,-21.5),(ax,10.8)):
        L=32.3;m=12.6;top_=FB;ops=[]
        for sg in(-1,1):
            for z in F4:
                h=1.9 if z<12 else 1.5;ops+=[tuple(sorted((m+sg*7.9,m+sg*7.1)))+(z+1.1,z+1.1+h,1,2),tuple(sorted((m+sg*9.6,m+sg*8.8)))+(z+1.1,z+1.1+h,1,2),tuple(sorted((m+sg*6.4,m+sg*5.6)))+(z+1.1,z+1.1+h,1,2)] if sg<0 else [tuple(sorted((m+sg*7.0,m+sg*6.2)))+(z+1.1,z+1.1+h,1,2),tuple(sorted((m+sg*9.4,m+sg*7.9)))+(z+1.1,z+1.1+h,2,2)]
        ops=[o for o in ops if o[3]<FB-.4];st=[(m+sg*4.6-.45,m+sg*4.6+.45,4.6,16.6,1,8) for sg in(-1,1)]
        pn=(m-3.6,m+3.6,0,16.6);W(b,0,L,0,top_,FA,ops+[(m-5.05,m+5.05,0,16.6)],.22);joints(b,L,0,top_,.6 if LV>1 else 1.2,'z_sem_ivory_j',0,0,ops+[(m-5.05,m+5.05,0,16.6)],.018)
        for o in ops:G(b,o[0],o[1],o[2],o[3],.18 if LV>=0 else 0,o[4],2,'glass_b','frame_green',.06,zs=[o[2]+1.25])
        for o in st:G(b,o[0]-.1,o[1]+.1,0,16.6,.2 if LV>=0 else 0,2,11,'z_sem_blue','z_sem_fr',.07)
        # greige stone panel, inverted-U window and arch
        a=arch(m-1.55,m+1.55,5.0,7.0,12);U=[(m-3.2,12.6),(m-2.1,12.6),(m-2.1,14.4),(m+2.1,14.4),(m+2.1,12.6),(m+3.2,12.6),(m+3.2,16.2),(m-3.2,16.2)]
        f=rect(m-4.05,m+4.05,0,16.6);y=-.12;b.fill([(x,y,z) for x,z in f],'z_sem_greige',[[(x,y,z) for x,z in o] for o in(a,U)]);b.face([(m-4.05,.22,0),(m-4.05,y,0),(m-4.05,y,16.6),(m-4.05,.22,16.6)],'z_sem_greige');b.face([(m+4.05,y,0),(m+4.05,.22,0),(m+4.05,.22,16.6),(m+4.05,y,16.6)],'z_sem_greige')
        for o in(a,U):
            for i in range(len(o)):p,r=o[i],o[(i+1)%len(o)];b.face([(p[0],y,p[1]),(r[0],y,r[1]),(r[0],.3,r[1]),(p[0],.3,p[1])],'z_sem_greige')
        Q(b,m-3.3,m+3.3,12.5,16.3,.28,'z_sem_glassd')
        if LV>0:
            for x in(-2.65,-1.6,-.55,.55,1.6,2.65):b.box(m+x-.04,m+x+.04,.18,.28,12.6,16.2,FR,'nbt')
            for z in(13.5,14.9,15.5):b.box(m-3.2,m+3.2,.2,.28,z-.03,z+.03,FR,'nwe')
            window(b,a,.16,'z_sem_fr',4,3,.08,.05,.08,'z_sem_blue')
            b.box(m-3.05,m-2.75,-.22,y,0,9.6,'z_sem_greige','nb');b.box(m+2.75,m+3.05,-.22,y,0,9.6,'z_sem_greige','nb');chars(b,'偉倫樓',m-1.35,m+1.35,y,10.7,.66,'z_sem_dletter',HEI,.07)
        else:Q(b,m-1.55,m+1.55,5,8.5,.25,'z_sem_blue')
        # low granite porch
        for x in(m-4.3,m+3.5):b.box(x,x+.8,-4.6,-3.8,.45,3.5,'z_sem_greige','b')
        b.box(m-4.6,m+4.6,-4.9,y,3.5,4.95,'z_sem_greige','n');G(b,m-2.2,m+2.2,.45,3.45,y-.35,4,1,'glass','frame_al',.1,zs=[2.9]);b.box(m-2.4,m+2.4,y-.33,y,.45,3.5,FR,'n')
        for i in range(3):b.box(m-4.9-.36*(2-i),m+4.9+.36*(2-i),-(5.2+.36*(2-i)),0,.15*i,.15*(i+1),'granite','nb')
        b.box(.0,2.4,-1.9,0,0,FB,FA,'nb');joints(b,2.4,0,FB,.6 if LV>1 else 1.2,'z_sem_ivory_j',0,0,(),.018,-1.9)   # pier at the south end
        if LV>0:
            for i in range(3):b.box(m-9.7+1.25*i,m-8.9+1.25*i,-.38,0,8.75,9.3,'acbox','n')
    # low curved wing closing the forecourt on the south
    r=9.;cx,cy=76.,-30.8;ar=[(cx+r*math.cos(math.radians(t)),cy+r*math.sin(math.radians(t))) for t in range(0,91,10)];q=[(ax,-41.4),(85,-41.2)]+ar+[(ax+1.9,-21.8)];HL=12.2
    for i,(p,u,L) in enumerate(edges(q)):
        if i==len(q)-1:continue
        with edge(b,p,u):
            big=i in(0,1) or i==len(q)-2;F=[.9,4.6,8.3];o2=[(a,c,z+1.0,z+2.7) for a,c in(cols(L,1.55,.5,.2) if L<2 else cols(L,2.0,.6,.4)) for z in F[1:2]];o1=[(.0,L,1.4,3.5)] if not big else [(a,c,1.4,3.5) for a,c in cols(L,3.6,2.8,.5)]
            if big and i<2:o2=o2+[(a,c,z+3.7,g+3.7) for a,c,z,g in o2]
            W(b,0,L,0,HL,FA,o1+o2,.22,cont=() if big else ((0,) if i>2 else ())+((L,) if i<len(q)-3 else ()))
            for o in o1:G(b,*o,.18 if LV>=0 else 0,max(1,round((o[1]-o[0])/.9)),2,'glass_b','frame_green',.06)
            for o in o2:G(b,*o,.18 if LV>=0 else 0,1,2,'glass_b','frame_green',.06)
            if not(i<2):
                for a,c in zip([0]+[o[1] for o in o2],[o[0] for o in o2]+[L]):Q(b,a,c,5.2,7.7,-.012,'z_sem_greyband')
            joints(b,L,0,HL,.6 if LV>1 else 1.2,'z_sem_ivory_j',0,0,o1+o2+[(0,L,5.2,7.7)],.018)
    top(b,q,HL,.5,FA,'z_sem_green',.3)
    out=[(cx+(r+2.4)*math.cos(math.radians(t)),cy+(r+2.4)*math.sin(math.radians(t))) for t in range(0,91,10)]+[(ax+2.2,cy+r+2.4)]
    b.sweep([(87.4,-41)]+out,[(.25,0),(.25,1.05),(-.05,1.1),(-.05,.8),(-2.35,.8),(-2.35,0)],'z_sem_ggran')
# ------------------------------------------------------------------ 公共管理学院 (伍舜德楼)
def sppm(s):
    b=s.b;rng=s.rng;H=18.6;F=[.75+3.55*i for i in range(5)];yb=-15.3
    q=[(-14,-35.8),(8.1,-35.8),(8.1,-6.4),(6.2,-6.4),(6.2,12),(6.2,34.2),(-14,34.2)]
    def wl(p,r,w=2.6,bay=4.0,rib=False):
        with edge(b,p,r):
            L=math.dist(p,r)
            if rib:ops=[(1.,L-1.,z+1,z+2.8,max(2,round(L/1.4)),2) for z in F]
            else:ops=[(a,c,z+1,z+2.85) for a,c in cols(L,bay,w,1.) for z in F]
            winrow(b,L,0,H,IV,ops,nx=3,nz=2,fr='frame_white',rng=rng,zs=[.7]);joints(b,L,0,H,.9,'z_sem_ivory_j',0,0,ops,.016);b.box(0,L,-.06,0,0,.7,'z_sem_ggran','n')
    wl((-14,-35.8),(8.1,-35.8));wl((8.1,-35.8),(8.1,yb));wl((6.2,34.2),(-14,34.2),rib=True);wl((-14,34.2),(-14,-35.8),2.9,3.9)
    o=[(-14,-35.8),(8.1,-35.8),(8.1,-14.6),(6.2,-14.6),(6.2,34.2),(-14,34.2)];top(b,o,H,.8,'z_sem_ivory','z_sem_roof',.3)
    # southern half: silver standing-seam roof either side of a white ridge
    z=H+.25
    for y0,y1,a,c in((-35,-25.4,.35,1.2),(-25.4,-16,1.2,.35)):b.face([(-13.4,y0,H+a),(6,y0,H+a),(6,y1,H+c),(-13.4,y1,H+c)],'z_sem_metal')
    b.box(-13.4,6,-25.7,-25.1,H+1.1,H+1.45,'white','b');b.box(-13.4,6,-16,-13.5,H,H+.9,'white','b')
    if LV>0:
        for i in range(1,24):x=-13.4+19.4*i/24;b.tube((x,-35,H+.36),(x,-25.6,H+1.21),.02,'z_sem_edge',4);b.tube((x,-25.2,H+1.21),(x,-16,H+.36),.02,'z_sem_edge',4)
    b.box(-7.5,1,24,32,H,H+2.8,IV,'bt');b.face([(-7.5,24,H+2.8),(1,24,H+2.8),(1,32,H+2.8),(-7.5,32,H+2.8)],'z_sem_blue');b.box(-7.5,0,13,24,H,H+2.2,'z_sem_roof','b');b.box(-13,-8,9,14,H,H+1.4,'z_sem_edge','b');b.box(-7.8,0,9.5,12.5,H,H+.9,'z_sem_glassg','b')
    if LV>=0:s.ac(-12,21,H,3);s.ac(-12,26,H,3,'y');s.ac(-6,-8,H,4)
    # east: glazed galleries under a pale sloping roof, louvres in front
    gx=12.7
    with edge(b,(gx,1.5),(gx,34.2)):
        L=32.7;Z=[0,3.9,7.45,11.,14.6];
        for a,c in zip(Z,Z[1:]):G(b,0,L,a+(.7 if a==0 else 0),c,0,16,1,'glass_b','frame_white',.08,zs=[c-1.0])
        b.box(0,L,-.05,0,0,.7,'z_sem_ggran','n')
        for z in Z[1:]:b.box(0,L,-.12,0,z-.25,z+.2,'z_sem_strip','n')
        if LV>0:
            for k in range(1,4):
                for j in range(3):b.box(0,L,-.75,-.45,Z[k]+.9+.7*j,Z[k]+.96+.7*j,'frame_white','')
                for i in range(9):x=.3+(L-.6)*i/8;b.box(x-.04,x+.04,-.6,0,Z[k]+.86,Z[k]+.9,'frame_white','');b.box(x-.03,x+.03,-.6,-.54,Z[k]+.2,Z[k+1]-.3,'frame_white','')
    with edge(b,(gx,34.2),(6.2,34.2)):G(b,0,6.5,0,14.6,0,4,8,'glass_b','frame_white',.08)
    b.face([(6.2,1.5,15.6),(gx+.3,1.5,14.7),(gx+.3,34.4,14.7),(6.2,34.4,15.6)],'white');b.face([(gx+.3,1.5,14.45),(gx+.3,34.4,14.45),(gx+.3,34.4,14.7),(gx+.3,1.5,14.7)],'white');b.face([(gx+.3,34.4,14.45),(6.2,34.4,14.45),(6.2,34.4,15.6),(gx+.3,34.4,14.7)],'white')
    with edge(b,(6.2,1.5),(6.2,34.2)):Q(b,0,32.7,14.6,H,0,IV);G(b,1,31.7,16.0,17.8,-.02,16,1,'glass_b','frame_white',.07)
    # lobby: glass bay between the gallery and the granite box
    y0,y1=-6.4,1.5
    with edge(b,(9.0,y0),(9.0,y1)):L=y1-y0;G(b,0,L,.75,14.6,0,5,5,'glass','frame_al',.1);b.box(0,L,-.0,.3,14.6,15.4,IV,'n');Q(b,0,L,0,.75,0,'granite')
    b.face([(6.2,y0,15.4),(9,y0,15.4),(9,y1,15.4),(6.2,y1,15.4)],'white');b.face([(gx,y1,0),(9,y1,0),(9,y1,14.6),(gx,y1,14.6)][::-1],IV)
    with edge(b,(6.2,y0),(6.2,y1)):Q(b,0,L,15.4,H,0,IV)
    # granite box with the name and a projecting louvred bay, black granite pier, white tile above (photo 清華大學伍舜德樓)
    bx,ya,yc=14.0,-14.6,-6.4;HB=16.6
    with edge(b,(bx,ya),(bx,yc)):
        L=yc-ya;gp=L-1.9;Q(b,0,gp,0,4.4,0,'z_sem_ggran');joints(b,gp,0,4.4,.62,'z_sem_granite_j',0,1.25,(),.02);b.box(-.2,gp,-.55,0,0,.7,'granite','nb');Q(b,0,gp,4.4,5.0,0,'z_sem_strip');Q(b,0,gp,5.0,HB,0,'z_sem_ggran');joints(b,gp,5.,HB,.9,'z_sem_granite_j',0,1.25,(),.02)
        b.box(gp,L,-.35,.3,0,HB,'z_sem_dgran','nb');joints(b,L,0,HB,1.25,'z_sem_ggran',gp,0,(),.012,-.35)
        b.box(-.3,gp-1.2,-1.15,0,4.4,4.75,'conc','n')
        for k in range(3):
            z=4.75+3.5*k
            with b.at(0,-1.05):G(b,0,gp-1.4,z,z+3.2,0,4,3,'z_sem_glass','frame_white',.06)
            b.face([(0,0,z),(0,-1.05,z),(0,-1.05,z+3.2),(0,0,z+3.2)],'z_sem_glass');b.face([(gp-1.4,-1.05,z),(gp-1.4,0,z),(gp-1.4,0,z+3.2),(gp-1.4,-1.05,z+3.2)],'z_sem_glass');b.box(-.2,gp-1.3,-1.15,0,z+3.2,z+3.5,'conc','n')
            if LV>0:
                for j in range(4):b.box(-.3,gp-1.1,-1.6,-1.05,z+.5+.8*j,z+.56+.8*j,'frame_white','n')
        if LV>0:
            disc(b,.95,-.02,2.75,.52,'z_sem_letter',20);disc(b,.95,-.027,2.75,.44,'z_sem_ggran',20);disc(b,.95,-.034,2.75,.26,'z_sem_letter',5);chars(b,'公共管理学院',1.65,5.6,0,2.72,.55,'z_sem_letter',KAI,.06);text(b,'SCHOOL OF PUBLIC POLICY & MANAGEMENT',3.62,0,2.32,.225,'z_sem_letter',ARI,.05,1.0)
            chars(b,'伍舜德楼',gp+.75,gp+1.75,-.35,2.95,.25,'steel',KAI,.03);b.box(gp+.8,gp+1.7,-.38,-.35,1.7,2.75,'z_sem_ggran','n')
            for j in range(3):b.box(gp+.12,gp+.6,-.39,-.35,1.55+.55*j,1.98+.55*j,'gold','n')
    with edge(b,(8.1,ya),(bx,ya)):L=bx-8.1;Q(b,0,L,0,HB,0,'z_sem_ggran');joints(b,L,0,HB,.9,'z_sem_granite_j',0,1.25,(),.02)
    with edge(b,(bx,yc),(6.2,yc)):Q(b,.3,5,0,HB,0,IV);Q(b,5,7.8,15.4,HB,0,IV)
    with edge(b,(6.2,ya),(6.2,yc)):Q(b,0,yc-ya,HB,H,0,IV)
    top(b,[(6.2,ya),(bx,ya),(bx,yc),(6.2,yc)],HB,.5,'z_sem_ivory','z_sem_roof',.3)
    with edge(b,(8.1,yb),(8.1,ya)):Q(b,0,ya-yb,0,H,0,IV)
    # steps, vestibule, tilted glass canopy on white beams, red emblem
    m=(y0+y1)/2
    with edge(b,(9.0,y0),(9.0,y1)):
        L=y1-y0
        for i in range(5):b.box(.05,L-.05,-(4.6+.34*(4-i)),0,.15*i,.15*(i+1),'granite','nb')
        u,v=L/2-2.4,L/2+2.4;G(b,u,v,.75,3.6,-2.2,4,1,'glass','steel',.12,zs=[2.95]);b.face([(u,0,.75),(u,-2.2,.75),(u,-2.2,3.6),(u,0,3.6)],'glass_b');b.face([(v,-2.2,.75),(v,0,.75),(v,0,3.6),(v,-2.2,3.6)],'glass_b');b.box(u,v,-2.2,0,3.6,3.75,'steel','bn')
        if LV>=0:
            for i in range(4):x=.6+(L-1.2)*i/3;b.tube((x,-5.6,5.6),(x,0,4.4),.09,'white',4)
            for t in(.05,.35,.65,.95):b.tube((.3,-5.6*t,4.4+1.2*t+.08),(L-.3,-5.6*t,4.4+1.2*t+.08),.06,'white',4)
            b.face([(.2,-5.7,5.76),(L-.2,-5.7,5.76),(L-.2,0,4.56),(.2,0,4.56)],'z_sem_glassg');b.face([(.2,0,4.55),(L-.2,0,4.55),(L-.2,-5.7,5.75),(.2,-5.7,5.75)],'z_sem_glassg')
            for x in(.6+(L-1.2)/3,.6+(L-1.2)*2/3):b.tube((x,-4.4,5.45),(x,0,7.6),.05,'white',6)
        if LV>0:yd=-2.26 if LV>1 else -2.235;disc(b,L/2,yd,3.55,.5,'z_sem_letter',22);disc(b,L/2,yd-.007,3.55,.46,'z_sem_red',22);disc(b,L/2,yd-.014,3.55,.26,'z_sem_letter',5)
# ------------------------------------------------------------------ 微电子所
def micro(s):
    b=s.b;rng=s.rng;P_='z_sem_panel';J='z_sem_roof';H=13.2
    M=[(-14.3,-18),(42.3,-18),(42.3,22.6),(-14.3,22.6)];A=[(-34.5,-14),(-14.3,-14),(-14.3,18.6),(-34.5,18.6)]
    def w(p,r,ops=(),h=H,z=0):
        with edge(b,p,r):L=math.dist(p,r);winrow(b,L,0,h,P_,list(ops),nx=3,nz=1,fr='frame_al',rng=rng);joints(b,L,0,h,1.2,J,0,2.7,ops,.03);b.box(0,L,-.05,0,0,.35,'conc','n') if LV>0 and not ops else 0
    w(M[0],M[1],[(a,c,z,z+1.5) for a,c in cols(56.6,8.1,3.6,2) for z in(5.6,9.4)]);w(M[2],M[3],[(a,c,z,z+1.5) for a,c in cols(56.6,8.1,3.6,2) for z in(1.6,5.6,9.4)])
    # east front: recessed entrance 6 m wide, blank panels above, six pale steps (photo 清華大學微電所, taken from the east)
    with edge(b,M[1],M[2]):
        L=40.6;u=14.;v=20.6;z0=.9;z1=4.3;o=[(u,v,z0,z1)];W(b,0,L,0,H,P_,o,1.7 if LV>=0 else 0);joints(b,L,.9,H,1.18,J,0,2.7,o,.035)
        G(b,u,v,z0,z1,1.65 if LV>=0 else 0,7,1,'glass','steel',.09,zs=[z1-.75])
        if LV>=0:
            for i in range(6):b.box(u-2.6,v+1.8,-(1.9+.36*(5-i)),0,.15*i,.15*(i+1),'granite','nb')
            b.box(v+1.8,v+5.6,-1.9,0,0,.9,'conc','nb')
            for x in(u,v-.04):b.box(x,x+.04,.35,1.35,2.0,3.5,'frame_al','')
            for i in(0,1):b.box(v+.55+1.3*i,v+1.75+1.3*i,-.05,0,2.75,3.7,'z_sem_metal','n')
    w(M[3],(-14.3,18.6));w((-14.3,-14),M[0]);w(A[0],A[1],[(a,c,5.6,7.1) for a,c in cols(20.2,6.5,3.,2)],9.6);w(A[2],A[3],(),9.6);w(A[3],A[0],[(a,c,z,z+1.5) for a,c in cols(32.6,8.1,3.6,2) for z in(1.6,5.6)],9.6)
    with edge(b,(-14.3,18.6),(-14.3,-14)):Q(b,0,32.6,9.6,H,0,P_)
    top(b,M,H,.9,P_,'z_sem_felt',.35);top(b,A,9.6,.6,P_,'z_sem_concroof',.3)
    # roof: white clean-room hall with a low ridge, north duct yard
    hx0,hx1,hy0,hy1=-16.5+5,37.,-13.5,1.6;zr=H;ym=(hy0+hy1)/2;hh=2.6
    b.box(hx0,hx1,hy0,hy1,zr,zr+hh,'z_sem_metal','bt');b.face([(hx0-.3,hy0-.3,zr+hh),(hx1+.3,hy0-.3,zr+hh),(hx1+.3,ym,zr+hh+.8),(hx0-.3,ym,zr+hh+.8)],'white');b.face([(hx0-.3,ym,zr+hh+.8),(hx1+.3,ym,zr+hh+.8),(hx1+.3,hy1+.3,zr+hh),(hx0-.3,hy1+.3,zr+hh)],'white')
    for x,d in((hx0-.3,-1),(hx1+.3,1)):f=[(x,hy0-.3,zr+hh),(x,hy1+.3,zr+hh),(x,ym,zr+hh+.8)];b.face(f if d>0 else f[::-1],'white')
    b.sweep(R(hx0,hx1,hy0,hy1),[(.0,zr+hh-.2),(.3,zr+hh-.2),(.3,zr+hh)],'white',True)
    b.box(-10,34,5.5,11,zr,zr+.8,'z_sem_edge','b');b.box(3,32,13.5,15.2,zr+.4,zr+1.9,'z_sem_tan','');b.box(3,4.4,9,15.2,zr,zr+2.2,'z_sem_edge','b');b.box(4,8,2.4,6,zr,zr+3.6,'z_sem_metal','b')
    if LV>=0:
        for i in range(9):b.cyl(.35,zr+.8,zr+1.6,'steel',-6+4.4*i,8,8)
        for i in range(5):b.cyl(.4,zr,zr+1.5,'steel',38.8,-9+2.4*i,8)
        for i in range(4):b.cyl(.5,zr,zr+1.2,'z_sem_edge',6+4*i,12.2,8)
    for x,y,h in((-28.6,-9.8,5.6),(-22.4,-5.6,6.4)):b.lathe([(1.7,9.6),(1.7,9.6+h),(1.35,9.6+h+.5),(1.35,9.6+h+.55),(0,9.6+h-.4)],'z_sem_edge',16 if LV>0 else 8,x,y)
    b.box(-33.5,-20.5,5.5,17.5,9.6,11.,'z_sem_concroof','b')
# ------------------------------------------------------------------ 西配楼: the beige 主楼 skin; plan re-measured on the satellite (OSM is about 5 m too far south)
def xipei(s):
    b=s.b;rng=s.rng;BE='z_sem_beige';H=16.1;PH=1.4;ST=3.75;z0=1.0
    q=[(-38.8,-13.2),(-22.4,-13.2),(-22.4,-9.6),(20.6,-9.6),(20.6,-12.2),(35.4,-12.2),(35.4,16.2),(20.6,16.2),(20.6,6.2),(-22.4,6.2),(-22.4,13.4),(-38.8,13.4)]
    door={8:None}
    for i,(p,r,L) in enumerate(edges(q)):
        with edge(b,p,r):
            c=cols(L,3.95,2.35,1.05 if L>9 else .5) if L>5 else [];ops=[(a,d,z0+ST*f+1.05,z0+ST*f+3.3) for a,d in c for f in range(4)]
            D=[]
            if i==8:m=c[len(c)//2];D=[(m[0]-.1,m[1]+.1,z0-.0,z0+3.2)]
            if i==5:m=c[len(c)//2];D=[(m[0]-.1,m[1]+.1,z0,z0+3.2)]
            if D:ops=[o for o in ops if not(abs(o[0]-D[0][0])<.5 and o[2]<z0+2)]
            wy=.16 if LV>=0 else 0
            with b.at(0,wy):
                W(b,0 if not wy else 0,L,z0,H+PH,BE,ops+D,.2)
                for o in ops:
                    G(b,*o,.16 if LV>=0 else 0,4,2,'glass_b' if rng.random()<.3 else 'glass_c' if rng.random()<.2 else 'glass','z_sem_wfr',.075,zs=[o[2]+1.5])
                    if o[2]<3 and LV>1 and i in(8,9,10,3):
                        for k in range(9):x=o[0]+.1+(o[1]-o[0]-.2)*k/8;b.box(x-.015,x+.015,-.08,-.05,o[2],o[3],'iron','nbt')
                        for z in(o[2]+.3,o[3]-.3):b.box(o[0],o[1],-.09,-.05,z-.02,z+.02,'iron','n')
                    if LV>0 and rng.random()<.34:
                        x=rng.choice((o[0]+.45,o[1]-.45));z=o[2]-.72;b.box(x-.42,x+.42,-.42,0,z,z+.56,'acbox','n');disc(b,x-.1,-.425,z+.28,.21,'grille',8)
                for o in D:leafdoor(b,o[0],o[1],o[2],o[3],.18 if LV>=0 else -.01,'z_sem_wfr',2)
            # flat wide piers between the window bays, one height from the plinth to the frieze
            if LV>=0:
                xs=[0]+[v for a,d in c for v in(a-.12,d+.12)]+[L]
                for k in range(0,len(xs),2):
                    a,d=xs[k],xs[k+1]
                    if d-a>.05:b.box(a,d,0,wy,z0,H-.55,BE,('n' if 0<k<len(xs)-2 else 'nw' if k==0 else 'ne')+'b')
                    joints(b,d,z0,H-.55,.94,'z_sem_beige_b',a,0,(),.018)
                Q(b,0,L,H-.55,H+PH,0,BE);b.face([(0,wy,H-.55),(L,wy,H-.55),(L,0,H-.55),(0,0,H-.55)],BE);joints(b,L,H-.55,H+PH,.9,'z_sem_beige_b',0,0,(),.018)
            if D:
                a,d=D[0][:2]
                if LV>=0:b.box(a-.5,a,-.18,wy,z0,z0+3.6,BE,'nb');b.box(d,d+.5,-.18,wy,z0,z0+3.6,BE,'nb');b.box(a-.7,d+.7,-.4,wy,z0+3.6,z0+4.0,BE,'n');stairs(b,(a+d)/2,3.6,z0,1.4)
    b.sweep(q,[(.12,0),(.12,z0-.1),(0,z0),(-.17,z0)],'z_sem_beige_b',True)
    zt=H+PH;b.sweep(q,[(0,zt-.32),(.25,zt-.28),(.32,zt-.2),(.72,zt-.16),(.72,zt+.06),(.6,zt+.1),(-.35,zt+.1),(-.35,H+.4)],BE,True);b.fill([(x,y,H+.4) for x,y in q],'z_sem_felt')
    zr=H+.4
    if LV>0:
        for i in range(1,11):x=-22.4+43*i/11;b.box(x-.06,x+.06,-9,5.6,zr,zr+.05,'z_sem_beige_b','b')
        for x,y0,y1 in((-18,-9,-3),(-6,-9,-3),(6,-9,-4),(17,-9,-3)):b.box(x-.25,x+.25,y0,y1,zr,zr+.3,'z_sem_beige_b','b')
    for x0,x1,y in((-35,-25,10.6),(-35,-25,6.6),(-34.4,-29,2.8),(-34.4,-29,-1.2),(-34.4,-28.3,-4.6),(-34.4,-28.3,-7.9)):   # sawtooth skylights of the west block
        y0,y1=y-1.7,y+1.;h=1.5;b.face([(x0,y0,zr),(x1,y0,zr),(x1,y1-.2,zr+h),(x0,y1-.2,zr+h)],'z_sem_skyl');b.face([(x1,y1,zr),(x0,y1,zr),(x0,y1-.2,zr+h),(x1,y1-.2,zr+h)],'z_sem_glassd');b.face([(x0,y1,zr),(x0,y0,zr),(x0,y1-.2,zr+h)],'conc');b.face([(x1,y0,zr),(x1,y1,zr),(x1,y1-.2,zr+h)],'conc')
    if LV>=0:b.box(12.6,13.2,-8.4,-5.4,zr,zr+1.6,'white','b')
    # closed end bay of the bridge over 清华路 (seen in 清華大學西配樓): fills the strip between the bridge outline and this block
    bx0,bx1,ya,yb=22.6,32.3,16.2,18.95;h=13.0        # plain joint, set back behind the bridge piers
    for p,r in(((bx1,ya),(bx1,yb)),((bx0,yb),(bx0,ya))):
        with edge(b,p,r):L=yb-ya;Q(b,0,L,0,h,0,BE);joints(b,L,1.0,h,.94,'z_sem_beige_b',0,0,(),.018)
    b.face([(bx0,ya,h),(bx1,ya,h),(bx1,yb,h),(bx0,yb,h)],'z_sem_felt');b.face([(bx1,yb,0),(bx0,yb,0),(bx0,yb,h),(bx1,yb,h)],BE)
SPEC={937482182:sem_new,817157928:law,80916524:nano,84653293:sem_old,226667976:sppm,85553379:micro,743595593:xipei}
build=zone(SPEC)
