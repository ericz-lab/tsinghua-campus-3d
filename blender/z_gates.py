"""Campus gates and the outer fence, in world coordinates (x east, y north, z 0 = paving).  build() returns objects g_*.
The tall piers, wings and guard houses of the south-east main gate belong to z_arch.py; here are its name wall on the round island, tents, folding gates and road fences.
Seen in photos: main-gate name wall, west gate, south gate (2003), north-west brick pier, east tent gate (2022).  Everything else is assumed from satellite pictures or OSM points (see GUESS)."""
from zkit import *
import a_monuments as MO
import numpy as np
rad=math.radians
GUESS='north, north-east, south-west and service gates; the whole fence type; depth of the west gate; guard booths of the south gate'
def q(l2,l1,l0,lf=None):return {2:l2,1:l1,0:l0}.get(LV,l0 if lf is None else lf)
say=lambda *a,**k:MO.say(*a,**k) if LV>=1 else None
def bx(b,*a,c=.012,skip='b'):MO.bx(b,*a[:7],c,skip)
def fin(b):
    o=b.build()
    if LV==2:
        for m in o.data.materials:
            if m:MO.dress(m.name)
    return o
S1='g_stone';WH='m_whitec';ST='m_steelb'
OUT=(120,0)
def heading(x,y):
    """direction (degrees) of the nearest road segment at a gate, turned so that the -y front of a model looks out of the campus"""
    best=(1e9,0)
    for w in CAMPUS['ways']:
        if not w['tags'].get('highway') or w['tags']['highway'] in('footway','platform','steps'):continue
        for p,r in zip(w['pts'],w['pts'][1:]):
            l=math.dist(p,r)
            if l<.5:continue
            t=max(0,min(1,((x-p[0])*(r[0]-p[0])+(y-p[1])*(r[1]-p[1]))/l/l));d=math.hypot(p[0]+t*(r[0]-p[0])-x,p[1]+t*(r[1]-p[1])-y)
            if d<best[0]-.01:best=(d,math.degrees(math.atan2(r[1]-p[1],r[0]-p[0])))
    a=best[1]+90;dx,dy=math.sin(rad(a)),-math.cos(rad(a))
    if dx*(x-OUT[0])+dy*(y-OUT[1])<0:a+=180
    return a
# ---------------------------------------------------------------- parts (front = -y, x across)
def folding(b,x0,x1,y=0,h=1.15):
    """stainless folding gate"""
    if x1-x0<.3:return
    n=max(1,round((x1-x0)/q(.42,.6,2.5)));g=(x1-x0)/n
    if LV<=0:b.box(x0,x1,y-.03,y+.03,.25,.9,'g_net','b');return
    for i in range(n+1):
        x=x0+g*i
        for s in(-1,1):b.box(x-.018,x+.018,y+s*.20-.018,y+s*.20+.018,.08,h,ST,'b')
        if LV==2:MO.pipe(b,[(x,y-.20,h),(x,y-.17,h+.08),(x,y,h+.13),(x,y+.17,h+.08),(x,y+.20,h)],.018,ST,6);b.cyl(.05,.0,.09,'m_blackbase',x,y,8)
        else:b.box(x-.018,x+.018,y-.2,y+.2,h,h+.04,ST,'')
        if i<n:
            for s in(-1,1):
                for z0,z1 in((.15,.62),(.62,1.05)):
                    MO.obox(b,(x+g/2,y+s*.20,(z0+z1)/2),(g/2,0,(z1-z0)/2),(0,.006,0),(-.012*(z1-z0)/g,0,.012),ST)
                    if LV==2:MO.obox(b,(x+g/2,y+s*.205,(z0+z1)/2),(g/2,0,-(z1-z0)/2),(0,.006,0),(.012*(z1-z0)/g,0,.012),ST)
def white_fence(b,L_,h=1.0):
    """white tubular road fence along +x from 0, modules of 3 m on rubber feet"""
    n=max(1,round(L_/3));g=L_/n;W='m_whitec'
    for i in range(n+1):
        x=g*i;b.box(x-.035,x+.035,-.035,.035,0,h+.08,W,'b')
        if LV>=1:b.prism([(x-.12,-.22),(x+.12,-.22),(x+.12,.22),(x-.12,.22)],0,.07,'m_blackbase')
    for z in(.18,h-.16) if LV>=1 else(h-.16,):b.box(0,L_,-.018,.018,z-.018,z+.018,W,'')
    if LV>=1:
        k=round(L_/q(.17,.34,1))
        for i in range(k):
            x=L_*(i+.5)/k;b.box(x-.010,x+.010,-.010,.010,.18,h-.02,W,'b')
        if LV==2:
            for i in range(0,k-1,2):
                x0,x1=L_*(i+.5)/k,L_*(i+1.5)/k;MO.pipe(b,[(x0,0,h-.02),(x0+(x1-x0)*.2,0,h+.05),((x0+x1)/2,0,h+.08),(x1-(x1-x0)*.2,0,h+.05),(x1,0,h-.02)],.010,W,5)
def tent(b,w,d,h,rise,sides='lr',m='membrane'):
    """white frame tent, ridge along y (depth), front gable at -y"""
    x,y=w/2,d/2;R=[(-x-.12,h-.02),(0,h+rise),(x+.12,h-.02)]
    for (xa,za),(xb,zb) in zip(R,R[1:]):
        b.face([(xa,-y,za),(xb,-y,zb),(xb,y,zb),(xa,y,za)],m);b.face([(xa,y,za-.03),(xb,y,zb-.03),(xb,-y,zb-.03),(xa,-y,za-.03)],m)
        for s in(-1,1):b.face([(xa,s*y,za-.03),(xb,s*y,zb-.03),(xb,s*y,zb),(xa,s*y,za)][::-s],m)   # rake edges of the cloth
    for s,(xe,ze) in((-1,R[0]),(1,R[2])):b.face([(xe,-y,ze-.03),(xe,y,ze-.03),(xe,y,ze),(xe,-y,ze)][::s],m)   # eave edges
    for s in(-1,1):b.face([(-x,s*y,h),(x,s*y,h),(0,s*y,h+rise)][::(1 if s<0 else -1)],m);b.face([(-x,s*(y-.02),h),(x,s*(y-.02),h),(0,s*(y-.02),h+rise)][::(-1 if s<0 else 1)],m)
    n=max(1,round(d/4))
    for i in range(n+1):
        yy=-y+.06+(d-.12)*i/n
        for s in(-1,1):b.box(s*x-.05,s*x+.05,yy-.05,yy+.05,0,h,ST,'b')
        if LV>=1:b.box(-x,x,yy-.03,yy+.03,h-.10,h,ST,'');MO.pipe(b,[(-x,yy,h),(0,yy,h+rise-.06),(x,yy,h)],.035,ST,q(6,4,3))
    for s in(-1,1):
        if ('l' if s<0 else 'r') in sides:b.box(s*x-.012,s*x+.012,-y,y,.05,h,m,'')
        elif LV>=1:b.box(s*x-.012,s*x+.012,-y,y,h-.45,h,m,'')
def boom(b,x,y,L_,s=1):
    """lift barrier: yellow box and red-white pole along s*x"""
    b.box(x-.17,x+.17,y-.15,y+.15,0,1.02,'g_yellow','b');n=q(8,6,1);a=min(x+s*.17,x+s*L_);w=(L_-.17)/n
    for i in range(n):x0=x+s*(.17+w*i);x1=x0+s*w;b.box(min(x0,x1),max(x0,x1),y-.03,y+.03,.86,.96,WH if i%2 else 'm_redpaint','ew' if 0<i<n-1 else '')
def booth(b,x0,x1,y0,y1,h=2.8,m=WH,roof='m_gran',sill=1.0):
    """guard booth with windows all round"""
    b.box(x0,x1,y0,y1,0,sill,m,'bt');b.box(x0+.05,x1-.05,y0+.05,y1-.05,sill,h-.35,'glass_b','bt');b.box(x0,x1,y0,y1,h-.35,h,m,'t' if LV>0 else 'bt');b.box(x0-.3,x1+.3,y0-.3,y1+.3,h,h+.18,roof,'')
    if LV>=1:
        b.box(x0,x1,y0,y1,sill-.06,sill,m,'b')
        for xa,xb,ya,yb in((x0,x1,y0,y0),(x0,x1,y1,y1),(x0,x0,y0,y1),(x1,x1,y0,y1)):
            l=max(xb-xa,yb-ya);n=max(1,round(l/1.2))
            for i in range(n+1):
                x=xa+(xb-xa)*i/n;y=ya+(yb-ya)*i/n;x=min(max(x,x0+.05),x1-.05);y=min(max(y,y0+.05),y1-.05);b.box(x-.05,x+.05,y-.05,y+.05,sill,h-.35,m,'bt')
def leaf_gate(b,x0,x1,y=0,h=2.2,m='m_blackbase'):
    """steel bar gate leaf"""
    b.box(x0,x0+.06,y-.03,y+.03,.08,h,m,'');b.box(x1-.06,x1,y-.03,y+.03,.08,h,m,'')
    for z in(.10,h*.5,h-.06):b.box(x0,x1,y-.025,y+.025,z,z+.05,m,'')
    if LV>=1:
        n=round((x1-x0)/q(.13,.26,1))
        for i in range(1,n):x=x0+(x1-x0)*i/n;b.box(x-.01,x+.01,y-.01,y+.01,.12,h-.04,m,'tb')
def brick_pier(b,x,y,w=.6,h=2.7,m='redbrick'):
    b.box(x-w/2,x+w/2,y-w/2,y+w/2,0,h,m,'bt');bx(b,x-w/2-.07,x+w/2+.07,y-w/2-.07,y+w/2+.07,h,h+.14,'m_gran',skip='')
def urn(b,x,y,flowers=True):
    b.lathe([(.30,0),(.30,.08),(.13,.16),(.11,.30),(.20,.42),(.48,.60),(.58,.74),(.60,.82),(.52,.80),(0,.76)] if LV>=1 else [(.28,0),(.12,.25),(.58,.8),(0,.78)],WH,q(32,14,6),x,y)
    if flowers:
        r=random.Random(int(x*31+y*17))
        if LV<=0:b.lathe([(.55,.80),(.40,1.02),(0,1.08)],'m_redpaint',6,x,y);return
        b.lathe([(.53,.79),(.42,.95),(0,1.03)],'m_leafd',q(20,10,6),x,y)
        for i in range(q(260,60,0)):
            a=r.uniform(0,6.28);rr=.56*math.sqrt(r.random());z=1.05-.55*rr*rr+r.uniform(-.02,.06);s=r.uniform(.03,.055);u=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,.5))).normalized();v=u.cross(V((r.gauss(0,.5),r.gauss(0,.5),1))).normalized();c=V((x+rr*math.cos(a),y+rr*math.sin(a),z));b.face([c-u*s,c-v*s,c+u*s,c+v*s],'m_redpaint' if r.random()<.62 else 'm_leaf')
def lion(b,x,y,side=1):
    """seated stone lion on a plinth, looking along -y"""
    P0='m_palegran';bx(b,x-.55,x+.55,y-.80,y+.80,0,.95,P0);bx(b,x-.62,x+.62,y-.87,y+.87,.95,1.10,P0,skip='')
    if LV<0:b.box(x-.35,x+.35,y-.5,y+.5,1.1,2.4,P0,'b');return
    A,un,ell,limb,smin=MO.A_,MO.un,MO.ell,MO.limb,MO.smin;N=MO.Noise(3,.05,10)
    def f(P):
        X,Y,Z=P.T;d=un([limb(P,(0,.42,.32),(0,-.10,.78),(0,.5,1),(.30,.28,.24)),ell(P,(.20,.36,.24),(.16,.30,.24)),ell(P,(-.20,.36,.24),(.16,.30,.24)),limb(P,(.17,-.18,.70),(.17,-.36,.08),(0,1),(.115,.085)),limb(P,(-.17,-.18,.70),(-.17,-.36,.08),(0,1),(.115,.085)),ell(P,(.17,-.44,.06),(.10,.15,.075)),ell(P,(-.17,-.44,.06),(.10,.15,.075))],.06)
        h=un([ell(P,(0,-.26,1.12),(.25,.25,.25)),ell(P,(0,-.46,1.05),(.17,.13,.13))],.05);th=np.arctan2(X,Z-1.1);curl=.028*np.sin(X*34)*np.sin(Y*34)*np.sin(Z*34);m=ell(P,(0,-.10,1.05),(.33,.24,.36))+curl*1.3;h=np.minimum(h,m)
        for s in(-1,1):h=smin(h,ell(P,(s*.10,-.47,1.17),(.045,.04,.04)),.01);h=smin(h,ell(P,(s*.20,-.24,1.33),(.06,.05,.08)),.02)
        h=MO.smax(h,-ell(P,(0,-.60,.985),(.12,.09,.030)),.01);h=smin(h,ell(P,(0,-.58,1.09),(.05,.04,.035)),.01);d=smin(d,h,.05);d=smin(d,limb(P,(0,.66,.20),(0,.62,.75),(0,.5,1),(.07,.09,.05))+curl,.04);return smin(d,ell(P,(side*.17,-.50,.13),(.14,.14,.14)),.01)+.003*N(P)
    b.push(Matrix.Translation((x,y,1.10)));MO.solid(b,f,(-.55,-.75,0),(.55,.85,1.6),P0,(160,1500,26000),.014,floor=0.);b.pop()
# ---------------------------------------------------------------- the gates
def west():
    """西門 1933: stepped pale stone portal, 16 x 9.6 m, opening 5 x 6"""
    b=B('g_west');M=S1
    with b.at(-771,-423,0,-90):
        w,h=2.5,6.0;st=[(0,0),(.42,.55),(.80,1.10)] if LV>=0 else [(0,0),(.7,.9)]
        def hole(k):   # corbelled corners
            x=w+.28*k;H=h+.22*k;p=[(-x,0),(x,0),(x,H-1.10)]
            if LV>=0:p+=[(x-.35,H-1.10),(x-.35,H-.55),(x-.75,H-.55),(x-.75,H),(-x+.75,H),(-x+.75,H-.55),(-x+.35,H-.55),(-x+.35,H-1.10),(-x,H-1.10)]
            else:p+=[(x,H),(-x,H)]
            return p
        D=1.25;body=[(-4.6,0),(4.6,0),(4.6,8.9),(4.1,8.9),(4.1,9.6),(-4.1,9.6),(-4.1,8.9),(-4.6,8.9)]
        def shell(y0,y1,ho):   # ring-shaped slab between an outline and an arch that starts on the ground
            o=[(4.6,0),(4.6,8.9),(4.1,8.9),(4.1,9.6),(-4.1,9.6),(-4.1,8.9),(-4.6,8.9),(-4.6,0)];n=len(ho);P=o+[ho[0]]+ho[:1:-1]+[ho[1]];P=o+[ho[0]]+[ho[i] for i in range(n-1,1,-1)]+[ho[1]];b.xz(P,y0,y1,M)
        if LV>=0:
            shell(-D,-D+.45,hole(2));shell(-D+.45,-D+.9,hole(1));shell(-D+.9,D-.9,hole(0));shell(D-.9,D-.45,hole(1));shell(D-.45,D,hole(2))
        else:shell(-D,D,hole(0))
        for s in(-1,1):   # stepped shoulders and long side walls
            for i,(x0,x1,H,d) in enumerate(((4.6,5.35,8.15,1.12),(5.35,6.05,7.35,.98),(6.05,6.75,6.55,.84),(6.75,8.0,5.4,.70))):b.box(min(s*x0,s*x1),max(s*x0,s*x1),-d,d,0,H,M,'b');(LV>=1) and b.box(min(s*x0,s*x1)-.04*(s<0),max(s*x0,s*x1)+.04*(s>0),-d-.05,d+.05,H,H+.12,M,'')
            b.box(min(s*8,s*16),max(s*8,s*16),-.28,.28,0,2.9,M,'b');b.box(min(s*8,s*16.1),max(s*8,s*16.1),-.36,.36,2.9,3.06,M,'');b.box(s*15.72-.27,s*15.72+.27,.28,4.6,0,2.88,M,'b')
            if LV==2:
                for k in range(3):x=s*(3.42+.13*k);b.box(x-.03,x+.03,-D-.045,-D,0,6.6,M,'nb')
        if LV>=1:   # stone joints
            J='m_slabj'
            for k in range(1,13):
                z=.74*k
                for s in(-1,1):
                    if z<8.8:b.face([(s*3.9,-D-.003,z-.008),(s*4.6,-D-.003,z-.008),(s*4.6,-D-.003,z+.008),(s*3.9,-D-.003,z+.008)][::s],J)
                if z>6.9 and z<9.5:b.face([(-3.9,-D-.003,z-.008),(3.9,-D-.003,z-.008),(3.9,-D-.003,z+.008),(-3.9,-D-.003,z+.008)],J)
            for k in range(-3,4):
                x=1.15*k;b.face([(x-.008,-D-.003,6.66),(x+.008,-D-.003,6.66),(x+.008,-D-.003,9.6),(x-.008,-D-.003,9.6)],J)
        for i,c in enumerate('清华大学'):say(b,c,-2.05+1.36*i,7.95,1.15,'m_gold','xing',-D-.03)
        if LV==2:
            for i,c in enumerate('清华大学'):say(b,c,-2.05+1.36*i,7.95,1.15,'m_gildworn','xing',-D-.012)
        b.cyl(.045,9.6,14.2,ST,0,0,q(12,8,4))
        if LV>=0:
            n=q(12,5,1)
            for k in range(n):
                f=lambda t:(.05+1.75*t,.16*math.sin(t*7)*t,13.95-.18*t);a,c=f(k/n),f((k+1)/n);F=[(a[0],a[1],a[2]-1.15),(c[0],c[1],c[2]-1.15),c,a];b.face([(u,v-.0018,w_) for u,v,w_ in F],'m_redpaint',None,True);b.face([(u,v+.0018,w_) for u,v,w_ in F[::-1]],'m_redpaint',None,True)
        for s in(-1,1):
            lion(b,s*5.4,-3.1,s)
            for k in range(3):urn(b,s*(7.4+1.7*k),-2.2)
            with b.at(s*5.2,6.5):tent(b,3.2,3.2,2.5,.9,'')
            leaf_gate(b,min(s*.05,s*2.45),max(s*.05,s*2.45),.55,2.5) if s<0 else leaf_gate(b,2.45,4.0,1.6,2.5)
        folding(b,-2.4,2.4,3.4)
    return fin(b)
def main_front():
    """in front of the south-east main gate (piers: see z_arch): round island with the name wall, tents, folding gates, road fences"""
    b=B('g_main_front');x0,y0=710.5,-828.;n=q(72,36,14,10)
    b.lathe([(8.25,0),(8.25,.05),(6.42,.05)],'m_granp',n,x0,y0,smooth=False);b.lathe([(6.42,.05),(6.42,.24),(6.25,.24),(6.25,.18)],'m_gran',n,x0,y0,smooth=False);b.lathe([(6.25,.18),(4.,.26),(0,.30)],'grass',n,x0,y0)
    with b.at(x0,y0):
        M='m_granp'
        if LV>=1:
            for i in range(6):
                for s in(-1,1):b.push(Matrix.Rotation(0 if s<0 else math.pi,4,'Z'));bx(b,-4+8/6*i+.004,-4+8/6*(i+1)-.004,-.50,-.10,.36,1.72,'g_wall',skip='bn');b.pop()
            b.box(-3.99,3.99,-.47,.47,.36,1.70,'m_slabj','b');bx(b,-4.12,4.12,-.60,.60,.15,.36,'m_gran',skip='b');b.box(-3.996,3.996,-.12,.12,.36,1.72,'g_wall','bns')
            for s,t,h,sp in((0,'清华大学',.86,1.62),(180,'自强不息 厚德载物',.50,.80)):
                b.push(Matrix.Rotation(rad(s),4,'Z'))
                for i,c in enumerate(t):
                    if c!=' ':say(b,c,(i-(len(t)-1)/2)*sp,1.05,h,'m_ink','xing',-.506)
                b.pop()
        else:b.box(-4,4,-.5,.5,.15,1.72,'g_wall','b')
        for i in range(24 if LV>=0 else 0):
            a=2*math.pi*(i+.5)/24;x,y=7.35*math.cos(a),7.35*math.sin(a)
            b.lathe([(.16,.05),(.21,.27),(.18,.27),(0,.25)] if LV>=1 else [(.2,.05),(.2,.27)],'m_conc',q(16,8,4),x,y);b.lathe([(.17,.25),(.25,.40),(.21,.56),(.09,.64),(0,.65)],'m_leaf',q(14,7,4),x,y)
    for x,y,w,d,h in((730,-818,14,5,2.8),(690,-828,5.5,4.5,2.5)):
        with b.at(x,y):tent(b,w,d,h,1.2 if w<8 else 1.7,'lr')
    folding(b,704.4,707.6,-800);folding(b,713.4,716.6,-800)
    for x in(703.4,717.6):
        with b.at(x,-826.,0,90):white_fence(b,18.)
    return fin(b)
def south():
    """南門: long flat lintel on square piers, white vertical name board on the east pier, two booths, sliding grilles"""
    b=B('g_south');M='m_conc'
    with b.at(369.5,-1009):
        bx(b,-6.0,6.0,-.85,.85,5.5,6.25,M,skip='');b.box(-6.2,6.2,-1.0,1.0,6.25,6.4,M,'')
        for s in(-1,1):bx(b,s*5.35-.55,s*5.35+.55,-.6,.6,0,5.5,M,skip='bt')
        bx(b,-.35+5.35,.35+5.35,-.70,-.605,1.6,4.6,WH,skip='n',c=.01);say(b,'清华大学',5.35,4.45,.60,'m_ink','xing',-.705,True,1.18)
        for i in range(9 if LV>=1 else 0):bx(b,-4.4+1.1*i-.12,-4.4+1.1*i+.12,-.86,-.852,5.62,6.1,'m_gran',c=0)
        leaf_gate(b,-4.8,-.9,.35,2.1);leaf_gate(b,1.4,4.8,.35,2.1);folding(b,-.8,1.3,.35)
        for x0,x1 in((-31.5,-5.9),(5.9,23.6)):fence_run(b,[(x0,0),(x1,0)])
        for i in range(3 if LV>=0 else 0):b.box(-3.4+3.4*i-.25,-3.4+3.4*i+.25,-.55,.0,5.18,5.48,WH,'')
    booth(b,361,365,-1030.5,-1025.5,3.);booth(b,380,384,-1029.5,-1024.5,3.);boom(b,366.2,-1027,4.6,1);boom(b,379,-1027,4.2,-1)
    return fin(b)
def northwest():
    """西北門: brick pier with a white board (photo), white canopy over the lanes (satellite)"""
    b=B('g_northwest');a=heading(-511.9,243.7)
    with b.at(-511.5,253,0,a):
        for s in(-1,1):brick_pier(b,s*6.6,-3.5,.9,3.1)
        bx(b,-6.6-.30,-6.6+.30,-4.04,-3.955,.45,2.85,WH,skip='n',c=.008);say(b,'清华大学',-6.6,2.72,.46,'m_ink','xing',-4.044,True,1.2)
        for x in(-5.6,5.6):
            for y in(-3.2,3.2):b.cyl(.11,0,4.4,ST,x,y,q(14,8,4))
        bx(b,-6.5,6.5,-4,4,4.4,4.75,'membrane',skip='');booth(b,-1.1,1.1,-1.8,1.8,2.7);boom(b,-1.4,-1.0,3.9,-1);boom(b,1.4,1.0,3.9,1)
    return fin(b)
def canopy_gate(name,x,y,w,d,h=4.4,a=None,road=None,label=None):
    b=B(name);a=heading(x,y) if a is None else a
    with b.at(x,y,0,a):
        for sx in(-w/2+.3,w/2-.3):
            for sy in(-d/2+.4,d/2-.4):b.cyl(.09,0,h,ST,sx,sy,q(12,8,4))
        bx(b,-w/2,w/2,-d/2,d/2,h,h+.28,'membrane',skip='');booth(b,-.95,.95,-1.3,1.3,2.6);boom(b,-1.2,-.4,w/2-1.8,-1);boom(b,1.2,.4,w/2-1.8,1)
        for s in(-1,1):brick_pier(b,s*(w/2+.7),-d/2,.6,2.7)
        if label and LV>=1:bx(b,w/2+.7-.24,w/2+.7+.24,-d/2-.36,-d/2-.302,.5,2.5,WH,skip='n',c=.006);say(b,label,w/2+.7,2.4,.34,'m_ink','kai',-d/2-.363,True,1.25)
    return fin(b)
def east():
    """新東門 as in the 2022 photo: white tent hall with two side tents, 20 m folding gate, 5 km/h signs; foot gate further north"""
    b=B('g_east')
    with b.at(1054.5,-253.2,0,90):
        with b.at(0,3.4):tent(b,12,6,4.4,2.0,'lr')
        for s in(-1,1):
            with b.at(s*8.6,3.0):tent(b,3.6,3.6,2.4,1.1,'lr')
        folding(b,-10,10,-1.6,1.2)
        for x in(-1.6,2.6) if LV>=0 else():
            b.cyl(.03,0,2.9,ST,x,-1.95,q(10,6,3));bx(b,x-.30,x+.30,-2.02,-1.985,1.25,1.95,'g_yellow',skip='',c=.005)
            if LV>=1:
                for r_,m,y in((.25,'m_redpaint',-2.024),(.19,WH,-2.028)):b.fill([(x+r_*math.cos(t),y,1.64+r_*math.sin(t)) for t in np.linspace(0,2*math.pi,q(28,14,8)+1)[:-1]],m)
                say(b,'5',x,1.64,.27,'m_ink','lat',-2.032)
        if LV>=0:bx(b,2.3,2.9,-2.02,-1.985,2.05,2.85,'m_blue',skip='',c=.005)
        if LV==2:
            for i,s in enumerate(('校园车辆','专用通道')):say(b,s,2.6,2.66-.17*i,.115,WH,'hei',-2.024)
            say(b,'减速慢行',-1.6,1.32,.09,'m_ink','hei',-2.024);say(b,'减速慢行',2.6,1.32,.09,'m_ink','hei',-2.024)
        for s in(-1,1):fence_run(b,[(s*10.6,-1.6),(s*13.4,-1.6)][::s])
    with b.at(1053.5,-141.6,0,90):
        tent(b,5,4,2.6,1.2,'lr')
        for x in(-1.5,-.5,.5,1.5):bx(b,x-.10,x+.10,-.65,.65,0,1.0,ST)
    return fin(b)
def service():
    """plain gates: two brick piers and a pair of steel leaves (type assumed)"""
    b=B('g_service')
    for x,y,w,t in((-762,-318.9,6,'油库门'),(1064.3,-201,4,None),(-360.25,779.64,6,None),(-426.5,426.1,5,None),(-466.5,884.3,6,None),(-64.0,1038.5,7,None),(1066.6,-362.6,6,None),(1059.4,-8.5,5,None),(170.8,1046,7,None),(-458.4,775.3,7,None),(611.25,-606.23,4,None),(-347.5,1011,5,None)):
        with b.at(x,y,0,heading(x,y)):
            for s in(-1,1):brick_pier(b,s*(w/2+.35),0,.6,2.6)
            leaf_gate(b,-w/2+.1,-.03,0,2.1);leaf_gate(b,.03,w/2-.1,0,2.1)
            if t and LV>=1:bx(b,w/2+.35-.2,w/2+.35+.2,-.36,-.302,.9,2.3,WH,skip='n',c=.006);say(b,t,w/2+.35,2.15,.33,'m_ink','kai',-.363,True,1.2)
    return fin(b)
# ---------------------------------------------------------------- the outer fence
def fence_run(b,P):
    """brick plinth and piers with black steel pickets along the open path P (type assumed)"""
    BR='g_brick' if LV<1 else 'redbrick';K='m_blackbase'
    for (xa,ya),(xb,yb) in zip(P,P[1:]):
        l=math.dist((xa,ya),(xb,yb))
        if l<.8:continue
        with b.at(xa,ya,0,math.degrees(math.atan2(yb-ya,xb-xa))):
            n=max(1,round(l/3.6));g=l/n
            b.box(.2,l-.2,-.12,.12,0,.42,BR,'bew');(LV>=1) and b.box(.2,l-.2,-.15,.15,.42,.49,'m_conc','ew')
            if LV<0:   # far: one thin dark band instead of bars
                for z in(.62,1.95):b.box(0,l,-.02,.02,z,z+.06,K,'ewb')
            else:
                for z in(.62,1.95):b.box(.2,l-.2,-.02,.02,z,z+.045,K,'ew')
            step=1 if LV>=0 else 2
            for i in range(0,n+1,step):
                x=g*i;x=min(max(x,.2),l-.2);b.box(x-.2,x+.2,-.2,.2,0,2.3,BR,'bt');b.box(x-.25,x+.25,-.25,.25,2.3,2.4,'m_conc','b' if LV<1 else '')
            if LV>=1:
                for i in range(n):
                    x0,x1=g*i+.2,g*(i+1)-.2;k=round((x1-x0)/q(.135,.27,1))
                    for j in range(1,k):
                        x=x0+(x1-x0)*j/k
                        if LV==2:
                            b.box(x-.009,x+.009,-.009,.009,.49,2.10,K,'tb')
                            for r_ in((( -.016,0),(0,-.010)),((0,-.010),(.016,0)),((.016,0),(0,.010)),((0,.010),(-.016,0))):b.face([(x+r_[0][0],r_[0][1],2.10),(x+r_[1][0],r_[1][1],2.10),(x,0,2.22)],K)
                        else:
                            # flat bar as one face: building materials are drawn double-sided on the page and in the stills
                            b.face([(x-.016,0,.49),(x+.016,0,.49),(x+.016,0,2.15),(x-.016,0,2.15)],K)
# gaps: (x,y,half width); plus boxes left free for the big gates
GAPS=[(-764,-318.9,3.8),(187.5,-1032.8,8),(-277.2,-1145.1,7),(-426.5,426.1,3.4),(-432.6,492.5,3.5),(-469.4,884.1,4),(-466.5,884.3,4),(-458.4,775.3,4.6),(-459,781,2),(-458,771,2),(944.4,618.1,8),(-512,255.2,8.6),(1064.5,-201,2.9),(1067.8,-362.6,4),(1059.4,-8.5,3.4),(170.8,1049.6,4.6),(-64,1040,4.6),(207,1051,9),(196,1050.5,9),(-347.5,1014.3,3.4),(-335.5,1017,2),(-276,1031,2)]
BOX=[(-775,-440,-760,-406),(683,-837,739,-800),(337.8,-1040,397,-1008),(1058,-270,1072,-236),(1050,-146,1068,-137),(-480,888,-468,935.6)]
def _inside(p,ring):
    c=False
    for a,d in zip(ring,ring[1:]+ring[:1]):
        if (a[1]>p[1])!=(d[1]>p[1]) and p[0]<(d[0]-a[0])*(p[1]-a[1])/(d[1]-a[1])+a[0]:c=not c
    return c
def _near(p,ring):
    for a,d in zip(ring,ring[1:]+ring[:1]):
        l=math.dist(a,d)
        if l<1e-6:continue
        t=max(0,min(1,((p[0]-a[0])*(d[0]-a[0])+(p[1]-a[1])*(d[1]-a[1]))/l/l))
        if math.hypot(a[0]+t*(d[0]-a[0])-p[0],a[1]+t*(d[1]-a[1])-p[1])<.7:return True
    return _inside(p,ring)
def fence():
    R=CAMPUS['boundary'];R=R[:-1] if R[0]==R[-1] else R;O=[];Bs=[]
    for bl in CAMPUS['buildings']:
        ring=bl['outer'][0];xs=[p[0] for p in ring];ys=[p[1] for p in ring];Bs.append((min(xs)-1,min(ys)-1,max(xs)+1,max(ys)+1,[tuple(p) for p in ring]))
    def blocked(p):
        if any(a<=p[0]<=c and d<=p[1]<=e for a,d,c,e in BOX) or any(math.hypot(p[0]-x,p[1]-y)<r for x,y,r in GAPS):return True
        return any(a<=p[0]<=c and d<=p[1]<=e and _near(p,ring) for a,d,c,e,ring in Bs)
    runs=[];cur=[]
    for a,c in zip(R,R[1:]+R[:1]):
        l=math.dist(a,c);n=max(1,int(l/.5));last=None
        for i in range(n+1):
            p=(a[0]+(c[0]-a[0])*i/n,a[1]+(c[1]-a[1])*i/n)
            if blocked(p):
                if cur and last:cur.append(last)
                if len(cur)>1:runs.append(cur)
                cur=[];last=None
            else:
                if not cur:cur=[p]
                last=p
        if last and cur and math.dist(cur[-1],last)>.01:cur.append(last)
    if len(cur)>1:runs.append(cur)
    # one object per quarter of the plan so that far pieces can be culled
    parts={}
    for r in runs:
        for p,s in zip(r,r[1:]):parts.setdefault((int((p[0]+s[0])/2//500),int((p[1]+s[1])/2//500)),[]).append((p,s))
    for k,v in sorted(parts.items()):
        b=B(f'g_fence_{k[0]}_{k[1]}')
        for s in v:fence_run(b,s)
        if len(b.f):O.append(fin(b))
    return O
MO.LOOK['g_stone']='g'
PLAIN.update(g_stone=((.50,.465,.395),.85,0),g_net=((.55,.57,.58),.4,.6),g_yellow=((.78,.52,.03),.5,0),g_brick=((.30,.11,.07),.85,0),g_wall=((.42,.345,.27),.8,0))
import b_gates as BG                                        # the three big gates after photographs (research/b_gates.md)
def _new(n,*f):
    b=B(n);[g(b) for g in f];return fin(b)
PARTS=dict(west=lambda:_new('g_west',BG.west),main=lambda:_new('g_main_front',BG.island,BG.front),south=lambda:_new('g_south',BG.south),northwest=northwest,north=lambda:canopy_gate('g_north',-167.5,740.5,10,5.5,label='北门'),northeast=lambda:canopy_gate('g_northeast',801.8,621.8,11,5,label='东北门'),northeast2=lambda:canopy_gate('g_northeast2',776.5,606.1,8,4),southwest=lambda:canopy_gate('g_southwest',-281,-1140,9,5.5,label='西南门'),east=east,service=service,fence=fence)
def build():
    MO.L=max(LV,0);only=os.environ.get('G_ONLY');O=[]
    for k,f in PARTS.items():
        if only and k not in only.split(','):continue
        try:r=f()
        except Exception:
            import traceback;print('FAILED',k);traceback.print_exc();continue
        O+=r if isinstance(r,list) else [r]
        if os.environ.get('Z_STAT'):print('STAT',k,sum(MO.tris(o.data) for o in (r if isinstance(r,list) else [r])),flush=True)
    return O
