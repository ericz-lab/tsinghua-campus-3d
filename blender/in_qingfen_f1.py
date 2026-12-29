"""清芬园一层 风味小吃: the green snack floor of the central canteen, entered through its lime lobby. Evidence: research/in_qingfen_f1.md, photos ref/in_qingfen_f1/, plan ref/qingfen/go_48.jpg, west elevation go_53.jpg.
Written in frame Q of the building (x east, y north, metres; see b_qingfen.md) and moved by OX, OY, so that the opening from the white atrium into the lobby lies in y = 0."""
from inkit import *
import random
OX,OY=-9.4,-23.46
S_='in_qingfen_f1_'
kit.SIZE.update({S_+'floor':2.4,S_+'lobby':1.2,S_+'tile':.9,S_+'ply':.6,S_+'lam':1.2,**{S_+'food%d'%k:.30 for k in(1,2,3,4)}})
FLOOR,LOBBY,TILE,PLY,LAM=(S_+q for q in('floor','lobby','tile','ply','lam'));INOX='qf1_inox'
PLAIN.update(in_glass=((.10,.14,.13),.04,0),qf1_front=((.27,.27,.265),.26,.88),qf1_inox=((.36,.36,.355),.27,.88),qf1_net=((.075,.088,.11),.9,0),qf1_atr=((.02,.075,.27),.5,0),qf1_belt=((.45,.012,.03),.6,0),
  qf1_wall=((.73,.72,.69),.85,0),qf1_ceil=((.62,.61,.58),.9,0),qf1_white=((.80,.79,.77),.45,0),qf1_lime=((.30,.53,.012),.5,0),qf1_col=((.25,.45,.020),.12,0),qf1_pale=((.36,.60,.43),.15,0),qf1_post=((.55,.66,.54),.35,0),
  qf1_duct=((.013,.017,.030),.8,0),qf1_pipe=((.42,.42,.41),.45,.2),qf1_ins=((.62,.61,.57),.7,0),qf1_rod=((.10,.10,.10),.5,.3),qf1_frame=((.020,.021,.024),.4,0),qf1_steel=((.50,.50,.49),.27,.80),qf1_steeld=((.24,.24,.24),.35,.6),qf1_grey=((.36,.37,.37),.6,0),
  qf1_black=((.012,.012,.013),.35,0),qf1_edge=((.70,.50,.26),.5,0),qf1_hole=((.10,.055,.02),.8,0),qf1_purple=((.29,.05,.26),.35,0),qf1_plate=((.33,.09,.30),.3,0),qf1_red=((.55,.025,.03),.4,0),qf1_kfl=((.42,.42,.41),.4,0),qf1_kceil=((.66,.67,.67),.3,.1),
  qf1_leaf=((.050,.125,.026),.6,0),qf1_leaf2=((.13,.24,.055),.6,0),qf1_cane=((.10,.085,.035),.6,0),qf1_board=((.012,.055,.040),.3,0),qf1_edgeg=((.035,.075,.06),.1,0),qf1_frost=((.62,.68,.68),.35,0),qf1_yel=((.70,.42,.03),.5,0),qf1_txt=((.12,.13,.45),.5,0),qf1_tray=((.022,.021,.022),.4,0),
  qf1_f1=((.23,.065,.018),.5,0),qf1_f2=((.07,.22,.02),.5,0),qf1_f3=((.45,.21,.02),.5,0),qf1_f4=((.55,.50,.38),.6,0),qf1_blue=((.10,.16,.45),.4,0),qf1_skirt=((.12,.12,.12),.5,0),qf1_wash=((.50,.52,.53),.5,0))
EMIT.update(in_sky=((.70,.84,1.),3.2),qf1_led=((1.,.97,.92),9.),qf1_dl=((1.,.96,.88),9.),qf1_scr=((.42,.46,1.),1.25),qf1_exit=((.10,1.,.32),2.4),qf1_case=((.78,.90,1.),5.),qf1_lcd=((.40,.62,.25),.6))
# lettering: name of the atlas tex/ins_qingfen_f1_*.png, u0, v0, u1, v1, width / height
U={'东':('red',0.00391,0.81641,0.19531,0.99609,1.0652),'南':('red',0.20117,0.81445,0.39258,0.99609,1.0538),'风':('red',0.39844,0.82031,0.58984,0.99609,1.0889),'味':('red',0.5957,0.81543,0.78711,0.99609,1.0595),'西':('red',0.79297,0.82422,0.98438,0.99609,1.1136),'北':('red',0.00391,0.63086,0.19531,0.80859,1.0769),'面':('red',0.20117,0.63086,0.39258,0.80859,1.0769),'食':('red',0.39844,0.62402,0.58984,0.80859,1.037),'麻':('red',0.5957,0.62598,0.78711,0.80859,1.0481),'辣':('red',0.79297,0.62695,0.98438,0.80859,1.0538),'香':('red',0.00391,0.43652,0.19531,0.61816,1.0538),'锅':('red',0.20117,0.43848,0.39258,0.61816,1.0652),'米线河粉':('red',0.39844,0.53418,0.69531,0.61816,3.5349),'套餐饭':('red',0.70117,0.53418,0.92773,0.61816,2.6977),'特色烧菜':('red',0.00391,0.34766,0.30078,0.43066,3.5765),'生煎小笼':('red',0.30664,0.34766,0.60352,0.43066,3.5765),'2':('red',0.60938,0.33496,0.69434,0.43066,0.8878),'3':('red',0.7002,0.33301,0.78516,0.43066,0.87),'4':('red',0.79102,0.33789,0.87598,0.43066,0.9158),'p0':('strip',0.00391,0.44531,0.06641,0.99219,0.2286),'p1':('strip',0.07227,0.44531,0.13477,0.99219,0.2286),'p2':('strip',0.14062,0.44531,0.20312,0.99219,0.2286),'p3':('strip',0.20898,0.44531,0.27148,0.99219,0.2286),'strip':('strip',0.00391,0.26953,0.98047,0.43359,11.9048),'g风':('green',0.00391,0.60742,0.21289,0.99219,1.0863),'g味':('green',0.21875,0.59961,0.42773,0.99219,1.0647),'g小':('green',0.43359,0.61133,0.64258,0.99219,1.0974),'g吃':('green',0.64844,0.60547,0.85742,0.99219,1.0808),'band':('green',0.00391,0.42383,0.98047,0.58789,11.9048),'exit':('green',0.00391,0.11914,0.35547,0.41211,2.4),'clean':('green',0.36133,0.11914,0.6543,0.41211,2.0),'floors':('board',0.00313,0.05833,0.37812,0.99583,0.5333),'index':('board',0.38281,0.4125,0.69531,0.99583,0.7143),'banner':('board',0.7,0.1625,0.95781,0.99583,0.4125),'dining':('small',0.00391,0.84961,0.62891,0.99609,4.2667),'smoke':('small',0.63477,0.72266,0.83008,0.99609,0.7143),'note':('small',0.00391,0.49219,0.35547,0.7168,1.5652),'hydrant':('small',0.36133,0.24805,0.55664,0.7168,0.4167),'clock':('small',0.5625,0.5918,0.6875,0.7168,1.0),'qr':('small',0.69336,0.52148,0.83984,0.7168,0.75),'index2':('extra',0.00439,0.15690,0.45264,0.99414,0.7143),'hose':('extra',0.46143,0.80013,0.58740,0.99414,0.8667),'ext':('extra',0.46143,0.59440,0.58740,0.78841,0.8667),'tray':('extra',0.59814,0.85221,0.89014,0.99414,2.7273),'notice':('extra',0.59814,0.49023,0.78271,0.83789,0.7090),'plate':('extra',0.00439,0.03190,0.45264,0.13997,5.4762),'low':('extra',0.46143,0.50846,0.58740,0.58008,2.3214),'wet':('small',0.00391,0.04688,0.19922,0.24219,1.0)}
# ================================================================== helpers
def q4(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def sg(b,k,x,z,h,y=-.005,w=None,mid=True):
    """lettering k of the sign atlases, h high, centred at x, z, facing -y"""
    a,u0,v0,u1,v1,r=U[k];w=w or h*r;b.face([(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],'ins_qingfen_f1_'+a,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
def to(b,p,q):
    """frame of a wall from p to q with the room on the right hand: x along it, -y into the room"""
    return b.at(p[0],p[1],0,math.degrees(math.atan2(q[1]-p[1],q[0]-p[0])))
def wl(b,p,q,z0,z1,m,ops=(),rev=.2,rm=None,skirt=None):
    L=math.dist(p,q)
    with to(b,p,q):
        wall(b,0,L,z0,z1,m,[rect(*o) for o in ops],0,rev,rm)
        if skirt:
            x=0
            for a,c in sorted((o[0],o[1]) for o in ops if o[2]<=.12)+[(L,L)]:
                if a-x>.02:b.box(x,a,-.012,0,0,.1,skirt,'nb')
                x=c
def rod(b,x,y,z0,z1=4.5,w=.012):b.box(x-w/2,x+w/2,y-w/2,y+w/2,z0,z1,'qf1_rod','bt')
def pipe(b,P,r,m,seg=6):
    """round bar through the points P, no end caps"""
    P=[V(p) for p in P];R=[]
    for i,p in enumerate(P):
        d=((P[min(i+1,len(P)-1)]-p).normalized()+(p-P[max(i-1,0)]).normalized());d=d.normalized() if d.length>1e-6 else V((0,0,1));s=d.cross(V((0,0,1)));s=s.normalized() if s.length>1e-3 else V((1,0,0));t=s.cross(d).normalized();R.append([p+(s*math.cos(2*math.pi*k/seg)+t*math.sin(2*math.pi*k/seg))*r for k in range(seg)])
    for A,C in zip(R,R[1:]):
        for k in range(seg):j=(k+1)%seg;b.face([A[k],C[k],C[j],A[j]],m,None,True)
def exitsign(b,x,y,z,r,arrow=1):
    """green running-man box, hung; readable from the side that r turns to (0 = seen from the south)"""
    with b.at(x,y,0,r):
        b.box(-.19,.19,-.02,.02,z,z+.15,'qf1_black');rod(b,-.15,0,z+.15);rod(b,.15,0,z+.15)
        for s in(1,-1):
            with b.at(0,0,0,0 if s>0 else 180):
                e=arrow*s;f=lambda P:b.fill([(p[0]*e,-.023,z+p[1]) for p in (P if e>0 else P[::-1])],'qf1_exit')
                f([(.05,.068),(.12,.068),(.12,.045),(.165,.076),(.12,.107),(.12,.084),(.05,.084)])                                   # arrow
                f([(-.12,.02),(-.105,.02),(-.105,.13),(-.12,.13)]);f([(-.105,.118),(-.02,.118),(-.02,.13),(-.105,.13)]);f([(-.02,.02),(-.008,.02),(-.008,.13),(-.02,.13)])      # door
                f([(-.075,.05),(-.055,.05),(-.045,.09),(-.065,.09)]);f([(-.095,.022),(-.082,.02),(-.055,.05),(-.072,.055)]);f([(-.055,.05),(-.03,.022),(-.02,.028),(-.045,.06)]);f([(-.062,.094),(-.046,.094),(-.046,.110),(-.062,.110)])
# ================================================================== furniture
def tableset(lod=1):
    """fixed set for four: cream top 1.2 x .72, plywood shells, bent black tube [02 04 05]"""
    b=B('tableset');h=.75
    pts=[]
    for cx,cy,a0 in((.345,.585,0),(-.345,.585,90),(-.345,-.585,180),(.345,-.585,270)):pts+=[(cx+.015*math.cos(math.radians(a0+k*45)),cy+.015*math.sin(math.radians(a0+k*45))) for k in range(3)]
    b.prism(pts,h-.032,h,'qf1_edge',True,True,LAM);b.box(-.05,.05,-.42,.42,h-.075,h-.033,'qf1_black','t')
    for s in(-1,1):
        for t in(-1,1):
            y=.29*t
            pipe(b,[(.0,y*.45,.70),(.05*s,y*.5,.55),(.13*s,y*.62,.40),(.26*s,y*.85,.325),(.42*s,y,.31),(.55*s,y,.29),(.605*s,y,.20),(.615*s,y,.0)],.024,'qf1_black',6)
            pipe(b,[(.60*s,y,.27),(.60*s,y,.415)],.022,'qf1_black',5);b.box(.52*s,.70*s,y-.09,y+.09,.408,.42,'qf1_black','')
            shell(b,s,y)
        pipe(b,[(.12*s,-.20,.40),(.12*s,.20,.40)],.02,'qf1_black',5)
    return b.build()
PR=[(.405,.425,.33),(.42,.437,.385),(.52,.434,.40),(.65,.428,.40),(.735,.438,.38),(.785,.475,.365),(.812,.545,.385),(.832,.655,.41),(.844,.735,.405),(.850,.785,.385),(.8535,.812,.345),(.8555,.829,.285),(.8565,.838,.20)]
def shell(b,s,y0):
    n=4;T=.013
    def P(i,k,side):
        x,z,w=PR[i];a,c=PR[max(i-1,0)],PR[min(i+1,len(PR)-1)];d=V((c[0]-a[0],0,c[1]-a[1])).normalized();u=(k/n-.5);bow=(2*u*w/.4)**2*(.018 if i>4 else .010)
        nx,nz=-d.z,d.x;t=side*T+bow;return V(((x+nx*t)*s,y0+u*w,z+nz*t))
    for i in range(len(PR)-1):
        for k in range(n):
            for side in(1,0):
                q=[P(i,k,side),P(i+1,k,side),P(i+1,k+1,side),P(i,k+1,side)];uv=[(p.y/.6,(j+(PR[i+e][0]+PR[i+e][1]))/.6) for p,e,j in zip(q,(0,1,1,0),(0,0,0,0))]
                if (side==1)==(s>0):q,uv=q[::-1],uv[::-1]
                b.face(q,PLY,uv,True)
    rim=[(i,0) for i in range(len(PR))]+[(len(PR)-1,k) for k in range(1,n+1)]+[(i,n) for i in range(len(PR)-2,-1,-1)]+[(0,k) for k in range(n-1,0,-1)]
    for (i,k),(j,l) in zip(rim,rim[1:]+rim[:1]):
        q=[P(i,k,0),P(j,l,0),P(j,l,1),P(i,k,1)];b.face(q if s<0 else q[::-1],'qf1_edge')
    for side,e in((1,.0032),(0,-.0032)):                                                                       # grip hole
        o=[]
        for k in range(12):
            a=2*math.pi*k/12;zz=.752+.024*math.sin(a);f=(zz-PR[7][1])/(PR[8][1]-PR[7][1]);x=PR[7][0]+(PR[8][0]-PR[7][0])*f;o.append(((x-side*T-e*1.0-.001*side)*s,y0+.055*math.cos(a),zz))
        b.face(o if (side==1)==(s<0) else o[::-1],'qf1_hole')
def batten(lod=1):
    b=B('batten');b.box(-.60,.60,-.035,.035,.05,.085,'qf1_white','');b.box(-.58,.58,-.032,.032,.0,.05,'qf1_led','t');b.box(-.60,-.58,-.034,.034,0,.05,'qf1_white','t');b.box(.58,.60,-.034,.034,0,.05,'qf1_white','t');return b.build()
def cassette(lod=1):
    """ceiling cassette in its grey case, hung on rods [03]"""
    b=B('cassette');o=[(.42,.30),(.30,.42),(-.30,.42),(-.42,.30),(-.42,-.30),(-.30,-.42),(.30,-.42),(.42,-.30)];b.prism(o,.04,.30,'qf1_grey',True,False);b.box(-.47,.47,-.47,.47,0,.04,'qf1_ins','')
    b.box(-.26,.26,-.26,.26,-.004,0,'qf1_steeld','t')
    for k in range(9):y=-.24+k*.06;b.box(-.25,.25,y-.009,y+.009,-.010,-.004,'qf1_ins','t')
    for a in range(4):
        with b.at(0,0,0,a*90):b.box(-.27,.27,-.40,-.335,-.004,0,'qf1_black','t');b.box(-.25,.25,-.375,-.36,-.012,-.004,'qf1_ins','t')
    for x in(-.40,.40):
        for y in(-.32,.32):b.box(x-.006,x+.006,y-.006,y+.006,.25,1.18,'qf1_rod','bt')
    return b.build()
def screen(lod=1):
    """digital menu, face to -y, leaning; z = 0 is its lower edge [01]"""
    b=B('screen');R=random.Random(4);M=Matrix.Rotation(math.radians(9),4,'X');b.push(M);b.box(-.62,.62,.0,.05,0,.70,'qf1_black','');q4(b,-.605,.605,.015,.685,-.002,'qf1_scr')
    for c in range(3):
        for k in range(13):
            x=-.56+c*.39;z=.635-k*.046;w=.13+R.random()*.10
            q4(b,x,x+w,z-.010,z+.004,-.004,'qf1_txt');q4(b,x+.27,x+.31,z-.010,z+.004,-.004,'qf1_txt')
    b.pop()
    for x in(-.3,.3):b.box(x-.012,x+.012,.02,.045,.62,2.45,'qf1_black','bt')
    return b.build()
def dome(lod=1):
    b=B('dome');b.cyl(.035,.10,.30,'qf1_white',0,0,8);b.lathe([(.0,.0),(.055,.02),(.075,.06),(.075,.07)],'qf1_black',10);b.lathe([(.078,.07),(.085,.10),(.05,.14),(0,.15)],'qf1_white',10);return b.build()
def hydrant(lod=1):
    """fire hose cabinet: red body, white door in an aluminium frame [01 04 10]"""
    b=B('hydrant');b.box(-.375,.375,0,.24,.05,1.85,'qf1_red','');b.box(-.375,.375,-.02,0,.05,1.85,'qf1_grey','n')
    q4(b,-.33,.33,.10,.62,-.022,'qf1_white');q4(b,-.33,.33,.66,1.81,-.022,'qf1_white');sg(b,'hydrant',0,1.22,1.1,-.024,.46);b.box(-.31,-.285,-.03,-.022,1.05,1.2,'qf1_black','n');return b.build()
def hydrant2(lod=1):
    """the cabinet beside the floor board: two white doors with small red signs [10]"""
    b=B('hydrant2');b.box(-.33,.33,0,.24,.05,1.85,'qf1_red','');b.box(-.33,.33,-.02,0,.05,1.85,'qf1_grey','n');q4(b,-.285,.285,.10,.66,-.022,'qf1_white');q4(b,-.285,.285,.72,1.80,-.022,'qf1_white')
    sg(b,'hose',0,1.50,.26,-.024);sg(b,'ext',0,.42,.26,-.024)
    for z in(1.12,.36):b.box(-.315,-.295,-.027,-.022,z,z+.09,'qf1_steel','n')
    return b.build()
def post(lod=1):
    """belt post [10]"""
    b=B('post');b.lathe([(.165,0),(.165,.018),(.03,.04)],'qf1_steel',18);b.cyl(.031,.03,.90,'qf1_steel',0,0,12,False);b.lathe([(.036,.88),(.036,.965),(0,.967)],'qf1_black',12);return b.build()
def bamboo(lod=1):
    """artificial bamboo beside a green column [01 04]: canes and a cloud of narrow leaves"""
    b=B('bamboo');R=random.Random(11)
    for k in range(9):
        x,y=R.uniform(-.16,.16),R.uniform(-.13,.13);P=[(x+R.uniform(-.03,.03)*j,y+R.uniform(-.02,.02)*j,.02+j*.98) for j in range(4)];pipe(b,P,.012,'qf1_cane',4)
    for k in range(1500):
        z=R.uniform(.55,3.05);r=(.15+.36*min(1,max(0,(z-.5)/1.5))**1.5*(1 if z<2.6 else 1-(z-2.6)*.9))*math.sqrt(R.random())*1.15;a=R.uniform(0,2*math.pi);p=V((r*math.cos(a),r*.8*math.sin(a),z));a+=R.uniform(-.9,.9);d=V((math.cos(a),math.sin(a),R.uniform(-1.0,.15))).normalized();s=d.cross(V((R.uniform(-.5,.5),R.uniform(-.5,.5),1))).normalized();l=R.uniform(.15,.26);w=.021
        b.face([p,p+d*l*.35+s*w,p+d*l,p+d*l*.35-s*w],R.choice(('qf1_leaf','qf1_leaf','qf1_leaf2')))
    b.box(-.26,.26,-.18,.18,0,.16,'qf1_steeld','b');return b.build()
def trayshelf(lod=1):
    """shelf with stacks of black trays to the right of the entrance [01]"""
    b=B('trayshelf');R=random.Random(2)
    for z in(.16,.46,.80,1.02):b.box(-.72,.72,-.22,.22,z,z+.025,'qf1_edge','')
    for x in(-.70,.68):
        for y in(-.21,.19):b.box(x,x+.02,y,y+.02,0,1.05,'qf1_black','b')
    for z,H_ in((.185,.23),(.485,.27),(.825,.17),(1.045,.72)):
        for k in range(3):
            x=-.46+k*.46;h=H_*(1 if z<1 else (1.,.96,.42)[k]);n=max(2,round(h/.045))
            for i in range(n):e=R.uniform(-.006,.006);b.box(x-.205+e,x+.205+e,-.17+e,.17+e,z+h*i/n,z+h*(i+.86)/n,'qf1_tray','b')
    return b.build()
def _pan(name,m,seed):
    def f(lod=1):
        b=B(name);R=random.Random(seed);X,Y,H_=.155,.115,.055
        for (x0,y0),(x1,y1) in zip([(-X,-Y),(X,-Y),(X,Y),(-X,Y)],[(X,-Y),(X,Y),(-X,Y),(-X,-Y)]):
            b.face([(x0,y0,0),(x1,y1,0),(x1,y1,H_),(x0,y0,H_)],'qf1_steel');b.face([(x0,y0,H_),(x1,y1,H_),(x1*.93,y1*.91,H_),(x0*.93,y0*.91,H_)],'qf1_steel');b.face([(x1*.93,y1*.91,.02),(x0*.93,y0*.91,.02),(x0*.93,y0*.91,H_),(x1*.93,y1*.91,H_)],'qf1_steel')
        n,k=6,5;G=[[(-.142+.284*i/n,-.103+.206*j/k,.036+(R.uniform(.008,.030) if 0<i<n and 0<j<k else 0)) for j in range(k+1)] for i in range(n+1)]
        for i in range(n):
            for j in range(k):b.face([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]],m,None,True)
        return b.build()
    return f
def bowl(lod=1):
    b=B('bowl');b.lathe([(.06,0),(.075,.012),(.135,.075),(.15,.10),(.142,.10),(.118,.066)],'qf1_white',18);b.lathe([(.1385,.074),(.1475,.092)],'qf1_blue',18);b.lathe([(.082,.016),(.100,.034)],'qf1_blue',18)
    for k in range(18):                                                                                                # painted leaves between the two bands
        a=2*math.pi*k/18;P=lambda t,z:(( .0755+.0597*(z-.012)/.063+.002)*math.cos(a+t),(.0755+.0597*(z-.012)/.063+.002)*math.sin(a+t),z);b.face([P(0,.040),P(.11,.054),P(0,.069),P(-.11,.054)],'qf1_blue')
    b.lathe([(.122,.070),(.07,.090),(0,.096)],S_+'food2',12);b.lathe([(.05,.0965),(.02,.108),(0,.110)],S_+'food4',9);return b.build()
def plates(lod=1):
    b=B('plates');P=[]
    for i in range(10):z=i*.022;P+=[(.075,z),(.125,z+.012),(.125,z+.016),(.078,z+.0215)]
    b.lathe(P+[(0,.215)],'qf1_plate',14);return b.build()
def scale(lod=1):
    """price scale, display towards the guest (-y) [06 07]"""
    b=B('scale');b.xz([(-.15,0),(.15,0),(.135,.15),(-.135,.15)],-.05,.10,'qf1_wash');b.box(-.12,.02,-.055,-.05,.045,.115,'qf1_black','n');q4(b,-.11,.01,.055,.105,-.057,'qf1_lcd');b.box(.035,.115,-.055,-.05,.03,.125,'qf1_blue','n');return b.build()
def radiator(lod=1):
    """white column radiator, 1 m [10]"""
    b=B('radiator')
    for k in range(16):x=-.5+k*.0667;b.box(x-.026,x+.026,-.05,.05,.10,.66,'qf1_white','');
    for z in(.15,.60):b.box(-.55,.56,-.018,.018,z-.018,z+.018,'qf1_white','')
    for x in(-.45,.45):b.box(x-.02,x+.02,-.03,.03,0,.11,'qf1_white','tb')
    return b.build()
def meal(lod=1):
    b=B('meal');b.box(-.20,.20,-.14,.14,0,.006,'qf1_tray','b');[b.box(*e,.006,.02,'qf1_tray','b') for e in((-.20,.20,-.14,-.13),(-.20,.20,.13,.14),(-.20,-.19,-.13,.13),(.19,.20,-.13,.13))]
    b.lathe([(.04,.007),(.05,.012),(.085,.06),(.08,.06),(.065,.04)],'qf1_plate',14,-.08,.0);b.lathe([(.066,.042),(0,.050)],S_+'food1',12,-.08,0);b.lathe([(.05,.007),(.085,.02),(.082,.022),(0,.016)],'qf1_white',14,.10,.03);b.lathe([(.05,.018),(.02,.04),(0,.042)],S_+'food2',10,.10,.03)
    for e in(0,.012):b.box(.02,.17,-.10+e,-.094+e,.007,.013,'qf1_edge','b')
    return b.build()
def downlight(lod=1):
    b=B('downlight');b.lathe([(.085,-.002),(.112,-.012),(.118,-.001)],'qf1_white',18);b.fill([(.088*math.cos(-2*math.pi*k/18),.088*math.sin(-2*math.pi*k/18),-.004) for k in range(18)],'qf1_dl');return b.build()
ITEMS=dict(hydrant2=hydrant2,post=post,tableset=tableset,batten=batten,cassette=cassette,screen=screen,dome=dome,hydrant=hydrant,bamboo=bamboo,trayshelf=trayshelf,pan1=_pan('pan1',S_+'food1',1),pan2=_pan('pan2',S_+'food2',2),pan3=_pan('pan3',S_+'food3',3),pan4=_pan('pan4',S_+'food4',4),bowl=bowl,plates=plates,scale=scale,meal=meal,radiator=radiator,downlight=downlight)
# ================================================================== room
YB=(64.4,56.8,49.3,41.75,34.15)                 # grid lines between the serving bays, north to south
LINES=(32.2,35.9,39.6,43.4,47.1,50.9,54.6,58.4,62.1)    # rows of battens, east-west [02 03]
COLS=[(x,y) for x in(8.0,15.8) for y in(34.2,41.75,49.2,56.8)]
WIN=dict(A=(54.55,55.65),B=(49.54,53.56),C=(47.31,48.57),D=(42.1,46.1),E=(37.08,41.06),F=(33.55,36.08),G=(30.12,30.83))      # west openings, from the elevation, checked with 02
HALL=[(.9,29.9),(8.3,29.9),(8.3,29.8),(16.05,29.8),(16.05,28.75),(21.05,28.75),(21.05,64.4),(14.55,64.4),(12.2,61.4),(8.15,61.4),(8.15,56.6),(.9,56.6)]
SOFF=4.5
def bay(b,R,X,Y,r,w,words=None,no=None,depth=2.5,q=4,edge=.3,food=True,strips=0,seed=0):
    """one serving window, front in the local plane y = 0 facing -y, x from 0 to w [06 07 08]"""
    rn=random.Random(seed);c,s=math.cos(math.radians(r)),math.sin(math.radians(r));W=lambda x,y:(X+c*x-s*y,Y+s*x+c*y);P=lambda n,x,y,z,rot=0:R.put(n,W(x,y)[0]+OX,W(x,y)[1]+OY,z,r+rot)
    zl,zt,x0,x1=1.73,2.80,edge,w-edge;L=(x1-x0)/q
    with b.at(X,Y,0,r):
        # kitchen behind
        dr=(x0+L*1.02,x0+L*1.02+1.0) if q==4 else None
        wall(b,x0,x1,0,2.95,TILE,[rect(dr[0],dr[1],0,2.1)] if dr else [],depth,.12,'qf1_steel')
        if dr:
            q4(b,dr[0],dr[1],0,2.1,depth+1.1,'qf1_grey');b.face([(dr[0],depth+.12,0),(dr[0],depth+1.1,0),(dr[0],depth+1.1,2.1),(dr[0],depth+.12,2.1)],'qf1_grey');b.face([(dr[1],depth+1.1,0),(dr[1],depth+.12,0),(dr[1],depth+.12,2.1),(dr[1],depth+1.1,2.1)],'qf1_grey')
            b.face([(dr[0],depth+.12,0),(dr[1],depth+.12,0),(dr[1],depth+1.1,0),(dr[0],depth+1.1,0)],'qf1_kfl');b.face([(dr[0],depth+1.1,2.1),(dr[1],depth+1.1,2.1),(dr[1],depth+.12,2.1),(dr[0],depth+.12,2.1)],'qf1_grey')
            for e in(dr[0]-.05,dr[1]):b.box(e,e+.05,depth-.02,depth,0,2.15,'qf1_steel','nb')
            b.box(dr[0]-.05,dr[1]+.05,depth-.02,depth,2.1,2.15,'qf1_steel','n')
        b.face([(x0,0,0),(x0,depth,0),(x0,depth,2.95),(x0,0,2.95)],TILE);b.face([(x1,depth,0),(x1,0,0),(x1,0,2.95),(x1,depth,2.95)],TILE)
        b.face([(x0,.0,0),(x1,.0,0),(x1,depth,0),(x0,depth,0)],'qf1_kfl');b.face([(x0,depth,2.95),(x1,depth,2.95),(x1,0,2.95),(x0,0,2.95)],'qf1_kceil')
        for k in range(1,int((x1-x0)/.3)):x=x0+k*.3;b.box(x-.006,x+.006,.12,depth,2.945,2.949,'qf1_steeld','t')
        for k in range(1 if q<4 else 3):
            x=x0+(x1-x0)*(k+.5)/(1 if q<4 else 3);b.box(x-.6,x+.6,depth*.42-.06,depth*.42+.06,2.87,2.93,'qf1_led','t')
        if q==4:   # hood over the stoves, work table, shelves with plates
            a,e=x0+2*L+.1,x1-L*.25;b.face([(a,1.35,2.0),(e,1.35,2.0),(e,1.75,2.94),(a,1.75,2.94)],INOX);b.box(a,e,1.35,depth-.02,1.93,2.0,INOX,'n');b.box(a,e,1.75,depth-.02,2.0,2.94,'qf1_steel','stbn')
            b.box(a,e,1.75,depth-.02,.1,.86,'qf1_steel','nb');b.box(a,e,1.70,depth-.02,.86,.89,'qf1_steeld','n')
            for k in range(3):b.cyl(.2,.89,1.02,'qf1_steeld',a+.5+k*.95,2.1,14,False);b.cyl(.21,1.02,1.03,'qf1_steel',a+.5+k*.95,2.1,14)
            for z in(.5,.95,1.40):b.box(x0+.15,x0+L*.9,depth-.42,depth-.04,z,z+.025,'qf1_steel','')
            for k in range(3):P('plates',x0+.40+k*.36,depth-.23,.975);P('plates',x0+.40+k*.36,depth-.23,.525)
            for xx in(x0+.15,x0+L*.9-.03):b.box(xx,xx+.03,depth-.42,depth-.39,0,1.42,'qf1_steel','b')
            sg(b,'clean',dr[1]+.42,1.42,.25,depth-.006);b.box(dr[1]+.27,dr[1]+.57,depth-.006,depth,.92,1.27,'qf1_white','nb')
        # counter
        b.box(x0,x1,-.30,.34,.77,.81,INOX,'n')
        for k in range(q):                                                                                                 # sheet steel fronts, each a little wavy
            a,e=x0+L*k+(.012 if k else 0),x0+L*(k+1)-(.012 if k<q-1 else 0);n_=7;ph=rn.uniform(0,6);f=lambda i,j:(a+(e-a)*i/n_,-.02-.004*math.sin(i*math.pi*2.3/n_+ph)*(1 if 0<i<n_ else 0)-.004*math.sin(j*math.pi/3),.13+.64*j/3)
            for i in range(n_):
                for j in range(3):b.face([f(i,j),f(i+1,j),f(i+1,j+1),f(i,j+1)],'qf1_front',None,True)
        for k in(1,2,3)[:q-1]:b.face([(x0+L*k-.012,-.016,.13),(x0+L*k+.012,-.016,.13),(x0+L*k+.012,-.016,.77),(x0+L*k-.012,-.016,.77)],'qf1_black')
        b.face([(x0,.34,.13),(x0,-.02,.13),(x0,-.02,.77),(x0,.34,.77)],'qf1_front');b.face([(x1,-.02,.13),(x1,.34,.13),(x1,.34,.77),(x1,-.02,.77)],'qf1_front')
        for k in range(q+1):
            x=min(max(x0+L*k,x0+.05),x1-.05)
            for e in(-.05,.05):b.box(x+e-.018,x+e+.018,.0,.036,0,.13,'qf1_steel','tb') if x0<x+e<x1 else None
        # display case
        b.face([(x0,-.02,.815),(x1,-.02,.815),(x1,.12,1.19),(x0,.12,1.19)],'in_glass');b.box(x0,x1,.10,.44,1.20,1.25,INOX,'');b.box(x0+.05,x1-.05,.14,.17,1.185,1.198,'qf1_case','t')
        for k in range(q+1):
            for e in((-.05,.05) if 0<k<q else (.03,) if k==0 else (-.03,)):x=x0+L*k+e;b.tube((x,-.03,.81),(x,.11,1.21),.011,'qf1_steel',5);b.box(x-.012,x+.012,.40,.424,.80,1.20,'qf1_steel','tb')
        b.box(x0,x1,.34,.80,.76,.80,'qf1_steel','');b.box(x0,x1,.42,.80,.10,.76,'qf1_steeld','tb')
        if food:
            for k in range(q):
                a=x0+L*k+.10;m=max(1,int((L-.2)/.335))
                if food=='mix' and k==0:
                    for i in range(4):P('bowl',a+.19+i*.355,.18,.812)
                    for i in range(3):P('pan2',a+.2+i*.36,.52,.802)
                    continue
                for i in range(m):
                    for j in range(2):P('pan%d'%rn.choice((1,1,2,3,3,4)),a+.17+i*(L-.2)/m,.13+j*.25,.812,0 if j else 180)
            for k in range(q):P('scale',x0+L*(k+(.72 if k<q-1 else .35)),.27,1.25)
            if q==4:
                for k in(1.55,2.4,3.6):P('plates',x0+L*k,.60,.80);P('plates',x0+L*k+.28,.60,.80)
        # steel frame with glass above the opening
        b.box(x0,x1,-.03,.09,zl-.10,zl,INOX,'');b.box(x0,x1,-.03,.09,zt,zt+.08,INOX,'')
        for k in range(q+1):x=min(max(x0+L*k,x0+.03),x1-.03);b.box(x-.03,x+.03,-.025,.085,zl,zt,'qf1_steel','tb')
        for k in range(q):q4(b,x0+L*k+.03,x0+L*(k+1)-.03,zl,zt,.03,'in_glass')
        q4(b,0,w,zt+.08,SOFF,-.03,'qf1_wall')
        # paper price strips on their wire
        if strips:
            b.box(x0+.03,x1-.03,.004,.008,zl+.245,zl+.251,'qf1_black','')
            for k in range(q):
                m=strips[k];X_=[(i+.5)/m for i in range(m)] if isinstance(m,int) else [a+(c-a)*(i+.5)/n for a,c,n in m for i in range(n)]
                for i,f in enumerate(X_):x=x0+L*k+.12+(L-.24)*f;sg(b,'p%d'%((i+k) % 2 if k<2 else 2+i%2),x,zl+.135,.215,.0)
        if words:
            for t,x,z,h in words:sg(b,t,x0+L*x,z,h,.022)
        if no:sg(b,no,x0+2*L,zl-.01,.15,-.036)
def big(t):return [(c,x,2.35,.30) for c,x in zip(t,(1.2,1.66,2.19,2.69))]
def pier(b,y,h=.36):
    """white tiled pier between two bays, running back into the kitchen wall"""
    b.box(20.93,21.12,y-h/2,y+h/2,0,2.91,TILE,'be');b.box(20.915,20.93,y-h/2-.0,y+h/2,0,.12,'qf1_steel','be')
def win(b,y0,y1,lights,top,box=False):
    """dark window from the floor to 3.32 m, top light, casements with two thin bars, low fixed light; b in the frame of the west wall (x = north) [02 03]"""
    z0,z1,za,zb=.10,3.32,.92,2.70;d=.16 if not box else .82;f=.065 if not box else .045
    if box:
        for e,rv in((y0,0),(y1,1)):
            q=[(e,.45,z0),(e,d,z0),(e,d,z1),(e,.45,z1)];b.face(q[::-1] if rv else q,'in_sky')
            for z in(z0,za,1.75,zb,z1-.05):b.box(e-.02 if rv else e,e if rv else e+.02,.45,d,z,z+.05,'qf1_frame','')
            b.box(e-.03 if rv else e,e if rv else e+.03,.42,.48,z0,z1,'qf1_frame','')
    b.face([(y0,d,z0),(y1,d,z0),(y1,d,z1),(y0,d,z1)],'in_sky');fr=lambda x0,x1,a,c,dd=.07:b.box(x0,x1,d-dd,d-.002,a,c,'qf1_frame','n')
    for x in(y0,y1-f):fr(x,x+f,z0,z1)
    for z in(z0,z1-f):fr(y0,y1,z,z+f)
    fr(y0,y1,zb,zb+f*1.2,.075);fr(y0,y1,za-f/2,za+f/2,.073) if not box else None
    for k in range(1,top):x=y0+(y1-y0)*k/top;fr(x-f/2,x+f/2,zb,z1)
    for k in range(1,lights):x=y0+(y1-y0)*k/lights;w=f*(1.1 if not box else .5);fr(x-w,x+w,z0 if box or k%2==0 else za,zb,.08)
    for k in range(lights):
        a,c=y0+(y1-y0)*k/lights,y0+(y1-y0)*(k+1)/lights
        if box:
            for z in(.95,1.78):fr(a,c,z,z+.035,.04)
        else:
            for x in(a+f*.9,c-f*.9-.045):fr(x,x+.045,za,zb,.095)                                                 # leaf frames
            fr(a,c,za+f/2,za+f/2+.06,.095);fr(a,c,zb-.06,zb,.095)
            q4(b,a+f*.9+.045,c-f*.9-.045,2.12,zb-.06,d-.034,'qf1_net')
            for z in(1.48,2.10):fr(a,c,z,z+.022,.03)
def ceiling(b,R):
    b.fill([(x,y,SOFF) for x,y in HALL][::-1],'qf1_ceil')
    for x in(8.0,15.8):b.box(x-.2,x+.2,29.8,61.4 if x<9 else 64.4,3.92,SOFF,'qf1_ceil','tns')
    b.box(.9,1.35,29.9,56.6,3.92,SOFF,'qf1_ceil','twns')
    for y in(34.2,41.75,49.2,56.8):b.box(.9 if y<56 else 8.15,21.05,y-.2,y+.2,3.88,SOFF,'qf1_ceil','tew')
    for y in(30.6,37.95,45.45,53.0,60.6):b.box(.9 if y<56 else 8.15,21.05,y-.13,y+.13,4.12,SOFF,'qf1_ceil','tew')
    for x in(4.6,11.9,18.6):
        for a,c in zip((29.9,34.4,41.95,49.4,57.0),(34.0,41.55,49.0,56.6,64.4)):
            if x<8 and a>56:continue
            b.box(x-.12,x+.12,a,min(c,61.4) if x<12 else c,4.16,SOFF,'qf1_ceil','tns')
    def duct(x0,x1,y0,y1,z0,z1,vents=()):
        b.box(x0,x1,y0,y1,z0,z1,'qf1_duct','');L=max(x1-x0,y1-y0);n=int(L/1.25)
        for k in range(1,n):
            t=k*L/n
            if x1-x0>y1-y0:b.box(x0+t-.018,x0+t+.018,y0-.012,y1+.012,z0-.012,z1+.012,'qf1_duct','')
            else:b.box(x0-.012,x1+.012,y0+t-.018,y0+t+.018,z0-.012,z1+.012,'qf1_duct','')
        for x,y in vents:
            b.box(x-.2,x+.2,y-.12,y+.12,z0-.05,z0,'qf1_white','t')
            for j in range(4):b.box(x-.18,x+.18,y-.09+j*.05,y-.07+j*.05,z0-.053,z0-.05,'qf1_steeld','t')
        for k in range(int(L/2.5)+1):
            t=min(L-.1,.4+k*2.5)
            for e in(0,1):rod(b,(x0+t) if x1-x0>y1-y0 else (x0-.03 if e==0 else x1+.03),(y0-.03 if e==0 else y1+.03) if x1-x0>y1-y0 else y0+t,z0-.03)
    duct(2.35,3.25,30.6,56.0,3.36,3.80)                                                        # trunk along the windows [02 03]
    for y,xa in((30.95,20.4),(36.5,20.0),(42.75,20.0),(47.75,20.0),(55.35,18.4),(59.3,18.4)):duct(3.25 if y<57 else 8.6,xa,y-(.42 if y<31 else .32),y+(.42 if y<31 else .32),3.30 if y<31 else 3.42,3.80 if y<31 else 3.72,[(6.4 if y<57 else 10.5,y),(13.2,y)])
    duct(18.4,19.9,49.6,63.9,3.40,3.84)                                                        # big duct before windows 4 and 5 [08]
    # battens on their trays
    for y in LINES:
        xs=[2.1+2.5*k for k in range(8)]
        if y>57:xs=[x for x in xs if x>(8.8 if y<61 else 13.6)]
        if y<33:xs=[4.6,9.6,12.1,14.6,17.1,19.6]
        for x in xs:R.put('batten',x+OX,y+OY,3.10)
        a,c=xs[0]-.6,xs[-1]+.6;b.box(a,c,y-.03,y+.03,3.19,3.235,'qf1_ins','')
        for k in range(int((c-a)/2.5)+1):rod(b,a+.05+k*2.5,y,3.235)
        n=2 if c-a>9 else 1
        for k in range(n):l=(c-a)/n;R.lamp((a+l*(k+.5)+OX,y+OY,3.07),l*11.5,(l*.92,.10),5900,'area')
    R.put('batten',18.4+OX,30.0+OY,3.10);b.box(17.8,19.0,29.97,30.03,3.19,3.235,'qf1_ins','');rod(b,17.9,30.0,3.235);rod(b,18.9,30.0,3.235);R.lamp((18.4+OX,30.0+OY,3.07),30,(1.2,.10),5900,'area')
    # pipes: sprinkler mains and branches, insulated pairs to the cassettes
    for x,r in((5.0,.055),(12.9,.055),(17.4,.04)):
        y1=56.4 if x<8 else 64.2;pipe(b,[(x,30.0 if x<16 else 29.0,3.80),(x,y1,3.80)],r,'qf1_pipe',6)
        for k in range(int((y1-30)/2.5)):rod(b,x,30.9+k*2.5,3.84)
    for y in LINES:
        x0,x1=(1.0,20.8) if y<56 else (8.3 if y<61 else 14.8,20.8);pipe(b,[(x0,y+.62,3.30),(x1,y+.62,3.30)],.021,'qf1_pipe',5)
        for k in range(int((x1-x0)/3.0)+1):
            x=x0+.5+k*3.0;rod(b,x,y+.62,3.32)
            if k%2:b.tube((x+.6,y+.62,3.30),(x+.6,y+.62,3.18),.012,'qf1_steel',5);b.box(x+.575,x+.625,y+.595,y+.645,3.17,3.185,'qf1_steel','')
    for y in(33.9,37.8,41.45,45.3,49.05,52.8,56.4,60.3):
        if y>56:X=(11.5,17.0) if y<61 else (17.0,)
        else:X=(6.5,11.5,17.0) if y not in(33.9,) else (11.4,17.6)
        for x in X:R.put('cassette',x+OX,y+OY,3.32)
        x0,x1=(3.4 if y<56 else 8.5),20.6
        for e,z,r in((.62,3.60,.045),(.80,3.66,.034)):
            pipe(b,[(x0,y+e,z),(x1,y+e,z)],r,'qf1_ins',6)
            for x in X:pipe(b,[(x+.40,y+(.05 if r>.04 else .2),3.50 if r>.04 else 3.56),(x+.60+e*.2,y+(.05 if r>.04 else .2),3.50 if r>.04 else 3.56),(x+.68+e*.2,y+(.12 if r>.04 else .28),z),(x+.68+e*.2,y+e,z)],r*.75,'qf1_ins',5)
        for k in range(int((x1-x0)/2.4)+1):rod(b,x0+.3+k*2.4,y+.62,3.64);rod(b,x0+.3+k*2.4,y+.80,3.69)
    for y in(35.0,40.4,46.2,51.8,54.9):
        for x in(5.7,10.1,14.0):b.box(x-.02,x+.02,y-.02,y+.02,3.62,SOFF,'qf1_rod','t');b.box(x-.12,x+.12,y-.02,y+.02,3.60,3.64,'qf1_rod','')          # black hangers [03]
def hall(b,R):
    b.fill([(x,y,0) for x,y in HALL],FLOOR)
    # west wall: windows and two glass boxes, pilasters, clock, radiators
    y0=29.9;ops=[(a-y0,c-y0,.10,3.32) for a,c in WIN.values()]
    with to(b,(.9,y0),(.9,56.6)):
        wall(b,0,26.7,0,SOFF,'qf1_wall',[rect(*o) for o in ops],0,.45,'qf1_wall')
        for k,(a,c) in WIN.items():win(b,a-y0,c-y0,dict(A=2,B=4,C=2,D=6,E=6,F=3,G=1)[k],dict(A=1,B=4,C=1,D=3,E=3,F=3,G=1)[k],k in 'BF')
        for y in(34.2,41.58,49.05,56.4):
            w=.65 if 41<y<42 else .48 if y>49 and y<50 else .4 if y>56 else .65
            if y<35:continue
            b.box(y-y0-w/2,y-y0+w/2,-.30,0,0,SOFF,'qf1_wall','nbt')
        for y in(41.98,46.45,49.38,54.2):pipe(b,[(y-y0,-.06,0),(y-y0,-.06,SOFF)],.028,'qf1_ins',6)
        for a,c in((0,.2),(.95,3.63),(6.2,7.16),(11.18,12.18),(16.22,17.39),(18.69,19.62),(23.68,24.63),(25.77,26.7)):b.box(a,c,-.012,0,0,.10,'qf1_skirt','nb')
        b.box(46.72-y0-.21,46.72-y0+.21,-.05,0,2.42,2.84,'qf1_black','n');sg(b,'clock',46.72-y0,2.63,.36,-.053)
    for a,c in WIN.values():R.window([(.80+OX,a+.05+OY,.95),(.80+OX,c-.05+OY,.95),(.80+OX,c-.05+OY,3.28),(.80+OX,a+.05+OY,3.28)])
    rn=random.Random(8)
    for a,c in WIN.values():
        x_=.76 if (a,c) not in(WIN['B'],WIN['F']) else .10
        w=(c-a)/8;u=rn.uniform(0,1-w);b.face([(x_,a+.01,.11),(x_,c-.01,.11),(x_,c-.01,3.31),(x_,a+.01,3.31)],'ins_qingfen_f1_trees',[(u,.0),(u+w,.0),(u+w,.97),(u,.97)])
    for y in(37.8,39.05,40.3,42.95,44.2,45.45,34.2,35.45,50.3,51.55,52.8):R.put('radiator',1.03+OX,y+OY,0,90)
    # north: plant room, stair door, sloping glass, end wall
    N_='qf1_wall'
    def door(b,x0,x1,h,m,n=2,glass=False):
        """closed door leaves set .08 into an opening of the wall frame"""
        for k in range(n):
            a,c=x0+(x1-x0)*k/n,x0+(x1-x0)*(k+1)/n;b.box(a+.01,c-.01,.06,.10,.01,h-.01,m,'n')
            if glass:q4(b,a+.12,c-.12,.15,h-.13,.058,'qf1_frost');b.box(a+.12,c-.12,.045,.058,.98,1.06,m,'n')
            x=(c-.09 if k==0 else a+.06) if n>1 else c-.12;b.box(x,x+.03,.02,.035,.95,1.25 if glass else 1.08,'qf1_steel','')
        for x in(x0-.05,x1):b.box(x,x+.05,-.015,.0,0,h+.05,m,'nb')
        b.box(x0,x1,-.015,0,h,h+.05,m,'n');b.face([(x0,.10,0),(x1,.10,0),(x1,.10,h),(x0,.10,h)],m)
    wl(b,(.9,56.6),(8.0,56.6),0,SOFF,N_,[(5.3,6.6,.0,2.15)],.10,skirt='qf1_skirt')
    with to(b,(.9,56.6),(8.0,56.6)):door(b,5.3,6.6,2.15,'qf1_wash')
    wl(b,(8.15,57.12),(8.15,61.4),0,SOFF,N_,(),skirt='qf1_skirt');wl(b,(8.15,61.4),(12.2,61.4),0,SOFF,N_,[(1.75,3.2,0,2.2)],.10,skirt='qf1_skirt')
    with to(b,(8.15,61.4),(12.2,61.4)):door(b,1.75,3.2,2.2,'qf1_white',2,True)
    g0,g1=(12.2,61.4),(14.55,64.4);L=math.dist(g0,g1)
    with to(b,g0,g1):
        q4(b,0,L,.10,3.9,.06,'in_sky');b.face([(.01,.054,.12),(L-.01,.054,.12),(L-.01,.054,3.4),(.01,.054,3.4)],'ins_qingfen_f1_trees',[(.40,0),(.87,0),(.87,1),(.40,1)]);q4(b,0,L,0,.10,0,N_);q4(b,0,L,3.9,SOFF,0,N_);b.face([(0,0,.1),(L,0,.1),(L,.06,.1),(0,.06,.1)],N_)
        for x in(0,L/3-.03,2*L/3-.03,L-.06):b.box(x,x+.06,-.02,.055,.10,3.9,'qf1_frame','n')
        for z in(.10,1.0,2.2,3.84):b.box(0,L,-.012,.055,z,z+.06,'qf1_frame','n')
        p=[b.M[-1]@V(q) for q in((.05,-.03,.3),(L-.05,-.03,.3),(L-.05,-.03,3.8),(.05,-.03,3.8))]
        R.window([tuple(p[i]) for i in(1,0,3,2)],.6)
    wl(b,(14.55,64.4),(21.05,64.4),0,SOFF,N_,[(2.6,4.2,0,2.15)],.10,skirt='qf1_skirt')
    with to(b,(14.55,64.4),(21.05,64.4)):door(b,2.6,4.2,2.15,'qf1_wash')
    # south wall beside the lobby: stair door, frosted panels; bulkhead over the glass
    wl(b,(8.3,29.9),(.9,29.9),0,SOFF,N_,[(5.75,6.95,0,2.15)],.10,skirt='qf1_skirt')
    with to(b,(8.3,29.9),(.9,29.9)):
        door(b,5.75,6.95,2.15,'qf1_wash')
        for k in range(2):
            x=1.35+k*1.95;q4(b,x+.03,x+1.89,.85,2.55,-.03,'qf1_frost')
            for a,c,z0,z1 in((x,x+1.92,.80,.85),(x,x+1.92,2.55,2.60),(x,x+.03,.85,2.55),(x+1.89,x+1.92,.85,2.55)):b.box(a,c,-.045,0,z0,z1,'qf1_steel','n')
            if k==0:
                for z in(1.62,1.95):[b.box(x+.52+e*.17,x+.66+e*.17,-.036,-.031,z,z+.14,'qf1_red','n') for e in range(5)]                          # two red lines, not readable on 04
    q4_=b.face;q4_([(16.05,29.8,3.06),(8.3,29.8,3.06),(8.3,29.8,SOFF),(16.05,29.8,SOFF)],N_);q4_([(8.3,29.8,3.06),(8.3,29.9,3.06),(8.3,29.9,SOFF),(8.3,29.8,SOFF)],N_)
    b.face([(8.3,29.8,0),(8.3,29.9,0),(8.3,29.9,3.06),(8.3,29.8,3.06)],'qf1_lime')
    with b.at(11.15,29.99,0,180):b.box(-.36,.36,0,.09,2.62,2.92,'qf1_steeld','');sg(b,'exit',0,2.77,.29,-.004);[rod(b,x,.045,2.92,3.42) for x in(-.3,.3)]
    # south-east niche with a small window, door to the kitchen passage
    b.face([(16.065,28.75,0),(16.065,29.8,0),(16.065,29.8,SOFF),(16.065,28.75,SOFF)],N_);b.face([(16.065,29.8,0),(16.05,29.8,0),(16.05,29.8,SOFF),(16.065,29.8,SOFF)],N_)
    with to(b,(21.05,28.75),(16.05,28.75)):
        q4(b,2.85,5.0,0,SOFF,0,N_);q4(b,0,.95,2.15,SOFF,0,N_);q4(b,0,.95,0,2.15,.10,'qf1_wash');door(b,.10,.93,2.1,'qf1_steeld',1)
    bay(b,R,20.10,28.75,180,1.9,None,None,1.2,2,.08,True,0,31)
    # counters
    for i in range(4):
        y=YB[i];w=y-YB[i+1];n=5-i;wd=None;st=(5,5,5,3)
        if n==2:wd=big('东南风味')+[('米线河粉',.55,2.14,.15),('套餐饭',1.42,2.09,.12),('特色烧菜',2.42,2.09,.12),('生煎小笼',3.5,2.10,.12)];st=(9,5,8,3)
        if n==3:wd=big('西北面')
        if n==4:wd=big('麻辣香锅');st=((),((.02,.62,8),(.70,1.,6)),((.12,.34,3),),((.05,.22,2),(.42,.92,6)))
        bay(b,R,21.05,y,-90,w,wd,str(n) if n<5 else None,2.5,4,.18,'mix' if n==2 else True,st,n)
    for y in YB[1:]:pier(b,y)
    pier(b,64.25,.3)
    with b.at(20.93,41.75,0,-90):sg(b,'note',0,1.32,.21,-.004)
    bay(b,R,21.05,32.15,-90,2.25,None,None,2.0,2,.08,True,(3,3),41);[R.put('screen',19.85+OX,q+OY,2.05,-90) for q in(31.1,35.35,38.70,42.45,45.90,49.25,52.75,56.20,59.65,63.10)]   # 35.35 to 49.25 measured on 01, the others in the same step
    with to(b,(21.05,33.85),(21.05,32.15)):q4(b,0,1.7,2.15,SOFF,0,N_);q4(b,0,.3,0,2.15,0,N_);q4(b,1.45,1.7,0,2.15,0,N_);door(b,.3,1.45,2.15,'qf1_steel',2);b.box(1.55,1.62,-.03,0,1.25,1.4,'qf1_black','n')
    for y in(41.75,56.8):R.put('dome',20.87+OX,y+.06+OY,2.42,0,.8)
    exitsign(b,20.86,38.6,3.25,-90,1)
    b.face([(21.05,29.9,0),(21.05,28.75,0),(21.05,28.75,SOFF),(21.05,29.9,SOFF)],N_)
    # red strips on the floor
    for i in range(4):
        for t in(1.4,3.7,6.0):
            for x,e in((20.0,0),(18.7,.55)):
                with b.at(x,YB[i]-t-e,.004,-90):
                    a,u0,v0,u1,v1,r=U['strip'];b.face([(-.62,-.052,0),(.62,-.052,0),(.62,.052,0),(-.62,.052,0)],'ins_qingfen_f1_strip',[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
    # columns
    for x,y in COLS+[(15.8,64.1)]:
        b.box(x-.33,x+.33,y-.33,y+.33,.09,2.9,'qf1_col','tb');b.box(x-.31,x+.31,y-.31,y+.31,2.9,3.95,'qf1_wall','tb');b.box(x-.335,x+.335,y-.335,y+.335,0,.09,'qf1_steeld','b');b.face([(x-.33,y-.33,2.9),(x+.33,y-.33,2.9),(x+.33,y+.33,2.9),(x-.33,y+.33,2.9)],'qf1_steel')
        for ex in(-1,1):
            for ey in(-1,1):b.box(x+ex*.33-.008,x+ex*.33+.008,y+ey*.33-.008,y+ey*.33+.008,.09,2.9,'qf1_steel','tb')
    col=lambda x,y,r:b.at(x,y,0,r)
    for x,y,r,k,z,h in((8.0,34.2,0,'smoke',1.72,.40),(15.8,49.2,-90,'smoke',1.72,.40),(8.0,41.75,90,'qr',1.62,.30),(8.0,49.2,90,'notice',1.60,.32)):
        with col(x,y,r):b.box(-h*U[k][5]/2-.008,h*U[k][5]/2+.008,-.342,-.33,z-h/2-.008,z+h/2+.008,'qf1_black','n');sg(b,k,0,z,h,-.344)
    with col(8.0,49.2,90):sg(b,'plate',0,2.02,.10,-.345,.48);b.box(-.245,.245,-.341,-.33,1.965,2.075,'qf1_black','n')
    with col(8.0,41.75,90):b.box(-.235,-.205,-.345,-.33,1.62,1.86,'qf1_white','n')
    for x,y in((8.0,41.75),(8.0,49.2),(15.8,41.75)):
        for e in(-.42,.42):R.put('dome',x+.0+OX,y+e+OY,3.0)
    for x,y in((15.8,34.2),(15.8,41.75)):R.put('bamboo',x+.12+OX,y-.52+OY,0,0);R.put('bamboo',x+.10+OX,y+.52+OY,0,137)
    R.put('hydrant',16.55+OX,41.70+OY,0,180);R.put('hydrant',16.55+OX,49.1+OY,0,180);R.put('trayshelf',17.15+OX,33.75+OY,0,0)
    b.cyl(.022,3.12,SOFF,'qf1_white',12.1,30.42,8,False);b.lathe([(0,2.76),(.05,2.77),(.095,2.82),(.11,2.90)],'qf1_grey',14,12.1,30.42);b.lathe([(.11,2.90),(.125,2.91),(.125,3.03),(.10,3.10),(.03,3.14)],'qf1_white',14,12.1,30.42)      # big dome camera behind the door [01]
    b.box(16.40,16.425,33.44,33.465,0,1.98,'qf1_steel','b')
    with b.at(16.41,33.43,0,-14):b.box(-.27,.27,-.012,.0,1.80,2.0,'qf1_white','');sg(b,'tray',0,1.90,.18,-.015);sg(b,'notice',.02,1.60,.32,-.004);b.face([(-.09,0,1.44),(-.09,0,1.76),(.13,0,1.76),(.13,0,1.44)],'qf1_white')
    # hanging signs and exit signs
    for x,y,r in((11.6,35.2,0),(10.6,57.6,0),(9.7,45.9,0),(4.2,55.6,0),(17.9,31.6,0),(6.9,31.9,0)):
        with b.at(x,y,0,r):b.box(-.72,.72,-.04,.04,2.55,2.89,'qf1_white','');sg(b,'dining',0,2.72,.33,-.042);[rod(b,e,0,2.89) for e in(-.6,.6)]
        with b.at(x,y,0,r+180):sg(b,'dining',0,2.72,.33,-.042)
    for q in((14.15,30.45,3.12,0,-1),(13.2,45.0,2.95,0,-1),(6.0,54.0,2.95,0,1),(18.9,38.0,2.95,0,1),(3.6,40.6,3.0,-90,-1),(3.6,50.0,3.0,-90,1),(10.5,61.15,2.45,0,1),(17.4,46.6,2.95,0,1)):exitsign(b,*q)
    # bins: steel tray return by the south glass [01, left edge]
    b.box(7.55,8.27,29.95,30.5,0,.95,'qf1_board','bs');b.box(7.53,8.29,29.93,30.52,.95,.98,'qf1_steel','b')
def lobby(b,R):
    X0,X1,Y0,Y1,H=8.3,16.05,23.46,29.8,3.06
    b.face([(X0,Y0,0),(X1,Y0,0),(X1,Y1,0),(X0,Y1,0)],LOBBY);b.face([(X0,Y1,H),(X1,Y1,H),(X1,26.36,H),(X0,26.36,H)],'qf1_lime');b.face([(X0,26.36,H),(X1,26.36,H),(X1,Y0,H),(X0,Y0,H)],'qf1_wall')
    # west: lime stair wall with blackboard and hose cabinet, white closing wall with a door to the lifts
    b.face([(X0,26.36,0),(X0,Y1,0),(X0,Y1,H),(X0,26.36,H)],'qf1_lime');wl(b,(X0,Y0),(X0,26.36),0,H,'qf1_wall',[(.75,2.25,0,2.2)],.10,skirt='qf1_wash')
    with to(b,(X0,Y0),(X0,26.36)):
        for k in range(2):a=.75+.75*k;b.box(a+.01,a+.74,.06,.10,.01,2.19,'qf1_white','n');q4(b,a+.12,a+.63,.95,2.0,.058,'qf1_frost');x=a+(.64 if k==0 else .08);b.box(x,x+.03,.02,.035,.95,1.25,'qf1_steel','')
        q4(b,.75,2.25,0,2.2,.10,'qf1_white')
    R.put('hydrant',X0+.245+OX,27.54+OY,.10,90)
    with to(b,(X0,26.36),(X0,Y1)):
        b.box(.57,1.91,-.03,0,2.08,2.44,'qf1_board','n')
        for a,c,z0,z1 in((.54,1.94,2.05,2.08),(.54,1.94,2.44,2.47),(.54,.57,2.08,2.44),(1.91,1.94,2.08,2.44)):b.box(a,c,-.04,0,z0,z1,'qf1_steel','n')
        b.box(0,Y1-26.36,-.012,0,0,.10,'qf1_wash','nb')
    # south: white wall of the atrium with the opening one comes in by
    b.push(Matrix());wl(b,(X1,Y0),(X0,Y0),0,H,'qf1_wall',[(X1-10.35,X1-8.49,0,2.6)],.6,'qf1_wall',skirt='qf1_wash');b.pop()
    b.face([(8.49,Y0-1.6,0),(10.35,Y0-1.6,0),(10.35,Y0,0),(8.49,Y0,0)],LOBBY)
    b.face([(8.49,Y0-.6,0),(8.49,Y0-1.6,0),(8.49,Y0-1.6,2.6),(8.49,Y0-.6,2.6)][::-1],'qf1_wall');b.face([(10.35,Y0-.6,0),(10.35,Y0-1.6,0),(10.35,Y0-1.6,2.6),(10.35,Y0-.6,2.6)],'qf1_wall');b.face([(8.49,Y0-1.6,0),(10.35,Y0-1.6,0),(10.35,Y0-1.6,2.6),(8.49,Y0-1.6,2.6)][::-1],'qf1_atr');b.face([(8.49,Y0-.6,2.6),(10.35,Y0-.6,2.6),(10.35,Y0-1.6,2.6),(8.49,Y0-1.6,2.6)],'qf1_wall')
    R.lamp((9.42+OX,Y0-1.1+OY,2.55),22,(1.2,.6),5000,'area')
    # east: lime wall, pale green glass pier, white closing wall with floor board, radiator, hose cabinet [10 11]
    b.face([(X1,Y1,0),(X1,26.9,0),(X1,26.9,H),(X1,Y1,H)],'qf1_lime');b.box(15.5,X1,26.35,26.9,0,H,'qf1_pale','te')
    for z in(.0,.98,2.2):b.box(15.494,X1,26.344,26.906,z,z+.016,'qf1_black','e')
    with to(b,(15.5,26.9),(15.5,26.35)):sg(b,'low',.275,.52,.125,-.014,.28);b.box(.13,.42,-.012,0,.44,.60,'qf1_black','n');b.box(.12,.22,-.045,0,1.42,1.54,'qf1_red','n')
    for x,y in((15.44,26.42),(15.44,26.78)):b.box(x,x+.06,y,y+.05,0,H,'qf1_frame','tb')
    with to(b,(X1,26.35),(X1,Y0)):
        q4(b,0,2.89,0,H,0,'qf1_white');b.box(0,2.89,-.012,0,0,.10,'qf1_wash','nb')
        for x in(.0,.36):b.box(x,x+.035,-.006,0,.10,H,'qf1_black','nb')
        b.box(.55,1.75,-.09,0,.72,2.97,'qf1_steel','n');sg(b,'floors',1.15,1.845,2.21,-.094,1.16)
        pipe(b,[(1.95,-.12,H),(1.95,-.12,.55),(2.02,-.12,.45),(2.12,-.12,.45)],.045,'qf1_red',8)
        for x in(1.82,1.87):pipe(b,[(x,-.04,.12),(x,-.04,H)],.014,'qf1_pipe',5)
    R.put('radiator',X1-.10+OX,26.35-1.15+OY,0,90);R.put('hydrant2',X1-.245+OX,26.35-2.48+OY,0,-90)
    PO=[(14.05,25.75),(14.75,24.85),(15.05,23.62)]
    for x,y in PO:R.put('post',x+OX,y+OY)
    for (x,y),(u,w) in zip(PO,PO[1:]):b.face([(x,y,.885),(u,w,.885),(u,w,.935),(x,y,.935)],'qf1_belt');b.face([(u,w,.885),(x,y,.885),(x,y,.935),(u,w,.935)],'qf1_belt')
    # board on a stand, banner, wet floor sign, belt posts
    with b.at(15.05,25.75,0,-62):
        M=Matrix.Rotation(math.radians(-7),4,'X');b.push(M);b.box(-.32,.32,.0,.02,.95,1.85,'qf1_white','');sg(b,'index2',0,1.40,.90,-.004,.64);b.box(-.12,.12,-.012,.025,1.84,1.875,'qf1_black','');b.pop()
        for x in(-.12,.12):b.tube((x,.10,0),(x,.20,1.3),.011,'qf1_black',5)
        b.box(-.2,.2,-.08,.24,0,.02,'qf1_black','b')
    with b.at(12.9,23.80,0,180):
        b.box(-.42,.42,-.16,.16,0,.05,'qf1_ins','b');sg(b,'banner',0,1.08,1.92,-.0,.80);b.face([(-.40,.004,.12),(-.40,.004,2.04),(.40,.004,2.04),(.40,.004,.12)],'qf1_white');pipe(b,[(-.44,.012,.04),(-.44,.012,2.02),(-.38,.012,2.10),(.38,.012,2.10),(.44,.012,2.02),(.44,.012,.04)],.014,'qf1_ins',6)
    with b.at(15.35,25.05,0,-70):
        for s in(0,180):
            with b.at(0,0,0,s):b.face([(-.14,-.13,0),(.14,-.13,0),(.12,-.01,.60),(-.12,-.01,.60)],'qf1_yel');a,u0,v0,u1,v1,r=U['wet'];b.face([(-.115,-.106,.15),(.115,-.106,.15),(.105,-.038,.52),(-.105,-.038,.52)],'ins_qingfen_f1_'+a,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
    for x,y in((12.2,28.23),(13.4,24.9)):b.cyl(.05,H-.04,H,'qf1_white',x,y,12,False);b.lathe([(0,H-.045),(.05,H-.04)],'qf1_white',12,x,y)
    b.box(11.71,11.73,27.64,27.66,H-.07,H,'qf1_steel','t');b.box(11.68,11.76,27.61,27.69,H-.075,H-.07,'qf1_steel','')
    for x in(9.08,10.83,12.58,14.33):
        for y in(25.1,27.9):R.put('downlight',x+OX,y+OY,H);R.lamp((x+OX,y+OY,H-.03),27,.2,5600,'area')
    # glass wall with two pairs of doors, all four leaves open towards the lobby [01]
    y=Y1;T=2.32
    for x in(8.33,10.0,13.72,15.99):b.box(x-.05,x+.05,y-.06,y+.06,0,H,'qf1_post','tb')
    b.box(10.05,13.67,y-.045,y+.045,T,T+.09,'qf1_post','ew');b.box(8.3,X1,y-.04,y+.04,H-.03,H,'qf1_post','tew')
    q4(b,8.38,9.95,.03,H-.03,y,'in_glass');q4(b,13.77,15.94,.03,H-.03,y,'in_glass');q4(b,10.05,13.67,T+.09,H-.03,y,'in_glass');b.box(9.196,9.204,y-.006,y+.006,.03,H-.03,'qf1_steeld','tb');b.box(14.85,14.858,y-.006,y+.006,.03,H-.03,'qf1_steeld','tb')
    for a,c in((8.38,9.95),(13.77,15.94)):
        b.box(a,c,y-.015,y+.015,0,.03,'qf1_steel','b')
        for r in(0,180):
            with b.at((a+c)/2,y,0,r):sg(b,'band',0,1.28,.105,-.006,c-a)
    def leaf(hx,a,w=.88,ch=''):
        """glass leaf hinged at hx, turned by a degrees from the wall line towards the lobby"""
        with b.at(hx,y-.02,0,a):
            q4(b,.01,w,.05,T-.05,0,'in_glass')
            for z in(.03,T-.08):b.box(.0,.16,-.02,.02,z,z+.05,'qf1_steel','')
            for x in(.01,w-.008):b.box(x,x+.008,-.006,.006,.05,T-.05,'qf1_edgeg','')
            for r in(0,180):
                with b.at(w/2,0,0,r):
                    sg(b,'band',0,1.28,.105,-.008,w-.03);[sg(b,'g'+t,-.17+.34*k,1.93,.27,-.008) for k,t in enumerate(ch)]
                    for e in((w/2-.20,w/2-.08) if r==0 else (-w/2+.08,-w/2+.20)):b.box(e-.014,e+.014,-.06,-.035,.78,1.68,'qf1_steel','')
                    e=w/2-.14 if r==0 else -w/2+.14
                    for z in(.78,1.655):b.box(e-.074,e+.074,-.06,-.035,z,z+.025,'qf1_steel','')
    leaf(10.07,-84,ch='风味');leaf(11.83,-97,ch='小吃');leaf(11.89,-83,ch='风味');leaf(13.65,-96,ch='小吃')
def seats(R):
    n=0
    for x in(3.5,5.35,7.2,10.8,12.65,14.5):
        for y in [43.1-1.5*k for k in range(8)]+[45.3+1.5*k for k in range(10)]:
            if x<8 and y>54.6:continue
            if x>10 and y>59.2:continue
            if x==7.2 and any(abs(y-c)<.95 for c in(34.2,41.75,49.2)):continue
            R.put('tableset',x+OX,y+OY,0,180*(n%2));n+=1
    for x,y,d in((10.62,36.3,90),(12.85,40.4,-90),(14.3,34.4,90),(5.55,38.9,-90),(3.3,46.5,90),(12.45,48.6,90),(7.0,52.6,90)):R.put('meal',x+OX,y+OY,.751,d)
    return n
def build():
    R=Room('qingfen_f1','清芬园 风味小吃',spawn=(.05,1.9,0,8))
    b=B('qingfen_f1');b.push(Matrix.Translation((OX,OY,0)))
    hall(b,R);ceiling(b,R);lobby(b,R);b.pop();R.add(b);seats(R)
    for i in range(4):y=(YB[i]+YB[i+1])/2;R.lamp((22.05+OX,y+OY,2.84),105,(.3,6.0),6000,'area',dir=(0,0,-1));R.lamp((21.24+OX,y+OY,1.18),13,(.05,6.6),6800,'area')
    R.lamp((22.0+OX,31.0+OY,2.84),34,(.8,1.6),6000,'area');R.lamp((19.15+OX,28.2+OY,2.84),20,(1.2,.5),6000,'area')
    R.exit(8.55+OX,10.3+OX,0,.6,0)
    v=lambda n,c,l,f:R.view(n,(c[0]+OX,c[1]+OY,c[2]),(l[0]+OX,l[1]+OY,l[2]),f)
    v('正门',(9.28,24.95,1.6),(11.70,34.65,2.2),51);v('窗边',(16.3,44.2,1.55),(6.53,46.35,-.02),55);v('东南风味',(18.5,41.45,1.6),(22.6,37.9,1.5),60);v('麻辣香锅',(18.75,55.25,1.6),(22.6,51.6,1.5),60);v('回望大门',(9.1,54.0,1.6),(11.2,38.0,1.0),55);v('楼层牌',(12.3,24.9,1.6),(16.0,25.1,1.55),60)
    return R
