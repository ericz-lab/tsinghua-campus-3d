"""同方部 (Tongfang Hall, 1911): grey-brick hall of one tall storey with its door in the WEST gable, facing the lawn of the 大礼堂, and a two-storey cross wing at its east end.
Called by xuetang.build() and written in the frame of that module (PLACE there puts it on the campus).  Every figure was solved from photos in ref/jixie_tongfang (see research/b_tongfang.md);
OSM draws the house 3 m too deep.  Shown as photographed 2015-2019: blue-grey joinery, white board 同方部, clipped gables under orange pan tiles."""
import os,math,random,glob as _g
import kit
from kit import *
LV=int(os.environ.get('LV',2))
SIZE.update(jt_brick=2,jt_rubble=2.4,jt_stone=3,jt_tile=2.5)
PLAIN.setdefault('glass_c',((.16,.155,.14),.08,0))
PLAIN.update(jt_blue=((.165,.205,.280),.45,0),jt_blued=((.115,.145,.200),.5,0),jt_red=((.060,.0155,.011),.5,0),jt_redp=((.21,.030,.019),.5,0),jt_cem=((.36,.345,.315),.9,0),jt_beam=((.050,.026,.019),.7,0),jt_barge=((.185,.187,.147),.85,0),jt_joint=((.10,.09,.075),.9,0),jt_purp=((.075,.045,.135),.5,0),jt_paper=((.70,.71,.70),.5,0),jt_pic1=((.17,.075,.06),.5,0),jt_pic2=((.12,.15,.20),.5,0),jt_pic3=((.27,.23,.18),.5,0),jt_pic4=((.10,.12,.08),.5,0),jt_band=((.66,.65,.62),.75,0),
  jt_lat=((.030,.045,.050),.45,0),jt_pane=((.29,.35,.32),.16,0),jt_paned=((.10,.125,.115),.10,0),jt_board=((.80,.80,.79),.6,0),jt_ink=((.012,.012,.012),.35,0),jt_plaque=((.020,.022,.026),.3,.1),jt_gold=((.50,.33,.09),.35,.6),jt_brass=((.52,.36,.12),.3,.7),
  jt_iron=((.012,.012,.013),.45,.3),jt_ls=((.26,.28,.25),.2,0),jt_steel=((.37,.355,.32),.35,.65),jt_cage=((.018,.040,.034),.5,.2),jt_green=((.045,.24,.18),.35,0),jt_poster=((.62,.66,.68),.4,0),jt_dark=((.006,.006,.007),.9,0),jt_mat=((.40,.40,.39),.6,0),jt_sheet=((.52,.53,.55),.6,0),jt_lens=((.10,.11,.11),.1,0))
BK='jt_brick';TI='jt_tile';WB='jt_band'
# plan (frame of xuetang) and levels
XW,XV,XE=15.2,38.4,43.2;Y0,Y1=41.65,54.40;YC=(Y0+Y1)/2;WO=.40            # west wall, wing west wall, east wall; hall south / north wall; the wing stands WO further out
W,L=Y1-Y0,XV-XW;OV,EA=.57,.58                                              # verge and eave overhang
ZE,KH=5.80,.54;ZH=ZE+KH*(W/2+EA)                                           # hall: eave tip, slope, ridge
WX,WZ,KW=(XV+XE)/2,6.42,.80;WE=.62;ZW=WZ+KW*((XE-XV)/2+WE)                 # wing: ridge x, eave tip, slope, ridge
HC,Z0=.39,.52                                                              # rustic course, top of the white band
ZP=5.69;PJ=.06                                                             # string over the sunk panels; projection of piers
_fc=None
def _font(n):
    L_=_g.glob(f'/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/{n}');return L_[0] if L_ else '/System/Library/Fonts/Supplemental/Songti.ttc'
def Q(b,x0,x1,z0,z1,y,m,uv=None):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m,uv)
def holes(b,pts,ops,y=0):b.fill([(x,y,z) for x,z in pts],BK,[[(x,y,z) for x,z in o] for o in ops])
def rust(b,x0,x1,z0,z1,skip='n',y=0):
    """quoin or pier: brick courses HC high with a deep joint between them"""
    if LV<0:b.box(x0,x1,y-PJ,y,z0,z1,BK,'nb');return
    k=0
    while Z0+k*HC<z1-.03:
        a,e=max(z0,Z0+k*HC),min(z1,Z0+(k+1)*HC-.034);k+=1
        if e-a>.04:b.box(x0,x1,y-PJ,y,a,e,BK,skip)
def reveal(b,o,d,m=BK):
    for (x,z),(u,v) in zip(o,o[1:]+o[:1]):b.face([(x,0,z),(u,0,v),(u,d,v),(x,d,z)],m)
def lintel(b,x0,x1,z,h=.42,key=True,y=0,spl=.16):
    """flat arch of bricks set on edge, fanned, with a raised keystone"""
    if LV<0:return
    n=7;s=SIZE[BK]
    for i in range(n):
        a,c=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;t=lambda f:(f-.5)*2*spl;A,C=x0-spl+(x1-x0+2*spl)*i/n,x0-spl+(x1-x0+2*spl)*(i+1)/n
        b.face([(a,y-.012,z),(c,y-.012,z),(C,y-.012,z+h),(A,y-.012,z+h)],BK,[(.06,a/s),(.06,c/s),(.06+h/s,c/s),(.06+h/s,a/s)])
    b.face([(x0-spl,y,z+h),(x0-spl,y-.012,z+h),(x1+spl,y-.012,z+h),(x1+spl,y,z+h)],BK);b.face([(x0,y,z),(x0-spl,y,z+h),(x0-spl,y-.012,z+h),(x0,y-.012,z)][::-1],BK);b.face([(x1,y,z),(x1+spl,y,z+h),(x1+spl,y-.012,z+h),(x1,y-.012,z)],BK);b.face([(x0,y,z),(x0,y-.012,z),(x1,y-.012,z),(x1,y,z)][::-1],BK)
    if key:
        c=(x0+x1)/2;q=[(c-.13,z-.0),(c+.13,z-.0),(c+.21,z+h+.04),(c-.21,z+h+.04)];b.face([(p,y-.055,r) for p,r in q],BK,[(.06,-.06),(.06,.06),(.06+h/s,.1),(.06+h/s,-.1)])
        for (p,r),(u,v) in zip(q,q[1:]+q[:1]):b.face([(p,y-.055,r),(p,y,r),(u,y,v),(u,y-.055,v)],BK)
def sill(b,x0,x1,z,h=.12,out=.12,m=WB):
    if LV<0:Q(b,x0-.08,x1+.08,z-h,z,-.02,m);return
    b.box(x0-.13,x1+.13,-out,.06,z-h,z,m,'n')
def lattice(b,x0,x1,z0,z1,y,t=.011):
    """a square hung in the middle of the pane, tied to the frame by four short bars"""
    w,h=x1-x0,z1-z0;a,c=x0+w*.31,x1-w*.31;e,g=z0+h*.24,z1-h*.24;xm,zm=(x0+x1)/2,(z0+z1)/2;m='jt_lat'
    for p in((a-t,a+t,e-t,g+t),(c-t,c+t,e-t,g+t),(a+t,c-t,e-t,e+t),(a+t,c-t,g-t,g+t),(xm-t,xm+t,z0,e-t),(xm-t,xm+t,g+t,z1),(x0,a-t,zm-t,zm+t),(c+t,x1,zm-t,zm+t)):Q(b,*p,y,m)
def leaf(b,x0,x1,z0,z1,y,rows,f,fm,G,lat=True,d=.05,fr=.030):
    """one casement: stiles f wide, `rows` panes, thin bars between them"""
    if LV>0:
        b.xz(rect(x0,x1,z0,z1),y,y+d,fm,[rect(x0+f,x1-f,z0+f*1.15,z1-f)])
    else:
        for q in((x0,x0+f,z0,z1),(x1-f,x1,z0,z1),(x0+f,x1-f,z0,z0+f),(x0+f,x1-f,z1-f,z1)):Q(b,*q,y,fm)
    a,c,e,g=x0+f,x1-f,z0+f*1.15,z1-f;Q(b,a,c,e,g,y+d*.7,G)
    for i in range(1,rows):z=e+(g-e)*i/rows;b.box(a,c,y+.006,y+d*.7,z-fr/2,z+fr/2,fm,'nwe') if LV>0 else Q(b,a,c,z-fr/2,z+fr/2,y,fm)
    if lat and LV>0:
        for i in range(rows):lattice(b,a,c,e+(g-e)*i/rows+(fr/2 if i else 0),e+(g-e)*(i+1)/rows-(fr/2 if i<rows-1 else 0),y+d*.55)
def bigwin(b,x0,x1,z0,z1,y,panes):
    """three-light window of the west front: transom with three panes, heavy rail, three casements of three panes"""
    f=.075;m='jt_blue';zt=z0+(z1-z0)*.715
    if LV<0:
        Q(b,x0,x1,z0,z1,y,m)
        for i in range(3):a=x0+f+(x1-x0-2*f)*i/3;e=a+(x1-x0-2*f)/3;Q(b,a+.05,e-.05,z0+.12,zt-.06,y-.01,'jt_paned' if i!=1 else 'jt_pane');Q(b,a+.04,e-.04,zt+.08,z1-.1,y-.01,'jt_pane')
        return
    b.box(x0,x0+f,y-.05,y+.08,z0,z1,m,'n');b.box(x1-f,x1,y-.05,y+.08,z0,z1,m,'n');b.box(x0+f,x1-f,y-.05,y+.08,z1-f,z1,m,'nwe');b.box(x0+f,x1-f,y-.05,y+.08,z0,z0+f*.8,m,'nwe')
    b.box(x0+f,x1-f,y-.075,y+.08,zt-.05,zt+.05,m,'nwe');b.box(x0+f,x1-f,y-.095,y-.075,zt+.012,zt+.05,m,'n')
    a0,a1=x0+f,x1-f;T=(a1-a0)/3
    for i in range(3):leaf(b,a0+T*i,a0+T*(i+1),zt+.05,z1-f,y,1,.045,m,panes[0])
    c=[0,.312,.688,1]
    for i in range(3):leaf(b,a0+(a1-a0)*c[i],a0+(a1-a0)*c[i+1],z0+f*.8,zt-.05,y-(.0 if i==1 else .02),3,.062,m,panes[1+i])
def lantern(b,x,z,y=0):
    if LV<0:return
    if LV<1:b.box(x-.10,x+.10,y-.32,y-.12,z-.02,z+.34,'jt_iron','');return
    m='jt_iron';b.box(x-.045,x+.045,y-.03,y,z-.30,z-.02,m,'n');b.box(x-.018,x+.018,y-.22,y-.03,z-.14,z-.10,m,'n');b.lathe([(0,z-.17),(.03,z-.14),(.022,z-.06),(.07,z-.02),(.075,z+.0),(0,z+.0)],m,8,x,y-.20)
    b.lathe([(.125,z+.33),(.135,z+.345),(.05,z+.42),(.018,z+.44),(.022,z+.47),(0,z+.50)],m,6,x,y-.20,smooth=False)
    for i in range(6):
        a,c=math.pi*i/3,math.pi*(i+1)/3;P=lambda t,r,zz:(x+r*math.cos(t),y-.20+r*math.sin(t),zz);b.face([P(a,.072,z),P(c,.072,z),P(c,.118,z+.33),P(a,.118,z+.33)],'jt_ls');b.tube(P(a,.075,z),P(a,.122,z+.33),.009,m,4)
    b.lathe([(0,z+.329),(.125,z+.329)],m,6,x,y-.20,smooth=False)
def ac(b,x,z,y=0,w=.82,h=.58):
    if LV<0:return
    b.box(x-w/2,x+w/2,y-.40,y-.10,z,z+h,'jt_mat','')
    if LV<1:return
    b.face([(x-.12+.21*math.cos(t*math.pi/6),y-.405,z+h/2+.21*math.sin(t*math.pi/6)) for t in range(12)],'jt_dark')
    for r in(.07,.14):b.tube((x-.12-r,y-.41,z+h/2),(x-.12+r,y-.41,z+h/2),.005,'jt_mat',4)
    for s in(-1,1):b.box(x+s*w*.36-.02,x+s*w*.36+.02,y-.42,y,z-.05,z,'jt_iron','n');b.box(x+s*w*.36-.02,x+s*w*.36+.02,y-.04,y,z-.42,z-.05,'jt_iron','n')
    b.tube((x+w*.3,y-.12,z+h*.8),(x+w*.3+.25,y-.03,z+h+.25),.025,'jt_mat',5)
def oculus(b,x,z,r,hole=True,n=20,y=0,keys=4,lv='jt_dark'):
    """louvred round opening in a ring of bricks on edge, four key bricks; the wall behind must carry the hole circ(x,z,r)"""
    C=circ(x,z,r,n);D=circ(x,z,r+.24,n);s=SIZE[BK];d=y+.16
    for i in range(n):
        a,c,e,g=C[i],C[(i+1)%n],D[(i+1)%n],D[i];b.face([(a[0],y,a[1]),(a[0],d,a[1]),(c[0],d,c[1]),(c[0],y,c[1])][::-1],BK)
        if LV>=0:b.face([(g[0],y-.012,g[1]),(e[0],y-.012,e[1]),(c[0],y-.012,c[1]),(a[0],y-.012,a[1])],BK,[(.03+.24/s,.1*i),(.03+.24/s,.1*i+.034),(.03,.1*i+.034),(.03,.1*i)])
    b.face([(p,d,q) for p,q in C],'jt_red')
    if LV>0:
        for k in range(-3,4):
            zz=z+k*r*.25;h=math.sqrt(max(r*r-(k*r*.25)**2,0))
            if h>.05:
                f=[(x-h,d-.055,zz-r*.10),(x+h,d-.055,zz-r*.10),(x+h,d-.01,zz+r*.10),(x-h,d-.01,zz+r*.10)];b.face(f,'jt_red');b.face(f[::-1],'jt_red')
        for k in range(keys):
            a=math.pi/2*k;c,q=math.cos(a),math.sin(a);P=[((r-.0),-.07),((r+.32),-.10),((r+.32),.10),((r-.0),.07)];O=[(x+u*c-v*q,z+u*q+v*c) for u,v in P]
            b.face([(p,y-.05,w) for p,w in O],BK)
            for (p,w),(u,v) in zip(O,O[1:]+O[:1]):b.face([(p,y-.05,w),(p,y,w),(u,y,v),(u,y-.05,v)],BK)
def circ(x,z,r,n=20):return [(x+r*math.cos(2*math.pi*(i+.5)/n),z+r*math.sin(2*math.pi*(i+.5)/n)) for i in range(n)]
def base(b,path,m='jt_rubble'):
    """rubble stone foot and the white band above it"""
    b.sweep(path,[(PJ+.07,-.15),(PJ+.05,.33),(0,.33)],m);b.sweep(path,[(0,.31),(PJ+.045,.31),(PJ+.045,Z0-.02),(PJ,Z0),(0,Z0)],WB)
def string(b,x0,x1,z,y=0,h=.085,out=.10):
    if LV<0:return
    b.box(x0,x1,y-out,y,z,z+h,BK,'n')
# ================================================================== west front
def westfront(b):
    """u from the north-west corner to the south; the door and the board"""
    ZTOP=lambda u:ZE+KH*(min(u,W-u)+EA)-.10
    wins=[(1.92,3.69),(8.98,10.72)];z0,z1=1.28,4.81;dx=(5.47,7.17);dz=(.40,4.81);co=W/2
    jh=.86*KH;P=[(0,ZP),(W,ZP),(W,ZTOP(W)),(co+.80,ZH-.45-.02),(co-.80,ZH-.45-.02),(0,ZTOP(0))]
    ops=[rect(a,c,z0,z1) for a,c in wins]+[rect(*dx,Z0,dz[1])]
    holes(b,[(0,Z0),(dx[0],Z0),(dx[0],dz[1]),(dx[1],dz[1]),(dx[1],Z0),(W,Z0),(W,ZP),(0,ZP)],ops[:2]);oc=(co-.05,7.82,.33)
    holes(b,P,[circ(*oc)],-PJ);[b.face([(x,-PJ,ZP),(x,-PJ,ZTOP(x)),(x,0,ZTOP(x)),(x,0,ZP)][::d],BK) for x,d in((0,-1),(W,1))];b.face([(0,-PJ,ZP),(0,0,ZP),(W,0,ZP),(W,-PJ,ZP)],BK)                       # gable: flush with the piers
    with_=b.at(0,-PJ);oculus(b,*oc);b.pop()
    piers=[(0,1.12),(4.13,4.98),(7.72,8.55),(W-1.12,W)]
    for i,(a,c) in enumerate(piers):rust(b,a-(PJ if i==0 else 0),c+(PJ if i==3 else 0),Z0,ZP)
    for a,c in((1.12,4.13),(4.98,7.72),(8.55,W-1.12)):string(b,a-.04,c+.04,ZP-.01,-.0,.075,PJ+.045)
    rng=random.Random(3);G=['jt_pane','jt_paned']
    for i,(a,c) in enumerate(wins):
        o=rect(a,c,z0,z1);reveal(b,o,.20);bigwin(b,a,c,z0,z1,.16,(G[0] if i==0 else G[1],G[1],G[0],G[1]));lintel(b,a,c,z1);sill(b,a,c,z0,.13,.13)
    door(b,*dx,.36,z1);lintel(b,*dx,z1)
    for x in(dx[0]-.24,dx[1]+.24):lantern(b,x,3.22)
    if LV>=0:
        b.box(4.20,4.93,-PJ-.03,-PJ,2.36,2.84,'jt_plaque','n')
        if LV>0:
            t=text_();t(b,'清华校友总会',4.565,-PJ-.03,2.665,.088,'jt_gold',_font('Kaiti.ttc'),.008,1.1);t(b,'Tsinghua Alumni Association',4.565,-PJ-.03,2.565,.036,'jt_gold','/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf',.004,1.0);t(b,'Head Office',4.565,-PJ-.03,2.505,.036,'jt_gold','/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf',.004,1.0)
            b.tube((7.62,-.025,1.55),(7.62,-.025,5.62),.012,'jt_sheet',5);b.tube((4.02,-.025,4.9),(4.02,-.025,5.62),.012,'jt_sheet',5);b.box(7.50,7.74,-.10,0,1.42,1.62,'jt_sheet','n')
            b.box(W-.55,W-.43,-.20,-PJ,3.68,3.76,'jt_sheet','n');b.tube((W-.42,-.17,3.72),(W-.22,-.22,3.71),.04,'jt_sheet',8)                     # camera on the south quoin
    # steps, placed from two photos (snow, 2015): sill stone, two deep steps, and at each side a low block with a thicker slab on it; pinkish-yellow granite
    s='jt_stone';y=-PJ;a,c=4.88,7.62
    b.box(5.02,7.60,-.38,y,0,.36,s,'nb');b.box(dx[0],dx[1],y,.2,.30,.37,s,'n')
    if LV<0:b.box(a,c,-1.90,-.38,0,.16,s,'nb');return
    b.box(a,c,-1.34,-.38,0,.245,s,'nbwe');b.box(a,c,-1.92,-1.34,0,.125,s,'nbwe')
    for p,q in((4.34,4.86),(7.64,8.16)):b.box(p,q,-1.84,y-.05,0,.15,s,'nbt');b.box(p-.05,q+.03 if p<5 else q+.05,-1.95,y-.05,.15,.335,s,'n')
    if LV>0:
        for x,yy,z0,z1 in((6.42,-.38,.25,.352),(6.05,-1.34,.13,.238),(6.55,-1.92,0,.118),(5.62,-1.92,0,.118)):Q(b,x-.004,x+.004,z0,z1,yy-.001,'jt_joint')
def text_():
    import zkit;return zkit.text
BOARD=[   # the three characters 部方同, stroke by stroke (line, width), traced from tf_board_2019 in pixels of an enlargement: 2.6 px = 1 px of the photo, origin 310,230
 [(145,70),(190,72),37],[(105,143),(150,122),(203,112),26],[(132,178),(126,212),22],[(200,138),(180,188),22],[(50,268),(140,226),(220,190),28],[(108,290),(132,348),28],[(144,262),(204,242),28],[(202,244),(196,292),24],[(160,312),(208,294),28],
 [(250,158),(249,290),(248,434),38],[(262,166),(343,126),38],[(276,196),(312,194),(338,232),(332,284),(300,304),(286,288),27],
 [(612,82),(652,70),44],[(502,212),(620,172),(758,146),34],[(650,208),(608,264),(522,328),28],[(682,230),(702,250),(692,296),(652,340),(592,338),34],
 [(934,134),(952,184),(958,352),37],[(968,118),(1060,82),(1130,70),(1150,92),35],[(1152,92),(1152,240),(1152,368),34],[(1148,366),(1098,332),32],[(1002,166),(1100,132),32],[(1016,182),(1003,240),(1010,290),28],[(1052,216),(1102,206),31],[(1100,208),(1096,272),28],[(1012,292),(1102,282),28]]
def brush(b,x0,x1,z0,z1,y,m,dep=.016):
    """carved characters of the board: every stroke a rounded ridge with sloping sides; x0..z1 is the white field"""
    kx,kz=(x1-x0)/607,(z1-z0)/258;X=lambda p,q:(x0+(p/2.6+310-255)*kx,z1-(q/2.6+230-200)*kz);nc=(3,5,7)[max(LV,0)]
    for i,st in enumerate(BOARD):
        P=[V(X(*q)) for q in st[:-1]];r=st[-1]/2.6*kx/2*1.10
        if len(P)>2 and LV>0:                                  # round the bends
            for _ in range(LV):P=[P[0]]+[q for u,v in zip(P,P[1:]) for q in(u*.75+v*.25,u*.25+v*.75)]+[P[-1]]
        def side(k):
            L_,R_=[],[]
            for j,q in enumerate(P):
                d=(P[min(j+1,len(P)-1)]-P[max(j-1,0)]).normalized();n=V((-d.y,d.x));L_.append(q+n*k);R_.append(q-n*k)
            d0,d1=(P[1]-P[0]).normalized(),(P[-1]-P[-2]).normalized();a0,a1=math.atan2(d0.y,d0.x),math.atan2(d1.y,d1.x)
            cap=lambda q,a,s_:[q+V((math.cos(a+t),math.sin(a+t)))*k for t in(s_+math.pi*j/nc for j in range(1,nc))]
            return R_+cap(P[-1],a1,-math.pi/2)+L_[::-1]+cap(P[0],a0,math.pi/2)
        O,I=side(r),side(r*.80);h=y-dep-.0005*(i%5);n=len(O);c=len(P);f=lambda q,yy:(q.x,yy,q.y)
        for j in range(n):b.face([f(O[j],y),f(O[(j+1)%n],y),f(I[(j+1)%n],h),f(I[j],h)],m)
        b.fill([f(q,h) for q in I],m)
def door(b,x0,x1,z0,z1):
    """transom light, the white board, double door with glass above and two sunk panels below"""
    reveal(b,rect(x0,x1,z0,z1),.22);m='jt_blue';y=.16;f=.08;zb0,zb1,zt=3.04,3.76,3.92
    if LV<0:Q(b,x0,x1,z0,z1,y,m);Q(b,x0+.1,x1-.1,zt+.05,z1-.1,y-.01,'jt_pane');Q(b,x0+.05,x1-.05,zb0,zb1,y-.03,'jt_board');[Q(b,x0+q-.13,x0+q+.13,3.26,3.58,y-.04,'jt_ink') for q in(.42,.84,1.36)] if 0 else Q(b,x0+.45,x1-.45,3.30,3.52,y-.04,'jt_ink');return
    b.box(x0,x0+f,y-.05,y+.06,z0,z1,m,'nb');b.box(x1-f,x1,y-.05,y+.06,z0,z1,m,'nb');b.box(x0+f,x1-f,y-.05,y+.06,z1-f,z1,m,'nwe');b.box(x0+f,x1-f,y-.06,y+.06,zb1+.02,zt,m,'nwe');b.box(x0+f,x1-f,y-.05,y+.06,zb0-.14,zb0-.02,m,'nwe')
    T=(x1-x0-2*f)/3
    for i in range(3):leaf(b,x0+f+T*i,x0+f+T*(i+1),zt,z1-f,y,1,.045,m,'jt_pane')
    b.box(x0+.045,x1-.045,y-.085,y,zb0-.02,zb1+.02,m,'n');b.box(x0+.075,x1-.075,y-.095,y-.08,zb0+.01,zb1-.01,'jt_board','n')
    brush(b,x0+.075,x1-.075,zb0+.01,zb1-.01,y-.095,'jt_ink')
    c=(x0+x1)/2;zh=zb0-.14
    for s in(-1,1):
        a,e=(x0+f,c-.003) if s<0 else (c+.003,x1-f);H=zh-z0;g0,g1=z0+H*.485,zh-.17;w=.125
        b.xz(rect(a,e,z0+.01,zh),y-.01,y+.04,m,[rect(a+w,e-w,g0,g1)]);b.face([(a+w,y+.02,g0),(e-w,y+.02,g0),(e-w,y+.02,g1),(a+w,y+.02,g1)],'glass');zm=g0+(g1-g0)*.5;b.box(a+w,e-w,y-.002,y+.02,zm-.02,zm+.02,m,'nwe')
        if LV>0:
            for k in(0,1):
                p=a+.105+(e-a-.21+.05)/2*k;r=p+(e-a-.21-.05)/2;z,q=z0+.20,g0-.13;fr=.018
                for u in((p,p+fr,z,q),(r-fr,r,z,q),(p+fr,r-fr,z,z+fr),(p+fr,r-fr,q-fr,q)):b.box(u[0],u[1],y-.022,y-.01,u[2],u[3],m,'n')
                Q(b,p+fr,r-fr,z+fr,q-fr,y-.0105,'jt_blued')
            h=c+s*.055;b.box(h-.022,h+.022,y-.02,y-.01,z0+1.10,z0+1.42,'jt_brass','n');b.tube((h,y-.055,z0+1.13),(h,y-.055,z0+1.39),.011,'jt_steel',6)
            for zz in(1.14,1.38):b.tube((h,y-.055,z0+zz),(h,y-.012,z0+zz),.010,'jt_steel',5)
    if LV>0:b.box(c+.03,c+.075,y-.02,y-.01,z0+.86,z0+1.04,'jt_brass','n')
# ================================================================== long sides
def smallwin(b,x0,x1,z0,z1,cols=1,m='jt_red',rows=2,G='glass',d=.17,lin=True,sm=WB):
    o=rect(x0,x1,z0,z1)
    if LV<0:Q(b,x0,x1,z0,z1,-.005,'glass');Q(b,x0-.08,x1+.08,z0-.1,z0,-.02,sm);return
    reveal(b,o,d+.04);y=d;f=.055;b.xz(o,y-.03,y+.03,m,[rect(x0+f,x1-f,z0+f,z1-f)]) if LV>0 else [Q(b,*q,y-.03,m) for q in((x0,x0+f,z0,z1),(x1-f,x1,z0,z1),(x0+f,x1-f,z0,z0+f),(x0+f,x1-f,z1-f,z1))]
    Q(b,x0+f,x1-f,z0+f,z1-f,y+.01,G);zt=z1-(z1-z0)*.30
    for i in range(1,cols):x=x0+f+(x1-x0-2*f)*i/cols;b.box(x-.03,x+.03,y-.028,y+.01,z0+f,z1-f,m,'nbt') if LV>0 else Q(b,x-.03,x+.03,z0+f,z1-f,y-.02,m)
    if rows>1:b.box(x0+f,x1-f,y-.034,y+.01,zt-.03,zt+.03,m,'nwe') if LV>0 else Q(b,x0+f,x1-f,zt-.03,zt+.03,y-.025,m)
    if lin:lintel(b,x0,x1,z1,.36,False)
    sill(b,x0,x1,z0,.10,.09,sm)
PIERS=[3.23+3.41*k for k in range(6)]                      # centres from the west corner, .88 wide [snow photo, tf_north]
BAYS=[1.95,4.93,8.35,11.75,15.17]                          # one narrow window each
def longside(b,north):
    """north side: s from the west corner = L-x in this wall's frame; the south side mirrors it (behind bamboo in every photo: windows inferred), with the porch in bay 4"""
    f=(lambda s:L-s) if north else (lambda s:s);S=lambda a,c:tuple(sorted((f(a),f(c))));zt=ZE+KH*EA-.05;zp=5.50
    ops=[];W_=[]
    for i,c in enumerate(BAYS):
        if not north and i==3:continue
        W_.append((*S(c-.435,c+.435),3.22,4.74,1))
    W_.append((*S(17.72,19.42),2.00,3.72,4))
    dr=None if north else (*S(11.75-.8,11.75+.8),.36,2.9)
    ops=[rect(*o[:4]) for o in W_]
    if dr:holes(b,[(0,Z0),(dr[0],Z0),(dr[0],dr[3]),(dr[1],dr[3]),(dr[1],Z0),(L,Z0),(L,zt),(0,zt)],ops)
    else:holes(b,rect(0,L,Z0,zt),ops)
    for a,c,z0,z1,n in W_:smallwin(b,a,c,z0,z1,n,rows=2)
    for c in PIERS:a,e=S(c-.44,c+.44);rust(b,a,e,Z0,zp)
    a,e=S(0,1.12);rust(b,a,e,Z0,zp,'ne' if north else 'nw')
    if LV>=0:b.box(0,L,-PJ,0,zp,zt,BK,'nt'+('e' if north else 'w'))
    if north:
        w=W_[-1]
        if LV>0:b.box(w[0]-.03,w[1]+.03,-.14,0,w[3]-.02,w[3]+.17,'jt_red','n')           # roller-blind box
        ac(b,f(21.9),1.55);ac(b,f(17.05),1.15,-PJ,.7,.5)
        if LV>0:
            for s in(1.32,5.75,9.2):b.tube((f(s),-.03,.6),(f(s),-.03,5.45),.025,'jt_beam',5)
    else:
        a,e,z0,z1=dr;reveal(b,rect(a,e,z0,z1),.18);Q(b,a,e,z0,z1,.14,'jt_red')
        if LV>0:
            for s in(0,1):p=a+.06+(e-a-.09)/2*s;q=p+(e-a-.15)/2;b.box(p,q,.10,.14,z0,z1-.55,'jt_red','n');Q(b,p+.1,q-.1,z0+1.05,z1-.65,.095,'glass');b.box(p+.1,q-.1,.085,.10,z0+.15,z0+.92,'jt_red','n')
            Q(b,a+.06,e-.06,z1-.48,z1-.06,.13,'glass')
        porch(b,11.75)
def porch(b,xc):
    """small gabled wooden porch: red posts and lattice railing, red tiles; stands on two steps"""
    import xuetang as X
    w,d,ze,zr=2.05,2.25,2.75,3.85;r='jt_redp'
    b.box(xc-w,xc+w,-d,-PJ-.13,0,.34,'granite','nb');b.box(xc-.8,xc+.8,-d-.35,-d,0,.17,'granite','nb')
    for x in(xc-w+.12,xc-.75,xc+.75,xc+w-.12):b.box(x-.06,x+.06,-d+.08,-d+.20,.34,ze,r,'bt')
    for x in(xc-w+.12,xc+w-.12):b.box(x-.06,x+.06,-.24,-.12,.34,ze,r,'bt')
    b.box(xc-w,xc+w,-d+.06,-d+.22,ze-.16,ze,r,'')
    for s in(-1,1):b.box(xc+s*(w-.12)-.07,xc+s*(w-.12)+.07,-d+.22,-.06,ze-.16,ze,r,'sn')
    b.xz([(xc-w-.1,ze),(xc+w+.1,ze),(xc,zr-.05)],-d+.05,-d+.12,r)
    for s in(-1,1):
        q=[(xc+s*(w+.35),-d-.25,ze-.16),(xc+s*(w+.35),0,ze-.16),(xc,0,zr),(xc,-d-.25,zr)];X.tiles(b,q,m=TI) if LV>0 else b.face(q if s>0 else q[::-1],TI)
        u=[(x,y,z-.06) for x,y,z in q];b.face(u[::-1] if s>0 else u,'jt_beam')
        a,e=((xc-w-.35,ze-.16),(xc,zr)) if s<0 else ((xc,zr),(xc+w+.35,ze-.16));b.xz([(a[0],a[1]-.16),(e[0],e[1]-.16),(e[0],e[1]+.03),(a[0],a[1]+.03)],-d-.27,-d-.22,r)
    if LV>0:
        b.box(xc-w-.30,xc+w+.30,-d-.0,-d+.05,ze-.02,ze+.0,r,'')
        for a,e in((xc-w+.18,xc-.81),(xc+.81,xc+w-.18)):
            for z in(.55,1.15):b.box(a,e,-d+.11,-d+.17,z-.025,z+.025,r,'we')
            n=6
            for i in range(1,n):x=a+(e-a)*i/n;b.box(x-.015,x+.015,-d+.125,-d+.155,.575,1.125,r,'bt')
# ================================================================== east wing
def wingend(b,south):
    """gable of the cross wing, x 0..w. North: wide window, grey panel, segment-arched window over it, green cages. South: double door, white panel, the same upper window"""
    w=XE-XV;c=w/2;top=lambda x:WZ+KW*(min(x,w-x)+WE)-.10;zj=ZW-.62;hw=(ZW-.10-zj)/KW
    lo=(c-1.0,c+1.0,1.36,3.08) if not south else (c-1.02,c+1.02,.50,3.18);zu=4.08 if south else 3.77;up=arch(c-1.02,c+1.02,zu,5.0,10,.30)
    if south:pts=[(0,Z0),(lo[0],Z0),(lo[0],up[2][1]+0) if 0 else (lo[0],lo[3]),(lo[1],lo[3]),(lo[1],Z0),(w,Z0)]
    else:pts=[(0,Z0),(w,Z0)]
    P=pts+[(w,top(w)),(c+hw,zj),(c-hw,zj),(0,top(0))];oc=(c,7.15,.19)
    holes(b,P,([] if south else [rect(*lo)])+[up,circ(*oc,14)]);oculus(b,*oc,n=14)
    if LV>=0:
        for a,e in((-PJ,.82),(w-.82,w+PJ)):rust(b,a,e,Z0,6.02)
        for a,e in((.82,1.3),(w-1.3,w-.82)):string(b,a,e,5.35,0,.075,.055);b.box(e-.07 if e<c else a,e if e<c else a+.07,-.055,0,5.35,5.95,BK,'n')
        string(b,1.23,w-1.23,5.95,0,.075,.055);string(b,0,.82,6.0,0,.08,.10);string(b,w-.82,w,6.0,0,.08,.10)
    # upper window, segment head
    reveal(b,up,.2)
    if LV<0:b.face([(x,.02,z) for x,z in up],'glass')
    else:
        window(b,up,.13,'jt_red',3,1 if LV<1 or south else 2,.13 if south else .07,.10 if south else .05,.06,'glass_c' if south else 'glass');i=[(p,q) for p,q in up[2:]]
        s=SIZE[BK];O=[(c+(p-c)*1.14,q+.34) for p,q in i]
        for k in range(len(i)-1):b.face([(i[k+1][0],-.012,i[k+1][1]),(i[k][0],-.012,i[k][1]),(O[k][0],-.012,O[k][1]),(O[k+1][0],-.012,O[k+1][1])],BK,[(.06,.1*k),(.06,.1*k+.1),(.23,.1*k+.1),(.23,.1*k)])
        b.box(c-.12,c+.12,-.06,0,up[2][1]+.28,up[2][1]+.70,BK,'n')
    # panel between the two openings
    Q(b,lo[0],lo[1],lo[3]+.0,zu,-.012,'jt_cem' if not south else 'jt_band')
    if not south:
        smallwin(b,*lo,cols=4,rows=1,lin=False,G='glass_c')
        if LV>0:[b.box(x-.03,x+.03,-.03,-.012,lo[3]+.02,zu-.02,'jt_red','n') for x in(c-.34,c+.34)]
        if LV>0:
            for z0,z1 in((1.22,3.20),(3.66,5.36)):       # window cages
                x0,x1=lo[0]-.14,lo[1]+.14;y=-.34;m='jt_cage'
                for z in(z0,(z0+z1)/2,z1):
                    b.box(x0,x1,y-.012,y+.012,z-.012,z+.012,m,'')
                    for x in(x0,x1):b.box(x-.012,x+.012,y,0,z-.012,z+.012,m,'sn')
                for i in range(16):x=x0+(x1-x0)*i/15;b.box(x-.007,x+.007,y-.007,y+.007,z0,z1,m,'bt')
                for x in(x0,x1):
                    for yy in(-.22,-.11):b.box(x-.007,x+.007,yy-.007,yy+.007,z0,z1,m,'bt')
            b.box(.08,.62,-PJ-.03,-PJ,3.28,3.72,'jt_gold','n');b.fill([(.35+(.075 if k%2==0 else .03)*math.sin(-math.pi*k/5),-PJ-.034,3.50+(.075 if k%2==0 else .03)*math.cos(math.pi*k/5)) for k in range(10)],'jt_redp')
    else:
        a,e,z0,z1=lo;reveal(b,rect(*lo),.2);y=.14
        Q(b,a,e,z0,z1,y+.03,'jt_red')
        if LV>=0:
            for s in(0,1):
                p,q=(a+.06,c-.004) if s==0 else (c+.004,e-.06);b.box(p,q,y-.01,y+.03,z0,z1-.06,'jt_red','n')
                if LV>0:
                    for u,v in((.10,.42),(.47,.60),(.65,.95)):b.box(p+.12,q-.12,y-.028,y-.01,z0+(z1-z0)*u,z0+(z1-z0)*v,'jt_red','n')
            b.box(a-.35,a-.02,-1.0,-PJ-.1,0,.44,'granite','nb');b.box(e+.02,e+.35,-1.0,-PJ-.1,0,.44,'granite','nb')
        for i,(d,h) in enumerate(((1.35,.17),(1.0,.34),(.62,.50))):b.box(a-.02,e+.02,-d,-(.62 if i==1 else 1.0) if i<2 else 0,0,h,'granite','nb') if i<2 else b.box(a-.02,e+.02,-.62,.18,0,h,'granite','nb')
        if LV>0:
            b.box(w-.74,w-.12,-PJ-.03,-PJ,2.36,2.86,'jt_plaque','n');s5=[(w-.43+(.09 if k%2==0 else .035)*math.sin(math.pi*k/5),2.60+(.09 if k%2==0 else .035)*math.cos(math.pi*k/5)) for k in range(10)];b.fill([(x,-PJ-.034,z) for x,z in s5[::-1]],'jt_redp')
def eastside(b):
    """two storeys under one long eave; lower windows in dark green frames, upper ones dark red; positions good to half a metre, middle part inferred"""
    D=W+2*WO;zt=WZ+KW*WE-.05;t=lambda s:D-s                          # s from the north-east corner
    LOW=[(2.05,.88),(3.25,.88),(6.9,.88),(10.9,.95)];UPP=[(2.0,.85),(3.15,.85),(6.9,.85),(10.4,.85)]
    ops=[(t(s)-w/2,t(s)+w/2,1.22,3.12,0) for s,w in LOW]+[(t(s)-w/2,t(s)+w/2,4.08,5.75,1) for s,w in UPP]
    holes(b,rect(0,D,Z0,zt),[rect(*o[:4]) for o in ops])
    for o in ops:smallwin(b,*o[:4],1,m='jt_red' if o[4] else 'jt_cage',rows=2,lin=not o[4],G='glass')
    rust(b,0,.95,Z0,zt-.25);rust(b,D-.95,D,Z0,zt-.25);string(b,.95,D-.95,3.62,0,.09,.07)
    for s,z in((1.25,3.95),(1.35,2.45),(9.6,2.35),(4.6,2.45),(12.0,2.40)):ac(b,t(s),z,-.02 if .95<s<D-.95 else -PJ)
    if LV>0:
        for s in(9.0,5.2):b.tube((t(s),-.06,.55),(t(s),-.06,zt-.1),.045,'jt_beam',7)
# ================================================================== roofs
def slab(b,q,m=TI,cap=True):
    import xuetang as X
    if LV>0:X.tiles(b,q,LV>1,TI)
    else:
        n=(V(q[1])-V(q[0])).cross(V(q[2])-V(q[0]));b.face(q if n.z>0 else q[::-1],TI)
def under(b,q,d=.11):
    u=[(x,y,z-d) for x,y,z in q];n=(V(u[1])-V(u[0])).cross(V(u[2])-V(u[0]));b.face(u if n.z<0 else u[::-1],'jt_beam')
def rim(b,p,q,d=.13,m='jt_beam'):
    """closing board along a roof edge"""
    f=[(*p[:2],p[2]-d),(*q[:2],q[2]-d),(*q[:2],q[2]+.055),(*p[:2],p[2]+.055)];b.face(f,m)
def bargeboard(b,p,q,out,t=.06,h=.23,m='jt_barge'):
    """painted board on the verge from p to q (3D, roof surface level); `out` = unit vector away from the house"""
    p,q,o=V(p),V(q),V(out);Z=V((0,0,1))
    if (q-p).cross(Z).dot(o)<0:p,q=q,p
    A=[p-Z*h,q-Z*h,q+Z*.05,p+Z*.05];F=[a+o*t for a in A];b.face(F,m);b.face(A[::-1],m)
    for i in range(4):j=(i+1)%4;b.face([A[i],A[j],F[j],F[i]],m)
    if LV>0:                                                    # lower fillet: the board is built of two planks
        F=[p-Z*(h-.10)+o*t,q-Z*(h-.10)+o*t,q+Z*.05+o*t,p+Z*.05+o*t];G=[a+o*.025 for a in F];b.face(G,m)
        for i in range(4):j=(i+1)%4;b.face([F[i],F[j],G[j],G[i]],m)
def purlin(b,p,out,l,s=.085):
    if LV<1:return
    p,o=V(p),V(out);t=V((-o.y,o.x,0));A=[p+t*a+V((0,0,c)) for a,c in((-s,-2.1*s),(s,-2.1*s),(s,0),(-s,0))];E=[a+o*l for a in A]
    b.face(E if (E[1]-E[0]).cross(E[2]-E[0]).dot(o)>0 else E[::-1],'jt_beam')
    c=sum(A,V((0,0,0)))/4
    for i in range(4):
        j=(i+1)%4;f=[A[i],A[j],E[j],E[i]]
        if (f[1]-f[0]).cross(f[2]-f[0]).dot((A[i]+A[j])/2-c)<0:f=f[::-1]
        b.face(f,'jt_beam')
def roofs(b):
    import xuetang as X
    # hall: two slopes, clipped gable to the west, the east end runs under the wing and hips out above its ridge
    xa=XW-OV;j=.86;h=lambda d:ZH-KH*abs(d);dm=W/2+EA;xj=xa+j*.95;xr=XE+WE-(ZH-WZ)/KW;dd=(ZH-ZW)/KH
    for s in(1,-1):
        q=[(xa,YC+s*dm,ZE),(XV,YC+s*dm,ZE),(WX,YC+s*dd,ZW),(xr,YC,ZH),(xj,YC,ZH),(xa,YC+s*j,h(j))];slab(b,q);under(b,q)
        e0,e1=(xa,YC+s*dm,ZE),(XV,YC+s*dm,ZE);rim(b,*((e1,e0) if s>0 else (e0,e1)),.13)
        bargeboard(b,(xa,YC+s*dm,ZE),(xa,YC+s*j,h(j)),(-1,0,0))
        for k in range(6):d=.95+(dm-1.25)*k/5;purlin(b,(XW,YC+s*d,h(d)-.10),(-1,0,0),OV-.04)
        if LV>0:
            n=round(L/.62)
            for i in range(n):x=XW+.3+(L-.5)*i/(n-1);b.box(x-.035,x+.035,*sorted((YC+s*(W/2),YC+s*(dm-.05))),0,.0,'jt_beam') if 0 else rafter(b,x,YC+s*W/2,YC+s*(dm-.06),h(W/2)-.11,h(dm-.06)-.11)
    q=[(xa,YC+j,h(j)),(xa,YC-j,h(j)),(xj,YC,ZH)];slab(b,q);under(b,q);bargeboard(b,q[0],q[1],(-1,0,0))
    q=[(WX,YC-dd,ZW),(WX,YC+dd,ZW),(xr,YC,ZH)];slab(b,q)
    if LV>=0:
        X.capline(b,(xj,YC,ZH+.05),(xr,YC,ZH+.05),.11,TI)
        for s in(1,-1):X.capline(b,(xa,YC+s*j,h(j)+.05),(xj,YC,ZH+.05),.10,TI);X.capline(b,(WX,YC+s*dd,ZW+.05),(xr,YC,ZH+.05),.10,TI)
    # wing
    g=lambda d:ZW-KW*abs(d);wm=(XE-XV)/2+WE;yN,yS=Y1+WO+.60,Y0-WO-.60;jw=.76;sv=ZE;dv=(ZH-WZ)/KH           # dv: where the wing's west eave meets the hall slope
    q=[(WX+wm,yS,WZ),(WX+wm,yN,WZ),(WX+jw,yN,g(jw)),(WX,yN-.8,ZW),(WX,yS+.8,ZW),(WX+jw,yS,g(jw))];slab(b,q);under(b,q);rim(b,q[0],q[1])
    for s,y in((1,yN),(-1,yS)):
        ys=y-s*.8;q=[(WX-wm,y,WZ),(WX-wm,YC+s*dv,WZ),(WX,YC+s*dd,ZW),(WX,ys,ZW),(WX-jw,y,g(jw))];slab(b,q);under(b,q)
        a,c=(q[0],q[1]) if s>0 else (q[1],q[0]);rim(b,a,c)
        q=[(WX-jw,y,g(jw)),(WX+jw,y,g(jw)),(WX,ys,ZW)];slab(b,q);under(b,q);o=(0,s,0)
        bargeboard(b,q[0],q[1],o)
        for e in(-1,1):bargeboard(b,(WX+e*wm,y,WZ),(WX+e*jw,y,g(jw)),o);X.capline(b,(WX+e*jw,y,g(jw)+.05),(WX,ys,ZW+.05),.10,TI) if LV>=0 else 0
        yw=Y1+WO if s>0 else Y0-WO
        for e in(-1,1):
            for d in(.95,1.65,2.35,2.85):purlin(b,(WX+e*d,yw,g(d)-.10),o,.56,.075)
        if LV>0:X.capline(b,(WX-wm,YC+s*dv,WZ+.03),(WX,YC+s*dd,ZW+.03),.07,'jt_dark')
    if LV>=0:X.capline(b,(WX,YC+dd,ZW+.05),(WX,yN-.8,ZW+.05),.11,TI);X.capline(b,(WX,yS+.8,ZW+.05),(WX,YC-dd,ZW+.05),.11,TI)
    if LV>0:
        D=W+2*WO;n=round(D/.62)
        for i in range(n):y=Y0-WO+.3+(D-.6)*i/(n-1);rafter(b,y,XE,WX+wm-.06,g(XE-WX)-.11,g(wm-.06)-.11,True)
def rafter(b,t,p,q,zp,zq,alongx=False,w=.04,h=.10):
    """rafter end under an eave, running from the wall (p, underside of the roof zp) to the tip q"""
    P=(lambda u,v,z:(v,u,z)) if alongx else (lambda u,v,z:(u,v,z));A=[(t-w,p,zp-h),(t+w,p,zp-h),(t+w,p,zp),(t-w,p,zp)];E=[(t-w,q,zq-h),(t+w,q,zq-h),(t+w,q,zq),(t-w,q,zq)];F=[[A[0],A[1],E[1],E[0]],[A[1],A[2],E[2],E[1]],[A[3],A[0],E[0],E[3]],E]
    c=V(P(t,(p+q)/2,(zp+zq)/2-h/2))
    for f in F:
        f=[V(P(*v)) for v in f]
        if (f[1]-f[0]).cross(f[2]-f[0]).dot((f[0]+f[2])/2-c)<0:f=f[::-1]
        b.face(f,'jt_beam')
def dormer(b,s,out):
    """red dormer with a clipped little gable on the south slope, over the porch"""
    import xuetang as X
    x=XW+s;d=4.35;z=ZH-KH*d;w,h,l=.95,1.15,2.3;r='jt_redp'
    with b.at(x,YC-d,z-.1):
        b.box(-w,w,0,.06,0,h,r,'nb');Q(b,-w+.18,w-.18,.30,h-.16,-.005,'jt_dark')
        if LV>0:
            for k in range(7):zz=.34+k*.09;b.box(-w+.18,w-.18,-.03,0,zz,zz+.03,r,'n')
            for e in(-w+.12,0,w-.12):b.box(e-.05,e+.05,-.045,0,.2,h-.1,r,'n')
        for e in(-1,1):
            f=[(e*w,.0,0),(e*w,(h)/KH,h),(e*w,0,h)];b.face(f if e>0 else f[::-1],r)
        zt=h+.52;a=w+.22;E=(h-.06)/KH
        for e in(-1,1):
            q=[(e*a,-.25,h-.06),(e*a,E,h-.06),(0,zt/KH,zt),(0,.2,zt),(e*.42,-.25,h+.29)];slab(b,q);under(b,[q[0],q[1],q[2],q[3],q[4]],.06);rim(b,*((q[0],q[1]) if e>0 else (q[1],q[0])),.06);bargeboard(b,q[0],q[4],(0,-1,0),.04,.12,r)
        q=[(-.42,-.25,h+.29),(.42,-.25,h+.29),(0,.2,zt)];slab(b,q);bargeboard(b,q[0],q[1],(0,-1,0),.04,.12,r);b.xz([(-w,h-.02),(w,h-.02),(.40,h+.24),(-.40,h+.24)],.0,.05,r)
        if LV>=0:X.capline(b,(0,.2,zt+.03),(0,zt/KH,zt+.03),.08,TI)
# ================================================================== things that stand beside it
def noticeboard(b,x,y,rot):
    """notice case of brushed steel on two round posts, a cove of sheet steel over it [placed from the snow photo and the 2015 photo: gap 3 cm]"""
    if LV<0:return
    with b.at(x,y,0,rot):
        P=[(-.44,2.46),(-.30,2.36),(-.13,2.30),(.13,2.28)]
        for (a,za),(c,zc) in zip(P,P[1:]):b.face([(-1.5,a,za),(1.5,a,za),(1.5,c,zc),(-1.5,c,zc)],'jt_steel');b.face([(-1.5,c,zc-.03),(1.5,c,zc-.03),(1.5,a,za-.03),(-1.5,a,za-.03)],'jt_steel')
        for yy,z,d in((-.44,2.46,1),(.13,2.28,-1)):q=[(-1.5,yy,z-.03),(1.5,yy,z-.03),(1.5,yy,z),(-1.5,yy,z)];b.face(q[::d],'jt_steel')
        for e in(-1,1):q=[(e*1.5,p,z) for p,z in P]+[(e*1.5,p,z-.03) for p,z in P[::-1]];b.face(q[::-e],'jt_steel')
        for e in(-1,1):b.tube((e*1.335,0,-.05),(e*1.335,0,2.27),.05,'jt_steel',10 if LV>0 else 5)
        b.box(-1.29,1.29,-.065,.065,.84,2.14,'jt_steel','')
        for f,r in((-1,0),(1,180)):
            with b.at(0,0,0,r):poster(b,-1.21,1.21,.91,2.07,-.066,5+f,'jt_purp' if f<0 else 'jt_paper')
def poster(b,x0,x1,z0,z1,y,seed,edge):
    """printed sheet: coloured margin, two headings, rows of small photographs"""
    Q(b,x0,x1,z0,z1,y,edge);m=.05;x0,x1,z0,z1=x0+m,x1-m,z0+m,z1-m;Q(b,x0,x1,z0,z1,y-.002,'jt_paper')
    if LV<1:Q(b,x0+.1,x1-.1,z0+.1,z1-.2,y-.004,'jt_pic3');return
    r=random.Random(seed);w=(x1-x0)/2;C=('jt_pic1','jt_pic2','jt_pic3','jt_pic4','jt_pic3','jt_blued');h=(z1-z0-.16)/4
    for k in(0,1):
        a=x0+w*k+.05;Q(b,a,a+w*.62,z1-.085,z1-.055,y-.004,'jt_blued');Q(b,a,a+w*.40,z1-.125,z1-.112,y-.004,'jt_blued')
        for j in range(4):
            x=a;z=z1-.16-h*(j+1)
            while x<x0+w*(k+1)-.13:
                g=min(r.choice((.115,.115,.14,.24)),x0+w*(k+1)-.04-x);Q(b,x,x+g,z+.045,z+h-.02,y-.004,r.choice(C));Q(b,x+.01,x+g*.8,z+.018,z+.026,y-.004,'jt_blued');x+=g+.03
def shelter(b,x,y,rot,w=3.25):
    """green notice shelter: barrel of green sheet on four legs, case in the middle, railing under it [placed from tf_ne_2018 and tf_north_2015]"""
    if LV<0:return
    with b.at(x,y,0,rot):
        m='jt_cage'
        for e in(-1,1):
            for f in(-.26,.26):b.box(e*w/2-.03,e*w/2+.03,f-.03,f+.03,-.05,2.06,m,'b')
            b.box(e*w/2-.02,e*w/2+.02,-.70,.70,2.00,2.05,m,'')
            for z in((.52,.92,1.12,1.94) if LV>0 else (1.5,)):b.box(e*w/2-.02,e*w/2+.02,-.23,.23,z-.02,z+.02,m,'sn')
        b.box(-w/2+.03,w/2-.03,-.09,.09,1.08,1.98,m,'')
        for f,r in((-1,0),(1,180)):
            with b.at(0,0,0,r):poster(b,-w/2+.12,w/2-.12,1.14,1.92,-.091,9+f,'jt_blue')
        for z in(.52,.92):b.box(-w/2+.03,w/2-.03,-.02,.02,z-.02,z+.02,m,'')
        if LV>0:
            for i in range(1,18):x_=-w/2+w*i/18;b.box(x_-.008,x_+.008,-.008,.008,.54,.90,m,'bt')
        n=8 if LV>0 else 4;H=w/2+.10;P=[(-.70*math.cos(math.pi*i/n),2.03+.32*math.sin(math.pi*i/n)**.8 if 0<i<n else 2.03) for i in range(n+1)]
        for (a,za),(c,zc) in zip(P,P[1:]):b.face([(-H,a,za),(H,a,za),(H,c,zc),(-H,c,zc)],'jt_green');b.face([(-H,c,zc-.02),(H,c,zc-.02),(H,a,za-.02),(-H,a,za-.02)],'jt_green')
        if LV>0:
            for e in(-H+.02,-w/6,w/6,H-.02):
                for (a,za),(c,zc) in zip(P,P[1:]):b.tube((e,a,za+.004),(e,c,zc+.004),.018,'jt_mat',4)
            for f in(-1,1):b.box(-H,H,f*.70-.015,f*.70+.015,2.00,2.04,m,'')
def tongfang():
    b=B('tongfang')
    with b.at(XW,Y1,0,-90):westfront(b)
    with b.at(XV,Y1,0,180):longside(b,True)
    with b.at(XW,Y0):longside(b,False)
    with b.at(XE,Y1+WO,0,180):wingend(b,False)
    with b.at(XV,Y0-WO):wingend(b,True)
    with b.at(XE,Y0-WO,0,90):eastside(b)
    a,c=5.47-.02,7.17+.02;p0,p1=XW+11.75-.82,XW+11.75+.82;d0,d1=WX-1.04,WX+1.04      # foot of the walls, broken only by the three doors
    base(b,[(XW,Y1-c),(XW,Y0),(p0,Y0)]);base(b,[(p1,Y0),(XV,Y0)]);base(b,[(XV,Y0),(XV,Y0-WO),(d0,Y0-WO)],'jt_cem');base(b,[(d1,Y0-WO),(XE,Y0-WO),(XE,Y1+WO),(XV,Y1+WO),(XV,Y1)],'jt_cem');base(b,[(XV,Y1),(XW,Y1),(XW,Y1-a)])
    zt=WZ+KW*WE-.05
    for s in(1,-1):                                             # west cheek of the wing: proud of the hall by WO, and above its roof
        y=Y1 if s>0 else Y0;ya=y+s*WO
        with b.at(XV,ya if s>0 else y,0,-90):Q(b,0,WO,0,zt,0,BK)
        yb=YC+s*3.6;f=[(XV,y,ZE+KH*EA-.2),(XV,y,zt),(XV,yb,zt),(XV,yb,ZH-KH*3.6-.2)];b.face(f if s<0 else f[::-1],BK)
    roofs(b);dormer(b,11.55,-1)
    noticeboard(b,XW-1.02,Y1+.53,-90)
    for x in(30.90,34.85):shelter(b,x,Y1+4.62,180)
    return b.build()
def build():return [tongfang()]
