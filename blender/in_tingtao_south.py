"""听涛园一层南大厅: the long canteen hall behind the south front with the hexagon lamps. Evidence: research/in_tingtao_south.md, photos ref/in_tingtao_south/ (numbers in brackets).
Frame: x along the south front (b_dingxiang_tingtao.md: u = x + 10.2), y north from the inner face of the south wall, z 0 = hall floor; the door in y = 0 is the inner door of the west porch.
Piers, windows and porches stand where the outside module has them; heights, arch, LED screen and the lattice of the lamps were measured in photos 02 and 03 after solving their cameras against the known piers."""
from inkit import *
import random
S_='in_tingtao_south_';kit.SIZE.update({S_+'floor':3,S_+'granite':1.8,S_+'marble':1.3,S_+'deck':1,S_+'tile':1.2,S_+'brick':1})
FLOOR,GRAN,MARB,DECK,TILE,BRICK=(S_+q for q in('floor','granite','marble','deck','tile','brick'))
PLAIN.update(tt_pave=((.26,.25,.24),.8,0),tt_strip=((.62,.20,.17),.5,0),tt_kback=((.20,.222,.216),.35,.1),in_glass=((.10,.13,.13),.04,0),tt_wall=((.40,.425,.475),.38,.0),tt_pier=((.44,.465,.51),.38,0),tt_joint=((.075,.08,.095),.7,0),tt_steel=((.70,.71,.72),.5,0),tt_white=((.76,.76,.77),.45,0),tt_blue=((.040,.108,.25),.45,0),tt_slat=((.62,.64,.68),.4,0),tt_gold=((.46,.26,.04),.45,.0),
  tt_black=((.012,.012,.014),.35,0),tt_frame=((.020,.018,.017),.35,0),tt_alu=((.40,.42,.45),.35,.4),tt_inox=((.46,.47,.48),.28,.85),tt_inoxd=((.22,.225,.23),.35,.7),tt_frost=((.17,.24,.33),.12,0),tt_chair=((.006,.030,.36),.32,0),tt_beam=((.50,.51,.52),.4,.1),tt_cone=((.010,.010,.011),.5,0),
  tt_top=((.56,.68,.69),.08,0),tt_edge=((.42,.28,.15),.5,0),tt_print=((.20,.06,.30),.4,0),tt_grey=((.22,.23,.24),.5,0),tt_brass=((.50,.33,.10),.3,.7),tt_bowl=((.72,.66,.55),.35,0),tt_ac=((.80,.80,.79),.35,0),tt_acg=((.42,.43,.44),.5,0),tt_leaf=((.045,.12,.022),.55,0),tt_leaf2=((.11,.22,.045),.55,0),tt_pot=((.035,.030,.028),.7,0),tt_soil=((.03,.02,.014),.9,0),
  tt_pink=((.62,.11,.24),.6,0),tt_viol=((.24,.09,.48),.6,0),tt_curt=((.21,.016,.014),.75,0),tt_led=((.115,.118,.115),.55,0),tt_paper=((.78,.74,.63),.7,0),tt_red=((.55,.035,.035),.5,0),tt_kceil=((.70,.71,.71),.5,0),tt_food1=((.30,.10,.03),.5,0),tt_food2=((.10,.22,.03),.5,0),tt_food3=((.55,.34,.08),.5,0),tt_plate=((.66,.66,.66),.4,0),tt_cream=((.66,.62,.54),.7,0),tt_hall=((.40,.42,.44),.6,0),tt_ledg=((.17,.175,.17),.55,0),tt_door=((.40,.42,.45),.45,0),tt_pipe=((.66,.66,.67),.45,0),tt_dstep=((.05,.05,.055),.4,0))
EMIT.update(in_sky=((.78,.89,1.),3.4),tt_lamp=((.93,.97,1.),9.),tt_kl=((.95,1.,.98),4.),tt_dl=((1.,.98,.92),10.),tt_exit=((.10,1.,.32),2.4),tt_panel=((1.,.98,.94),4.))
XW,XE,YN=-9.8,32.4,15.8;X=lambda u:u-10.2
PIERS=[X(u) for u in(6.4,12.43,18.3,24.3,30.45,36.5)];ZW,RISE=6.05,.95
def zc(y):return ZW+RISE*(1-abs(2*min(1,max(0,y/YN))-1)**1.7)                       # roof sheet: a very flat arch [02 10, outside gable]
def q4(b,x0,x1,z0,z1,y,m,uv=None):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m,uv)
UV=[(0,0),(1,0),(1,1),(0,1)]
def lines(b,xs,zs,x0,x1,z0,z1,y=-.003,w=.012,m='tt_joint'):
    """dark joints between the metal panels"""
    for x in xs:q4(b,x-w/2,x+w/2,z0,z1,y,m)
    for z in zs:q4(b,x0,x1,z-w/2,z+w/2,y,m)
# ================================================================== furniture
def tableset(lod=1):
    """fixed set for four: glass-look top 1.2 x .7 with a thin wood edge, crossed grey beams, blue shells on black cones [04 02 05 01]; long side along x"""
    b=B('tableset');b.box(-.60,.60,-.35,.35,.718,.742,'tt_edge','t');b.box(-.60,.60,-.35,.35,.742,.75,'tt_top','b')
    b.face([(.30,.14,.7506),(.54,.14,.7506),(.54,.20,.7506),(.30,.20,.7506)],'tt_print');b.face([(.32,.21,.7506),(.42,.21,.7506),(.42,.31,.7506),(.32,.31,.7506)],'tt_grey')
    for s in(-1,1):
        b.box(-.36,.36,s*.60-.022,s*.60+.022,.335,.385,'tt_beam')
        for x in(-.31,.31):
            b.lathe([(.095,.0),(.098,.02),(.038,.30)],'tt_cone',14,x,s*.60);b.lathe([(.034,.30),(.034,.425)],'tt_beam',10,x,s*.60)
        # the crossing pair, from the foot beam up to the far edge of the top
        for t in(-1,1):
            a,c=V((t*.34,s*.57,.36)),V((t*.34,-s*.26,.705));d=(c-a).normalized();n=V((0,-d.z,d.y))*.024;w=V((.02 if t>0 else .0,0,0))+V((s*.022,0,0));e=V((.018,0,0))
            p=[a-n,c-n,c+n,a+n];L=[q+w-e for q in p];R=[q+w+e for q in p];b.fill(L[::-1],'tt_beam');b.fill(R,'tt_beam')
            for i in(0,2):j=(i+1)%4;b.face([L[i],R[i],R[j],L[j]],'tt_beam')
            b.box(t*.34-.03+.0,t*.34+.05,s*.30-.03,s*.30+.03,.70,.718,'tt_beam','t')
        # shells: seat, pinched waist, back
        for x in(-.31,.31):
            P=[(.40,.452,.185),(.46,.448,.215),(.60,.432,.225),(.72,.436,.195),(.80,.470,.165),(.835,.535,.160),(.86,.62,.195),(.885,.72,.215),(.915,.855,.200)]
            F=[];K=[]
            for i,(o,z,w) in enumerate(P):
                a=V(P[max(i-1,0)][:2]);c=V(P[min(i+1,len(P)-1)][:2]);t=(c-a).normalized();n=V((-t.y,t.x))*.011;dip=.014 if i<4 else .0;bow=.018 if i>4 else 0
                F.append([(x+w*k,s*(o+n.x+bow*(k*k)*-1),z+n.y+dip*k*k) for k in(-1,-.5,.5,1)]);K.append([(x+w*k,s*(o-n.x+bow*(k*k)*-1),z-n.y+dip*k*k) for k in(-1,-.5,.5,1)])
            f=lambda q:b.face(q if s>0 else q[::-1],'tt_chair',None,True)
            for i in range(len(P)-1):
                for k in range(3):f([F[i][k],F[i][k+1],F[i+1][k+1],F[i+1][k]]);f([K[i][k+1],K[i][k],K[i+1][k],K[i+1][k+1]])
                b.face([F[i][0],F[i+1][0],K[i+1][0],K[i][0]] if s>0 else [K[i][0],K[i+1][0],F[i+1][0],F[i][0]],'tt_chair');b.face([F[i+1][3],F[i][3],K[i][3],K[i+1][3]] if s>0 else [K[i+1][3],K[i][3],F[i][3],F[i+1][3]],'tt_chair')
            for k in range(3):
                q=[F[-1][k],F[-1][k+1],K[-1][k+1],K[-1][k]];b.face(q if s>0 else q[::-1],'tt_chair');q=[K[0][k],K[0][k+1],F[0][k+1],F[0][k]];b.face(q if s>0 else q[::-1],'tt_chair')
    return b.build()
def _bar(b,p,q,w,h,m,lit='tt_lamp',out=None):
    """lamp profile from p to q (x, y): lit foot 25 mm, painted body above"""
    p,q=V((*p,0)),V((*q,0));d=(q-p).normalized();n=V((d.y,-d.x,0))*w/2;P=[p-n,p+n,q+n,q-n]
    U=lambda v,z:(v.x,v.y,z)
    b.face([U(v,0) for v in P[::-1]],lit)
    for z0,z1,k in((0,.022,lit),(.022,h,m)):
        for i,j in((1,2),(3,0),(0,1),(2,3)):b.face([U(P[i],z0),U(P[j],z0),U(P[j],z1),U(P[i],z1)],k)
    b.face([U(v,h) for v in P],m)
def _wire(b,x,y,h=1.7):
    for a,c in((.004,0),(0,.004)):b.face([(x-a,y-c,.19),(x+a,y+c,.19),(x+a,y+c,h),(x-a,y-c,h)],'tt_grey')
def _ring(name,R,m,sides=range(6),h=.19):
    b=B(name);w=.055;Ri=R-w/math.cos(math.pi/6);c=lambda r,i:(r*math.cos(math.pi*i/3),r*math.sin(math.pi*i/3));sides=list(sides)
    for i in sides:
        o0,o1,i0,i1=c(R,i),c(R,i+1),c(Ri,i),c(Ri,i+1);b.face([(*o0,0),(*i0,0),(*i1,0),(*o1,0)],'tt_lamp')
        for z0,z1,k in((0,.022,'tt_lamp'),(.022,h,m)):b.face([(*o0,z0),(*o1,z0),(*o1,z1),(*o0,z1)],k);b.face([(*i1,z0),(*i0,z0),(*i0,z1),(*i1,z1)],k)
        b.face([(*o0,h),(*o1,h),(*i1,h),(*i0,h)],m)
        if (i-1)%6 not in sides:b.face([(*i0,0),(*o0,0),(*o0,h),(*i0,h)],m)
        if (i+1)%6 not in sides:b.face([(*o1,0),(*i1,0),(*i1,h),(*o1,h)],m)
    for i in sides[::2]:_wire(b,*c(R-w/2,i))
    return b.build()
def ringw():return _ring('ringw',1.02,'tt_white')
def ringb():return _ring('ringb',1.02,'tt_blue')
def rings():return _ring('rings',.63,'tt_white')
def ringh():return _ring('ringh',1.02,'tt_white',(2,3,4,5))
def hatch():
    b=B('hatch')
    for k in range(-2,3):d=k*.36;L=1.0-abs(d)/math.sqrt(3);_bar(b,(-L,d),(L,d),.055,.12,'tt_white');_wire(b,-L*.7,d);_wire(b,L*.7,d)
    return b.build()
def can():
    """small white cylinder lamp under the roof, off by day [03]"""
    b=B('can');b.lathe([(.055,0),(.06,.01),(.06,.17),(0,.17)],'tt_white',12);b.lathe([(0,.012),(.052,.012)],'tt_grey',12);b.box(-.008,.008,-.008,.008,.17,.75,'tt_white','bt');return b.build()
def ac():
    """tall floor-standing air conditioner .6 x .4 x 1.9 [05 11], front to +y"""
    b=B('ac');b.prism([(.30,-.2),(.30,.13),(.24,.2),(-.24,.2),(-.30,.13),(-.30,-.2)][::1],0,1.88,'tt_ac');b.box(-.25,.25,.2,.206,1.42,1.80,'tt_acg','s');
    for i in range(7):b.box(-.24,.24,.206,.222,1.45+.048*i,1.462+.048*i,'tt_ac','s')
    b.box(-.09,.09,.2,.205,1.18,1.32,'tt_black','s');b.box(-.25,.25,.2,.205,.12,.62,'tt_acg','s')
    for i in range(9):b.box(-.24,.24,.205,.215,.14+.052*i,.155+.052*i,'tt_ac','s')
    for s in(-1,1):b.box(s*.301-.003,s*.301+.003,-.12,.08,.2,1.2,'tt_acg')
    return b.build()
def sconce():
    """uplighter: glass bowl on two brass stems, on the wall towards -y [05 13]"""
    b=B('sconce');b.lathe([(.03,.0),(.10,.02),(.22,.07),(.30,.15),(.305,.165),(.285,.16),(.20,.09),(0,.06)],'tt_bowl',20,0,.31)
    for x in(-.035,.035):b.tube((x,.16,-.95),(x*.8,.30,.01),.011,'tt_brass',6)
    b.box(-.05,.05,0,.18,-.98,-.94,'tt_brass','s');b.box(-.045,.045,.0,.26,-.32,-.30,'tt_brass','s');return b.build()
def plant():
    rnd=random.Random(4);b=B('plant');b.lathe([(.10,0),(.145,.26),(.15,.27),(.13,.27),(.12,.23)],'tt_pot',12);b.lathe([(.125,.24),(0,.25)],'tt_soil',12)
    for i in range(270):
        a=rnd.uniform(0,6.283);r=rnd.uniform(.04,.30)*rnd.uniform(.6,1);h=.32+rnd.uniform(0,.52)*(1-.5*r/.3);p=V((r*math.cos(a),r*math.sin(a),h));d=V((math.cos(a+rnd.uniform(-.8,.8)),math.sin(a+rnd.uniform(-.8,.8)),rnd.uniform(-.7,.5))).normalized();s=d.cross(V((0,0,1))).normalized();L=rnd.uniform(.09,.17);w=L*.30;m='tt_leaf' if rnd.random()<.6 else 'tt_leaf2';n=V((0,0,.02))
        q=[p,p+d*L*.5+s*w-n,p+d*L,p+d*L*.5-s*w-n];b.face(q,m);b.face(q[::-1],m)
    for i in range(7):a=i*.9;b.tube((0,0,.24),(.12*math.cos(a),.12*math.sin(a),.55),.005,'tt_leaf',4)
    return b.build()
def _flow(name,c1,seed):
    rnd=random.Random(seed);b=B(name)
    for i in range(130):
        p=V((rnd.uniform(-.5,.5),rnd.uniform(-.10,.10),rnd.uniform(.0,.20)));a=rnd.uniform(0,6.28);fl=rnd.random()<.45
        if fl:
            p.z=rnd.uniform(.12,.27);r=rnd.uniform(.022,.040);t=V((rnd.uniform(-.4,.4),-.6,1)).normalized();s=t.cross(V((1,0,0))).normalized();u=s.cross(t);q=[p+s*r*math.cos(k*1.0472)+u*r*math.sin(k*1.0472) for k in range(6)];b.face(q,c1);b.face(q[::-1],c1)
        else:
            d=V((math.cos(a),math.sin(a),rnd.uniform(.2,1.2))).normalized();s=d.cross(V((0,0,1))).normalized()*.014;q=[p-s,p+d*.05-s*1.6,p+d*.12,p+d*.05+s*1.6];m=rnd.choice(('tt_leaf','tt_leaf2'));b.face(q,m);b.face(q[::-1],m)
    return b.build()
def flowp():return _flow('flowp','tt_pink',1)
def flowv():return _flow('flowv','tt_viol',2)
def cabinet():
    """white machine with a dark screen by the way to the wash basins [01 08]"""
    b=B('cabinet');b.box(-.42,.42,-.28,.28,.08,1.72,'tt_ac','b');b.box(-.40,.40,-.26,.26,0,.08,'tt_acg','tb');b.box(-.34,.34,.28,.288,1.18,1.62,'tt_black','s');b.box(-.34,.34,.28,.284,.16,1.05,'tt_ac','s');b.box(-.36,.36,.28,.2805,1.08,1.10,'tt_acg','s');b.box(.27,.29,.284,.31,.50,.72,'tt_inox','s');return b.build()
def fan():
    """black wall fan beside the entrance [05]"""
    b=B('fan');b.box(-.05,.05,0,.05,-.12,.12,'tt_black','s');b.tube((0,.05,0),(0,.22,.05),.02,'tt_black',6);b.push(Matrix.Translation((0,.30,.06))@Matrix.Rotation(math.radians(-100),4,'X'));b.lathe([(.05,-.08),(.07,-.02),(.06,.06),(0,.07)],'tt_black',10)
    for r,z in((.23,0),(.20,.05),(.12,.075),(.20,-.05)):b.lathe([(r-.006,z-.004),(r+.004,z),(r-.006,z+.004)],'tt_black',20)
    for k in range(20):t=k*math.pi/10;c,q=math.cos(t),math.sin(t);b.tube((c*.05,q*.05,.08),(c*.23,q*.23,0),.0025,'tt_black',3);b.tube((c*.05,q*.05,-.07),(c*.23,q*.23,0),.0025,'tt_black',3)
    for k in range(3):
        t=k*2.0944;q=[(.05*math.cos(t),.05*math.sin(t),-.01),(.19*math.cos(t-.4),.19*math.sin(t-.4),-.02),(.20*math.cos(t+.35),.20*math.sin(t+.35),.02),(.05*math.cos(t+.6),.05*math.sin(t+.6),.01)];b.face(q,'tt_acg');b.face(q[::-1],'tt_acg')
    b.pop();return b.build()
def outside():
    """14 m of what the south windows show: paving, parked bicycles, trees and the house behind (own drawing), sky [05 09 13]; an item, so that it takes no room in the light map.
    Its origin lies 5.2 m in front of the wall, clear of the porches: the page lights an item by the value measured above its origin"""
    b=B('outside');y0,y1,yt,ys=-1.2,4.85,-1.1,-1.25;b.face([(0,y0,-.45),(14,y0,-.45),(14,y1+.05,-.45),(0,y1+.05,-.45)],'tt_pave');b.face([(0,yt,-.45),(14,yt,-.45),(14,yt,8.05),(0,yt,8.05)],'ins_tingtao_south_trees',UV)
    b.face([(0,ys,-.45),(14,ys,-.45),(14,ys,8.1),(0,ys,8.1)],'in_sky');b.face([(0,y1,8.1),(14,y1,8.1),(14,ys,8.1),(0,ys,8.1)],'in_sky');return b.build()
def outend():
    """the same at the two ends, facing along the front"""
    b=B('outend');b.face([(0,-3.05,-.45),(0,3.05,-.45),(0,3.05,8.05),(0,-3.05,8.05)],'ins_tingtao_south_trees',[(0,0),(.43,0),(.43,1),(0,1)]);b.face([(.05,-3.05,-.45),(.05,3.05,-.45),(.05,3.05,8.05),(.05,-3.05,8.05)],'in_sky');return b.build()
def bin_():
    b=B('bin');b.lathe([(.19,0),(.24,.62),(.255,.62),(.255,.66),(.23,.66),(.21,.5),(0,.5)],'tt_grey',16);return b.build()
ITEMS=dict(tableset=tableset,ringw=ringw,ringb=ringb,rings=rings,ringh=ringh,hatch=hatch,can=can,ac=ac,sconce=sconce,plant=plant,flowp=flowp,flowv=flowv,bin=bin_,cabinet=cabinet,fan=fan,outside=outside,outend=outend)
# ================================================================== parts of the shell (all in a frame with the wall in y = 0 and the room towards -y)
def pane(b,x0,x1,z0,z1,y,fm,g,cols=1,split=(),fw=.05):
    """window: dark frame at depth y with single-face glass g; split = columns that also have a middle rail"""
    W=(x1-x0-fw)/cols
    b.box(x0,x1,y-.05,y,z0,z0+fw,fm,'nwe');b.box(x0,x1,y-.05,y,z1-fw,z1,fm,'nwe')
    for i in range(cols+1):b.box(x0+W*i,x0+W*i+fw,y-.05,y,z0+fw,z1-fw,fm,'ntb')
    for i in range(cols):
        a,c=x0+W*i+fw,x0+W*(i+1);q4(b,a,c,z0+fw,z1-fw,y-.012,g)
        if i in split:z=(z0+z1)/2;b.box(a,c,y-.04,y-.011,z-.022,z+.022,fm,'nwe')
def exitsign(b,x,y,z,r,zt):
    with b.at(x,y,0,r):
        b.box(-.19,.19,-.022,.022,z,z+.15,'tt_black')
        for k in(-.15,.15):b.box(k-.005,k+.005,-.005,.005,z+.15,zt,'tt_pipe','bt')
        for s in(0,180):
            with b.at(0,0,0,s):
                e=1 if s==0 else -1;f=lambda P:b.fill([(p[0]*e,-.025,z+p[1]) for p in(P if e>0 else P[::-1])],'tt_exit')
                f([(.05,.068),(.12,.068),(.12,.045),(.165,.076),(.12,.107),(.12,.084),(.05,.084)]);f([(-.12,.02),(-.105,.02),(-.105,.13),(-.12,.13)]);f([(-.105,.118),(-.02,.118),(-.02,.13),(-.105,.13)]);f([(-.02,.02),(-.008,.02),(-.008,.13),(-.02,.13)])
                f([(-.075,.05),(-.055,.05),(-.045,.09),(-.065,.09)]);f([(-.095,.022),(-.082,.02),(-.055,.05),(-.072,.055)]);f([(-.055,.05),(-.03,.022),(-.02,.028),(-.045,.06)])
def pier(b,x,z1,cap=(3.42,3.86)):
    """clad pier .6 wide, .25 proud, with the thicker collar at the height of the band"""
    b.box(x-.3,x+.3,-.25,0,0,z1,'tt_pier','nbt');b.box(x-.34,x+.34,-.29,0,cap[0],cap[1],'tt_pier','n')
    b.box(x-.305,x+.305,-.258,0,0,.12,'tt_dstep','nb')
    with b.at(0,-.25,0):lines(b,(),(1.15,2.3,4.95),x-.3,x+.3,0,0)
def curtain(b,x0,x1,z0,z1,y,m,n=22,amp=.022):
    P=[(x0+(x1-x0)*i/n,y+amp*math.sin(i*1.5)+amp*.3*math.sin(i*.6)) for i in range(n+1)]
    for p,q in zip(P,P[1:]):b.face([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],m,None,True);b.face([(*q,z0),(*p,z0),(*p,z1),(*q,z1)],m,None,True)
def porch(b,x0,x1,dx,cur):
    """glazed screen of a porch bay seen from the hall, and the brick porch with its white block ladders behind it [02 05]; local x runs west, dx = door centre"""
    fm='tt_alu';ZT,ZH=3.40,2.27
    b.box(x0,x1,.02,.10,ZT-.07,ZT,fm,'nwe');b.box(x0,x1,-.02,.12,ZH,ZH+.17,fm,'we');b.box(x0,x0+.07,.02,.10,0,ZT-.07,fm,'tbw');b.box(x1-.07,x1,.02,.10,0,ZT-.07,fm,'tbe')
    a,c=dx-1.,dx+1.
    for x in(a-.07,c):b.box(x,x+.07,.02,.10,0,ZH,fm,'tb')
    q4(b,x0+.07,x1-.07,ZH+.17,ZT-.07,.06,'in_glass')
    for p,q in((x0+.07,a-.07),(c+.07,x1-.07)):
        if q-p>.15:
            q4(b,p,q,.12,ZH,.06,'in_glass');b.box(p,q,.03,.09,0,.12,fm,'bwe')
            if q-p>1.4:m=(p+q)/2;b.box(m-.025,m+.025,.03,.09,.12,ZH,fm,'tb')
    for p,q,h in((a,dx-.004,1),(dx+.004,c,-1)):                                    # two leaves with steel handles
        for r in((p,p+.07,.01,ZH-.01),(q-.07,q,.01,ZH-.01),(p+.07,q-.07,.01,.16),(p+.07,q-.07,ZH-.09,ZH-.01)):b.box(r[0],r[1],.035,.085,r[2],r[3],fm)
        q4(b,p+.07,q-.07,.16,ZH-.09,.06,'in_glass');hx=dx-.10*h;b.box(hx-.013,hx+.013,-.02,.0,.85,1.45,'tt_inox');b.box(hx-.013,hx+.013,0,.035,.88,.92,'tt_inox','sn');b.box(hx-.013,hx+.013,0,.035,1.38,1.42,'tt_inox','sn')
    if cur:                                                                      # red wind curtain with small clear panes, drawn aside in the middle
        b.box(dx-1.12,dx+1.12,-.10,-.02,ZH+.02,ZH+.07,'tt_alu')
        for p,q in((dx-1.12,dx-.01),(dx+.01,dx+1.12)):curtain(b,p,q,.06,ZH+.03,-.062,'tt_curt',30,.022);m=(p+q)/2;b.box(m-.11,m+.11,-.094,-.088,1.35,1.85,'tt_frost','n');[b.box(*r,'tt_black','n') for r in((m-.13,m+.13,-.093,-.087,1.33,1.35),(m-.13,m+.13,-.093,-.087,1.85,1.87))]
    # behind: 3.35 m deep
    D=3.45;xa,xb=x0-.35,x1+.35;ZC=3.55
    b.face([(xa,.12,0),(xa,D,0),(xb,D,0),(xb,.12,0)][::-1],'tt_dstep');b.face([(xa,.12,ZC),(xa,D,ZC),(xb,D,ZC),(xb,.12,ZC)],'tt_white')
    for x,r in((xa,1),(xb,-1)):
        f=lambda y0,y1,z0,z1,m,e=0:b.face([(x+e*r,y0,z0),(x+e*r,y1,z0),(x+e*r,y1,z1),(x+e*r,y0,z1)] if r<0 else [(x+e*r,y1,z0),(x+e*r,y0,z0),(x+e*r,y0,z1),(x+e*r,y1,z1)],m)
        f(.12,.45,0,ZC,BRICK);f(3.05,D,0,ZC,BRICK);f(.45,3.05,3.2,ZC,BRICK);f(.45,3.05,0,3.2,'in_glass')
        for y in(.45,.95,1.75,2.55,2.99):b.box(min(x,x+.06*r),max(x,x+.06*r),y,y+.06,0,3.2,'tt_alu','tb')
        for z in(.0,2.2,3.12):b.box(min(x,x+.05*r),max(x,x+.05*r),.45,3.05,z,z+.08,'tt_alu','ns')
    o=rect(xa+.45,xb-.45,.33,3.23);b.fill([(x,D,z) for x,z in rect(xa,xb,0,ZC)],BRICK,[[(x,D,z) for x,z in o]]);q4(b,xa+.45,xb-.45,.33,3.23,D+.35,'in_glass')
    for p,q in(((xa+.45,.33),(xa+.45,3.23)),((xb-.45,3.23),(xb-.45,.33)),((xa+.45,3.23),(xb-.45,3.23)),((xb-.45,.33),(xa+.45,.33))):b.face([(p[0],D,p[1]),(p[0],D+.35,p[1]),(q[0],D+.35,q[1]),(q[0],D,q[1])],'tt_white')
    for i in range(7):
        x=xa+.60+(xb-xa-1.2-.46)*i/6
        for e in(0,.42):b.box(x+e-.05,x+e+.05,D-.03,D+.24,.33,3.23,'tt_cream','tb')
        for j in range(7):b.box(x+.05,x+.37,D+.02,D+.18,.55+.4*j,.66+.4*j,'tt_cream','we')
def south(R,b):
    BAY=[(.95,5.75,2.1,4.6),(12.98,17.72,13.95,16.55),(18.88,23.72,20.0,22.6),(24.88,29.87,26.05,28.6),(37.13,41.92,38.1,40.65)];PO=[(6.92,11.92,10.2),(30.95,35.95,34.0)];M=lambda u:-X(u)
    with b.at(0,0,0,180):
        xa,xb=-XE,-XW;ops=[]
        for u0,u1,p,q in BAY:
            for a,c in((u0,p-.15),(p+.15,q-.15),(q+.15,u1)):
                a,c=M(c),M(a);w=c-a>1.8;ops+=[rect(a,c,.85,3.35),rect(a,c,3.85,4.97)]
                pane(b,a,c,.87,3.35,.27,'tt_frame','in_glass',1);pane(b,a,c,3.85,4.97,.27,'tt_frame','in_glass',2 if w else 1,(0,))
            for x in(M(p),M(q)):b.box(x-.14,x+.14,-.07,0,.85,5.55,'tt_pier','nb')
            a,c=M(u1),M(u0);R.window([(X(u1),.02,.9),(X(u0),.02,.9),(X(u0),.02,3.3),(X(u1),.02,3.3)],1.05);R.window([(X(u1),.02,3.9),(X(u0),.02,3.9),(X(u0),.02,4.92),(X(u1),.02,4.92)],1.05)
        for u0,u1,d in PO:ops.append([(M(u1),0),(M(u0),0),(M(u0),3.4),(M(u1),3.4)])
        b.fill([(x,0,z) for x,z in rect(xa,xb,0,zc(0))],'tt_wall',[[(x,0,z) for x,z in o] for o in ops if o[0][1]>.1 or 1])
        for o in ops:
            for i in range(4):
                p,q=o[i],o[(i+1)%4]
                if p[1]==0 and q[1]==0:continue
                g=.27 if o[0][1]>.1 else .12;b.face([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],g,q[1]),(p[0],g,p[1])],'tt_pier')
        # dark granite below the sills, deep sill, silver grilles low down [05]
        for u0,u1,p,q in BAY:
            a,c=M(u1)-.33,M(u0)+.33;a=max(a,xa);c=min(c,xb)
            b.box(a,c,-.13,0,0,.85,GRAN,'nbt');b.face([(a,-.15,.87),(c,-.15,.87),(c,0,.87),(a,0,.87)],GRAN);b.face([(a,-.15,.83),(c,-.15,.83),(c,-.15,.87),(a,-.15,.87)],GRAN)
            for s,e in((u0,p-.15),(p+.15,q-.15),(q+.15,u1)):b.face([(M(e),0,.87),(M(s),0,.87),(M(s),.27,.87),(M(e),.27,.87)],GRAN)
            for x in(M(p)+.05,M(q)-.05):
                b.box(x-.45,x+.45,-.136,-.13,.10,.34,'tt_black','n')
                for i in range(6):b.box(x-.45,x+.45,-.148,-.136,.105+.04*i,.125+.04*i,'tt_alu','n')
        for x in PIERS:pier(b,-x,zc(.25))
        # joints: band between the two rows of windows, plain panels over the porches
        E=[xa]+[-x for x in PIERS[::-1]]+[xb]
        for i in range(7):
            a,c=E[i]+(.3 if i else 0),E[i+1]-(.3 if i<6 else 0);b.box(a,c,-.10,0,3.56,3.62,'tt_pier','nwe');lines(b,(),(3.44,5.12),a,c,0,0)
        for u0,u1,d in PO:
            a,c=M(u1)-.25,M(u0)+.25;lines(b,[a+(c-a)*k/4 for k in(1,2,3)],(4.45,),a,c,3.62,zc(0),w=.014);porch(b,M(u1),M(u0),M(d),d<20)
            if d<20:
                pt=lambda u,y,z:(X(u),y,z);R.window([(X(u1),-.35,.4),(X(u0),-.35,.4),(X(u0),-.35,3.2),(X(u1),-.35,3.2)],.55);R.lamp((X((u0+u1)/2),-1.8,3.4),25,(2.,1.),5000,'area')
            else:R.window([(X(u1),-.35,.4),(X(u0),-.35,.4),(X(u0),-.35,3.2),(X(u1),-.35,3.2)],.55)
        b.tube((xa,-.32,3.70),(xb,-.32,3.70),.016,'tt_pipe',6)
    # way back to the porch: tray return in the first bay [05 02]
def north(R,b):
    PN=[X(.4)]+PIERS+[X(42.6)]
    with b.at(0,YN,0):
        top=zc(YN);xa,xb=XW,XE;ops=[]
        for i in range(1,7):
            c=(PN[i]+PN[i+1])/2 if i<6 else PN[6]+3.02
            for a,e in((-2.42,-1.36),(-1.1,1.1),(1.36,2.42)):ops.append(rect(c+a,c+e,4.30,5.40));pane(b,c+a,c+e,4.32,5.40,.13,'tt_frame','tt_frost',2,(),.055)
            for x in(c-1.23,c+1.23):b.box(x-.10,x+.10,-.05,0,4.06,top,'tt_pier','nbt')
        b.fill([(x,0,z) for x,z in rect(PN[1],xb,3.98,top)],'tt_wall',[[(x,0,z) for x,z in o] for o in ops]);b.fill([(x,0,z) for x,z in rect(xa,PN[1],3.35,top)],'tt_wall')
        for o in ops:
            for k in range(4):p,q=o[k],o[(k+1)%4];b.face([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],.13,q[1]),(p[0],.13,p[1])],'tt_pier')
        lines(b,[xa+1.6,xa+3.2,xa+4.8],(4.3,5.2),xa,PN[1]-.3,3.4,top)
        for x in PIERS:pier(b,x,zc(.25),(3.02,3.10));b.box(x-.3,x+.3,0,.35,0,3.05,'tt_pier','stb')
        # serving windows
        WD=['liangcai',None,'guilin','taocan',None,None,None,None,None,None,None,None]
        for i in range(1,7):
            a,c=PN[i]+.3,(PN[i+1]-.3 if i<6 else xb);lines(b,(),(4.12,5.55),a,c,0,0)
            # five pale slats with gold shadow gaps between them [03 04 08]
            q4(b,a,c,3.04,3.98,-.02,'tt_gold')
            for k in range(5):z=3.05+k*.20;b.box(a,c,-.11,-.02,z,z+.115,'tt_slat','nwe')
            b.box(a,c,-.16,.10,2.93,3.05,'tt_slat','we')
            for k in range(4):x=a+(c-a)*(.12,.33,.56,.83)[k];b.lathe([(.05,2.925),(0,2.925)][::-1],'tt_dl',10,x,-.05)
            # steel frame and glass from the sill of the hatch to the band
            n=3;W=(c-a)/n
            for k in range(n+1):x=a+W*k;b.box(max(a,x-.035),min(c,x+.035),.02,.09,.92,2.93,'tt_inox','tb')
            b.box(a,c,.03,.08,1.20,1.24,'tt_inox','we');b.box(a,c,.03,.08,2.87,2.93,'tt_inox','we');q4(b,a,c,1.24,2.87,.055,'in_glass')
            b.box(a,c,.10,.34,1.485,1.51,'tt_white','we')                                                                 # shelf behind the glass with the standing price strips
            rnd=random.Random(i);x=a+.2
            while x<c-.25:
                if rnd.random()<.86:
                    b.box(x,x+.10,.17,.18,1.51,1.80,'tt_white','b');q4(b,x+.022,x+.078,1.545,1.765,.168,'tt_strip')
                x+=.165
            # counter
            b.box(a,c,-.42,.10,0,.88,'tt_inox','nbt');b.box(a,c,-.45,.62,.88,.92,'tt_inox','bwen');b.box(a,c,-.44,-.42,0,.10,'tt_black','nbt')
            for k in range(1,6):x=a+(c-a)*k/6;q4(b,x-.006,x+.006,.12,.86,-.422,'tt_inoxd')
            for k in range(3):b.tube((a+.05,-.52-.09*k,.80),(c-.05,-.52-.09*k,.80),.012,'tt_inox',6)
            for k in range(4):x=a+.4+(c-a-.8)*k/3;b.box(x-.012,x+.012,-.72,-.42,.775,.788,'tt_inox')
            # trays of food behind the glass
            for k in range(8):
                x=a+.35+(c-a-.7)*k/7;b.box(x-.25,x+.25,.70,1.05,.90,.955,'tt_inox','b');b.face([(x-.22,.73,.957),(x+.22,.73,.957),(x+.22,1.02,.957),(x-.22,1.02,.957)],('tt_food1','tt_food2','tt_food3')[(k*5+i*3)%3])
            b.box(a,c,.62,1.10,0,.90,'tt_inoxd','nbwe')
            for s in(0,1):
                w=WD[(i-1)*2+s];x=a+(c-a)*(1/6 if s==0 else 5/6)
                if w:h=.36;L=h*{'liangcai':340,'guilin':640,'taocan':640}[w]/190;q4(b,x-L/2,x+L/2,2.02,2.02+h,.045,'ins_tingtao_south_'+w,UV)
            q4(b,a+W*1.55,a+W*1.55+.30,1.62,2.02,.047,'tt_paper');q4(b,a+W*2.12,a+W*2.12+.30,1.56,1.80,.047,'tt_white')
        # notices in black frames on the piers [03 08]
        for x in PIERS:b.box(x-.23,x+.23,-.31,-.25,1.52,2.36,'tt_black','n');q4(b,x-.15,x+.15,1.66,2.20,-.313,'tt_paper');b.box(x-.03,x+.03,-.40,-.25,2.86,2.94,'tt_white','n');b.box(x-.10,x+.10,-.44,-.36,2.70,2.78,'tt_white')
        # kitchen
        K0,K1=PN[1]-.3+.6,xb;kd=3.4;b.face([(K0,.35,.0),(K1,.35,.0),(K1,kd,.0),(K0,kd,.0)],TILE);b.face([(K0,.0,3.02),(K0,kd,3.02),(K1,kd,3.02),(K1,.0,3.02)],'tt_kback');q4(b,K0,K1,0,3.02,kd,'tt_kback');[q4(b,x-.004,x+.004,0,3.02,kd-.003,'tt_joint') for x in [K0+1.2*k for k in range(1,int((K1-K0)/1.2))]]
        b.face([(K0,0,0),(K0,kd,0),(K0,kd,3.02),(K0,0,3.02)],'tt_kback');b.face([(K1,kd,0),(K1,0,0),(K1,0,3.02),(K1,kd,3.02)],'tt_kback')
        for i in range(1,7):
            a,c=PN[i],PN[i+1];m=(a+c)/2;b.box(a+.7,c-.7,1.35,1.50,2.90,2.95,'tt_kl','t');b.box(a+1.5,c-1.5,2.35,2.50,2.90,2.95,'tt_kl','t');R.lamp((m,YN+1.5,2.86),(2.,3.,4.,7.,7.,5.)[i-1],(4.2,.9),5200,'area')
            if i in(4,5):b.box(a+.6,c-.6,2.2,kd,1.95,2.75,'tt_inox','n');b.box(a+.6,c-.6,2.45,kd,0,.86,'tt_inoxd','nb')      # hoods over the ranges
            else:
                b.box(a+2.6,c-.5,2.75,kd,0,.88,'tt_inoxd','nb');b.box(a+2.6,c-.5,3.05,kd,1.45,1.50,'tt_inox','n');[b.box(a+2.75+.42*k,a+3.05+.42*k,3.1,kd-.02,1.50,1.72,'tt_plate','nb') for k in range(6)]
                b.box(a+.9,a+1.95,kd-.05,kd,0,2.15,'tt_door','nb');b.box(a+1.0,a+1.4,kd-.056,kd-.05,1.2,1.9,'tt_frost','n');b.box(a+1.47,a+1.87,kd-.056,kd-.05,1.2,1.9,'tt_frost','n');b.box(a+1.42,a+1.435,kd-.054,kd-.05,.02,2.13,'tt_black','n')
        # west end bay: glazing with doors to the west block [08]
        a,c=xa,PN[1]-.3;P=[a,a+1.15,a+3.95,c];fr='tt_frame'
        for x in(P[1],P[2]):b.box(x-.16,x+.16,-.06,.14,0,3.35,'tt_pier','tb')
        for k,(p,q) in enumerate(((P[0]+.02,P[1]-.16),(P[1]+.16,P[2]-.16),(P[2]+.16,P[3]))):
            b.box(p,q,.03,.10,3.27,3.35,fr,'nwe');b.box(p,p+.05,.03,.10,0,3.27,fr,'tb');b.box(q-.05,q,.03,.10,0,3.27,fr,'tb')
            if k==1:
                m=(p+q)/2;b.box(p+.05,q-.05,.03,.10,2.14,2.24,'tt_alu','we');q4(b,p+.05,q-.05,2.24,3.27,.06,'in_glass')
                for s,e in((p+.05,m-.004),(m+.004,q-.05)):
                    for r in((s,s+.07,.01,2.14),(e-.07,e,.01,2.14),(s+.07,e-.07,.01,.14),(s+.07,e-.07,2.05,2.14)):b.box(r[0],r[1],.035,.09,r[2],r[3],'tt_alu')
                    q4(b,s+.07,e-.07,.14,2.05,.06,'in_glass')
                for hx in(m-.11,m+.11):b.box(hx-.013,hx+.013,-.03,-.01,.85,1.45,'tt_inox');b.box(hx-.013,hx+.013,-.01,.035,1.38,1.42,'tt_inox','sn');b.box(hx-.013,hx+.013,-.01,.035,.88,.92,'tt_inox','sn')
                q4(b,m-.86,m+.86,2.30,2.66,.02,'ins_tingtao_south_ercengfx',UV);b.box(m-.86,m+.86,.022,.03,2.30,2.66,'tt_print','s')
            else:q4(b,p+.05,q-.05,.10,3.27,.06,'in_glass');b.box(p,q,.03,.10,0,.10,fr,'bwe');b.box(p,q,.035,.095,1.05,1.09,fr,'we') if k==0 else q4(b,(p+q)/2-.38,(p+q)/2+.38,2.02,2.42,.045,'ins_tingtao_south_yinliao',UV)
        # what is behind: a lit passage closed with plain doors
        c=PN[1]+.3;D=2.8;floor(b,a,c,YN,YN+D,.0,-YN);b.face([(a,0,3.2),(a,D,3.2),(c,D,3.2),(c,0,3.2)],'tt_white') if 0 else b.face([(a,.10,3.4),(a,D,3.4),(c,D,3.4),(c,.10,3.4)],'tt_white');q4(b,a,c,0,3.4,D,'tt_hall');b.face([(a,0,0),(a,D,0),(a,D,3.4),(a,0,3.4)],'tt_hall');b.face([(c-.0,D,0),(c-.0,0,0),(c-.0,0,3.4),(c-.0,D,3.4)],'tt_hall')
        for x in(a+1.4,a+4.0):b.box(x-.6,x+.6,D-.05,D,0,2.1,'tt_door','nb');b.box(x-.006,x+.006,D-.055,D-.05,0,2.1,'tt_black','n');b.box(x-.12,x-.10,D-.09,D-.05,.95,1.10,'tt_inox','n');b.box(x+.10,x+.12,D-.09,D-.05,.95,1.10,'tt_inox','n')
        for x in(a+1.6,a+4.4):b.box(x-.3,x+.3,1.2,1.8,3.37,3.40,'tt_panel','t')
        R.lamp((a+3,YN+1.5,3.3),22,(3.,.8),4500,'area')
def floor(b,x0,x1,y0,y1,z=0,off=0):
    P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];b.face([(x,y+off,z) for x,y in P],FLOOR,[((x-10.17)/3,(y-5.45)/3) for x,y in P])
def ends(R,b):
    ys=[YN*i/16 for i in range(17)]
    # west wall with the painting [12 01 16 05 10]
    with b.at(XW,0,0,90):
        b.fill([(0,0,.0),(YN,0,.0)]+[(y,0,zc(y)) for y in ys[::-1]],'tt_wall');Z=[1.95,2.85,3.75,4.65,5.55]
        for k in range(1,13):x=1.2*k+.1;q4(b,x-.006,x+.006,.95,zc(x)-.01,-.003,'tt_joint')
        lines(b,(),Z,0,YN,0,0);lines(b,(),(6.45,),3.4,12.4,0,0)
        b.box(0,YN,-.12,0,0,.93,GRAN,'nbwe');b.box(0,YN,-.15,0,.93,.97,GRAN,'nbwe')
        a,c,z0,z1=2.45,14.05,2.05,4.25;w=.075
        for k in range(3):q4(b,a+(c-a)*k/3,a+(c-a)*(k+1)/3,z0,z1,-.05,f'ins_tingtao_south_paint{k+1}',UV)
        for r in((a-w,c+w,z0-w,z0),(a-w,c+w,z1,z1+w),(a-w,a,z0,z1),(c,c+w,z0,z1)):b.box(r[0],r[1],-.085,0,r[2],r[3],'tt_gold','n')
        q4(b,14.55,15.15,2.30,2.68,-.012,'ins_tingtao_south_xishou',UV);b.box(14.55,15.15,-.011,0,2.30,2.68,'tt_white','ns')
    # east wall: dark marble segment arch round a white field with the LED screen, clock above, granite base with a flower trough [06 02 01]
    with b.at(XE,0,0,-90):
        P=lambda y0,y1:(-y1,-y0);c0=-7.9;hw=3.45;fw=.46;zs,cr=3.82,4.50
        ao=arch(c0-hw,c0+hw,1.08,zs,18,cr-zs);ai=arch(c0-hw+fw,c0+hw-fw,1.08,zs-.10,18,cr-zs-.08)
        b.fill([(-y,0,0) for y in(YN,0)]+[(-y,0,zc(y)) for y in ys],'tt_wall',[[(x,0,z) for x,z in ai]])
        n=len(ao);z=[(x,-.16,q) for x,q in ao];zi=[(x,-.16,q) for x,q in ai];am=[(x*.5+u*.5,q*.5+w*.5) for (x,q),(u,w) in zip(ao,ai)]
        for i in range(1,n):
            j=(i+1)%n;o,p,s,t=ao[i],ao[j],ai[i],ai[j];mo,mp=am[i],am[j]
            b.face([(o[0],-.16,o[1]),(p[0],-.16,p[1]),(mp[0],-.16,mp[1]),(mo[0],-.16,mo[1])][::-1],MARB);b.face([(o[0],0,o[1]),(p[0],0,p[1]),(p[0],-.16,p[1]),(o[0],-.16,o[1])][::-1],MARB)
            b.face([(mo[0],-.16,mo[1]),(mp[0],-.16,mp[1]),(mp[0],-.06,mp[1]),(mo[0],-.06,mo[1])][::-1],MARB);b.face([(mo[0],-.06,mo[1]),(mp[0],-.06,mp[1]),(t[0],-.06,t[1]),(s[0],-.06,s[1])][::-1],MARB);b.face([(s[0],-.06,s[1]),(t[0],-.06,t[1]),(t[0],.35,t[1]),(s[0],.35,s[1])][::-1],MARB)
        b.fill([(x,.35,q) for x,q in ai],'tt_white')
        L,H=4.36,1.24;b.box(c0-L/2,c0+L/2,.24,.35,2.25,2.25+H,'tt_black','n');q4(b,c0-L/2+.06,c0+L/2-.06,2.31,2.19+H,.236,'tt_led')
        for k in range(1,28):x=c0-L/2+.06+(L-.12)*k/28;q4(b,x-.002,x+.002,2.31,2.19+H,.233,'tt_ledg')
        for k in range(1,8):zq=2.31+(H-.12)*k/8;q4(b,c0-L/2+.06,c0+L/2-.06,zq-.002,zq+.002,.2325,'tt_ledg')
        b.box(c0-.21,c0+.21,.29,.35,3.58,3.95,'tt_black','n');q4(b,c0-.165,c0+.165,3.62,3.91,.287,'tt_white')
        for a,l in((-50,.075),(65,.11)):t=math.radians(a);d=(math.sin(t),math.cos(t));w=.006;b.face([(c0-d[1]*w,.285,3.765+d[0]*w),(c0+d[1]*w,.285,3.765-d[0]*w),(c0+d[1]*w+d[0]*l,.285,3.765-d[0]*w+d[1]*l),(c0-d[1]*w+d[0]*l,.285,3.765+d[0]*w+d[1]*l)],'tt_black')
        for k in range(12):t=k*math.pi/6;x,zq=c0+.125*math.sin(t),3.765+.125*math.cos(t);q4(b,x-.005,x+.005,zq-.012,zq+.012,.2855,'tt_black')
        # base, trough
        b.box(-YN,-.0,-.12,0,0,1.02,GRAN,'nbtwe');b.face([(-YN,-.15,1.06),(0,-.15,1.06),(0,0,1.06),(-YN,0,1.06)],GRAN);q4(b,-YN,0,1.02,1.06,-.15,GRAN);b.face([(-YN,-.12,1.02),(-YN,-.15,1.02),(0,-.15,1.02),(0,-.12,1.02)],GRAN)
        b.face([(c0-hw+fw,0,1.08),(c0+hw-fw,0,1.08),(c0+hw-fw,.35,1.08),(c0-hw+fw,.35,1.08)],'tt_soil')
        # panels .8 x 1.2, half-bond [06 01]
        ab=lambda x:max([q for (u,q),(v,_) in zip(ao[2:],ao[3:]) if min(u,v)-.21<=x<=max(u,v)+.21] or [1.06])
        Z=[1.06,2.0,3.2,4.4,5.6,7.2]
        for r in range(5):
            for k in range(21):
                x=-.8*k-(.4 if r%2 else 0)
                if not -YN+.1<x<-.1:continue
                lo=Z[r];hi=min(Z[r+1],zc(-x)-.01)
                if abs(x-c0)<hw+.02:lo=max(lo,ab(x)+.02)
                if hi>lo:q4(b,x-.006,x+.006,lo,hi,-.003,'tt_joint')
        for zq in Z[1:5]:
            if zq<cr:
                w=hw if zq<zs else 1.35 if zq>4.3 else hw
                for a,c in((-YN,c0-w-.0),(c0+w,0)):q4(b,a,c,zq-.006,zq+.006,-.003,'tt_joint')
            else:q4(b,-YN,0,zq-.006,zq+.006,-.003,'tt_joint')
        q4(b,-3.45,-2.85,2.72,2.985,-.014,'ins_tingtao_south_video',UV);b.box(-3.45,-2.85,-.013,0,2.72,2.985,'tt_white','ns')
        b.box(-13.9,-12.9,-.30,-.18,1.32,1.94,'tt_black');b.box(-13.45,-13.35,-.26,-.20,.03,1.32,'tt_grey','bt');b.box(-13.75,-13.05,-.45,-.15,0,.03,'tt_grey','b')     # flat screen on a stand north of the arch [02]
def roof(R,b):
    N=20;y=[YN*i/N for i in range(N+1)];e=XW,XE
    for p,q in zip(y,y[1:]):b.face([(e[0],q,zc(q)),(e[1],q,zc(q)),(e[1],p,zc(p)),(e[0],p,zc(p))],DECK,[(x,v) for x,v in((e[0],q),(e[1],q),(e[1],p),(e[0],p))])
    # purlins, rafters over the piers, rods, pipes: all white
    for k in range(1,11):v=YN*k/11;z=zc(v);b.box(e[0],e[1],v-.022,v+.022,z-.11,z-.005,'tt_steel','twe')
    G=[YN*i/8 for i in range(9)]
    for x in PIERS:
        for p,q in zip(G,G[1:]):
            a,c=zc(p)-.17,zc(q)-.17;h=.34;f=lambda x0,x1,s0,s1:[b.face(F,'tt_steel') for F in([(x0,q,c-s0),(x0,p,a-s0),(x0,p,a-s1),(x0,q,c-s1)][::-1],[(x1,p,a-s0),(x1,q,c-s0),(x1,q,c-s1),(x1,p,a-s1)][::-1],[(x0,q,c-s1),(x1,q,c-s1),(x1,p,a-s1),(x0,p,a-s1)],[(x0,p,a-s0),(x1,p,a-s0),(x1,q,c-s0),(x0,q,c-s0)])]
            f(x-.006,x+.006,.015,h-.015);f(x-.10,x+.10,h-.015,h)
    B_=[XW]+PIERS+[XE]
    for i in range(7):                                                                                                 # flat-bar bracing in the end and middle bays, light truss rods [02]
        a,c=B_[i],B_[i+1]
        for s in(0,1):
            p,q=(a,.3),(c,YN/2);p,q=(p,q) if s==0 else ((a,YN/2),(c,YN-.3))
            if i%2==0:b.tube((p[0],p[1],zc(p[1])-.20),(q[0],q[1],zc(q[1])-.20),.014,'tt_pipe',5);b.tube((q[0],p[1],zc(p[1])-.20),(p[0],q[1],zc(q[1])-.20),.014,'tt_pipe',5)
        for v in(2.6,5.3,10.5,13.2):b.tube((a+.1,v,zc(v)-.50),(c-.1,v,zc(v)-.50),.012,'tt_pipe',5)
    for i in range(7):                                                                                                 # pairs of slotted struts and thin hangers between the rafters [03 04]
        for t in(.33,.67):
            x=B_[i]+(B_[i+1]-B_[i])*t
            for p,q in zip(G,G[1:]):
                for d in(-.045,.045):b.face([(x+d-.02,p,zc(p)-.125),(x+d+.02,p,zc(p)-.125),(x+d+.02,q,zc(q)-.125),(x+d-.02,q,zc(q)-.125)][::-1],'tt_steel')
            for v in(1.9,5.6,9.3,13.1):b.tube((x,v,zc(v)-.12),(x,v,zc(v)-.60),.005,'tt_pipe',3)
    for v,r,d in((3.7,.030,.58),(7.6,.045,.62),(12.1,.030,.58),(1.1,.022,.52),(14.7,.022,.52)):b.tube((XW,v,zc(v)-d),(XE,v,zc(v)-d),r,'tt_pipe',7)
    for k in range(13):                                                                                                 # sprinkler branches
        x=XW+1.9+3.2*k
        for p,q in((3.7,7.6),(7.6,12.1)):b.tube((x,p,zc(p)-.56),(x,q,zc(q)-.56),.013,'tt_pipe',5)
def trays(R,b):
    """tray return in the south-west corner [05 02 07]"""
    b.box(X(.75),X(5.85),.16,.80,0,.80,'tt_inox','bts');b.box(X(.72),X(5.88),.13,.84,.80,.84,'tt_inox','b')
    for k in range(1,6):x=X(.75+.85*k);b.box(x-.005,x+.005,.80,.803,.08,.78,'tt_inoxd','s')
    for k in range(4):b.tube((X(.9),.90+.08*k,.76),(X(5.7),.90+.08*k,.76),.012,'tt_inox',6)
    for k in range(5):x=X(1.0+1.15*k);b.box(x-.012,x+.012,.82,1.17,.735,.748,'tt_inox')
    for k in range(3):                                                                                               # racks with bowls and plates
        x=X(1.5+1.5*k);b.box(x-.30,x+.30,.20,.62,.84,.95,'tt_inoxd','b')
        for j in range(3):
            for h in range(3):b.lathe([(.055,.95+.035*h),(.09,1.0+.035*h),(.082,1.0+.035*h),(.05,.96+.035*h)],'tt_plate',12,x-.19+.19*j,.41)
    # sign on a light frame: one board to the east, one along the counter
    for x,y in((X(6.05),.35),(X(6.05),1.55),(X(3.65),1.55)):b.box(x-.02,x+.02,y-.02,y+.02,0,2.22,'tt_alu','b')
    b.box(X(6.05)-.015,X(6.05)+.015,.37,1.53,1.86,2.20,'tt_white');b.face([(X(6.05)+.018,.40,1.90),(X(6.05)+.018,1.50,1.90),(X(6.05)+.018,1.50,2.11),(X(6.05)+.018,.40,2.11)],'ins_tingtao_south_shoucan',UV)
    b.box(X(3.67),X(6.03),1.535,1.565,1.86,2.20,'tt_white')
    # planter with a glass screen between the return and the tables [07]
    x0,x1,y=XW+.16,X(2.6),2.9
    b.box(x0,x1,y-.16,y+.16,0,.62,'tt_white','btw');b.box(x0,x1,y-.13,y+.13,.55,.56,'tt_soil','bnsew')
    for r in((x0,x1,y-.16,y-.13),(x0,x1,y+.13,y+.16),(x1-.03,x1,y-.13,y+.13)):b.face([(r[0],r[2],.62),(r[1],r[2],.62),(r[1],r[3],.62),(r[0],r[3],.62)],'tt_white')
    b.box(x0+.03,x1-.03,y-.13,y-.129,.55,.62,'tt_white','btsew');b.box(x0+.03,x1-.03,y+.129,y+.13,.55,.62,'tt_white','btnew');b.box(x0,x1+.02,y-.20,y+.20,0,.08,'tt_acg','bw')
    b.box(x1-.05,x1+.03,y-.04,y+.04,.62,1.75,'tt_acg','b');b.box(x0,x1-.05,y-.012,y+.012,.80,1.42,'in_glass','w')
# ---- lamps on a lattice of flat-topped hexagons, 1.55 m along the hall, 1.79 across. Letters: W white, B blue, S small, H half open, 0 1 2 bars at 0 60 120 degrees.
# columns -3..7 as photographed in 03 (2024); west of them fitted cell by cell to 04 and 02 (2025, both cameras solved); east of column 7 after the clusters in 02, 01, 11
CELL={(-1,-1):'W',(0,0):'B',(1,-1):'W',(2,0):'B',(3,-1):'W',(3,0):'H',(1,0):'S',(-1,0):'W',(0,1):'W',(1,1):'B',(2,1):'W',(0,2):'W',(0,3):'W',(-1,1):'H',(-1,2):'S',(1,2):'S',(2,2):'H',(2,3):'S',(3,2):'S',(3,1):'W',(4,1):'B',(5,1):'W',(5,2):'B',(6,2):'B',(7,3):'1',
 (-3,1):'W',(-3,2):'H',(-2,3):'W',(0,-2):'W',(2,-2):'W',
 (-5,3):'B',(-5,1):'W',(-6,2):'W',(-4,0):'B',(-3,-1):'1',(-5,-2):'B',(-5,-3):'W',(-6,-1):'1',(-3,-3):'1',(-7,0):'0',(-8,1):'1',(-8,2):'W',(-8,3):'1',(-9,2):'B',(-8,-1):'W',(-9,-2):'W',
 (5,-1):'W',(6,0):'B',(6,1):'W',(5,-2):'0',(7,0):'W',(8,1):'W',(8,0):'W',(8,2):'B',(9,1):'B',(9,2):'W',(10,1):'W',(10,0):'0',(9,-1):'W',(8,-1):'B',(11,0):'B',(11,1):'W',(11,2):'W',(10,3):'0',(12,2):'B',(12,-1):'W',(13,-1):'0',(13,0):'W',(12,-2):'B',(9,-2):'1',(13,2):'2',(12,1):'W'}
def lamps(R):
    Z=5.10;bins={}
    for (a,j),k in CELL.items():
        x,y=X(20.45)+1.55*a,5.95+1.79*j+(.895 if a%2 else 0);x,y=(x-.8,y+.3) if a<=-3 else (x,y);n={'W':'ringw','B':'ringb','S':'rings','H':'ringh'}.get(k,'hatch');R.put(n,x,y,Z,60*int(k) if n=='hatch' else (60*((a*7+j)%6) if k=='H' else 0))
        bins.setdefault((int((x-XW)//5.3),int(y//5.3)),[]).append((x,y,.6 if k=='S' else 1.))
    for L in bins.values():w=sum(q[2] for q in L);x=sum(q[0]*q[2] for q in L)/w;y=sum(q[1]*q[2] for q in L)/w;R.lamp((x,y,Z-.03),30*w,(3.4,3.0),5600,'area')
    for k in range(7):R.lamp((XW+3+6.03*k,YN/2,Z+.30),13,(4.,8.),5600,'area',(0,0,1))
    for k in range(14):
        for y in(2.2,5.9,9.6,13.3):R.put('can',XW+1.6+3.0*k,y+(.5 if k%2 else 0),zc(y)-.75)
def build():
    R=Room('tingtao_south','听涛园',spawn=(0,1.6,0,0))
    b=B('floor');floor(b,XW,XE,0,YN);b.face([(X(6.92),-.12,0),(X(11.92),-.12,0),(X(11.92),0,0),(X(6.92),0,0)],FLOOR,[((x-10.17)/3,(y-5.45)/3) for x,y in((X(6.92),-.12),(X(11.92),-.12),(X(11.92),0),(X(6.92),0))]);b.face([(X(30.95),-.12,0),(X(35.95),-.12,0),(X(35.95),0,0),(X(30.95),0,0)],FLOOR);b.face([(X(6.7),YN,0),(XE,YN,0),(XE,YN+.35,0),(X(6.7),YN+.35,0)],TILE);R.add(b)
    for f in(south,north,ends,roof,trays):b=B(f.__name__);f(R,b);R.add(b)
    b=B('signs')
    for u,y in((15.5,13.6),(27.4,13.6),(38.,13.6),(6.6,13.0),(9.6,2.3),(17.2,1.7),(29.6,1.7),(39.4,1.9)):exitsign(b,X(u),y,4.28,0,zc(y)-.1)
    # small things: conduits down the piers, sockets, the blue plate [05], extinguisher boxes
    for i,x in enumerate(PIERS):
        b.box(x+.20,x+.23,.25,.27,.12,ZW+.1,'tt_pipe','tb');b.box(x+.12,x+.21,.25,.262,.30,.39,'tt_white','s');b.box(x-.24,x-.21,YN-.27,YN-.25,2.95,ZW+.1,'tt_pipe','b')
        if i in(1,4):b.box(x-.26,x+.10,.25,.43,.02,.66,'tt_red','s');b.box(x-.22,x+.06,.43,.434,.10,.58,'tt_white','s')
    b.box(X(18.3)-.09,X(18.3)+.09,.25,.256,1.95,2.17,'tt_blue','s');b.box(X(18.3)-.05,X(18.3)+.05,.256,.258,2.01,2.11,'tt_white','s')
    R.add(b);lamps(R)
    # tables: long side along the hall as on ordinary days [14 16 02 04], aisles at the door, in the middle and in the east
    for j,y in enumerate((2.95,4.9,6.85,10.0,11.95)):
        for u in(2.9,4.65,6.4,8.15,12.35,14.1,15.85,17.6,19.35,22.55,24.3,26.05,27.8,29.55,32.7,34.45,36.2,37.95):
            if j==0 and u<6:continue
            R.put('tableset',X(u),y,0,0 if (j+int(u*4))%3 else 180)
    for u in(18.3,24.3,36.5):R.put('ac',X(u)+(-.62 if u<30 else .62),.36)
    R.put('cabinet',XW+.45,14.85,0,-90);R.put('fan',PIERS[0]-.12,.25,2.48,8)
    for x in PIERS:R.put('sconce',x,.25,2.70)
    for u in(1.5,3.2,5.2,13.4,15.0,17.2,19.4,21.1,23.2,25.4,27.4,29.3,37.6,39.4,41.3):R.put('plant',X(u),-.10,.87,u*77)
    for k in range(6):R.put('flowp',XE+.17,5.4+k,1.08,90+180*(k%2))
    for k in range(2):R.put('flowv',XW+.7+k*.95,2.9,.56,180*k)
    for u in(5.2,4.5):R.put('bin',X(u),1.95)
    for k in range(4):R.put('outside',-17+14*k,-5.2)
    for x,q in((-16.9,180),(38.9,0),(39.,0)):R.put('outend',x,-3.35,0,q)
    R.exit(-1.05,1.05,.10,.68)
    R.view('全景',(-8.9,8.45,1.6),(6.,7.0,2.35),60);R.view('六边形灯',(10.8,1.5,1.6),(10.8,12.,3.9),68);R.view('壁画',(4.6,8.45,1.6),(-9.8,8.2,2.75),50);R.view('打饭窗口',(14.6,12.95,1.6),(4.2,15.9,1.95),55);R.view('大屏',(20.5,8.45,1.6),(32.,7.9,2.55),50);R.view('南窗',(13.6,8.45,1.6),(3.4,.2,2.2),58);R.view('收残台',(.75,3.7,1.6),(-7.2,1.0,1.75),48)
    return R
