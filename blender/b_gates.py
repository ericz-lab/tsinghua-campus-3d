"""主校门 (1128051495/6 and the name stone), 西门 and 南门, rebuilt from photographs; evidence, measures and what is assumed: research/b_gates.md.
z_gates.py takes west(b), island(b), south(b); z_arch.py takes f_gate_w, f_gate_e. World coordinates are x east, y north, z 0 = paving; inside `with b.at(..)` the front of a gate looks along -y."""
from zkit import *
import a_monuments as MO
import b_gates_name as NM
import numpy as np
rad=math.radians
SIZE.update(gt_west=3,gt_pier=2,gt_beam=4,gt_stone=1.4,gt_pink=2,gt_turf=1.8,gt_plinth=2,gt_westd=3,gt_rough=2)
PLAIN.update(gt_joint=((.115,.100,.078),.95,0),gt_joint2=((.34,.30,.235),.95,0),gt_gold=((.70,.33,.003),.32,0),gt_shade=((.060,.055,.048),.9,0),gt_soffit=((.60,.585,.55),.7,0),gt_slab=((.47,.45,.415),.85,0),
  gt_ink=((.010,.010,.010),.35,0),gt_red=((.34,.008,.008),.55,0),gt_green=((.020,.105,.080),.45,.1),gt_teal=((.060,.088,.105),.45,.2),gt_teald=((.030,.046,.056),.5,.1),gt_box=((.25,.070,.018),.65,0),gt_boxd=((.22,.066,.022),.7,0),gt_globe=((.83,.64,.27),.28,0),gt_mag=((.42,.022,.12),.7,0),gt_purp=((.095,.012,.075),.75,0),gt_frame=((.21,.008,.105),.5,0),gt_screen=((.020,.022,.024),.18,0),gt_violet=((.050,.022,.20),.5,0),gt_pole=((.20,.085,.03),.6,.1),gt_brass=((.170,.110,.034),.5,.3),gt_plaque=((.60,.34,.04),.32,.1),gt_flag=((.215,.002,.003),.75,0),gt_star=((.88,.62,.05),.6,0),
  gt_rail=((.76,.77,.77),.45,0),gt_lion=((.34,.300,.235),.9,0),gt_wood=((.10,.055,.030),.7,0),gt_orange=((.42,.075,.001),.5,0),gt_metal=((.33,.35,.36),.35,.6),gt_dark=((.030,.032,.034),.45,0),gt_yellow=((.50,.21,.001),.5,0),gt_blue=((.006,.045,.25),.45,0),gt_led=((.85,.86,.84),.3,0),
  gt_strip=((.13,.16,.10),.45,.3),gt_tile=((.105,.105,.105),.9,0),gt_wallb=((.155,.140,.122),.92,0),gt_wallj=((.27,.25,.225),.95,0),gt_mull=((.17,.145,.095),.45,.3),gt_leaf=((.040,.105,.016),.8,0),gt_leafd=((.014,.036,.007),.9,0),gt_bronze=((.13,.065,.025),.35,.7))
MO.LOOK.update(gt_lion='g')
S='gt_west';J='gt_joint';ST='m_steelb';WH='gt_rail'
def q(l2,l1,l0=None,lf=None):l0=l1 if l0 is None else l0;return {2:l2,1:l1,0:l0}.get(LV,l0 if lf is None else lf)
def bx(b,*a,c=.012,skip='b'):MO.bx(b,*a[:7],c,skip)
class mirror:
    """with mirror(b,c): everything is reflected at x=c, faces stay outwards"""
    def __init__(s,b,c=0):s.b=b;s.M=Matrix.Translation((2*c,0,0))@Matrix.Scale(-1,4,(1,0,0))
    def __enter__(s):s.b.push(s.M);s.n=len(s.b.f)
    def __exit__(s,*a):
        b=s.b;b.pop()
        for i in range(s.n,len(b.f)):
            b.f[i]=b.f[i][::-1]
            if b.uv[i]:b.uv[i]=b.uv[i][::-1]
# ---------------------------------------------------------------- lettering
def place(P,x,z,h):return [[[(x+u*h,z+v*h) for u,v in r] for r in g] for g in P]
def thin_(r):return r if LV==2 else r[::2] if len(r)>14 else r
def raised(b,G,y0,y1,m,ms=None):
    """solid letters standing on the plane y1, front at y0"""
    for g in G:
        g=[thin_(r) for r in g] if LV<2 else g;b.fill([(x,y0,z) for x,z in g[0]],m,[[(x,y0,z) for x,z in h] for h in g[1:]])
        if LV<1:continue
        for r in g:
            a=sum(p[0]*n[1]-n[0]*p[1] for p,n in zip(r,r[1:]+r[:1]));r=r if (a>0)==(r is g[0]) else r[::-1]
            for p,n in zip(r,r[1:]+r[:1]):b.face([(p[0],y1,p[1]),(n[0],y1,n[1]),(n[0],y0,n[1]),(p[0],y0,p[1])],ms or m)
def lie(b,G,y,m):
    for g in G:g=[thin_(r) for r in g] if LV<2 else g;b.fill([(x,y,z) for x,z in g[0]],m,[[(x,y,z) for x,z in h] for h in g[1:]])
# ---------------------------------------------------------------- ashlar
def stones(b,x0,x1,y0,y1,Z,cols,m=S,j=J,g=.016,d=.022,skip='',bot=False):
    """block of dressed stones: Z = course levels, cols(k) = inner joints of course k as fractions of the width; joints are real grooves"""
    if LV<=0:b.box(x0,x1,y0,y1,Z[0],Z[-1],m,('' if bot else 'b')+skip);return
    b.box(x0+d,x1-d,y0+d,y1-d,Z[0],Z[-1]-.02,j,'t' if bot else 'bt')
    for k,(a,e) in enumerate(zip(Z,Z[1:])):
        X=[x0]+[x0+(x1-x0)*f for f in cols(k)]+[x1]
        for i,(p,n) in enumerate(zip(X,X[1:])):
            z0=a+(g/2 if k else 0);z1=e-(g/2 if k<len(Z)-2 else 0);u0=p+(g/2 if i else 0);u1=n-(g/2 if i<len(X)-2 else 0);sk=('b' if k==0 and not bot else '')+skip
            if LV==2:MO.bx(b,u0,u1,y0,y1,z0,z1,m,.007,sk)
            else:b.box(u0,u1,y0,y1,z0,z1,m,sk)
two=lambda k:(.5,) if k%2 else (.30,.70)
three=lambda k:(.29,.77)
one=lambda k:()
def rail(b,L_,h=1.0,m=WH,step=.17,post=3.):
    """hooped road rail along +x"""
    n=max(1,round(L_/post));g=L_/n
    for i in range(n+1):
        x=g*i;b.box(x-.035,x+.035,-.035,.035,.07 if LV>=1 else 0,h+.08,m,'b')
        if LV>=1:b.prism([(x-.12,-.22),(x+.12,-.22),(x+.12,.22),(x-.12,.22)],0,.07,'m_blackbase')
    for z in(.18,h-.16) if LV>=1 else(h-.16,):b.box(0,L_,-.018,.018,z-.018,z+.018,m,'')
    if LV>=1:
        k=round(L_/q(step,step*2,1))
        for i in range(k):x=L_*(i+.5)/k;b.box(x-.010,x+.010,-.010,.010,.18,h-.02,m,'b')
        if LV==2:
            for i in range(0,k-1,2):
                x0,x1=L_*(i+.5)/k,L_*(i+1.5)/k;MO.pipe(b,[(x0,0,h-.02),(x0+(x1-x0)*.2,0,h+.05),((x0+x1)/2,0,h+.08),(x1-(x1-x0)*.2,0,h+.05),(x1,0,h-.02)],.010,m,5)
def pfence(b,L_,h=1.25):
    """flat-topped white tubular fence of the west gate along +x: double top rail, pickets with a violet sleeve in the middle (2019 to 2024)"""
    m=WH;n=max(1,round(L_/3.));g=L_/n
    for i in range(n+1):x=g*i;b.box(x-.03,x+.03,-.03,.03,0,h+.04,m,'b')
    for z in(.10,h-.16,h-.02) if LV>=1 else(h-.02,):b.box(0,L_,-.02,.02,z-.02,z+.02,m,'')
    if LV>=1:
        k=round(L_/q(.145,.29))
        for i in range(k):
            x=L_*(i+.5)/k;b.box(x-.014,x+.014,-.014,.014,.12,h-.18,m,'bt');b.box(x-.017,x+.017,-.017,.017,.52,.82,'gt_violet','')
            if i%6==3:b.box(x-.014,x+.014,-.014,.014,h-.14,h-.04,m,'bt')
    elif LV==0:b.box(0,L_,-.012,.012,.50,.80,'gt_violet','')
def leaf(b,L_=2.05,z0=.10,z1=2.30):
    """blue-grey steel leaf of the south gate along +x: tube frame with round corners, a row of rings above and below, close bars, a double diamond in the middle, a wheel at the free end"""
    m='gt_teal';r=.028;c=.13
    b.box(-.09,-.01,-.05,.05,0,z1+.06,m,'b')                                           # hinge post on the pier
    if LV<1:
        b.box(0,L_,-.02,.02,z0,z1,'gt_teald','');return
    arc=lambda x,z,a:[(x+c*math.cos(rad(a+30*i)),0,z+c*math.sin(rad(a+30*i))) for i in range(q(4,2))] if LV==2 else [(x+c*.7*math.cos(rad(a+45)),0,z+c*.7*math.sin(rad(a+45)))]
    P=arc(L_-c,z0+c,270)+arc(L_-c,z1-c,0)+arc(c,z1-c,90)+arc(c,z0+c,180);MO.pipe(b,P+[P[0]],r,m,q(8,5))
    k=.17;b.box(r,L_-r,-.018,.018,z0+k,z0+k+.035,m,'ew');b.box(r,L_-r,-.018,.018,z1-k-.035,z1-k,m,'ew')
    n=round((L_-.06)/(k-.02))
    if LV==2:
        for i in range(n):
            x=.03+(L_-.06)*(i+.5)/n
            for z in(z0+k/2+.008,z1-k/2-.008):MO.ring(b,(x,0,z),.058,.011,(0,1,0),m,18,5)
    nb=q(19,10);w=q(.030,.045)
    for i in range(1,nb):x=L_*i/nb;b.box(x-w/2,x+w/2,-.012,.012,z0+k+.035,z1-k-.035,m,'bt')
    x,z=L_/2,(z0+z1)/2
    for e in(.30,.16) if LV==2 else(.30,):
        Q=[(x+e*.72,0,z),(x,0,z+e),(x-e*.72,0,z),(x,0,z-e)]
        for a_,e_ in zip(Q,Q[1:]+Q[:1]):
            A,E=V(a_),V(e_);d=(E-A)/2;MO.obox(b,(A+E)/2,d,(0,.020,0),V((-d.z,0,d.x)).normalized()*.017,m)
    b.cyl(.05,.0,.10,'m_blackbase',L_-.10,0,q(12,6))
def brass_rail(b,L_,h=1.12):
    """golden road railing of the city along +x: square posts with a cap, two rails, flat bars"""
    m='gt_brass';n=max(1,round(L_/3.));g=L_/n
    for i in range(n+1):
        x=g*i;b.box(x-.06,x+.06,-.06,.06,0,h,m,'b')
        if LV>=0:b.box(x-.08,x+.08,-.08,.08,h,h+.05,m,'');b.box(x-.14,x+.14,-.14,.14,0,.09,m,'b')
        if LV>=1 and i<n:
            for z in(.18,.92):b.box(x+.06,x+g-.06,-.025,.025,z,z+.05,m,'ew')
            k=round(g/q(.15,.30,1))
            for a in range(1,k):b.box(x+g*a/k-.014,x+g*a/k+.014,-.010,.010,.23,.92,m,'bt')
    if LV<1:b.box(0,L_,-.02,.02,.9,.98,m,'')
def flag(b,x,y,z,w=1.95,h=1.3,a=.28,stars=True):
    """national flag flying along +x from a pole at (x,y), top edge at z, half blown"""
    n=q(14,7,2)
    f=lambda t,v:(x+.03+w*(t-.10*t*t)*.88,y+a*math.sin(t*6.5+.6*v)*t**.8,z-v*h-.62*t**1.35-.05*math.sin(t*5)*t)
    vs=(0,.33,.67,1) if LV>=1 else (0,1)
    for k in range(n):
        for v0,v1 in zip(vs,vs[1:]):
            F=[f(k/n,v1),f((k+1)/n,v1),f((k+1)/n,v0),f(k/n,v0)]
            for s in(-1,1):P=[(X,Y+s*.002,Z_) for X,Y,Z_ in F];b.face(P if s<0 else P[::-1],'gt_flag',None,True)
    if stars and LV>=1:
        for t,v,r in((.16,.25,.15),(.33,.10,.05),(.40,.20,.05),(.40,.35,.05),(.33,.45,.05)):
            t2=[(t+r*(1 if i%2==0 else .4)*math.sin(math.pi*i/5)*h/w,v-r*(1 if i%2==0 else .4)*math.cos(math.pi*i/5)) for i in range(10)]
            for s in(-1,1):P=[(X,Y+s*.012,Z_) for X,Y,Z_ in(f(*p) for p in t2)][::-1];b.fill(P if s>0 else P[::-1],'gt_star')
def two_(b,c,u,v,m):
    n=u.cross(v).normalized()*.002;F=[c-u,c-v,c+u,c+v];b.face([p+n for p in F],m);b.face([p-n for p in F[::-1]],m)
def urn(b,x,y,h=1.02,fl='gt_purp'):
    """white garden urn: wide shallow bowl with a rolled lip and ribs, short fluted stem with four volutes, stepped octagonal foot; a dome of flowers"""
    if LV<0:b.lathe([(.30,0),(.25,.5),(.68,.8)],WH,6,x,y);b.lathe([(.68,.8),(0,1.08)],fl,6,x,y);return
    rg=random.Random(int(x*31+y*17)+5);b.push(Matrix.Translation((x,y,0))@Matrix.Scale(h/1.02,4));n=q(40,16,7)
    if LV>=1:
        with b.at(0,0,0,22.5):b.lathe([(.40,0),(.40,.09),(.345,.09),(.345,.13)],WH,8,smooth=False)
        b.face([(.345*math.cos(rad(45*i+22.5)),.345*math.sin(rad(45*i+22.5)),.13) for i in range(8)],WH)
        b.lathe([(.32,.13),(.33,.155),(.30,.18),(.255,.25),(.215,.36),(.205,.43)],WH,q(48,16),flute=(16,.10) if LV==2 else None)
        b.lathe([(.205,.43),(.235,.445),(.235,.47),(.20,.485),(.21,.52),(.30,.56)],WH,n)
        for i in range(4):                                                                 # volutes under the bowl
            with b.at(0,0,0,45+90*i):
                if LV==2:
                    MO.ring(b,(.30,0,.505),.045,.022,(0,1,0),WH,18,6);b.ball(.024,.30,0,.505,WH,8)
                else:b.box(.25,.34,-.03,.03,.46,.55,WH,'')
        if LV==2:b.lathe([(.28,.555),(.42,.585),(.55,.65),(.625,.74)],WH,96,flute=(32,.045))
        else:b.lathe([(.28,.555),(.42,.585),(.55,.65),(.625,.74)],WH,n)
        b.lathe([(.625,.74),(.655,.765),(.655,.785),(.665,.80),(.70,.825),(.705,.85),(.69,.87),(.64,.87),(.62,.82),(0,.82)],WH,n)
        if LV==2:
            for i in range(28):                                                            # wreath of leaves in low relief below the lip
                a=2*math.pi*i/28;b.push(Matrix.Rotation(a,4,'Z')@Matrix.Translation((.628,0,.745))@Matrix.Rotation(rad(14),4,'Y')@Matrix.Rotation(rad(35 if i%2 else -35),4,'X'));b.push(Matrix.Diagonal((.35,.62,1.1,1)));b.ball(.045,0,0,0,WH,6);b.pop();b.pop()
    else:b.lathe([(.38,0),(.30,.13),(.21,.42),(.30,.56),(.62,.74),(.70,.86),(0,.86)],WH,n)
    b.lathe([(.64,.83),(.655,.91),(.52,1.02),(.28,1.10),(0,1.12)],'gt_leafd' if LV>=1 else fl,q(24,12,6))
    if LV>=1:
        for i in range(q(150,46)):                                                         # heads: rosettes of crinkled petals
            a=2.39996*i;u=math.sqrt((i+.5)/q(150,46));rr=.68*u;z=1.13-.20*u**2.2+rg.uniform(-.02,.03);c=V((rr*math.cos(a),rr*math.sin(a),z));N=V((math.cos(a)*u*.8,math.sin(a)*u*.8,1)).normalized();U=N.cross(V((0,0,1))+V((.01,.3,0))).normalized();W=N.cross(U);s=rg.uniform(.050,.070)*(1 if LV==2 else 1.7);m=fl if rg.random()<.80 else 'gt_leaf'
            for j in range(q(5,2)):
                a2=6.283*j/q(5,2)+a;d=U*math.cos(a2)+W*math.sin(a2);two_(b,c+d*s*.55+N*.012*(j%2),(d+N*.45).normalized()*s*.62,N.cross(d)*s*.62,m)
    b.pop()
def lion(b,x,y,side=1):
    """seated stone lion with a heavy curled mane on a carved plinth, looking along -y; 2.85 m in all"""
    P0='gt_lion'
    if LV>=1:
        bx(b,x-.66,x+.66,y-.90,y+.90,0,.16,P0);bx(b,x-.60,x+.60,y-.84,y+.84,.16,.30,P0,skip='b');bx(b,x-.52,x+.52,y-.76,y+.76,.30,.86,P0,skip='bt');bx(b,x-.60,x+.60,y-.84,y+.84,.86,1.0,P0,skip='');bx(b,x-.56,x+.56,y-.80,y+.80,1.0,1.12,P0,skip='b')
        for s,w in((0,.40),(90,.64),(180,.40),(270,.64)):
            with b.at(x,y,0,s):
                d=.76 if s%180==0 else .52;bx(b,-w,w,-d-.025,-d+.01,.38,.78,P0,skip='n',c=.012);bx(b,-w+.07,w-.07,-d-.045,-d-.02,.45,.71,P0,skip='n',c=.012)
    else:b.box(x-.6,x+.6,y-.84,y+.84,0,1.12,P0,'b')
    if LV<0:b.box(x-.42,x+.42,y-.55,y+.55,1.12,2.75,P0,'b');return
    un,ell,limb,smin,smax=MO.un,MO.ell,MO.limb,MO.smin,MO.smax;N=MO.Noise(3,.05,10)
    # curls of the mane: rows of snail buttons over the back of the head and the neck
    rg=np.random.default_rng(11);cc=np.array((0.,-.04,1.05));cr=np.array((.47,.42,.53));K=[]
    for k in range(175):
        ph=math.acos(1-1.70*(k+.5)/175);th=2.39996*k;d=np.array((math.sin(ph)*math.cos(th),math.sin(ph)*math.sin(th),math.cos(ph)));p=cc+cr*d
        if d[1]<-.50 and abs(d[0])<.66 and d[2]<.50:continue                                 # the face stays free
        K.append((*p,.076+.016*rg.random()))
    for s in(-1,1):                                                                          # two rows frame the face and end under the jaw
        for k in range(6):a=-1.15+.36*k;K.append((s*(.40*math.cos(a*.8)),-.43+.22*max(0,math.sin(a)),1.10+.36*math.sin(a),.078))
        for k in range(2):K.append((s*(.075+.15*k),-.515+.05*k,1.40-.03*k,.078))
    K=np.array(K,np.float32)
    def curls(P):
        o=np.full(len(P),9.,np.float32)
        for x_,y_,z_,r_ in K:
            e=P-np.array((x_,y_,z_),np.float32);r2=np.einsum('ij,ij->i',e,e);n=r2<.05
            if n.any():v=np.sqrt(r2[n]);o[n]=np.minimum(o[n],v-r_+.010*np.cos(v*95.)*(v<r_*1.1))
        return o
    def f(P):
        body=un([limb(P,(0,.50,.30),(0,-.02,.72),(0,.5,1),(.36,.34,.33)),ell(P,(0,-.20,.70),(.37,.27,.30)),ell(P,(.27,.36,.24),(.19,.36,.25)),ell(P,(-.27,.36,.24),(.19,.36,.25)),ell(P,(.31,.02,.07),(.11,.22,.08)),ell(P,(-.31,.02,.07),(.11,.22,.08))],.08)
        for s in(-1,1):                                                                      # forelegs apart, broad paws with toes
            top=.24 if s==side else 0.;body=smin(body,limb(P,(s*.25,-.24,.74),(s*.27,-.50,.12+top),(0,.45,1),(.165,.125,.105)),.06)
            body=smin(body,ell(P,(s*.27,-.60,.09+top),(.155,.17,.10)),.04)
            for j in(-1.5,-.5,.5,1.5):body=smin(body,ell(P,(s*.27+.066*j,-.725+.02*abs(j),.075+top),(.042,.07,.065)),.012)
        d=body
        head=un([ell(P,(0,-.27,1.13),(.36,.30,.36)),ell(P,(0,-.53,1.015),(.27,.20,.120)),ell(P,(.16,-.55,1.045),(.125,.16,.085)),ell(P,(-.16,-.55,1.045),(.125,.16,.085)),ell(P,(0,-.47,.845),(.225,.19,.085)),limb(P,(0,-.50,1.24),(0,-.66,1.13),(0,1),(.085,.075))],.045)
        head=smin(head,ell(P,(0,-.700,1.105),(.125,.060,.052)),.02)                          # broad flat nose
        for s in(-1,1):
            head=smin(head,ell(P,(s*.085,-.700,1.092),(.052,.050,.040)),.012);head=smax(head,-ell(P,(s*.165,-.60,1.180),(.095,.075,.055)),.02);head=smin(head,ell(P,(s*.155,-.575,1.185),(.072,.070,.058)),.004)
            head=smin(head,limb(P,(s*.075,-.625,1.265),(s*.30,-.50,1.255),(0,.5,1),(.045,.058,.045)),.02);head=smin(head,ell(P,(s*.315,-.555,1.285),(.05,.05,.05)),.01);head=smin(head,ell(P,(s*.28,-.40,.96),(.11,.14,.13)),.03)
        slit=np.maximum(np.abs(P[:,2]-(.925+.55*P[:,0]**2))-.036,np.maximum(np.abs(P[:,0])-.250,P[:,1]+.38));head=smax(head,-slit,.018)      # grin from ear to ear
        for k_ in range(-4,5):head=np.minimum(head,ell(P,(k_*.052,-.655+1.1*(k_*.052)**2,.955+.55*(k_*.052)**2),(.022,.030,.024)))
        head=smin(head,ell(P,(0,-.60,.79),(.12,.07,.06)),.02)
        d=smin(d,head,.03);d=smin(d,ell(P,(0,-.02,1.04),(.43,.38,.49)),.03);d=np.minimum(d,curls(P))
        # collar with a tassel and a bell on the chest
        a=P-np.array((0,-.12,.74),np.float32);rr=np.sqrt((a[:,0]/1.)**2+(a[:,1]/.88)**2);cl=np.maximum(np.abs(rr-.425)-.034,np.abs(a[:,2]+.55*(a[:,1]+.02))-.045);d=smin(d,cl*.8,.012)
        d=smin(d,ell(P,(0,-.505,.80),(.075,.045,.10)),.01);d=smin(d,ell(P,(0,-.525,.63),(.095,.085,.115)),.008)
        # ball under the raised paw (one side), curled tail on the back
        d=smin(d,ell(P,(side*.27,-.60,.145),(.17,.17,.165)),.008);d=smin(d,limb(P,(0,.80,.18),(0,.70,.70),(0,.5,1),(.09,.12,.075)),.03);d=np.minimum(d,ell(P,(0,.76,.66),(.13,.10,.17))+.012*np.sin(P[:,2]*60+P[:,0]*25))
        return d+.003*N(P)
    b.push(Matrix.Translation((x,y,1.12))@Matrix.Scale(1.04,4));MO.solid(b,f,(-.62,-.86,0),(.62,.98,1.66),P0,(260,3000,34000),.013,floor=0.);b.pop()
# ================================================================= 西门 1933
WEST=(-767.2,-423.4)                                        # middle of the opening, half depth; the outer face looks west
WZ=[1.68,2.47,3.14,3.94,4.77];WU=[4.77,5.43,6.15,6.86]
def west(b):
    """stepped ashlar portal, 14.9 m long and 9.0 m high, opening 4.3 x 5.9 m with corbelled corners, a foot passage and a pylon on either side"""
    with b.at(*WEST,0,-90):
        D0,D1,D2=.85,1.10,1.30
        if LV<0:
            b.xz([(4.25,0),(4.25,4.8),(4.05,4.8),(4.05,7.0),(3.75,7.0),(3.75,8.1),(2.95,8.1),(2.95,9.03),(-2.95,9.03),(-2.95,8.1),(-3.75,8.1),(-3.75,7.0),(-4.05,7.0),(-4.05,4.8),(-4.25,4.8),(-4.25,0),(-2.16,0),(-2.16,4.6),(-1.8,5.88),(1.8,5.88),(2.16,4.6),(2.16,0)],-D1,D1,S)
        else:
            # centre block: jambs, three corbel steps, lintel and the name panel
            for s in(-1,1):
                a=lambda x:(min(s*x,s*3.0),max(s*x,s*3.0));b.box(*a(2.16),-D0,D0,0,4.60,S,'b')
                for x,z0,z1 in((2.02,4.60,5.24),(1.90,5.24,5.59),(1.79,5.59,5.88)):b.box(*a(x),-D0,D0,z0,z1,S,'')
            col=lambda k:[(x+2.98)/5.96 for x in(-2.35,-1.68,-1.01,-.335,.335,1.01,1.68,2.35)]
            stones(b,-2.98,2.98,-D0,D0,[5.88,6.59],col,bot=True)
            stones(b,-2.98,2.98,-D0-.05,D0+.05,[6.59,7.33,8.00,8.71],col,bot=True);stones(b,-2.86,2.86,-D0+.02,D0-.02,[8.71,9.03],lambda k:(.12,.31,.5,.69,.88),'gt_westd')
            for s in(-1,1):
                with (b.at(0,0) if s>0 else mirror(b)):
                    stones(b,2.33,3.81,-D1,D1,[0,1.68,2.47,3.14,3.94,4.77,5.43,6.15,6.61],one);stones(b,2.46,3.81,-D1,D1,[6.61,7.09,7.87],lambda k:(.36,));stones(b,2.50,3.73,-D1+.03,D1-.03,[7.87,8.10],lambda k:(.55,),'gt_westd')
                    stones(b,2.65,4.25,-D2-.03,D2+.03,WZ,two);stones(b,2.755,4.12,-D2,D2,WU,three);stones(b,2.80,4.03,-D2+.04,D2-.04,[6.86,7.09],lambda k:(.62,),'gt_westd')
                    for p,z in((.12,1.50),(.06,1.68)):b.box(2.25 if p>.1 else 2.29,4.25+p,-D2-.03-p,D2+.03+p,0 if p>.1 else 1.50,z,S,'b')
                    # wing over the foot passage
                    W=.55
                    for x0,x1,x2,x3,z0,z1 in((4.25,4.41,5.85,5.87,0,2.25),(4.25,4.54,5.72,5.87,2.25,2.66),(4.25,4.665,5.595,5.87,2.66,3.0)):
                        for u,v in((x0,x1),(x2,x3)):b.box(u,v,-W,W,z0,z1,S,'b' if z0==0 else '')
                    stones(b,4.25,5.87,-W,W,[3.0,3.82,4.58],one,bot=True);stones(b,4.25,5.87,-W-.05,W+.05,[4.58,5.40,5.90],one,bot=True);stones(b,4.25,5.87,-W-.02,W+.02,[5.90,6.20],lambda k:(.5,),'gt_westd')
                    # pylon
                    stones(b,5.87,7.41,-D2-.03,D2+.03,WZ,two);stones(b,5.99,7.28,-D2+.08,D2-.08,WU,three);stones(b,6.03,7.22,-D2+.12,D2-.12,[6.86,7.09],lambda k:(.5,),'gt_westd')
                    for p,z in((.08,1.50),(.04,1.68)):b.box(5.87-p,7.41+p,-D2-.03-p,D2+.03+p,0 if p>.05 else 1.50,z,S,'b')
        # flank walls: coursed ashlar with a coping
        for s in(-1,1):
            x0,x1=7.41,16.6
            with (b.at(0,0) if s>0 else mirror(b)):
                stones(b,x0,x1,-.30,.30,[0,.75,1.5,2.25,3.0,3.55],lambda k:[(i+(.5 if k%2 else 0))/8 for i in range(1 if k%2==0 else 0,8)]);bx(b,x0,x1+.05,-.40,.40,3.55,3.75,'gt_westd',skip='')
        # letters: 1.25 m high, slanted, linked, raised on the panel
        y=-D0-.05
        for c in NM.WEST:
            G=place(c,0,7.33,1)
            if LV>=1:raised(b,G,y-.055,y-.008,'gt_gold');lie(b,place(c,.03,7.30,1),y-.003,'gt_joint')
            else:lie(b,G,y-.02,'gt_gold')
        # brass plaque on the left-hand (north) block
        bx(b,-3.98,-3.28,-D2-.075,-D2-.028,2.08,2.62,'gt_plaque',skip='n',c=.008)
        if LV>=1:
            for t,x,z,h in(('清',-3.86,2.50,.10),('华',-3.63,2.50,.10),('园',-3.40,2.50,.10),('QINGHUAYUAN',-3.63,2.395,.05),('西',-3.70,2.29,.10),('门',-3.56,2.29,.10),('北京市公安局监制',-3.47,2.145,.04)):MO.say(b,t,x,z,h,'gt_ink','hei',-D2-.077)
        # flag pole
        px=-.02;b.cyl(.052,9.03,12.65,WH,px,.0,q(14,8,4),False);b.ball(.095,px,0,12.76,'gt_bronze',q(16,8,4));b.cyl(.07,12.62,12.68,'gt_bronze',px,0,q(14,8,4))
        if LV>=0:flag(b,px+.05,0,12.35)
        # leaves of the steel gate, open against the inside of the jambs
        if LV>=0:
            for s in(-1,1):
                with b.at(s*2.06,.95,0,90 if s>0 else 90):
                    b.box(0,.05,-.025,.025,.08,3.0,'gt_green','');b.box(2.0,2.05,-.025,.025,.08,3.0,'gt_green','')
                    for z in(.10,1.25,2.75):b.box(.05,2.0,-.02,.02,z,z+.05,'gt_green','ew')
                    n=q(15,8,3)
                    for i in range(1,n):
                        x=.05+1.95*i/n;b.box(x-.011,x+.011,-.011,.011,.15,3.05,'gt_green','b')
                        if LV==2:
                            for u,v in(((-.028,0),(0,-.012)),((0,-.012),(.028,0)),((.028,0),(0,.012)),((0,.012),(-.028,0))):b.face([(x+u[0],u[1],3.05),(x+v[0],v[1],3.05),(x,0,3.20)],'gt_green')
        for k in range(5):urn(b,-3.4+1.47*k,-4.7)                      # one row across the opening (2017 to 2020)
        # purple steel frame with a black screen, a white notice hung below it; behind the south lion (2019 to 2024)
        with b.at(11.6,-3.9,0,14):
            for x in(-1.28,1.28):b.box(x-.10,x+.10,-.07,.07,0,4.35,'gt_frame','b')
            for z in(2.12,4.20):b.box(-1.18,1.18,-.07,.07,z,z+.15,'gt_frame','ew')
            b.box(-1.18,1.18,-.045,.045,2.27,4.20,'gt_screen','tbew')
            if LV>=0:b.box(-.62,.62,-.03,.03,.72,1.85,'gt_led','');b.box(-.62,.62,-.034,.034,.72,.86,'gt_blue','tb')
            for x in(-.55,.55):b.box(x-.02,x+.02,-.02,.02,1.85,2.12,'gt_metal','tb')
        if LV>=1:
            # black cable hanging down the steps of the south half, ivy on the wing beyond it
            P=[(2.55,-.35,9.05),(2.98,-.38,9.0),(3.02,-.42,8.15),(3.78,-.50,8.08),(3.86,-.55,7.15),(4.08,-.70,7.06),(4.16,-.75,6.4),(4.30,-.62,6.18),(4.45,-.60,4.9),(4.38,-.60,3.4)]
            MO.pipe(b,P,.028,'gt_dark',q(7,4))
            for a_ in(.05,.10):MO.pipe(b,[(x+a_+.03*math.sin(i*2.1),y,z-.02) for i,(x,y,z) in enumerate(P[:8])],.014,'gt_dark',4)
            bx(b,6.45,6.85,-.55,-.20,7.09,7.40,'gt_led',skip='b',c=.01)                                    # small white cabinet on the south pylon
            rg=random.Random(5)
            for u0,z0,u1,z1,n in((5.6,6.2,4.5,5.1,34),(5.9,6.25,5.2,4.4,44),(7.6,3.8,6.5,5.6,50),(7.9,3.8,9.4,2.7,60),(9.6,3.8,10.6,2.4,46)):
                y=-.625 if u1<5.8 else -1.27 if u1<7.3 else -.335
                for i in range(n if LV==2 else n//2):
                    f=rg.random()**.8;x=u0+(u1-u0)*f+rg.gauss(0,.16);z=z0+(z1-z0)*f+rg.gauss(0,.14);s=rg.uniform(.05,.10)*(1 if LV==2 else 1.5);a=rg.uniform(0,6.28)
                    if 5.87<x<7.28 and y>-1:continue
                    two_(b,V((x,y-rg.uniform(0,.05),z)),V((math.cos(a)*s,rg.uniform(-.4,.1)*s,math.sin(a)*s)),V((-math.sin(a)*s*.8,rg.uniform(-.4,.1)*s,math.cos(a)*s*.8)),'gt_leaf' if rg.random()<.6 else 'gt_leafd')
        # low guard rooms with grey tiled roofs behind the flank walls (north: photo 2017; south: satellite)
        if 1:
            for x0,x1,y0,y1,r in((-16.2,-8.6,.9,4.9,'x'),(8.0,14.0,1.2,4.2,'x')):
                b.box(x0,x1,y0,y1,0,3.1,'gt_wallb','bt');hip(b,x0,x1,y0,y1,3.15,1.25,'gt_tile',.35,'gg',.10,'gt_tile',.08)
                ym=(y0+y1)/2
                for x,s in((x0,-1),(x1,1)):P=[(x,y0,3.1),(x,y1,3.1),(x,ym,4.3)];b.face(P if s>0 else P[::-1],'gt_wallb')
                if LV>=0:
                    for i in range(3):x=x0+(x1-x0)*(i+.5)/3;b.box(x-.55,x+.55,y1,y1+.03,.95,2.45,'frame_green','s');b.box(x-.48,x+.48,y1+.03,y1+.035,1.02,2.38,'glass','s')
                    if LV>=1:
                        n=round((x1-x0)/.25)
                        for i in range(n):
                            x=x0+(x1-x0)*(i+.5)/n;k=1.25/((y1-y0)/2+.35)
                            for e,s in((y0-.33,1),(y1+.33,-1)):MO.pipe(b,[(x,e,3.15+.03),(x,ym,3.15+.03+1.25)],.045,'gt_tile',4,cap=False)
    # road front: golden railing at the kerb between the two crossings, white hoop rails before the flower urns
    with b.at(-780.4,-411.8,0,-90):brass_rail(b,19.)
    for x,y,a,L_ in((-774.6,-408.6,-90,10.2),(-774.6,-418.8,0,3.4),(-774.6,-428.6,-90,10.6),(-771.2,-428.6,180,3.4)):         # flat-topped fence round either lion
        with b.at(x,y,0,a):pfence(b,L_)
    # signal poles at the two crossings: three heads one above the other, turned to the road
    for y in(-406.2,-433.0):
        with b.at(-780.0,y,0,-90):
            b.cyl(.055,0,4.1,'gt_metal',0,0,q(12,6,4))
            for z in(2.2,2.95,3.6):bx(b,-.17,.17,-.24,-.06,z,z+.56,'gt_dark',skip='',c=.02)
# ================================================================= 主校门: piers and wings
AX=(710.73,-799.8)                                          # middle between the piers
def pier(b,cy):
    """one gate pier in the axis frame (road side = -x), about 3.55 x 7.1 m and 7.8 m high"""
    G='gt_pier';u0,u1=6.40,9.95;c=8.175;yh=3.55
    if LV<0:
        b.box(u0+.3,u1-.3,cy-3.1,cy+3.1,0,6.45,G,'b');b.box(u0,u1,cy-yh,cy+yh,6.45,7.3,G,'');b.box(u0+.42,u1-.42,cy-yh+.42,cy+yh-.42,7.3,7.8,G,'b');return
    with b.at(0,cy):
        # plinth, cut open by the sentry slot
        P='gt_plinth';x0,x1=6.42,9.93;ys=.97
        for a,e in((-3.5,-ys),(ys,3.5)):bx(b,x0,x1,a,e,0,.72,P)
        b.box(8.35,x1,-ys,ys,0,.72,P,'b')
        # body: courses .52 m high between deep grooves
        Z=[.72+.521*k for k in range(12)];g=.045;B0,B1=6.72,9.63;Y=2.38;yc=1.36
        b.box(B0+.05,B1-.05,-Y+.05,-yc,.72,6.45,J,'bt');b.box(B0+.05,B1-.05,yc,Y-.05,.72,6.45,J,'bt');b.box(8.35,B1-.05,-yc,yc,.72,6.45,J,'bt')
        for k in range(11):
            z0,z1=Z[k]+(g/2 if k else 0),Z[k+1]-(g/2 if k<10 else 0)
            for a,e in((-Y,-yc),(yc,Y)):bx(b,B0,B1,a,e,z0,z1,G,c=.010,skip='bt' if LV<1 else '')
            b.box(8.4,B1,-yc,yc,z0,z1,G,'nsw')
        # smooth road face: three square holes, arched niche, slot with the sentry step
        with b.at(B0+.045,0,0,-90):
            O=[[(-.96,4.12)]+arch(-.96,.96,4.12,4.42,q(24,12,8))[1:]]+[rect(x-.18,x+.18,5.80,6.36) for x in(-.70,0,.70)]
            pl=[(-yc,.72),(-.95,.72),(-.95,2.86),(.95,2.86),(.95,.72),(yc,.72),(yc,6.45),(-yc,6.45)]
            wall(b,0,0,0,0,G,O,0,.55,poly=pl);b.fill([(-.99,.55,4.0),(.99,.55,4.0),(.99,.55,6.4),(-.99,.55,6.4)],G)
            b.box(-.95,.95,1.55,1.60,0,2.86,G,'nbt')
            for s in(-1,1):b.face([(s*.95,0,.0),(s*.95,1.56,.0),(s*.95,1.56,2.86),(s*.95,0,2.86)][::1 if s<0 else -1],G)
            b.face([(-.95,1.56,2.86),(.95,1.56,2.86),(.95,0,2.86),(-.95,0,2.86)],G)
            # lamp: bar on two brackets with three globes
            for x in(-.45,.45):MO.obox(b,(x,-.16,3.62),(.02,0,0),(0,.17,0),(0,0,.025),'iron')
            MO.obox(b,(0,-.32,3.62),(.72,0,0),(0,.025,0),(0,0,.03),'iron')
            for x in(-.50,0,.50):
                b.lathe([(0,3.38),(.035,3.42),(.03,3.90),(.06,3.94),(.06,3.97)],'iron',q(12,6,4),x,-.36);b.ball(.165,x,-.36,4.12,'gt_globe',q(18,10,6))
        # paired columns north and south
        for s in(-1,1):
            y=s*2.70;b.box(7.02,9.33,min(s*2.36,s*3.28),max(s*2.36,s*3.28),.72,.88,G,'b')
            for x in(c-.565,c+.565):
                b.lathe([(.40,.88),(.40,2.4),(.365,5.86),(.40,5.87),(.40,5.95),(.37,5.96),(.37,6.16),(.43,6.19),(.45,6.26)],G,q(40,18,8),x,y);bx(b,x-.485,x+.485,y-.485,y+.485,6.26,6.45,G,skip='',c=.006)
        # stepped cornice
        bx(b,u0,u1,-yh,yh,6.45,6.96,G,skip='',c=.015);b.box(u0+.05,u1-.05,-yh+.05,yh-.05,6.96,6.99,J,'bt');bx(b,u0+.015,u1-.015,-yh+.015,yh-.015,6.99,7.31,G,skip='',c=.015);bx(b,u0+.42,u1-.42,-yh+.42,yh-.42,7.31,7.80,G,skip='b',c=.015)
        if LV>=1:
            for y in(-1.2,0,1.2):
                for x,s in((u0-.002,-1),(u1+.002,1)):b.face([(x,y-.006,6.46),(x,y+.006,6.46),(x,y+.006,6.95),(x,y-.006,6.95)][::s],'gt_joint2')
def wing(b,cy,F,bend,E,N,s):
    """low wing on one side: F = bends of the front fascia (x, y), E = corner block, N = room to the north; heights from the photographs of 2013 to 2025"""
    M='gt_beam';zb,zt=2.65,4.05
    with b.at(0,cy):
        back=2.6;T=[(9.63,F[0][1])]+F[1:]
        out=T+[(T[-1][0],back),(9.63,back)]
        if LV<0:b.prism(out,2.65,4.05,M,True,True);b.prism(E,0,4.05,M);b.box(N[0],N[1],back,N[2],0,3.7,M,'b');b.box(12.8,T[-1][0],-.2,back,0,2.65,'gt_shade','bt');return
        # parapet beam: outer face, inner face, soffit, roof
        n=len(T)
        for (xa,ya),(xb,yb) in zip(T,T[1:]):
            l=math.dist((xa,ya),(xb,yb));a=math.degrees(math.atan2(yb-ya,xb-xa))
            with b.at(xa,ya,0,a):
                b.face([(0,0,zb),(l,0,zb),(l,0,zt),(0,0,zt)],M)
                if LV>=1:
                    k=max(1,round(l/1.45));b.face([(0,-.004,3.30),(l,-.004,3.30),(l,-.004,3.315),(0,-.004,3.315)],'gt_joint2')
                    for i in range(1,k):x=l*i/k;b.face([(x-.006,-.004,zb),(x+.006,-.004,zb),(x+.006,-.004,zt),(x-.006,-.004,zt)],'gt_joint2')
        inn=[(x,y+.40) for x,y in T];b.fill([(*p,zt) for p in T+inn[::-1]],M)
        for p,r in zip(inn[::-1],inn[::-1][1:]):b.face([(*p,3.62),(*r,3.62),(*r,zt),(*p,zt)],M)
        roof_=inn+[(T[-1][0],back-.4),(9.63,back-.4)];b.fill([(*p,3.62) for p in roof_],'gt_slab');b.fill([(*p,zb) for p in out][::-1],M)
        x1=T[-1][0]
        b.face([(x1,back,zb),(9.63,back,zb),(9.63,back,zt),(x1,back,zt)],M);b.face([(9.63,back-.4,3.62),(x1,back-.4,3.62),(x1,back-.4,zt),(9.63,back-.4,zt)],M);b.fill([(9.63,back-.4,zt),(x1,back-.4,zt),(x1,back,zt),(9.63,back,zt)],M)
        # rooms: solid jamb beside the foot passage, a dark glazed door set back, then glass over a low sill that follows the bend of the parapet, a pale round column in the middle
        b.box(12.8,14.55,-.25,back-.02,0,zb,M,'bt')
        g0=15.95;off=.60;f=lambda x:next(ya+(yb-ya)*(x-xa)/(xb-xa) for (xa,ya),(xb,yb) in zip(T,T[1:]) if xa<=x<=xb)+off;xe=x1-.02
        Gp=[(g0,f(g0))]+[(x,y+off) for x,y in T[1:-1] if g0+.4<x<xe-.4]+[(xe,f(xe))]
        yd=max(-.35,Gp[0][1]+.25)
        b.box(14.5,xe,back-.06,back-.02,0,zb,M,'btsew')                                      # stone back wall towards the campus (2013)
        b.prism([(x,y) for x,y in Gp]+[(xe,back-.05),(g0,back-.05)],0,.70,M);b.prism([(x,y+.05) for x,y in Gp]+[(xe,back-.05),(g0,back-.05)],.70,zb,'gt_shade',False)
        b.box(14.55,g0,yd+.04,back-.05,0,zb,'gt_shade','btew');curtain(b,14.55,g0,.02,zb,2,1,yd,'glass','gt_mull',.06,.06)
        with b.at(g0-.012,yd,0,-90):curtain(b,0,yd-Gp[0][1],.74,zb,1,1,0,'glass','gt_mull',.06,.05)                  # the short return of the glass
        if LV>=0:
            for (xa,ya),(xb,yb) in zip(Gp,Gp[1:]):
                l=math.dist((xa,ya),(xb,yb));n=max(1,round(l/1.0))
                with b.at(xa,ya,0,math.degrees(math.atan2(yb-ya,xb-xa))):
                    curtain(b,0,l,.74,zb,n,1,0,'glass','gt_mull',.07,.08);b.box(0,l,-.07,0,2.0,2.07,'gt_mull','nb' if LV<1 else 'n');b.box(-.02,l+.02,-.10,.02,.70,.75,'gt_slab','n')
            x=xe-1.55;b.cyl(.17,.75,zb,'gt_soffit',x,f(x)+.02,q(24,12,6),False)
        if LV>=1:
            for x in(13.2,13.9):b.face([(x-.006,back-.015,0),(x-.006,back-.015,zb),(x+.006,back-.015,zb),(x+.006,back-.015,0)],'gt_joint2')
        # corner block and the room to the north
        b.prism(E,0,zt,M)
        if LV>=1:
            for (xa,ya),(xb,yb) in zip(E,E[1:]+E[:1]):
                l=math.dist((xa,ya),(xb,yb))
                with b.at(xa,ya,0,math.degrees(math.atan2(yb-ya,xb-xa))):
                    for z in(.55,1.30,2.65,3.30):b.face([(.01,-.003,z),(l-.01,-.003,z),(l-.01,-.003,z+.013),(.01,-.003,z+.013)],'gt_joint2')
                    for i in range(1,max(1,round(l/1.45))):x=l*i/round(l/1.45);b.face([(x-.006,-.003,0),(x+.006,-.003,0),(x+.006,-.003,zt),(x-.006,-.003,zt)],'gt_joint2')
        X0,X1,Y1=N;b.box(X0+.55,X1,back-.01,Y1-.55,0,zb,M,'bst');b.box(X0,X1,back-.01,Y1,zb,zt-.02,M,'s')
        for i in range(3):                                          # ribbon window to the inner drive, door
            y=back+.9+(Y1-back-1.4)*i/3
            with b.at(X0+.55,y+1.5,0,-90):
                w=(Y1-back-1.8)/3;z=1.0 if i<2 else .05
                if LV>=0:b.box(.05,w-.05,-.03,.0,z,2.65,'gt_mull','n');b.box(.12,w-.12,-.036,-.03,z+.07,2.58,'glass','n')
        # lamp pole with floodlight and camera behind the parapet
        pm='gt_pole' if s>0 else 'gt_metal';b.cyl(.05,3.62,6.15,pm,13.6,.6,q(10,6,4))
        if LV>=0:b.box(13.0,14.2,.57,.63,5.72,5.78,pm,'');bx(b,13.45,13.85,.35,.62,6.0,6.28,'gt_metal',skip='',c=.01);bx(b,13.0,13.36,.47,.62,5.78,5.95,'gt_metal',skip='',c=.01)
def half(s,side):
    b=s.b;A=rad(s.A);c_,s_=math.cos(A),math.sin(A);M=Matrix(((c_,s_,0,0),(-s_,c_,0,0),(0,0,1,0),(0,0,0,1)))@Matrix.Translation((-s.cx,-s.cy,0));b.push(M)   # world -> frame of the footprint
    with b.at(*AX):
        if side>0:
            pier(b,.40);wing(b,.40,[(9.63,-1.75),(14.5,-1.75),(16.4,-2.75),(18.75,-3.0)],0,[(18.75,-3.75),(22.9,-3.45),(21.2,2.6),(18.75,2.6)],(15.2,19.4,9.2),1)
        else:
            with b.at(0,-.35):                                                                # brass plaque and a grey notice on the outer block (2019)
                bx(b,-22.05,-21.25,-4.80,-4.745,2.10,2.65,'gt_plaque',skip='n',c=.008);bx(b,-22.02,-21.28,-4.785,-4.745,1.42,1.93,'gt_metal',skip='n',c=.006)
                if LV>=1:
                    for t_,x,z,h in(('清',-21.90,2.50,.11),('华',-21.65,2.50,.11),('园',-21.40,2.50,.11),('QINGHUAYUAN',-21.65,2.34,.055)):MO.say(b,t_,x,z,h,'gt_ink','hei',-4.803)
            with mirror(b):pier(b,-.35);wing(b,-.35,[(9.63,-1.95),(15.3,-1.95),(17.0,-2.65),(20.1,-3.65)],0,[(20.1,-4.75),(24.9,-4.75),(24.9,2.6),(20.1,2.6)],(17.4,24.4,8.2),-1)
    b.pop()
def f_gate_w(s):half(s,-1)
def f_gate_e(s):half(s,1)
# ================================================================= the name stone and its round square
ISL=(710.6,-828.7)                                          # centre of the disc
def island(b):
    """since April 2019: one block of granite on two feet, on a disc of artificial grass inside a granite ring, wooden flower boxes round it"""
    with b.at(*ISL):
        G='gt_stone';hw,hd=3.705,.50;z0,z1=.295,1.425;ft=(2.265,3.37)
        fronts=[([(-1.874,.869,.68),(-.613,.887,.66),(.619,.875,.48),(1.839,.893,.725)],NM.NAME),([((c/1700-.5)*7.41,.86,.385) for c in(305,455,605,745,955,1100,1240,1375)],NM.MOTTO)]
        for s in(-1,1):b.box(min(s*ft[0],s*ft[1]),max(s*ft[0],s*ft[1]),-hd+.07,hd-.07,-.02,z0,G,'bt')
        b.box(-hw,hw,-hd,hd,z0,z1,G,'sn')
        for r,(L_,CH) in zip((0,180),fronts):
            b.push(Matrix.Rotation(rad(r),4,'Z'));P=rect(-hw,hw,z0,z1)
            if LV<1:
                b.fill([(x,-hd,z) for x,z in P],G)
                if LV==0:
                    for (x,z,h),c in zip(L_,CH):lie(b,place(c,x,z,h),-hd-.006,'gt_ink')
            else:                                                     # really cut into the stone
                H=[];d=.016
                for (x,z,h),c in zip(L_,CH):
                    for g in place(c,x,z,h):
                        g=[thin_(r_) for r_ in g];H.append(g[0]);b.fill([(x_,-hd+d,z_) for x_,z_ in g[0]],'gt_ink',[[(x_,-hd+d,z_) for x_,z_ in h_] for h_ in g[1:]])
                        for h_ in g[1:]:b.fill([(x_,-hd,z_) for x_,z_ in h_],G)
                        for r_ in g:
                            a=sum(p[0]*n[1]-n[0]*p[1] for p,n in zip(r_,r_[1:]+r_[:1]));r_=r_ if (a>0)==(r_ is not g[0]) else r_[::-1]
                            for p,n in zip(r_,r_[1:]+r_[:1]):b.face([(p[0],-hd+d,p[1]),(n[0],-hd+d,n[1]),(n[0],-hd,n[1]),(p[0],-hd,p[1])],'gt_ink')
                # face with the letters cut out, in strips between the letters so that the triangles stay sane
                xs=[-hw]+[(a[0]+c_[0])/2 for a,c_ in zip(L_,L_[1:])]+[hw]
                for x0,x1 in zip(xs,xs[1:]):b.fill([(x0,-hd,z0),(x1,-hd,z0),(x1,-hd,z1),(x0,-hd,z1)],G,[[(x_,-hd,z_) for x_,z_ in h_] for h_ in H if x0<sum(p[0] for p in h_)/len(h_)<x1])
            b.pop()
        if LV>=0:                                                   # two rows of flush strip lights
            for y in(-hd-.34,hd+.34):
                n=q(6,3,1)
                for i in range(n):x0=-3.70+7.4*i/n;b.box(x0+.03,x0+7.4/n-.03,y-.022,y+.022,.0,.020,'gt_strip','b')
        # flower boxes: an arc round the north and a straight row down either road
        R=9.8;B=[]
        for i in range(12):
            a=rad(-12+204*i/11);B.append((R*math.cos(a),R*math.sin(a),math.degrees(a)+90))
        for s in(-1,1):
            for i in range(6):B.append((s*(9.85+.02*i),-4.9-2.35*i,90))
        rg=random.Random(7)
        for x,y,r in B:
            with b.at(x,y,0,r):
                w,d,h=(.70,.27,.50)
                if LV<0:b.box(-w,w,-d,d,0,h+.2,'gt_box','b');continue
                for k in range(q(4,4,1)):
                    e=h/q(4,4,1);g=.012 if LV>=1 else 0;b.box(-w,w,-d,d,.05+e*k*.9+g,.05+e*(k+1)*.9,'gt_box','' if LV>=1 else 'b')
                if LV>=1:
                    b.box(-w+.02,w-.02,-d+.02,d-.02,.0,.48,'gt_boxd','bt')
                    for sx in(-1,1):
                        for sy in(-1,1):b.box(sx*w-.04,sx*w+.04,sy*d-.04,sy*d+.04,0,.54,'gt_boxd','b')
                b.box(-w+.03,w-.03,-d+.03,d-.03,.46,.50,'gt_wood','b')
                n=q(330,66,0)
                if not n:b.box(-w+.05,w-.05,-d+.05,d-.05,.5,.72,'gt_leaf','b');continue
                b.lathe([(.27,.50),(.30,.62),(.17,.76),(0,.80)],'gt_leafd',q(10,6,4),-.36,0);b.lathe([(.27,.50),(.30,.62),(.17,.76),(0,.80)],'gt_leafd',q(10,6,4),.36,0);b.lathe([(.24,.50),(.27,.62),(.15,.74),(0,.78)],'gt_leafd',q(10,6,4),0,0)
                for _ in range(n):
                    a_=rg.uniform(0,6.28);r_=.33*math.sqrt(rg.random());X=rg.choice((-.36,0,.36))+r_*math.cos(a_);Y_=r_*math.sin(a_);z=.83-2.2*r_*r_+rg.uniform(-.02,.03);s_=rg.uniform(.03,.06)*(1 if LV==2 else 1.6);u=V((rg.gauss(0,1),rg.gauss(0,1),rg.gauss(0,.6))).normalized();v=u.cross(V((rg.gauss(0,.5),rg.gauss(0,.5),1))).normalized();c=V((X,Y_,z));two_(b,c,u*s_,v*s_,('gt_mag' if rg.random()<.45 else 'gt_flag') if rg.random()<.60 else 'gt_leaf')
        # black posts with two red belts along the outer arc (photographs of 2023 to 2025)
        if LV>=0:
            n=13;Q=[(10.25*math.cos(rad(-14+208*i/(n-1))),10.25*math.sin(rad(-14+208*i/(n-1)))) for i in range(n)]
            for x,y in Q:b.cyl(.032,.05,.98,'gt_dark',x,y,q(12,6,4));b.lathe([(.17,0),(.16,.03),(.05,.05)],'gt_dark',q(18,8,5),x,y)
            for (xa,ya),(xb,yb) in zip(Q,Q[1:]):
                with b.at(xa,ya,0,math.degrees(math.atan2(yb-ya,xb-xa))):
                    l=math.dist((xa,ya),(xb,yb))
                    for z in(.90,.48):b.box(.03,l-.03,-.003,.003,z,z+.05,'gt_flag','ew')
def front(b):
    """what stands on the drives before the piers: folding gates half drawn back, hooped rails, flower urns"""
    import z_gates as ZG
    ZG.folding(b,704.5,707.4,-800.4);ZG.folding(b,713.9,716.9,-800.0)
    for P in([(700.6,-805.2),(697.2,-809.6),(694.5,-816.),(693.7,-825.),(693.4,-846.)],[(718.7,-805.),(721.6,-809.6),(723.9,-815.5),(726.4,-826.),(729.2,-838.),(731.,-846.)]):
        for p,n in zip(P,P[1:]):
            with b.at(*p,0,math.degrees(math.atan2(n[1]-p[1],n[0]-p[0]))):rail(b,math.dist(p,n))
    for x,y,a,w,d in((690.35,-828.25,0,3.0,4.8),(687.3,-828.25,0,3.0,4.8),(727.4,-818.9,10.8,6.9,4.8),(734.2,-817.6,10.8,6.9,4.8)):      # white tents of the visitors' check (satellite)
        with b.at(x,y,0,a):ZG.tent(b,w,d,2.6,1.1 if w<5 else 1.6,'l' if x>730 else '')
    for x,y in((701.6,-804.7),(718.6,-804.4)):urn(b,x,y,fl='gt_leaf')
# ================================================================= 南门
SOUTH=(378.0,-1010.5)                                       # axis of the drive, middle of the canopy
def south(b):
    """flat canopy (weathered grey edge, white soffit) on four deep piers of pinkish washed plaster with level joints only, blue-grey steel leaves, name board on the inner east pier, a low lodge on either side, two toll islands before it"""
    P='gt_pink';hz,ht=4.56,4.98
    with b.at(*SOUTH):
        # canopy 16 x 4.7 m; recessed rounds of light in the soffit
        b.box(-8,8,-2.35,2.35,hz,ht,'gt_beam','bt');b.box(-8.07,8.07,-2.42,2.42,ht,ht+.055,'gt_westd','b');b.face([(-8.07,-2.42,ht),(-8.07,2.42,ht),(8.07,2.42,ht),(8.07,-2.42,ht)],'gt_westd')
        b.face([(-8,2.35,hz),(8,2.35,hz),(8,-2.35,hz),(-8,-2.35,hz)],'gt_soffit')
        if LV>=1:
            for y in(-2.352,2.352):
                for i in range(1,11):x=-8+16*i/11;b.face([(x-.006,y,hz),(x+.006,y,hz),(x+.006,y,ht),(x-.006,y,ht)][::1 if y<0 else -1],'gt_joint')
        if LV>=0:
            for y in(-1.75,1.75):
                for x in(-7.1,-5.0,-3.0,-1.0,1.0,3.0,5.0,7.1):b.lathe([(0,hz-.10),(.12,hz-.095),(.19,hz-.06),(.215,hz-.02),(.225,hz)],'gt_soffit',q(24,14,6),x,y)
        # piers: level joints every .85 m, no upright ones; the front part stands proud of the body on three sides; grey cement base; a dark door in the inner side of the outer piers
        Z=[.32,1.17,2.02,2.87,3.72,hz]
        for s in(-1,1):
            for x,w in((3.75,.33),(6.25,.33)):
                c=s*x
                if LV<1:b.box(c-w,c+w,-1.55,1.55,.32,hz,P,'bt');b.box(c-w-.03,c+w+.03,-1.58,1.58,0,.32,'gt_beam','b');continue
                for y0,y1,e in((-1.55,-1.02,0.),(-1.02,1.55,.055)):
                    for k,(z0,z1) in enumerate(zip(Z,Z[1:])):
                        b.box(c-w+e,c+w-e,y0,y1,z0+(.007 if k else 0),z1-(.007 if k<4 else 0),P,('b' if k==0 else 't' if k==4 else '')+('n' if e==0 else 's'))
                        if k:b.box(c-w+e+.012,c+w-e-.012,y0+(.012 if e==0 else -.02),y1-(.012 if e else -.02),z0-.008,z0+.008,'gt_joint','bt'+('n' if e==0 else 's'))
                    if e==0:b.face([(c+w,y1,.32),(c-w,y1,.32),(c-w,y1,hz),(c+w,y1,hz)],P)
                b.box(c-w-.025,c+w+.025,-1.575,-1.0,0,.32,'gt_beam','b');b.box(c-w+.03,c+w-.03,-1.0,1.575,0,.32,'gt_beam','bs')
                if x>5:
                    X=c-s*(w-.055);b.box(X-s*.012,X,.05,.80,.04,2.10,'gt_dark','e' if s>0 else 'w')
        # white board with the red name on the road face of the inner east pier, hung on a hook
        x=3.75;bx(b,x-.25,x+.25,-1.625,-1.565,.72,3.07,'gt_rail',skip='',c=.010)
        if LV>=1:MO.pipe(b,[(x-.13,-1.60,3.06),(x,-1.585,3.24),(x+.13,-1.60,3.06)],.006,'iron',4)
        for c,z,h in zip(NM.NAME,(2.71,2.17,1.66,1.10),(.43,.41,.34,.46)):
            G=place(c,x,z,h)
            if LV>=0:lie(b,G,-1.631,'gt_red')
        # brass plaque on the outer west pier
        x=-6.25;bx(b,x-.30,x+.22,-1.60,-1.552,2.02,2.50,'gt_plaque',skip='n',c=.006)
        if LV>=1:
            for t_,X,z,h in(('清',x-.20,2.39,.085),('华',x-.04,2.39,.085),('园',x+.12,2.39,.085),('QINGHUAYUAN',x-.04,2.285,.036),('南',x-.10,2.20,.080),('门',x+.02,2.20,.080)):MO.say(b,t_,X,z,h,'gt_ink','hei',-1.603)
        # blue-grey leaves folded back beside the inner piers: one into the drive, one into the footway on either side
        for s in(-1,1):
            with b.at(s*3.30,-1.42,0,90+s*7):leaf(b)
            with b.at(s*4.20,-1.42,0,90-s*9):leaf(b)
        # flag on the roof
        b.cyl(.035,ht+.06,8.6,'gt_dark',0,0,q(10,6,3))
        if LV>=0:
            with b.at(0,0,0,18):flag(b,.03,0,8.55,1.7,1.15,.16)
        # lodges, alike on both sides (2018): louvred panel in dark pebble-dash beside the pier, glazed door, a bay with a counter and a window, the outer end forward to the edge of the slab
        for s in(-1,1):
            with (b.at(0,0) if s>0 else mirror(b)):
                x0,x1,y0,y1=6.50,14.6,-1.35,1.9
                if LV<0:b.box(x0,x1,y0,y1,0,2.75,P,'bt');b.box(x0,x1+.5,y0-.9,y1+.45,2.75,2.95,'gt_beam','');continue
                O=[rect(7.55,9.10,1.0,2.33),rect(9.45,10.85,.05,2.45)]
                wall(b,x0,x1,0,2.75,P,O,y0,.20);b.box(x0,x1,y0+.20,y1,0,2.75,P,'bts')
                b.face([(x1,y0,0),(x1,y0+.20,0),(x1,y0+.20,2.75),(x1,y0,2.75)],P);b.face([(x0,y0+.195,0),(x1,y0+.195,0),(x1,y0+.195,2.75),(x0,y0+.195,2.75)],'gt_shade')
                b.fill([(x,y0-.012,z) for x,z in rect(x0,9.36,.98,2.75)],'gt_rough',[[(x,y0-.012,z) for x,z in O[0]]])
                b.box(x0,9.36,y0-.012,y0,.955,.98,P,'n')
                # louvres: heavy level slats of plaster in a dark olive frame
                for a_,e_,z0,z1 in((7.55,7.64,1.0,2.33),(9.01,9.10,1.0,2.33),(7.64,9.01,1.0,1.07),(7.64,9.01,2.26,2.33)):b.box(a_,e_,y0-.03,y0+.10,z0,z1,'gt_mull','n')
                n=q(8,8,4)
                for i in range(n):z=1.07+1.19*(i+.5)/n;b.box(7.64,9.01,y0+.0,y0+.13,z-.047,z+.047,P,'ew')
                if LV>=1:
                    for x,i0 in((8.02,0),(8.62,1),(8.32,1)):
                        for i in range(i0,n,2):z=1.07+1.19*(i+1)/n;b.box(x-.05,x+.05,y0+.015,y0+.12,z-.03,z+.03,P,'bt') if i<n-1 else None
                # glazed door with a transom
                curtain(b,9.45,10.85,.05,2.45,2,1,y0+.14,'glass','gt_wood',.09,.06)
                if LV>=0:b.box(9.45,10.85,y0+.07,y0+.14,2.02,2.10,'gt_wood','n');b.box(9.50,10.10,y0+.09,y0+.14,.08,.80,'gt_wood','n')
                # bay with counter and window, dark frames
                b.box(10.95,12.95,-2.0,y0+.01,0,.98,P,'btn');bx(b,10.86,13.04,-2.16,-1.9,.98,1.055,'gt_slab',skip='',c=.01);b.box(10.95,12.95,-2.0,y0,1.055,2.75,'gt_wood','nbts')
                curtain(b,10.95,12.95,1.055,2.75,3,1,-2.0,'glass','gt_wood',.08,.05)
                if LV>=0:b.box(10.95,12.95,-2.045,-1.998,2.12,2.19,'gt_wood','n')
                b.box(12.95,x1,-2.06,y0+.01,0,2.75,P,'btn')                                                # the outer end stands forward
                if LV>=1:
                    for a_,e_,y in((x0,9.36,y0-.002),(12.95,x1,-2.062)):
                        for z in((.45,) if a_==x0 else(.45,1.30,2.15)):b.face([(a_,y,z),(e_,y,z),(e_,y,z+.013),(a_,y,z+.013)],'gt_joint')
                if s<0:b.box(13.4,14.25,-2.07,-2.06,.98,2.32,'gt_wood','n');b.box(13.46,14.19,-2.076,-2.07,1.04,2.26,'glass','n')
                bx(b,x0,x1+.55,-2.42,y1+.45,2.75,2.93,'gt_beam',skip='',c=.01)
                # window and split unit on the campus side
                b.box(10.5,12.4,y1,y1+.04,.95,2.3,'frame_dark','s');b.box(10.58,12.32,y1+.04,y1+.046,1.03,2.22,'glass','s');b.box(10.4,12.5,y1,y1+.10,.87,.95,'gt_slab','s')
                if LV>=0:ac(b,9.6,y1+.15,1.1,180)
                if LV>=0 and s<0:ac(b,8.9,-.6,2.93,0)
        # toll islands with a steel booth, an air conditioner on top, an orange barrier box and a striped kerb
        for x,sg in((-3.6,-1),(1.45,1)):
            y0,y1=-16.4,-9.4;n=q(14,14,1)
            for i in range(n):
                a=y0+(y1-y0)*i/n;e=y0+(y1-y0)*(i+1)/n;b.box(x-.62,x+.62,a,e,0,.17,'gt_yellow' if i%2 else 'gt_dark',('b' if i==0 else 'bs')+('n' if i<n-1 else ''))
            b.box(x-.52,x+.52,y0+.1,y1-.1,.17,.19,'gt_slab','b')
            X0,X1,Y0,Y1=x-.55,x+.55,-13.4,-11.4
            b.box(X0,X1,Y0,Y1,.17,1.12,'gt_metal','b');b.box(X0+.04,X1-.04,Y0+.04,Y1-.04,1.12,2.2,'gt_dark','bt');b.box(X0,X1,Y0,Y1,2.2,2.42,'gt_metal','')
            if LV>=0:
                for sx in(X0,X1-.06):
                    for sy in(Y0,Y1-.06):b.box(sx,sx+.06,sy,sy+.06,1.12,2.2,'gt_metal','bt')
                ac(b,x-.05,-12.9,2.42,0)
                for sx in(x-.55,x+.55):
                    for sy in(y0+.15,y1-.15):
                        for k in range(q(6,6,1)):b.cyl(.055,.19+.13*k,.19+.13*(k+1),'gt_yellow' if k%2 else 'gt_dark',sx*.9+x*.1,sy,q(12,8,4),k==q(6,6,1)-1)
            bx(b,x-.42,x-.08,-15.6,-15.25,.19,1.22,'gt_orange',c=.02);b.box(x-.44,x-.06,-15.62,-15.23,1.22,1.30,'gt_blue','')
            bx(b,x+.08,x+.42,-14.9,-14.4,.19,1.35,'gt_led',c=.02)
            # barrier arm towards the lane west of the island
            L_=3.7 if x>0 else 3.2;n=q(8,5,1)
            for i in range(n):a=x-.42-L_*(i+1)/n;b.box(a,a+L_/n,-15.46,-15.39,1.08,1.17,'gt_blue' if i%2 else 'gt_led','' if i in(0,n-1) else 'ew')
            if LV>=0:
                b.cyl(.025,.19,2.5,'gt_metal',x+.3,-15.9,q(8,5,3));bx(b,x+.05,x+.43,-15.98,-15.89,2.05,2.3,'gt_led',skip='',c=.008)
        # yellow 5 km/h board and the blue notice on the east island
        if LV>=0:
            X=1.8;b.cyl(.03,.19,2.25,'gt_metal',X,-16.12,q(10,6,3));bx(b,X-.33,X+.33,-16.20,-16.155,1.0,2.25,'gt_yellow',skip='',c=.005)
            for r_,m,y in((.265,'gt_flag',-16.204),(.20,'gt_led',-16.208)):b.fill([(X+r_*math.cos(t),y,1.89+r_*math.sin(t)) for t in np.linspace(0,2*math.pi,q(32,18,8)+1)[:-1]],m)
            bx(b,X-.20,X+.46,-16.25,-16.21,.92,1.62,'gt_blue',skip='',c=.005)
            if LV>=1:MO.say(b,'5',X,1.89,.30,'gt_ink','lat',-16.212);[MO.say(b,t,X+.13,z,.135,'gt_led','hei',-16.254) for t,z in(('参观车辆',1.42),('禁止入校',1.14))]
        # hooped rails along the footways and a stainless folding gate half drawn across the east lane
        for x,y,a,L_ in((-7.4,-3.4,-90,17.),(6.2,-3.4,-90,12.),(6.9,3.2,90,12.),(-6.9,3.2,90,12.)):
            with b.at(x,y,0,a):rail(b,L_)
        import z_gates as ZG
        ZG.folding(b,4.6,7.2,-17.5,1.3)
        if LV>=1:
            for i in range(9):x=4.6+.29*i;b.box(x-.03,x+.03,-17.735,-17.705,.55,.95,'gt_flag','')
        # grey brick wall with a dark coping down the west side of the approach; brick piers and pickets elsewhere (type assumed)
        for (xa,ya),(xb,yb) in(((-14.6,0),(-14.9,-8.)),((-14.9,-8.),(-15.2,-26.))):
            l=math.dist((xa,ya),(xb,yb))
            with b.at(xa,ya,0,math.degrees(math.atan2(yb-ya,xb-xa))):
                b.box(0,l,-.15,.15,0,2.35,'greybrick','b');b.box(0,l,-.24,.24,2.35,2.45,'gt_tile','');b.box(0,l,-.10,.10,2.45,2.56,'gt_tile','b')
        # east side: low wall of grey stone blocks with an iron fence on it (2017)
        for (xa,ya),(xb,yb) in(((18.0,-22.6),(17.4,-1.0)),((17.4,-1.0),(15.15,.2))):
            l=math.dist((xa,ya),(xb,yb))
            with b.at(xa,ya,0,math.degrees(math.atan2(yb-ya,xb-xa))):
                n=max(1,round(l/q(.62,1.2,50)));stone_='gt_beam'
                if LV>=1:
                    b.box(.02,l-.02,-.15,.15,0,.84,'gt_joint','bt')
                    for k in range(3):
                        X=[0]+[l*(i+(.5 if k%2 else 0))/n for i in range(1 if k%2==0 else 0,n)]+[l]
                        for u,v in zip(X,X[1:]):b.box(u+.008,v-.008,-.17,.17,.28*k+.008,.28*(k+1)-.004,stone_,'b' if k==0 else 't')
                else:b.box(0,l,-.17,.17,0,.84,stone_,'bt')
                bx(b,-.03,l+.03,-.21,.21,.84,.93,stone_,skip='',c=.01)
                for z in(1.05,1.92):b.box(0,l,-.018,.018,z,z+.035,'iron','')
                k=round(l/q(.13,.26,1.5))
                for i in range(k+1):x=l*i/k;w=.028 if i%16==0 else .010;b.box(x-w,x+w,-w,w,.93,2.10 if w>.02 else 2.05,'iron','b')
        ZG.fence_run(b,[(-15.2,-26.),(-24.,-26.5),(-40.,-12.)])
        # stone kerbs of the hedge beds inside the gate, the corners painted yellow
        for s in(-1,1):
            for x0,x1,y0,y1 in((4.35,4.55,8.0,24.),(4.55,11.0,8.0,8.2)):
                b.box(min(s*x0,s*x1),max(s*x0,s*x1),y0,y1,0,.22,'gt_beam','b')
                if x1<5:b.box(min(s*x0,s*x1)-.004,max(s*x0,s*x1)+.004,y0-.004,y0+3.2,.10,.224,'gt_yellow','b')
                else:b.box(min(s*x0,s*(x0+2.4)),max(s*x0,s*(x0+2.4)),y0-.004,y1+.004,.10,.224,'gt_yellow','b')
def ac(b,x,y,z,r=0):
    """outdoor unit of a split air conditioner, fan to the front"""
    with b.at(x,y,z,r):
        bx(b,-.40,.40,-.14,.14,.05,.60,'gt_led',skip='',c=.015);b.box(-.34,-.28,-.12,.12,0,.05,'gt_dark','');b.box(.28,.34,-.12,.12,0,.05,'gt_dark','')
        if LV>=1:
            b.fill([(-.10+.22*math.cos(t),-.143,.325+.22*math.sin(t)) for t in np.linspace(0,2*math.pi,q(24,14,8)+1)[:-1]],'gt_metal')
            for r_ in(.08,.15):b.fill([(-.10+r_*math.cos(t),-.146,.325+r_*math.sin(t)) for t in np.linspace(0,2*math.pi,q(24,14,8)+1)[:-1]],'gt_dark',[[(-.10+(r_-.02)*math.cos(t),-.146,.325+(r_-.02)*math.sin(t)) for t in np.linspace(0,2*math.pi,q(24,14,8)+1)[:-1]]])
# ================================================================= for blender/preview.py --fn
def _p(f,n):
    MO.L=max(LV,0)
    b=B(n);f(b);o=b.build()
    if LV==2:
        for m in o.data.materials:MO.dress(m.name)
    return [o]
def p_west():return _p(west,'gt_west')
def p_south():return _p(south,'gt_south')
def p_main():
    s=[]
    for i,f in((1128051495,f_gate_w),(1128051496,f_gate_e)):
        k=Bld(i,LV);f(k);s.append(k.done())
    return s+_p(island,'gt_island')+_p(front,'gt_front')
