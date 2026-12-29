"""Zone "arts": Tsinghua University Art Museum (Mario Botta), Academy of Arts & Design (Perkins+Will), Tsinghua Science Museum (the 2025-27 building site between them).
Museum: plan OSM, heights/columns/cubes/courses measured with a camera solved on ref/bld_axis/web_tam5.jpg.  Frame: s east along the south wall from the SW corner, t north.
Academy: the entrance is on the NORTH side (photos ref/z_arts, ref/bld_axis/web_art.jpg + satellite); massing checked on the model shown with the Science Museum model.
Science Museum: two joined T = pi, shape from the official architectural model (Beijing Daily 2025-09-15, https://news.bjd.com.cn/2025/09/15/11308661.shtml); footprints OSM."""
from zkit import *
import glob
PLAIN.update(z_tam_l1=((.485,.338,.275),.82,0),z_tam_l2=((.445,.303,.245),.82,0),z_tam_l3=((.52,.375,.312),.82,0),z_tam_d1=((.295,.168,.130),.82,0),z_tam_d2=((.330,.190,.146),.82,0),z_tam_avg=((.41,.265,.205),.82,0),
  z_tam_soffit=((.30,.215,.150),.8,0),z_tam_roof=((.44,.39,.31),.9,0),z_tam_neck=((.105,.112,.118),.45,.5),z_joint=((.13,.085,.066),.9,0),
  z_aad1=((.435,.298,.212),.8,0),z_aad2=((.40,.272,.193),.8,0),z_aad3=((.465,.323,.234),.8,0),z_aadj=((.105,.068,.048),.9,0),z_aad_glass=((.095,.135,.145),.05,0),z_aad_band=((.215,.27,.275),.25,0),z_aad_fr=((.050,.049,.045),.45,.3),z_aad_can=((.115,.120,.122),.42,.5),
  z_aad_roof=((.26,.265,.25),.85,0),z_aad_barrel=((.27,.29,.34),.4,.5),z_aad_sky=((.17,.27,.26),.15,.1),z_silver=((.60,.62,.62),.35,.6),
  z_sci_l=((.53,.415,.285),.8,0),z_sci_l2=((.49,.38,.258),.8,0),z_sci_d=((.36,.215,.125),.8,0),z_sci_red=((.16,.035,.022),.7,0),z_sci_glass=((.085,.105,.115),.06,0),z_sci_lou=((.58,.58,.56),.5,0))
def _font(n,alt='/System/Library/Fonts/Supplemental/Songti.ttc'):
    g=glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/'+n);return g[0] if g else alt
XING=_font('Xingkai.ttc');HEI='/System/Library/Fonts/STHeiti Medium.ttc'
# ------------------------------------------------------------------ stone skins
def gaps(L,za,zb,holes):
    """parts of 0..L left free by the holes that touch the band za..zb (hole edges are band edges)"""
    c=0;out=[]
    for a,e in sorted((h[0],h[1]) for h in holes if h[2]<zb-1e-4 and h[3]>za+1e-4):
        if a>c+1e-4:out.append((c,a))
        c=max(c,e)
    if c<L-1e-4:out.append((c,L))
    return out
def bands(kind,z0,z1,cuts):
    """[(za,zb,'l'|'d')] courses between z0 and z1, cut at the given heights"""
    B_=[]
    if kind=='tam':
        P=.7688
        for k in range(-1,36):
            for a,e,t in((k*P,k*P+.48,'l'),(k*P+.48,(k+1)*P,'d')):B_.append((a,e,'l' if e<1.0 else t))
        B_=[(0,.7688+.48,'l')]+[q for q in B_ if q[0]>.7688+.4799]
    elif kind=='sci':
        for k in range(46):B_+= [(k*.6,k*.6+.42,'l'),(k*.6+.42,(k+1)*.6,'d')]
    else:
        z=0;i=0;c=(1.05,1.05,.26,1.05,.55,1.05,.26)
        while z<40:B_.append((z,z+c[i%7],'l'));z+=c[i%7];i+=1
    out=[]
    for a,e,t in B_:
        zs=[max(a,z0)]+sorted(z for z in cuts if max(a,z0)+1e-4<z<min(e,z1)-1e-4)+[min(e,z1)]
        out+=[(p,q,t) for p,q in zip(zs,zs[1:]) if q-p>1e-4]
    return out
T=dict(tam=(('z_tam_l1','z_tam_l1','z_tam_l2','z_tam_l3'),('z_tam_d1','z_tam_d1','z_tam_d2'),'z_tam_avg'),sci=(('z_sci_l','z_sci_l','z_sci_l2'),('z_sci_d',),'z_sci_l'),aad=(('z_aad1','z_aad1','z_aad2','z_aad3'),('z_aad1',),'z_aad1'))
def skin(b,L,z0,z1,kind='tam',holes=(),y=0,rng=random.Random(7),plain=False):
    """coursed stone wall facing -y; holes (x0,x1,z0,z1)"""
    l,d,avg=T[kind];cuts=sorted({round(z,4) for h in holes for z in h[2:4] if z0<z<z1})
    q=lambda x0,x1,a,e,m:b.face([(x0,y,a),(x1,y,a),(x1,y,e),(x0,y,e)],m)
    if plain or (LV<0 and kind!='tam'):
        zs=[z0]+cuts+[z1]
        for a,e in zip(zs,zs[1:]):
            for x0,x1 in gaps(L,a,e,holes):q(x0,x1,a,e,avg)
        return
    j=.04 if kind=='aad' else .012
    for a,e,t in bands(kind,z0,z1,cuts):
        G=gaps(L,a,e,holes);jj=j if (LV>1 or kind=='aad') and e-a>.1 else 0
        for x0,x1 in G:
            if jj:q(x0,x1,a,a+jj,'z_aadj' if kind=='aad' else 'z_joint')
            if LV<1:q(x0,x1,a+jj,e,(l if t=='l' else d)[0]);continue
            x=x0;first=True
            while x<x1-1e-4:
                w=(rng.uniform(1.15,1.6) if kind=='aad' else rng.uniform(.8,2.2))*(.55 if first else 1);first=False;n=x+w
                if x1-n<.5:n=x1
                m=rng.choice(l if t=='l' else d)
                if kind=='aad' and x>x0:q(x,x+.026,a+jj,e,'z_aadj');q(x+.026,n,a+jj,e,m)
                else:q(x,n,a+jj,e,m)
                x=n
def up(b,x0,x1,y0,y1,z,m):b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m)
def down(b,x0,x1,y0,y1,z,m):b.face([(x0,y0,z),(x0,y1,z),(x1,y1,z),(x1,y0,z)],m)
def patch(b,A,B_,C,D,nx,nz,glass,fr,w=.07,h=.09,lv=None):
    """glazed quad A B C D (CCW from outside, A-B bottom) with raised bars"""
    lv=LV if lv is None else lv;A,B_,C,D=map(V,(A,B_,C,D));b.face([A,B_,C,D],glass)
    if lv<0:return
    n=(B_-A).cross(D-A).normalized();P=lambda u,v:(A*(1-u)+B_*u)*(1-v)+(D*(1-u)+C*u)*v
    def bar(p,q):
        t=(q-p).normalized();s=n.cross(t)*w/2;o=n*(h if lv>0 else .02);a,c,e,g=p-s,p+s,q+s,q-s
        b.face([a+o,g+o,e+o,c+o][::-1] if (g-a).cross(c-a).dot(n)<0 else [a+o,g+o,e+o,c+o][::1],fr) if 0 else None
        f=[a+o,c+o,e+o,g+o]
        if (f[1]-f[0]).cross(f[3]-f[0]).dot(n)<0:f=f[::-1]
        b.face(f,fr)
        if lv>0:
            for u,v,sd in((a,g,-1),(c,e,1)):
                f=[u,v,v+o,u+o]
                if (f[1]-f[0]).cross(f[3]-f[0]).dot(s*sd)<0:f=f[::-1]
                b.face(f,fr)
    for i in range(nx+1):bar(P(i/nx,0),P(i/nx,1))
    for k in range(nz+1):bar(P(0,k/nz),P(1,k/nz))
def glz(b,p,q,z0,z1,bay=2.0,row=2.4,glass='glass_b',fr='alu_dark',**k):
    """vertical glazing from p to q (outside on the right hand)"""
    L=math.dist(p,q)
    with edge(b,p,q):curtain(b,0,L,z0,z1,max(1,round(L/bay)),max(1,round((z1-z0)/row)),0,glass,fr,**k)
# ------------------------------------------------------------------ Art Museum
def tam(s):
    s.cx,s.cy=880.2,-237.63;s.A=math.degrees(math.atan2(4.79,154.85));b=s.b;L,W=154.93,58.4;ZS,ZT=14.607,26.908;RT=23.8;ZP=12.6;R0,R1=18.,141.7;SL=107.6;S0,S1=27.2,36.0;rg=s.rng
    def wl(p,q,z0,z1,holes=(),sym=True,**k):
        n=math.dist(p,q)
        with edge(b,p,q):skin(b,n,z0,z1,'tam',holes,rng=rg,**k)
        if sym:
            with edge(b,(q[0],W-q[1]),(p[0],W-p[1])):skin(b,n,z0,z1,'tam',[(n-h[1],n-h[0],h[2],h[3]) for h in holes],rng=rg,**k)
    def gl(p,q,z0,z1,sym=True,**k):
        glz(b,p,q,z0,z1,**k)
        if sym:glz(b,(q[0],W-q[1]),(p[0],W-p[1]),z0,z1,**k)
    def ud(f,x0,x1,y0,y1,z,m,sym=True):
        f(b,x0,x1,y0,y1,z,m)
        if sym:f(b,x0,x1,W-y1,W-y0,z,m)
    H=[(0,8.5,0,6.7),(0,12,6.7,ZS),(R0,R1,ZP,RT),(80,R1,0,ZP),(R1,L,0,ZS)]
    wl((0,0),(L,0),0,ZT,H+[(18.2,32.2,0,6.0)],False)                                   # south, with the delivery opening
    with edge(b,(L,W),(0,W)):skin(b,L,0,ZT,'tam',[(L-h[1],L-h[0],h[2],h[3]) for h in H],rng=rg)
    wl((0,W),(0,0),0,ZT,[(0,16.4,0,ZS),(42,W,0,ZS),(16.4,42,6.7,ZS)],False)
    wl((L,0),(L,S0),ZS,ZT,(),False);wl((L,S0),(SL,S0),ZS,ZT,(),False);wl((L,S1),(L,W),ZS,ZT,(),False);wl((SL,S1),(L,S1),ZS,ZT,(),False)                                         # two prongs and the slot between them
    # soffit of the upper box
    F='z_tam_soffit'
    ud(down,0,12,0,16,ZS,F);down(b,0,4,16,W-16,ZS,F);ud(down,80,R1,4.2,13,ZS,F);down(b,SL,L,13,S0,ZS,F);down(b,SL,L,S1,W-13,ZS,F);ud(down,R1,L,0,13,ZS,F)
    # long recess with 15 hanging cubes on each long side
    ud(down,R0,R1,0,4.2,RT,F);ud(up,R0,80,0,4.5,ZP,'z_tam_l2')
    wl((R0,0),(R0,4.2),ZP,RT);wl((R1,4.2),(R1,0),ZS,RT)
    gl((R0,4.2),(80,4.2),ZP,RT,bay=2.03,row=2.2,glass='glass_blue');gl((80,4.2),(R1,4.2),ZS,RT,bay=2.03,row=2.2,glass='glass_blue')
    cw=6.3;g=(R1-R0-15*cw)/16;Z0,Z1=ZS,21.52
    for i in range(15):
        x=R0+g+(cw+g)*i;p=LV<0
        wl((x,0),(x+cw,0),Z0,Z1,plain=False);wl((x+cw,0),(x+cw,4.2),Z0,Z1,plain=p);wl((x,4.2),(x,0),Z0,Z1,plain=p);ud(up,x,x+cw,0,4.2,Z1,'z_tam_l2');ud(down,x,x+cw,0,4.2,Z0,F)
    seg={2:28,1:20,0:12}.get(LV,8);GX=[R0+g/2+(cw+g)*k for k in range(16)]
    for x in GX:
        for t in(3.5,W-3.5):
            if LV>=0 and not(x>90):b.lathe([(.3,ZP if x<80 else 0),(.3,RT)],'z_tam_neck',max(8,seg//2),x,t)
            elif LV>=0:b.lathe([(.3,ZS),(.3,RT)],'z_tam_neck',8,x,t)
    # round striped columns with steel necks
    def col(x,t):
        if LV<0:b.lathe([(.9,0),(.9,12.2)],'z_tam_avg',8,x,t)
        else:
            for a,e,k in bands('tam',0,12.2,()):b.lathe([(.9,a),(.9,e)],'z_tam_l1' if k=='l' else 'z_tam_d1',seg,x,t)
        b.lathe([(.9,12.2),(0,12.2)],'z_tam_d2',seg,x,t);b.lathe([(.46,12.2),(.46,ZS)],'z_tam_neck',max(8,seg//2),x,t)
        if LV>0:b.lathe([(1.02,0),(1.02,.22),(.9,.22)],'steel',seg,x,t)
    for x in GX[9:]+[L-3.1]:col(x,3.6);col(x,W-3.6)
    for x in(L-3.1,126.5):col(x,23.5);col(x,39.7)
    # west half: solid podium, corner rooms under the overhang
    with edge(b,(80,0),(80,4.5)):skin(b,4.5,0,ZP,'tam',rng=rg)
    with edge(b,(80,W-4.5),(80,W)):skin(b,4.5,0,ZP,'tam',rng=rg)
    gl((80,4.5),(80,12.6),0,ZS,bay=2.1);gl((80,12.6),(97.5,12.6),0,ZS,bay=1.75,row=2.45);gl((3.5,3.5),(12,3.5),0,ZS,bay=2.1,row=1.85,glass='glass_blue');glz(b,(3.5,W-3.5),(3.5,3.5),0,ZS,2.1,1.85,'glass_blue')
    wl((8.5,3.5),(8.5,0),0,6.7);wl((12,3.5),(12,0),6.7,ZS);ud(up,8.5,12,0,3.5,6.7,'z_tam_l2')
    with edge(b,(0,16.4),(3.5,16.4)):skin(b,3.5,0,6.7,'tam',rng=rg)
    with edge(b,(3.5,42),(0,42)):skin(b,3.5,0,6.7,'tam',rng=rg)
    up(b,0,3.5,16.4,42,6.7,'z_tam_l2')
    with edge(b,(18.2,0),(18.2,6)):skin(b,6,0,6,'tam',rng=rg)
    with edge(b,(32.2,6),(32.2,0)):skin(b,6,0,6,'tam',rng=rg)
    down(b,18.2,32.2,0,6,6.0,F)
    with edge(b,(18.2,6),(32.2,6)):
        b.face([(0,0,0),(14,0,0),(14,0,6),(0,0,6)],'grille')
        if LV>0:
            for i in range(15):b.box(i-.04,i+.04,-.08,0,0,6,'alu_dark','nbt')
    if LV>=0:
        for x in(21.5,29):b.lathe([(.25,0),(.25,6)],'z_tam_neck',10,x,1.2)
    # stone cores and glazed hall
    def core(x0,x1,t0,t1,w='',sym=False):
        for k,(p,q) in enumerate((((x0,t0),(x1,t0)),((x1,t0),(x1,t1)),((x1,t1),(x0,t1)),((x0,t1),(x0,t0)))):
            if 'senw'[k] not in w:wl(p,q,0,ZS,(),sym)
    core(97.5,107.7,12,21.5,'n',True);core(131.7,142,16,25);core(131.7,142,40,49)
    glz(b,(SL,21.5),(SL,W-21.5),0,ZS,1.92,2.45);glz(b,(SL,S0),(SL,S1),ZS,26.2,1.76,2.3);wl((SL,S0),(SL,S1),26.2,ZT,(),False)
    b.box(SL,114.4,23,35.4,4.1,4.4,'alu_dark','w');glz(b,(114.4,23),(114.4,35.4),0,4.1,1.55,2.05,'glass');glz(b,(SL,23),(114.4,23),0,4.1,1.7,2.05,'glass');glz(b,(114.4,35.4),(SL,35.4),0,4.1,1.7,2.05,'glass')
    if LV>0:
        for x,y,r in((114.4,26.1,90),(114.4,32.3,90)):
            with b.at(x,y,0,r):b.box(-1.5,1.5,-.9,0,2.6,2.75,'steel','n');[b.box(e-.03,e+.03,-.09,0,.9,1.6,'steel') for e in(-.12,.12)]
        with edge(b,(80,12.6),(97.5,12.6)):
            for x in(5,8.5,12):b.box(x-.04,x+.04,-.12,0,.9,1.7,'steel')
            b.box(3.4,13.8,-1.6,0,3.0,3.2,'alu_dark','n')
    # glazed bridge in the slot
    x0,x1=124,137.2;a,c=15.0,19.4;down(b,x0,x1,S0,S1,a-.35,'alu_dark');up(b,x0,x1,S0,S1,c+.1,'skylight')
    for p,q in(((x1,S0),(x1,S1)),((x0,S1),(x0,S0))):
        glz(b,p,q,a,c,4.4,2.2,'glass_b','alu_white')
        with edge(b,p,q):
            b.box(0,8.8,-.12,0,a-.35,a,'alu_dark','n');b.box(0,8.8,-.12,0,c,c+.1,'alu_white','n')
            if LV>=0:
                for u,v in(((0,a),(2.2,c)),((2.2,c),(4.4,a)),((4.4,a),(6.6,c)),((6.6,c),(8.8,a))):b.tube((u[0],-.16,u[1]),(v[0],-.16,v[1]),.09,'alu_white',6)
    # roof: parapet, paving, skylight boxes on the 8.15 m grid
    O=[(0,0),(L,0),(L,S0),(SL,S0),(SL,S1),(L,S1),(L,W),(0,W)];ZR=26.05
    b.sweep(O,[(0,ZT-.001),(-.55,ZT),(-.55,ZR)],'z_tam_l3',True)
    up(b,.5,SL-.5,.5,W-.5,ZR,'z_tam_roof');up(b,SL-.5,L-.5,.5,S0-.5,ZR,'z_tam_roof');up(b,SL-.5,L-.5,S1+.5,W-.5,ZR,'z_tam_roof')
    for i in range(16):
        x=23.4+8.12*i
        for k in range(6):
            t=8.8+8.16*k;big=(k in(1,4) and i in(2,6,10,14))
            if x>SL-3 and k in(2,3):continue
            if big:
                b.box(x-4.5,x+4.5,t-4.5,t+4.5,ZR,ZR+1.5,'alu_white','bt');up(b,x-4.5,x+4.5,t-4.5,t+4.5,ZR+1.5,'alu_white')
                if LV>=0:patch(b,(x-4.1,t-4.1,ZR+1.505),(x+4.1,t-4.1,ZR+1.505),(x+4.1,t+4.1,ZR+1.505),(x-4.1,t+4.1,ZR+1.505),5,5,'skylight','alu_white',.12,.05)
            else:
                b.box(x-1.5,x+1.5,t-1.5,t+1.5,ZR,ZR+2.3,'alu_grey','bt');up(b,x-1.5,x+1.5,t-1.5,t+1.5,ZR+2.3,'acbox')
                if LV>0:b.box(x-1.6,x+1.6,t-1.6,t+1.6,ZR+1.95,ZR+2.15,'alu_white','');b.box(x-1.25,x+1.25,t-1.54,t-1.5,ZR+.5,ZR+1.8,'grille','n')
    for t in(8.6,W-8.6):
        b.box(4.5,20,t-4,t+4,ZR,ZR+1.0,'z_tam_l2','bt');up(b,4.5,20,t-4,t+4,ZR+1.0,'grille')
        for x in(8.4,16):
            b.box(x-2.3,x+2.3,t-2.3,t+2.3,ZR+1.0,ZR+2.6,'acbox','b')
            if LV>=0:b.lathe([(1.6,ZR+2.6),(1.6,ZR+3.0),(1.52,ZR+3.0),(1.52,ZR+2.85)],'steel',16 if LV>0 else 8,x,t);b.lathe([(1.53,ZR+2.85),(0,ZR+2.85)],'grille',16 if LV>0 else 8,x,t)
        b.box(4.2,8,abs(t-1)+(6 if t<30 else -9),abs(t-1)+(9 if t<30 else -6),ZR,ZR+2.6,'acbox','b')
    # lettering
    if LV>=0:
        def logo(x,zt,w):
            c=w/11.65;h=c*.88
            C=[(0,3,0),(1,2,1),(1,2,2),(4.85,5.85,0),(3.85,4.85,1),(2.85,3.85,2),(4.85,5.85,2),(6.65,8.65,0),(9.65,11.65,0),(6.65,7.65,1),(8.65,9.65,1),(10.65,11.65,1),(6.65,7.65,2),(10.65,11.65,2)]
            for a,e,r in C:b.box(x+a*c,x+e*c,-.18,0,zt-(r+1)*h,zt-r*h,'z_silver','n')
        en=LV>0
        with edge(b,(L,0),(L,S0)):logo(S0-2.7-5.9,24.3,5.9)
        with edge(b,(L,S1),(L,W)):
            text(b,'清華大学',3.75,0,23.4,1.28,'z_silver',XING,.14,1.0);text(b,'艺术博物馆',8.2,0,23.45,1.05,'z_silver',HEI,.14,1.12)
            if en:text(b,'TSINGHUA UNIVERSITY ART MUSEUM',6.1,0,22.6,.68,'z_silver','/System/Library/Fonts/Supplemental/Arial Bold.ttf',.08,1.0)
        with edge(b,(0,0),(L,0)):
            logo(2.3,24.7,4.1);text(b,'清華大学',8.1,0,23.55,.92,'z_silver',XING,.12,1.0);text(b,'艺术博物馆',11.4,0,23.6,.76,'z_silver',HEI,.12,1.06);text(b,'黄如论馆',11.4,0,21.75,.86,'z_silver',HEI,.12)
            if en:text(b,'TSINGHUA UNIVERSITY ART MUSEUM',9.85,0,22.95,.5,'z_silver','/System/Library/Fonts/Supplemental/Arial Bold.ttf',.07,1.0);text(b,'HUANG RULUN BUILDING',11.4,0,21.25,.33,'z_silver','/System/Library/Fonts/Supplemental/Arial Bold.ttf',.07,1.0)
# ------------------------------------------------------------------ Academy of Arts & Design
def quarter(b,p,q,d,z,h,m,n,wall='z_aad1',ends=(1,1)):
    """quarter barrel: foot line p->q at height z, rising over depth d to the right hand side; ends closed with stone"""
    L=math.dist(p,q);C=[(-d*(1-math.cos(a)),z+h*math.sin(a)) for a in [math.pi/2*i/n for i in range(n+1)]]
    with edge(b,p,q):
        P=[(-(d*math.sin(math.pi/2*i/n)),z+h*(1-(1-math.sin(math.pi/2*i/n))**1.8)) for i in range(n+1)]
        for (y0,z0),(y1,z1) in zip(P,P[1:]):b.face([(0,y1,z1),(L,y1,z1),(L,y0,z0),(0,y0,z0)],m,None,True)
        for x,r in((0,0),(L,1)):
            if ends[r]:
                f=[(x,y,zz) for y,zz in P]+[(x,-d,z)];f=[f[-1]]+f[:-1]
                for i in range(1,len(f)-1):t=[f[0],f[i],f[i+1]];b.face(t if r==1 else t[::-1],wall)
def saw(b,u0,u1,v0,v1,z,h):
    """monitor: vertical glazing to the north, metal slope down to the south"""
    G='z_aad_sky';M='acbox';b.face([(u0,v0,z),(u1,v0,z),(u1,v1,z+h),(u0,v1,z+h)],M);b.face([(u1,v1,z),(u0,v1,z),(u0,v1,z+h),(u1,v1,z+h)],G)
    b.face([(u1,v0,z),(u1,v1,z),(u1,v1,z+h)],M);b.face([(u0,v1,z),(u0,v0,z),(u0,v1,z+h)],M)
    if LV>0:
        with b.at(u1,v1,0,180):
            for i in range(4):x=(u1-u0)*i/3;b.box(max(0,x-.05),min(u1-u0,x+.05),-.05,0,z,z+h,'alu_white','nb')
def academy(s):
    s.cx,s.cy,s.A=942.1,-435.6,2.1;b=s.b;rg=s.rng;S='z_aad1'
    U0,U1,U2=-87.,-6.,112.4;WN,WS,WZ=18.2,-30.6,20.5;MN,MS,MZ=17.2,-74.4,26.2;PA,PB=-21.,-7.
    def wl(p,q,z0,z1,holes=()):
        with edge(b,p,q):skin(b,math.dist(p,q),z0,z1,'aad',holes,rng=rg)
    def slot(p,q,x0,x1,z0,z1,n=1,k=None,dep=.45,fr='z_aad_fr'):
        """recessed glazing in a hole of wall p-q"""
        with edge(b,p,q):
            for f in([(x0,0,z0),(x0,dep,z0),(x0,dep,z1),(x0,0,z1)],[(x1,0,z1),(x1,dep,z1),(x1,dep,z0),(x1,0,z0)],[(x0,0,z1),(x0,dep,z1),(x1,dep,z1),(x1,0,z1)],[(x0,dep,z0),(x0,0,z0),(x1,0,z0),(x1,dep,z0)]):b.face(f,'z_aad2')
            curtain(b,x0,x1,z0,z1,n,k or max(1,round((z1-z0)/2.4)),dep,'z_aad_glass',fr)
    def win(p,q,rows,xs,w,h,n=2):
        """regular window holes for a side without photos"""
        H=[(x-w/2,x+w/2,z,z+h) for z in rows for x in xs]
        return H,lambda:[slot(p,q,*o,n=n,k=1 if h<2.2 else 2,dep=.3) for o in H]
    # west part ---------------------------------------------------------------
    e=-4.6;wl((e,WN),(U0,WN),0,WZ,[(e-PB,e-PA,0,5.8)])
    wl((e,MN),(e,WN),0,WZ);up(b,U1,e,MN,WN,WZ-.001,S)
    p,q=(U0,WN),(U0,WS);H,f=win(p,q,(1.2,5.4,9.6,13.8),(14,22,30,38),1.5,2.6,1);H.append((.9,3.0,9.7,WZ-.7));wl(p,q,0,WZ,H);f();slot(p,q,.9,3.0,9.7,WZ-.7,1,3,.5)
    if LV>0:                                                                               # the tilted open pane in the corner slot
        with edge(b,p,q):b.face([(1.0,.1,16.8),(2.9,-.75,13.2),(2.9,-.7,13.2),(1.0,.15,16.8)],'z_aad_fr');patch(b,(.91,-.55,13.3),(2.99,-.55,13.3),(2.99,.2,16.8),(.91,.2,16.8),1,1,'glass_blue','z_aad_fr',.06,.03);b.face([(.91,.22,16.8),(2.99,.22,16.8),(2.99,-.53,13.3),(.91,-.53,13.3)],'z_aad_fr')
    p,q=(U0,WS),(U1,WS);H,f=win(p,q,(1.2,5.9,10.6,15.3),[5+8*i for i in range(8)],5.4,2.1,4);H=H+[(PA-U0,PB-U0,0,5.8)];wl(p,q,0,WZ,H);f()
    # passage through the building
    for x,a in((PA,1),(PB,-1)):
        p,q=((x,WS),(x,WN)) if a>0 else ((x,WN),(x,WS))
        wl(p,q,0,5.8)
    down(b,PA,PB,WS,WN,5.8,'conc_dark')
    if LV>0:
        for v in range(-26,17,6):b.box(PA,PB,v-.2,v+.2,5.5,5.79,'z_aad_can','t')
    quarter(b,(U0+.03,WS+14.6),(-24,WS+14.6),14.6,WZ-1.2,6.2,'z_aad_barrel',8 if LV>0 else 4)
    with edge(b,(U0,WS),(-24,WS)):skin(b,63,WZ,WZ+5.0,'aad',rng=rg)
    C1=[(-25,7.5),(-25,-12),(-10,-12),(-10,7.5)]
    b.fill([(x,y,WZ-1.2) for x,y in((U0,WS),(-6,WS),(-6,WN),(U0,WN))],'z_aad_roof',[[(x,y,WZ-1.2) for x,y in C1]])
    b.sweep([(-23.9,WS),(U1,WS)],[(0,WZ-.001),(-.5,WZ),(-.5,WZ-1.2)],S);b.sweep([(e,WN),(U0,WN),(U0,WS+14.6)],[(0,WZ-.001),(-.5,WZ),(-.5,WZ-1.2)],S)
    # main part --------------------------------------------------------------
    wl((U2,MN),(U1,MN),6.6,MZ);wl((-3.9,MN),(U1,MN),0,6.6)
    p,q=(U1,MN),(U1,MS);H=[(0,MN-WS,0,WZ-1.2),(1.2,4.4,WZ+.3,MZ-.6)];xs=[MN-WS+6+8*i for i in range(5)];H2,f=win(p,q,(1.2,5.9,10.6,15.3,20.),xs,5.4,2.1,4);wl(p,q,0,MZ,H+H2);f();slot(p,q,1.2,4.4,WZ+.3,MZ-.6,2,2,.4)
    p,q=(U1,MS),(U2,MS);H,f=win(p,q,(1.2,5.9,10.6,15.3,20.),[6+8*i for i in range(14)],5.4,2.1,4);wl(p,q,0,MZ,H);f()
    p,q=(U2,MS),(U2,MN);H=[(x-.6,x+.6,a,c) for x in(12,26,40,54,68,82) for a,c in((2.,9.),(12.,22.))];wl(p,q,0,MZ,H);[slot(p,q,*o,n=1,dep=.4) for o in H]
    ZR=MZ-.7;C2=[(60.5,13.4),(60.5,-17),(77.7,-17),(77.7,13.4)];C3=[(0,-28.2),(0,-44.5),(50,-44.5),(50,-28.2)];C4=[(54,-32),(54,-48),(79.5,-48),(79.5,-21),(63,-21),(63,-32)];C5=[(84,-60),(84,-73.4),(100,-73.4),(100,-60)]
    b.fill([(x,y,ZR) for x,y in((U1,MS),(U2,MS),(U2,MN),(U1,MN))],'z_aad_roof',[[(x,y,ZR) for x,y in c] for c in(C2,C3,C4,C5)])
    for c,z in((C1,6.6),(C2,.05),(C3,.05),(C4,.05),(C5,20.5)):
        top=WZ-1.2 if c is C1 else ZR
        c_=c[::-1]
        for p,q in zip(c_,c_[1:]+c_[:1]):
            L=math.dist(p,q)
            with edge(b,p,q):curtain(b,0,L,z,top-1.2,max(2,round(L/(1.6 if LV>0 else 3.2))),max(2,round((top-1.2-z)/4.2)),0,'glass_b','alu_grey',lv=min(LV,0));b.face([(0,0,top-1.2),(L,0,top-1.2),(L,0,top+.35),(0,0,top+.35)],S)
        b.sweep(c_,[(0,top+.35),(-.3,top+.35),(-.3,top)],S,True);b.fill([(x,y,z) for x,y in c],'conc_dark' if c is not C5 else 'z_aad_roof')
    if LV>=0:
        for u in(88,92,96):b.box(u-.2,u+.2,-73.4,-60,ZR-.5,ZR+.1,'alu_grey','ns')
        b.box(84,100,-67.1,-66.7,ZR-.45,ZR,'alu_grey','ew')
    b.sweep([(U2,MN),(U1,MN),(U1,MS),(U2,MS)],[(0,MZ-.001),(-.5,MZ),(-.5,ZR)],S)
    quarter(b,(100.5,-69.97),(100.5,17.17),11.9,ZR,7.6,'z_aad_barrel',8 if LV>0 else 4)
    with edge(b,(U2,-70),(U2,MN)):skin(b,87.2,MZ,ZR+7.6,'aad',rng=rg)
    quarter(b,(U1+.03,-57),(83.5,-57),17.4,ZR,5.8,'z_aad_barrel',8 if LV>0 else 4)
    with edge(b,(U1,MS),(83.5,MS)):skin(b,89.5,MZ,ZR+5.8,'aad',rng=rg)
    # roof monitors
    m=[(u0,u1,v,5.2,3.) for u0,u1 in((-2.8,2.8),(10,16),(35,46.5)) for v in(6,-1,-8,-15)]+[(79.8,84,v,4,2.6) for v in(10,2,-6,-14)]+[(u,u+4,-51,4,2.4) for u in(12,20,28,36)]
    for u0,u1,v,d,h in m:saw(b,u0,u1,v,v+d,ZR,h)
    for u0,u1 in((-79.5,-74),(-71,-65.4),(-44,-38.5),(-35.5,-30)):
        for v in(5,-1,-12.5) if 0 else (4.5,-8.5):saw(b,u0,u1,v,v+5.8,WZ-1.2,2.7)
    for u0,u1,z in((-63,-47,WZ-1.2),(19,30.5,ZR)):
        for k in range(4):
            v=-14+5.2*k;zz=z+2.2;b.face([(u0,v,z+.3),(u1,v,z+.3),(u1,v+2.4,zz),(u0,v+2.4,zz)],'z_aad_sky');b.face([(u1,v+4.8,z+.3),(u0,v+4.8,z+.3),(u0,v+2.4,zz),(u1,v+2.4,zz)],'z_aad_sky')
            b.face([(u1,v,z+.3),(u1,v+4.8,z+.3),(u1,v+2.4,zz)],'alu_white');b.face([(u0,v+4.8,z+.3),(u0,v,z+.3),(u0,v+2.4,zz)],'alu_white');b.box(u0,u1,v,v+4.8,z,z+.3,'alu_white','bt')
            if LV>0:b.tube((u0,v+2.4,zz),(u1,v+2.4,zz),.09,'alu_white',5)
    if LV>=0:
        for u,v,n in((8,-24,3),(20,-24,3),(46,-24,2),(52,3,2),(88,0,3),(88,-22,3),(88,-40,3),(94,8,2),(-4,-50,2)):s.ac(u,v,ZR,n)
        s.head(86,92,-52,-46,ZR,3,S,'z_aad_roof');s.head(-3,1,-22,-17,ZR,3,S,'z_aad_roof')
    # north front: long glass slab leaning out over a curved stone podium ------------
    A0,A1=-5.6,91.8;z0,z1=10.5,25.2;vb,vt,bb=26.0,27.3,21.8
    n=66 if LV>0 else 33;patch(b,(A1,vb,z0),(A0,vb,z0),(A0,vt,z1),(A1,vt,z1),n,8,'z_aad_glass','z_aad_fr',.045,.09)
    if LV>=0:
        for z in(13.4,17.2,21.0):                                                         # floor edges shining through
            for k,(a,c) in enumerate(((z,z+.55),)):
                y=lambda zz:vb+(vt-vb)*(zz-z0)/(z1-z0)+.012;b.face([(A1,y(a),a),(A0,y(a),a),(A0,y(c),c),(A1,y(c),c)],'z_aad_band')
        y=vt-.18;b.face([(A1,y+.17,24.2),(A0,y+.17,24.2),(A0,y+.2,24.9),(A1,y+.2,24.9)],'z_aad_band')
    patch(b,(A0,vb,z0),(A0,bb,z0),(A0,bb+.9,z1),(A0,vt,z1),3,8,'z_aad_glass','z_aad_fr',.07,.10);patch(b,(A1,bb,z0),(A1,vb,z0),(A1,vt,z1),(A1,bb+.9,z1),3,8,'z_aad_glass','z_aad_fr',.07,.10)
    b.face([(A1,bb,z0),(A0,bb,z0),(A0,bb+.9,z1),(A1,bb+.9,z1)][::-1],'z_aad_fr');b.face([(A0,bb+.9,z1),(A1,bb+.9,z1),(A1,vt,z1),(A0,vt,z1)],'alu_grey');b.face([(A0,vb,z0),(A1,vb,z0),(A1,bb,z0),(A0,bb,z0)],'z_aad_fr')
    wl((A1-2,bb-.1),(A0+1.6,bb-.1),0,23.);wl((A0+1.6,bb-.1),(A0+1.6,MN),0,23.);wl((A1-2,MN),(A1-2,bb-.1),0,23.);up(b,A0+1.6,A1-2,MN,bb-.1,22.99,'z_aad_roof')
    N=[(2+110.4*i/16,0) for i in range(17)];N=[(u,31.9+4.2*(1-((u-60)/58)**2) if u<60 else 32.3+3.8*(1-((u-60)/52.4)**2)) for u,_ in N];zp=7.5
    for p,q in zip(N[::-1],N[::-1][1:]):wl(p,q,0,zp)
    wl(N[0],(2,24),0,zp);wl((U2,MN),N[-1],0,zp)
    b.sweep([(U2,MN)]+N[::-1],[(0,zp-.001),(-.45,zp),(-.45,zp-.8)],S)
    I_=[(u,v-1.3) for u,v in N];zi=zp-.15                                                      # raked strip light between podium and slab
    b.fill([(x,y,zp-.8) for x,y in [(2,MN),(U2,MN)]+N[::-1]],'z_aad_roof')
    for (u0,v0),(u1,v1) in zip(I_,I_[1:]):patch(b,(u1,v1,zi-.6),(u0,v0,zi-.6),(u0,vb-.02,z0+.02),(u1,vb-.02,z0+.02),5 if LV>0 else 2,1,'z_aad_glass','z_aad_fr',.045,.08)
    for (u,v),k in((I_[0],0),(I_[-1],1)):f=[(u,v,zi-.6),(u,bb,zi-.6),(u,bb,z0+.02),(u,vb-.02,z0+.02)];b.face(f if k==0 else f[::-1],'z_aad_glass')
    up(b,A1,U2,bb,vb-.02,z0+.02,'z_aad_fr');b.face([(A1-2,bb,zi-.6),(U2,bb,zi-.6),(U2,bb,z0+.02),(A1-2,bb,z0+.02)],'z_aad_fr');b.face([(A0,bb,0),(A0+1.6,bb,0),(A0+1.6,bb,z0),(A0,bb,z0)],S)
    # raked entrance glass under the slab's west end
    patch(b,(2,31.6,0),(A0,31.6,0),(A0,vb,z0),(2,vb,z0),5,4,'z_aad_glass','z_aad_fr',.08,.10);patch(b,(A0,31.6,0),(A0,bb,0),(A0,bb,z0),(A0,vb,z0),5,4,'z_aad_glass','z_aad_fr',.08,.10)
    # low glass prism along the west wall with the stone box of gate A
    a0,a1,h=PA-.2,-64.,9.8;f=24.;ft=22.3;patch(b,(a0,f,.5),(a1,f,.5),(a1,ft,h),(a0,ft,h),30 if LV>0 else 15,4,'z_aad_glass','z_aad_fr',.07,.12)
    patch(b,(a1,f,.5),(a1,WN,.5),(a1,WN,h),(a1,ft,h),2,4,'z_aad_glass','z_aad_fr',.09,.12);patch(b,(a0,WN,.5),(a0,f,.5),(a0,ft,h),(a0,WN,h),2,4,'z_aad_glass','z_aad_fr',.09,.12)
    patch(b,(a0,ft,h),(a1,ft,h),(a1,WN,h+.5),(a0,WN,h+.5),30 if LV>0 else 15,1,'z_aad_sky','z_aad_fr',.07,.08);b.box(a1-.35,a0,WN,f+.35,0,.5,S,'sb')
    for x,r in((a0,0),(a1,1)):t=[(x,WN,h),(x,ft,h),(x,WN,h+.5)];b.face(t if r==0 else t[::-1],'z_aad_fr')
    p,q=(-41,26.2),(-57,26.2);D=(3.4,6.6,.15,3.6);wl(p,q,0,8.2,[D]);wl((-57,26.2),(-57,21),0,8.2);wl((-41,21),(-41,26.2),0,8.2);up(b,-57,-41,21,26.2,8.2,S)
    slot(p,q,*D,n=4,k=2,dep=.35)
    with edge(b,p,q):
        b.box(2.6,7.4,-1.4,0,0,.15,'granite','nb')
        if LV>0:text(b,'A',8.1,-.03,2.75,.85,'z_aad_fr','/System/Library/Fonts/Supplemental/Arial Bold.ttf',.08);[b.box(x-.03,x+.03,.2,.35,.9,1.9,'steel') for x in(4.8,5.2)]
    # oval steel canopy ----------------------------------------------------------
    cu,cv,ra,rb=-16.5,25.6,25.,17.;zc=lambda v:7.1+.045*(v-cv);K=48 if LV>0 else 24 if LV==0 else 12;C='z_aad_can'
    E=[(cu+ra*math.cos(math.pi*i/K),cv+rb*math.sin(math.pi*i/K)) for i in range(K+1)]
    I=[(cu+(ra-.38)*math.cos(math.pi*i/K),cv+(rb-.38)*math.sin(math.pi*i/K)) for i in range(K+1)]
    for i in range(K):
        (x0,y0),(x1,y1),(X0,Y0),(X1,Y1)=E[i],E[i+1],I[i],I[i+1];za,zb,zA,zB=zc(y0),zc(y1),zc(Y0),zc(Y1);t=.62
        b.face([(x0,y0,za-t),(x1,y1,zb-t),(x1,y1,zb),(x0,y0,za)],C,None,True);b.face([(X1,Y1,zB-t),(X0,Y0,zA-t),(X0,Y0,zA),(X1,Y1,zB)],C,None,True);b.face([(x0,y0,za),(x1,y1,zb),(X1,Y1,zB),(X0,Y0,zA)],C);b.face([(x1,y1,zb-t),(x0,y0,za-t),(X0,Y0,zA-t),(X1,Y1,zB-t)],C)
    b.box(cu-ra,cu+ra,cv-.35,cv,zc(cv)-.62,zc(cv),C)
    Ms=[(-31,34.6),(-16.5,37.4),(-2,34.6)];rr=1.75
    if LV>=0:
        def beam(u,a,c,w=.09):
            for f_ in([(u-w,a,zc(a)-.08),(u+w,a,zc(a)-.08),(u+w,c,zc(c)-.08),(u-w,c,zc(c)-.08)],[(u-w,c,zc(c)-.42),(u+w,c,zc(c)-.42),(u+w,a,zc(a)-.42),(u-w,a,zc(a)-.42)],[(u+w,a,zc(a)-.42),(u+w,c,zc(c)-.42),(u+w,c,zc(c)-.08),(u+w,a,zc(a)-.08)],[(u-w,c,zc(c)-.42),(u-w,a,zc(a)-.42),(u-w,a,zc(a)-.08),(u-w,c,zc(c)-.08)]):b.face(f_,C)
        nb=29
        for i in range(1,nb):
            u=cu-ra+2*ra*i/nb;c=cv+(rb-.38)*math.sqrt(max(0,1-((u-cu)/(ra-.38))**2));P=[(cv,c)]
            for mu,mv in Ms:
                if abs(u-mu)<rr:d=math.sqrt(rr*rr-(u-mu)**2);P=[(cv,mv-d),(mv+d,c)]
            for a,c in P:
                if c-a>.2:beam(u,a,c)
        for mu,mv in Ms:
            k=24 if LV>0 else 12;R_=lambda r,i,o:(mu+r*math.cos(2*math.pi*i/k),mv+r*math.sin(2*math.pi*i/k),zc(mv+r*math.sin(2*math.pi*i/k))+o)
            for i in range(k):
                a,c=rr,rr-.22;b.face([R_(a,i,-.5),R_(a,i+1,-.5),R_(a,i+1,0),R_(a,i,0)],C,None,True);b.face([R_(c,i+1,-.5),R_(c,i,-.5),R_(c,i,0),R_(c,i+1,0)],C,None,True);b.face([R_(a,i,0),R_(a,i+1,0),R_(c,i+1,0),R_(c,i,0)],C);b.face([R_(a,i+1,-.5),R_(a,i,-.5),R_(c,i,-.5),R_(c,i+1,-.5)],C)
        for u in(-37,-23,-5,3):
            v=cv-.18;b.box(u-.16,u+.16,v-.2,v+.16,0,zc(cv)-.62,C,'bt')
    for mu,mv in Ms:                                                                       # raking masts, tie rods
        f0,t0=V((mu,mv-1.0,.05)),V((mu,mv+.46,10.3));dn=(t0-f0).normalized()
        for x in(-.24,.1):
            w=V((x,0,0));a=[f0+w+V((0,-.16,0)),f0+w+V((.14,-.16,0)),f0+w+V((.14,.3,0)),f0+w+V((0,.3,0))];c=[t0+w+V((0,-.12,0)),t0+w+V((.14,-.12,0)),t0+w+V((.14,.16,0)),t0+w+V((0,.16,0))]
            for i in range(4):b.face([a[i],a[(i+1)%4],c[(i+1)%4],c[i]],C)
            b.face(c,C)
        if LV>=0:
            b.box(mu-.45,mu+.45,mv-1.5,mv-.4,0,.12,'conc','b')
            for du,v in((-6.5,mv-3.5),(6.5,mv-3.5),(0,cv+.1),(0,cv+rb*math.sqrt(max(0,1-((mu-cu)/ra)**2))-.3)):b.tube(t0,(mu+du,v,zc(v)),.045,'z_aad_fr',5)
            for z in((1.6,3.4,5.2) if LV>0 else ()):p=f0+dn*z;b.box(mu-.12,mu+.12,p.y-.05,p.y+.2,z,z+.1,C)
    # lettering high on the west wall, near the north-west corner
    if LV>=0:
        with edge(b,(e,WN),(U0,WN)):
            L=e-U0;X=lambda w:L-w;text(b,'清華大学美術学院',X(11.1),0,16.7,1.5,'z_silver',XING,.14,1.12)
            if LV>0:text(b,'Academy of Arts & Design, Tsinghua University',X(11.1),0,16.05,.47,'z_silver','/System/Library/Fonts/Supplemental/Times New Roman.ttf',.07,1.0)
            x=X(16.9);k=20;o=lambda r,i:(x+.42*r*math.cos(2*math.pi*i/k),17.05+.98*(abs(math.sin(2*math.pi*i/k))**.7)*math.copysign(1,math.sin(2*math.pi*i/k)+1e-9)*(1-(1-r)*.43))
            for i in range(k):
                a,c,d_,g=o(1,i),o(1,i+1),o(.76,i+1),o(.76,i);b.face([(a[0],-.16,a[1]),(c[0],-.16,c[1]),(d_[0],-.16,d_[1]),(g[0],-.16,g[1])][::-1] if 0 else [(g[0],-.16,g[1]),(a[0],-.16,a[1]),(c[0],-.16,c[1]),(d_[0],-.16,d_[1])],'z_silver')
                b.face([(c[0],-.16,c[1]),(a[0],-.16,a[1]),(a[0],0,a[1]),(c[0],0,c[1])],'z_silver')
            for dx,za,zb in((-.13,16.7,17.6),(.02,17.0,17.75),(.15,16.55,17.45)):b.box(x+dx-.035,x+dx+.035,-.16,0,za,zb,'z_silver','n')
            b.box(x-.13,x+.17,-.16,0,16.9,16.98,'z_silver','n')
# ------------------------------------------------------------------ Science Museum (double T), under completion
def science_museum(s):
    s.cx,s.cy=1009.15,-330.07;s.A=1.75;b=s.b;rg=s.rng;D,L=41.26,71.0;ZS,ZT=17.4,26.4
    def wl(p,q,z0,z1,holes=()):
        with edge(b,p,q):skin(b,math.dist(p,q),z0,z1,'sci',holes,rng=rg)
    for p,q in(((0,0),(D,0)),((D,0),(D,L)),((D,L),(0,L)),((0,L),(0,0))):wl(p,q,ZS,ZT)
    down(b,0,D,0,L,ZS,'z_sci_l2')
    def leg(m):
        Y=(lambda y:y) if m==0 else (lambda y:L-y)
        def e(p,q):return ((p[0],Y(p[1])),(q[0],Y(q[1]))) if m==0 else ((q[0],Y(q[1])),(p[0],Y(p[1])))
        ya,yb=13.,22.7;zs=[1.3+2.08*k for k in range(8)]
        for x0,x1 in((0,8.),(D-8,D)):
            for (p,q),sl in((((x0,ya),(x1,ya)),0),(((x1,ya),(x1,yb)),1 if x1==D else 0),(((x1,yb),(x0,yb)),2),(((x0,yb),(x0,ya)),1 if x0==0 else 0)):
                p2,q2=e(p,q);n=math.dist(p,q);H=[]
                if sl==1 and LV>=0:
                    inner=(p[1]==yb)!=(m==1)                                                 # inner edge at the start of the wall?
                    H=[((0,3.9,z,z+.34) if inner else (n-3.9,n,z,z+.34)) for z in zs]
                if sl==2 and LV>=0:
                    out=(x0==0);st=(out!=(m==0));H=[((0,1.6,z,z+.34) if st else (n-1.6,n,z,z+.34)) for z in zs]
                wl(p2,q2,0,ZS,H)
                with edge(b,p2,q2):
                    for h in H:b.face([(h[0],.12,h[2]),(h[1],.12,h[2]),(h[1],.12,h[3]),(h[0],.12,h[3])],'z_sci_red');b.face([(h[0],0,h[2]),(h[1],0,h[2]),(h[1],.12,h[2]),(h[0],.12,h[2])],'z_sci_l2');b.face([(h[0],.12,h[3]),(h[1],.12,h[3]),(h[1],0,h[3]),(h[0],0,h[3])],'z_sci_l2');b.face([(h[0],0,h[2]),(h[0],.12,h[2]),(h[0],.12,h[3]),(h[0],0,h[3])],'z_sci_l2') if h[0]>.01 else 0;b.face([(h[1],0,h[3]),(h[1],.12,h[3]),(h[1],.12,h[2]),(h[1],0,h[2])],'z_sci_l2') if h[1]<n-.01 else 0
        def gl(p,q,z0,z1,bay=1.35):
            p,q=e(p,q);n=math.dist(p,q)
            with edge(b,p,q):
                curtain(b,0,n,z0,z1,max(1,round(n/bay)),max(1,round((z1-z0)/4.1)),0,'z_sci_glass','alu_dark')
                if LV>=0 and z1-z0>5:
                    k=round((z1-z0)/4.1)
                    for i in range(k):z=z0+(z1-z0)*i/k;b.box(-.14,n+.14,-.14,0,z,z+.62,'z_tam_neck','')
        xa,xb=1.6,D-1.6;o=2.4;zg=4.6
        gl((xa,o),(xb,o),zg,ZS);gl((xb,o),(xb,ya),zg,ZS);gl((xa,ya),(xa,o),zg,ZS)
        (y0,y1)=sorted((Y(o),Y(ya)));down(b,xa,xb,y0,y1,zg,'alu_dark')
        gl((xa+2.5,o+2.4),(xb-2.5,o+2.4),0,zg);gl((xb-2.5,o+2.4),(xb-2.5,ya),0,zg);gl((xa+2.5,ya),(xa+2.5,o+2.4),0,zg)
        for x in(xa+.6,xb-.6):y=Y(o+.6);b.box(x-.45,x+.45,y-.45,y+.45,0,zg,'z_sci_l','bt')
        gl((D-8,yb-.6),(8,yb-.6),0,ZS)                                                      # between the stone fins
        yi=yb+(2.6 if m==0 else 5.0);zi=ZS-.1 if m==0 else 7.4;xi,xj=(12,D-12)
        gl((xj,yi),(xi,yi),0 if m else 4.4,zi);gl((xj,yb-.6),(xj,yi),0 if m else 4.4,zi);gl((xi,yi),(xi,yb-.6),0 if m else 4.4,zi)
        (y0,y1)=sorted((Y(yb-.6),Y(yi)));up(b,xi,xj,y0,y1,zi+.004,'alu_dark');down(b,xi,xj,y0,y1,.05 if m else 4.4,'alu_dark')
    leg(0);leg(1)
    # roof: parapet box, raised dark grid with pale louvre panels, small glass pyramid in the middle
    ZR=ZT-1.5;b.sweep([(0,0),(D,0),(D,L),(0,L)],[(0,ZT-.001),(-.5,ZT),(-.5,ZR)],'z_sci_l',True);up(b,.4,D-.4,.4,L-.4,ZR,'z_sci_l2')
    x0,x1,y0,y1=3.5,D-3.5,5.2,L-5.2;zf=ZT+.55;b.box(x0,x1,y0,y1,zf-.7,zf,'alu_dark','');b.box(x0+1.5,x1-1.5,y0+1.5,y1-1.5,ZR,zf-.69,'alu_dark','bt')
    if LV>=0:
        for y in(2.2,L-2.2):b.box(.5,D-.5,y-.12,y+.12,ZT-.6,ZT-.2,'acbox','ew')
        for i in range(7):
            a=y0+(y1-y0)*i/7+.45;c=y0+(y1-y0)*(i+1)/7-.45
            for k in range(8):
                u=x0+(x1-x0)*k/8+.35;v=x0+(x1-x0)*(k+1)/8-.25
                if i==3 and k in(3,4):continue
                b.face([(u,a,zf+.05),(v,a,zf+.42),(v,c,zf+.42),(u,c,zf+.05)],'z_sci_lou');b.face([(v,a,zf),(v,c,zf),(v,c,zf+.42),(v,a,zf+.42)],'grille');b.face([(u,a,zf),(v,a,zf),(v,a,zf+.42),(u,a,zf+.05)],'grille');b.face([(v,c,zf),(u,c,zf),(u,c,zf+.05),(v,c,zf+.42)],'grille')
        c=(D/2,L/2);q=[(c[0]-4,c[1]-4),(c[0]+4,c[1]-4),(c[0]+4,c[1]+4),(c[0]-4,c[1]+4)]
        for p,r in zip(q,q[1:]+q[:1]):b.face([(*p,zf+.02),(*r,zf+.02),(*c,zf+2.2)],'skylight')
    # hexagonal glass pyramid over the Song astronomical clock tower, before the east front
    cx,cy,r,h=D+7.4,L/2,7.2,8.2;q=[(cx+r*math.cos(math.pi/3*i),cy+r*math.sin(math.pi/3*i)) for i in range(6)]
    b.prism(q,0,.35,'stone_grey')
    for p,o in zip(q,q[1:]+q[:1]):
        P,O,T_=V((*p,.35)),V((*o,.35)),V((cx,cy,h));b.face([P,O,T_],'z_sci_glass')
        if LV>=0:
            b.tube(P,T_,.09,'steel',6);b.tube(P,O,.09,'steel',6)
            for f in((.25,.5,.75) if LV>0 else (.5,)):b.tube(P+(T_-P)*f,O+(T_-O)*f,.045,'steel',5)
            for f in((1/3,2/3) if LV>0 else ()):b.tube(P+(O-P)*f,T_+(P+(O-P)*f-T_)*.04,.045,'steel',5)
def core_box(s):
    """one-storey stone box (stairs of the underground floors) west of the oval court"""
    q=BLD[s.id]['outer'][0];p=min(q,key=lambda c:c[0]+c[1]);s.cx,s.cy,s.A=p[0]+.65,p[1],1.35;b=s.b;w,l,h=10.92,22.15,4.2
    if q:s.cx=q[3][0];s.cy=q[3][1]
    P=[(0,0),(w,0),(w,l),(0,l)]
    for i,(p,q) in enumerate(zip(P,P[1:]+P[:1])):
        n=math.dist(p,q);H=[(l/2-3,l/2+3,.1,3.1)] if i==1 else []
        with edge(b,p,q):
            skin(b,n,0,h,'sci',H,rng=s.rng)
            for o in H:b.box(o[0],o[1],.02,.3,o[2],o[3],'z_sci_glass','nwetb');curtain(b,o[0],o[1],o[2],o[3],4,1,.02,'z_sci_glass','alu_dark')
    b.sweep(P,[(0,h-.001),(-.4,h),(-.4,h-.5)],'z_sci_l',True);up(b,.3,w-.3,.3,l-.3,h-.5,'roof_dark')
def extra():
    """rim of the oval sunken court between the science museum and its two west boxes with its round wall and floor below ground (hole cut in lay_ground.py)"""
    b=B('z_arts_oval_court');k=64 if LV>0 else 32 if LV==0 else 16;a,c=24.,11.6;A=math.radians(1.75)
    O=[(a*math.cos(2*math.pi*i/k),c*math.sin(2*math.pi*i/k)) for i in range(k)]
    D=-4.5                                          # depth assumed (one basement storey); only the ring wall is known, from the satellite
    b.sweep(O,[(0,0),(0,1.1),(-.9,1.1),(-.9,0)],'z_sci_l',True)
    for z0,z1 in((D,-3.02),(-3.0,-1.52),(-1.5,-.02)) if LV>0 else((D,0),):b.sweep(O,[(-.9,z1),(-.9,z0)],'z_sci_l',True)
    if LV>0:
        for z in(-3.02,-1.52,-.02):b.sweep(O,[(-.9,z+.02),(-.9,z)],'conc_dark',True)
    I=[(x*(a-.9)/a,y*(c-.9)/c) for x,y in O]
    b.fill([(*p,D) for p in I],'conc_dark')
    return [b.build((973,-297,0),1.75)]+([west_corner()] if LV>=0 else [])
def west_corner():
    """west end of the south lawn: rusty steel frame with bulged mirror panels and the two leaning museum boards (singhua_University_Art_Museum_Huang_Rulun_Building_20240707145554_.jpg; positions from that camera)"""
    b=B('z_arts_west_corner');rg=random.Random(11);C='z_corten'
    with b.at(863.6,-258.6,0,-26):
        W_=5.0;H=3.25;xs=[-W_/2+.32+(W_-.64)*k/6 for k in range(7)];zs=[.42,1.24,2.06,2.86]
        b.box(-W_/2-.5,W_/2+.5,-.7,.7,0,.03,'gravel' if 'gravel' in SIZE else 'conc','b')
        for x0,x1 in((-W_/2,-W_/2+.3),(W_/2-.3,W_/2)):b.box(x0,x1,-.32,.32,.02,H,C,'')
        P=[(-W_/2,H-.28),(-1.6,H-.2),(-.9,H-.36),(.7,H-.36),(1.3,H-.12),(W_/2,H-.2)]                      # broken line of the top beam
        for (x0,z0),(x1,z1) in zip(P,P[1:]):
            for y,f in((-.36,1),(.36,-1)):q=[(x0,y,z0),(x1,y,z1),(x1,y,z1+.34),(x0,y,z0+.34)];b.face(q[::f],C)
            b.face([(x0,-.36,z0+.34),(x1,-.36,z1+.34),(x1,.36,z1+.34),(x0,.36,z0+.34)],C);b.face([(x0,.36,z0),(x1,.36,z1),(x1,-.36,z1),(x0,-.36,z0)],C)
        for x,f in((-W_/2,-1),(W_/2,1)):z=P[0][1] if f<0 else P[-1][1];q=[(x,-.36,z),(x,.36,z),(x,.36,z+.34),(x,-.36,z+.34)];b.face(q[::f],C)
        b.box(-W_/2-.1,W_/2+.1,-.36,.36,.03,.38,C,'b')
        n=6 if LV>1 else 3 if LV>0 else 1
        for i in range(6):
            for k in range(3):
                a,c,e,g=xs[i]+.03,xs[i+1]-.03,zs[k]+.03,zs[k+1]-.03;d=rg.choice((-.16,.14,.18,-.12));yb=rg.uniform(-.05,.05)
                Z=lambda u,v:(a+(c-a)*u,yb-d*math.sin(math.pi*u)*math.sin(math.pi*v),e+(g-e)*v)
                for u in range(n):
                    for v in range(n):q=[Z(u/n,v/n),Z((u+1)/n,v/n),Z((u+1)/n,(v+1)/n),Z(u/n,(v+1)/n)];b.face(q,'z_mirror',None,True);b.face([(x,y+.02,z) for x,y,z in q[::-1]],'z_mirror',None,True)
            if i:b.tube((xs[i],0,.38),(xs[i],0,H-.3),.02,C,5)
        for z in zs[1:3]:b.tube((-W_/2+.3,0,z),(W_/2-.3,0,z),.02,C,5)
    for x,y in((869.9,-259.3),(870.75,-259.0)):
        with b.at(x,y,0,-118):
            f=lambda z:.055*z                                                    # boards lean back a little
            for y0,y1,m in((-.16,.0,'z_boardw'),(.0,.05,'z_boardp')):
                q=[(-.36,0),(.36,0),(.36,2.35),(-.36,2.35)]
                b.face([(u,y0+f(z),z) for u,z in q],m);b.face([(u,y1+f(z),z) for u,z in q][::-1],'z_boardp')
                for u,sg in((-.36,-1),(.36,1)):g=[(u,y0,0),(u,y1,0),(u,y1+f(2.35),2.35),(u,y0+f(2.35),2.35)];b.face(g[::sg],'z_boardp')
            b.box(-.5,.5,-.2+f(2.4),.22+f(2.4),2.34,2.41,'z_silver','')
            if LV>0:
                for k in range(16):z=.6+.09*k;b.box(-.28,-.28+rg.uniform(.25,.5),-.166+f(z),-.161+f(z),z,z+.03,'alu_dark','nbtwes' if 0 else '')
    return b.build()
PLAIN.update(z_corten=((0.052,0.018,0.012),.85,.1),z_mirror=((.55,.57,.55),.06,1.0),z_boardw=((.60,.61,.62),.5,0),z_boardp=((.17,.020,.12),.5,0))
SPEC={451335313:tam,19719020:academy,1371214611:science_museum,1371214608:core_box,1371214609:core_box}
build=zone(SPEC,extra)
