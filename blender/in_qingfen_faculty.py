"""清芬园 3F 教师餐厅 (Faculty Canteen, SUP Atelier, 2016). Evidence: research/in_qingfen_faculty.md; ad_NN = architects' photos, w_NN = visitors' photos.
Frame: the glazed double door from the 3F gallery is at (0,0); +y = north (Q frame of b_qingfen.py turned 2.8 deg), x = Qx-17.4, y = Qy-30.2. Read off ad_20 (17.7 px/m): x=(px-543)/17.7, y=(1126-py)/17.7.
Textures and signs:  <python with pillow> blender/in_qingfen_faculty.py"""
import sys,os,math,random
P_='in_qingfen_faculty_';G_='ins_qingfen_faculty_'
def paint():
    import numpy as np;from PIL import Image,ImageDraw,ImageFont,ImageFilter
    T=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','tex'))+'/';rg=np.random.default_rng(5);N=1024
    def noise(sx,sy,n=N):
        """tileable smooth noise, feature size sx, sy pixels"""
        f=np.fft.fft2(rg.normal(size=(n,n)));u=np.fft.fftfreq(n)[None,:]*sx*2.2;v=np.fft.fftfreq(n)[:,None]*sy*2.2;q=np.real(np.fft.ifft2(f*np.exp(-(u*u+v*v)*4)));return (q-q.mean())/q.std()
    def save(name,c,h,r,k):
        Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(f'{T}{P_}{name}_c.jpg',quality=92);dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;l=np.sqrt(dx*dx+dy*dy+1);Image.fromarray((np.dstack([-dx/l,dy/l,1/l])*127.5+127.5).astype('u1')).save(f'{T}{P_}{name}_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(f'{T}{P_}{name}_r.jpg',quality=90)
    # wood-look tiles 0.9 x 0.15 m, one tile of the texture = 1.8 m
    c=np.zeros((N,N,3));h=np.zeros((N,N));r=np.full((N,N),.24);g1,g2=noise(90,3),noise(260,9);R=12
    for j in range(R):
        y0,y1=round(j*N/R),round((j+1)*N/R);o=int(N/2*((j*.37)%1))
        for i in range(2):
            xs=(np.arange(N//2)+o+i*N//2)%N;t=rg.normal()*.035;s=rg.integers(0,N);ys=np.arange(y0,y1);a=g1[np.ix_((ys+s)%N,(xs+s)%N)];b=g2[np.ix_((ys+s)%N,(xs+2*s)%N)]
            v=1+t+.028*a+.045*b;q=np.array([.785,.66,.475])*(1+np.array([0,rg.normal()*.012,rg.normal()*.03]));c[np.ix_(ys,xs)]=v[...,None]*q;h[np.ix_(ys,xs)]=1+a*.02;r[np.ix_(ys,xs)]=.24+.02*b
            for w in range(3):x=xs[w];c[y0:y1,x]*=.52;h[y0:y1,x]=.3;r[y0:y1,x]=.7
        c[y0:y0+3]*=.52;h[y0:y0+3]=.3;r[y0:y0+3]=.7
    save('floor',c,h,r,1.2)
    # dark red-brown boards of the east wall, rows 75 mm, texture 2.4 m
    c=np.zeros((N,N,3));h=np.zeros((N,N));r=np.full((N,N),.48);R=32;g1,g2=noise(120,2.5),noise(300,7)
    for j in range(R):
        y0,y1=j*N//R,(j+1)*N//R;x=int(rg.integers(0,N));e=x+N
        while x<e-40:
            L=min(int(rg.uniform(.35,1.5)/2.4*N),e-x);L=e-x if e-x-L<120 else L;xs=np.arange(x,x+L)%N;ys=np.arange(y0,y1);s=int(rg.integers(0,N));a=g1[np.ix_((ys+s)%N,(xs+s)%N)];b=g2[np.ix_((ys+s)%N,(xs+s)%N)];t=float(np.clip(rg.normal(),-1.8,2.2));q=np.array([.46,.275,.175])*(1+.13*t)*np.array([1,1+.07*max(t,0),1+.10*max(t,0)])
            c[np.ix_(ys,xs)]=(1+.075*a+.07*b)[...,None]*q;h[np.ix_(ys,xs)]=1+.03*a+.1*t;c[y0:y1,xs[0]]*=.35;c[y0:y1,xs[1]]*=.6;h[y0:y1,xs[0]]=0;x+=L
        c[y0:y0+3]*=.33;h[y0:y0+2]=0
    save('wood',c,h,r,2.2)
    # beech / oak of the furniture, texture 0.8 m
    a,b=noise(150,2.2),noise(260,12);save('oak',(1+.032*a+.05*b)[...,None]*np.array([.83,.655,.41]),1+.02*a,.42+.02*b,1)
    # sprayed sandstone board of the vaults: warm white with a fine crust, texture 1 m
    a,b=noise(5,5),noise(12,12);h=.34*a+.22*b;save('crust',(1+.012*a+.008*b)[...,None]*np.array([.93,.915,.89]),h,.86+.02*a,.55)
    # terrazzo of the gallery
    a=noise(4,4);b=noise(60,60);t=(1+.05*a+.03*b)[...,None]*np.array([.74,.71,.65]);t[:3]*=.8;t[:,:3]*=.8;t[512:515]*=.8;t[:,512:515]*=.8;save('stone',t,1+.0*a,.3+.02*a,1)
    F=lambda n,s:ImageFont.truetype(n,s);H='/System/Library/Fonts/STHeiti Medium.ttc';K='/System/Library/Fonts/Supplemental/Songti.ttc';E='/System/Library/Fonts/HelveticaNeue.ttc'
    def pic(w,h,bg=(255,255,255,255)):i=Image.new('RGBA',(w,h),bg);return i,ImageDraw.Draw(i)
    def out(i,n):i.save(f'{T}{G_}{n}.png')
    def mid(d,x,y,s,f,c,sp=0):
        L=[d.textlength(q,font=f) for q in s];W=sum(L)+sp*(len(s)-1);x-=W/2
        for q,l in zip(s,L):d.text((x,y),q,font=f,fill=c,anchor='lm');x+=l+sp
    for n,z,e in(('pick','取餐区','Food Pick-up Area'),('dine','就餐区','Dining Area'),('cart','回收区','Recycling Area')):   # hanging signs [w_01 w_03 w_05]
        i,d=pic(768,176,(244,243,240,255));mid(d,384,66,z,F(H,74),(70,68,66,255),6);d.text((384,138),e,font=F(E,40),fill=(90,88,86,255),anchor='mm');out(i,n)
    i,d=pic(1024,96,(46,22,52,255));d.line((0,5,1024,5),fill=(150,140,155,255),width=3);d.line((0,91,1024,91),fill=(150,140,155,255),width=3);d.ellipse((310,22,362,74),outline=(170,160,178,255),width=4);d.ellipse((324,36,348,60),outline=(170,160,178,255),width=3);mid(d,560,49,'教师餐厅',F(K,56),(205,196,210,255),22);out(i,'band')
    i,d=pic(576,900,(60,140,120,255));A=np.zeros((900,576,4),'u1');yy,xx=np.mgrid[0:900,0:576];A[...,0]=40+150*(yy/900)*(xx/576);A[...,1]=150-40*(yy/900);A[...,2]=110-30*(xx/576);A[...,3]=255;i=Image.fromarray(A);d=ImageDraw.Draw(i);d.rectangle((40,40,536,860),fill=(222,232,222,255));mid(d,288,130,'温馨提示',F(H,46),(40,44,42,255),4)
    for k in range(8):d.rectangle((90 if k not in(1,7) else 140,215+k*52,(490,490,486,490,482,490,300,430)[k],232+k*52),fill=(118,128,122,255))
    d.text((490,790),'清芬园教师餐厅',font=F(H,30),fill=(60,66,62,255),anchor='rm');out(i,'notice')
    i,d=pic(512,820,(64,140,190,255));d.ellipse((60,250,452,642),fill=(238,238,234,255));d.ellipse((92,282,420,610),outline=(205,208,208,255),width=4);mid(d,256,390,'光盘',F(K,120),(92,58,44,255),4);mid(d,256,510,'行动',F(K,120),(92,58,44,255),4);d.line((330,330,470,40),fill=(40,60,110,255),width=11);d.line((352,340,498,60),fill=(40,60,110,255),width=11);d.rectangle((60,70,300,92),fill=(230,240,246,255));d.rectangle((60,108,250,122),fill=(200,222,236,255));out(i,'poster')
    i,d=pic(200,320,(112,46,122,255));d.text((22,36),'温馨提示：',font=F(H,29),fill=(248,240,250,255),anchor='lm')
    for k,s in enumerate(('　用餐后请','将餐盘送入收','盘车，谢谢您','的合作！')):d.text((16,82+k*38),s,font=F(H,27),fill=(240,228,244,255),anchor='lm')
    d.ellipse((108,232,180,304),fill=(246,214,40,255));d.arc((126,250,162,290),10,170,fill=(90,60,10,255),width=5);d.ellipse((128,254,136,264),fill=(60,40,10,255));d.ellipse((152,254,160,264),fill=(60,40,10,255));out(i,'stand')
    i,d=pic(512,192,(14,30,22,255));g=(96,236,150,255);d.rectangle((190,20,322,172),outline=g,width=8);mid(d,98,98,'安全出口',F(H,40),g,0);d.text((412,98),'EXIT',font=F(E,62),fill=g,anchor='mm')      # [w_05]
    d.ellipse((254,34,278,58),fill=g);d.line((262,62,248,104),fill=g,width=18);d.line((248,104,268,124),fill=g,width=11);d.line((268,124,262,156),fill=g,width=11);d.line((246,104,226,128),fill=g,width=11);d.line((226,128,206,128),fill=g,width=11);d.line((258,68,286,88),fill=g,width=9);d.line((258,68,232,82),fill=g,width=9);d.line((232,82,222,100),fill=g,width=9);out(i,'exit')
    # perforated outside blades: metal with round holes [ad_12 ad_16]
    i,d=pic(128,1024,(84,88,92,255))
    for y in range(0,1024,10):
        for x in range(0,128,10):q=x+(5 if (y//10)%2 else 0);d.ellipse((q+1.8,y+1.8,q+7.6,y+7.6),fill=(84,88,92,0))
    out(i,'perf')
    # trees and roofs in front of the sky
    W,Hh=2048,900;i,d=pic(W,Hh,(110,128,108,0));random.seed(3)      # seen from the third floor: roofs and crowns a little above eye level [ad_13 w_02]
    for k in range(6):x=random.randint(0,W);w=random.randint(160,330);t=random.randint(250,330);d.rectangle((x,t,x+w,Hh),fill=(176,166,158,255));[d.rectangle((x+14+q*34,t+24+u*46,x+32+q*34,t+50+u*46),fill=(120,124,128,255)) for q in range((w-30)//34) for u in range(5)]
    for b0,sc,cc,n_ in((270,1.,(168,182,172),150),(360,1.2,(146,164,140),190),(500,1.4,(122,146,112),260)):
        for t in range(24):
            cx=random.random()*W;cy=b0+random.gauss(0,60);rx=random.uniform(55,115)*sc;ry=rx*random.uniform(.9,1.3);d.line((cx,cy-ry*.6,cx+random.randint(-14,14),Hh),fill=(cc[0]-46,cc[1]-62,cc[2]-54,255),width=int(6*sc))
            for k in range(7):a=random.uniform(-2.6,-.5);q=random.uniform(.5,1.);y=cy+ry*random.uniform(-.2,.7);d.line((cx,y,cx+rx*q*math.cos(a),y+ry*q*math.sin(a)),fill=(cc[0]-40,cc[1]-54,cc[2]-48,255),width=3)
            for k in range(n_):
                a=random.random()*6.283;q=random.random()**.6;x=cx+rx*q*math.cos(a)*random.uniform(.8,1.15);y=cy+ry*q*math.sin(a)*random.uniform(.8,1.15);e=random.uniform(3,8)*sc;v=random.randint(-14,14)-int(14*(y-cy)/ry);d.ellipse((x-e,y-e*.7,x+e,y+e*.7),fill=(cc[0]+v,cc[1]+v,cc[2]+v,255))
    d.rectangle((0,760,W,Hh),fill=(132,146,122,255));out(i.filter(ImageFilter.GaussianBlur(1.6)).resize((1024,450),3),'trees')
    # framed black and white photographs of old buildings: the door of 清华学堂 [w_07], and an arcade
    i,d=pic(600,800,(236,232,224,255));s=(78,76,74);d.rectangle((70,80,530,720),fill=(52,50,50,255));d.rectangle((200,170,460,720),fill=(168,166,162,255));d.rectangle((215,215,445,265),fill=(205,203,198,255));mid(d,330,240,'堂學華清',F(K,34),(40,38,38,255),14)
    d.rectangle((190,160,470,176),fill=(214,212,206,255));d.rectangle((232,280,428,440),fill=(70,68,68,255))
    for x in(228,318,420):d.rectangle((x,272,x+18,450),fill=(220,218,212,255))
    d.rectangle((205,450,455,466),fill=(222,220,214,255))
    for x in range(214,450,14):d.rectangle((x,404,x+6,450),fill=(214,212,206,255))
    d.pieslice((262,520,402,660),180,360,fill=(44,42,42,255));d.rectangle((262,590,402,720),fill=(44,42,42,255));d.arc((250,508,414,672),180,360,fill=(224,222,216,255),width=9)
    for x in(214,424):d.rectangle((x,560,x+26,680),fill=(74,72,72,255))
    for k in range(700):
        x=random.choice((random.gauss(110,46),random.gauss(505,34)));y=random.uniform(84,560);q=random.randint(3,11)
        if 72<x-q and x+q<528 and 82<y-q and y+q<718:v=random.randint(26,92);d.ellipse((x-q,y-q,x+q,y+q),fill=(v,v,v,255))
    out(i.filter(ImageFilter.GaussianBlur(.8)),'photo1')
    i,d=pic(800,600,(236,232,224,255));d.rectangle((80,80,720,520),fill=(176,175,172,255));d.polygon([(80,300),(720,240),(720,520),(80,520)],fill=(96,94,92,255));d.polygon([(120,190),(690,120),(690,430),(120,440)],fill=(128,126,122,255))
    for k in range(9):x=140+k*61;y=205-k*7.2;d.rectangle((x,y,x+30,y+70),fill=(48,47,47,255));d.rectangle((x,y+110,x+30,y+190),fill=(48,47,47,255))
    d.polygon([(110,190),(400,110),(700,116),(700,128),(120,200)],fill=(60,59,58,255))
    for k in range(500):x=random.gauss(640,46);y=random.uniform(90,470);q=random.randint(3,10);v=random.randint(26,96);(82<x-q and x+q<718) and d.ellipse((x-q,y-q,x+q,y+q),fill=(v,v,v,255))
    out(i.filter(ImageFilter.GaussianBlur(.8)),'photo2')
if __name__=='__main__':paint();sys.exit()
from inkit import *
import kit,mathutils
for n,s in dict(floor=1.8,wood=2.4,oak=.8,crust=.8,stone=1.2).items():kit.SIZE[P_+n]=s
FLOOR,WOOD,OAK,CRUST,STONE=[P_+n for n in('floor','wood','oak','crust','stone')]
PLAIN.update(qff_wall=((.72,.70,.665),.75,0),qff_ceil=((.76,.75,.72),.8,0),qff_block=((.74,.72,.685),.55,0),qff_void=((.17,.17,.17),.9,0),qff_lvoid=((.17,.18,.20),.9,0),qff_trough=((.245,.215,.185),.5,.1),qff_tlip=((.40,.37,.335),.5,0),qff_lip=((.62,.585,.54),.5,0),qff_slat=((.33,.30,.265),.5,0),
  qff_black=((.018,.018,.019),.42,.1),qff_blackwall=((.02,.02,.021),.55,0),qff_brick=((.055,.045,.045),.85,0),qff_steel=((.60,.60,.60),.32,.55),qff_steeld=((.25,.255,.26),.35,.7),qff_mull=((.045,.058,.068),.45,.3),qff_shell=((.80,.79,.765),.32,0),qff_top=((.80,.79,.77),.22,0),
  qff_seat=((.022,.019,.018),.42,0),qff_cloth=((.44,.275,.20),.85,0),qff_glasstop=((.37,.265,.21),.06,0),qff_glassrim=((.07,.17,.13),.15,0),qff_sofa=((.205,.165,.17),.95,0),qff_door=((.66,.67,.67),.45,0),qff_frame=((.70,.70,.68),.4,0),qff_skirt=((.58,.555,.515),.6,0),
  qff_planter=((.018,.036,.038),.4,.1),qff_leaf=((.075,.21,.035),.5,0),qff_leaf2=((.14,.31,.045),.5,0),qff_leaf3=((.030,.105,.028),.5,0),qff_stem=((.13,.24,.05),.5,0),qff_soil=((.05,.035,.025),.95,0),qff_pot=((.72,.71,.69),.35,0),qff_potred=((.27,.055,.03),.6,0),qff_granite=((.045,.038,.034),.12,0),qff_orange=((.70,.12,.018),.45,0),qff_redfront=((.26,.035,.022),.5,0),
  qff_desk=((.085,.026,.014),.35,0),qff_chrome=((.66,.66,.67),.14,.95),qff_marble=((.12,.095,.075),.25,0),qff_paper=((.85,.85,.84),.8,0),qff_jar=((.30,.11,.05),.35,0),qff_picframe=((.30,.255,.20),.5,.1),qff_firebox=((.27,.255,.245),.2,.2),qff_reel=((.15,.035,.026),.4,0),qff_red=((.45,.02,.015),.5,0),qff_cam=((.70,.70,.70),.35,0),qff_wood2=((.20,.075,.032),.4,0),qff_frost=((.62,.63,.63),.4,0),qff_grille=((.60,.595,.58),.5,0),qff_grilled=((.12,.12,.12),.7,0),qff_metalplate=((.34,.35,.355),.35,.6),qff_flower=((.62,.03,.03),.6,0))
EMIT.update(qff_louvre=((1.,.90,.76),8.),qff_strip=((1.,.90,.76),4.),qff_t1=((.90,1.,.98),5.0),qff_t2=((.85,.97,.95),2.3),qff_t3=((.78,.90,.88),.95),qff_t1s=((.90,1.,.98),3.0),qff_t2s=((.80,.95,.92),1.4),qff_t3s=((.72,.86,.84),.66),qff_hatch=((.22,.48,.78),1.1),qff_gal=((.42,.66,.86),2.6),qff_exit=((.05,.75,.28),1.4),qff_screen=((.45,.62,.95),1.5),qff_fridge=((.80,.90,1.),2.2),qff_spot=((1.,.88,.7),6.),qff_pend=((1.,.92,.8),3.))
PI=math.pi;R_=lambda x:[round(q,4) for q in x]
TR=[.6+3.75*i for i in range(9)]            # troughs between the vaults: every second one on a column line (4.35, 11.85, 19.35, 26.85)
XW,XE=-9.28,3.36;YN=33.05;ZT,ZS=3.30,3.05    # vault field; underside of troughs, of the block soffit: measured in ad_03, w_01, w_03 against table and door heights; the section ad_24 has 3.57 and about 3.3
WX0=-12.23;EW=4.84;WP=-16.9                 # west edge of the soffit, east wall, inner face of the west piers
BAY=[(1.36,12.15,7.4),(13.3,24.3,19.7),(25.35,35.2,32.4)];SLOT=[(.06,1.36),(12.15,13.3),(24.3,25.35)];ZH=3.9;ZL=2.48
WIN=[(2.0,3.95),(4.7,11.45),(13.95,19.0),(19.7,23.6),(26.0,34.05)]
COLS=[4.35,11.85,19.35,26.85,34.35]
DO=(-5.9,35.2);DA=52.8;dg=lambda x,y:(DO[0]+x*math.cos(math.radians(DA))-y*math.sin(math.radians(DA)),DO[1]+x*math.sin(math.radians(DA))+y*math.cos(math.radians(DA)))    # diagonal arm: x along the glass front, y<0 inside
DL,DC=13.7,-2.14
# ================================================================== lattice of hollow blocks
def lattice(b,W,H,nu,nv,f,m='qff_block',d=.11,keep=None,hole=.40):
    """rows of blocks along u, holes staggered; f(u,v,depth) -> point; faces look towards depth<0"""
    pu,pv=W/nu,H/nv
    for j in range(nv):
        v0,v1=j*pv,(j+1)*pv;o=pu*(.5 if j%2 else 0);h=[]
        for i in range(-1,nu+1):
            a=i*pu+o+pu*(.5-hole/2);c=a+pu*hole
            if a<.02 or c>W-.02 or (keep and not keep((a+c)/2,(v0+v1)/2)):continue
            h.append((a,c))
        u=0.
        for a,c in h+[(W,W)]:
            if a-u>1e-4 and (not keep or keep((u+a)/2,(v0+v1)/2) or a-u<W*.9):b.face([f(u,v0,0),f(a,v0,0),f(a,v1,0),f(u,v1,0)],m)
            u=c
        for a,c in h:
            b.face([f(a,v0,0),f(a,v0,d),f(a,v1,d),f(a,v1,0)][::-1],m);b.face([f(c,v0,0),f(c,v0,d),f(c,v1,d),f(c,v1,0)],m)
            b.face([f(a,v1,0),f(c,v1,0),f(c,v1,d),f(a,v1,d)],m);b.face([f(a,v0,0),f(a,v0,d),f(c,v0,d),f(c,v0,0)],m)
def lunette():
    """origin on the floor below, looks to +y"""
    b=B('lunette');r=1.72;lattice(b,3.44,2.03,11,14,lambda u,v,d:(1.72-u,-d,ZT+v),keep=lambda u,v:math.hypot(u-1.72,max(0,v-.25))<r+.12);return b.build()
def lunette_s():
    b=B('lunette_s');lattice(b,2.0,1.26,6,9,lambda u,v,d:(1.0-u,-d,ZT+v),keep=lambda u,v:math.hypot(u-1.0,max(0,v-.25))<1.12);return b.build()
def soffit_w():
    b=B('soffit_w');W=WX0-XW;w=-W;lattice(b,35.2/9,w,13,21,lambda u,v,d:(-w/2+v,u-35.2/18,ZS+d));return b.build()
def soffit_e():
    b=B('soffit_e');w=EW-XE;lattice(b,35.2/9,w,13,10,lambda u,v,d:(-w/2+v,u-35.2/18,ZS+d));return b.build()
def soffit_n():
    b=B('soffit_n');lattice(b,3.16,35.2-YN,10,15,lambda u,v,d:(u-1.58,-(35.2-YN)/2+v,ZS+d),);return b.build()
def fascia():
    """west edge of the soffit, rising to the folded ceiling; looks to -x [ad_12]"""
    b=B('fascia');lattice(b,35.2/9,.84,13,6,lambda u,v,d:(d,35.2/18-u,ZS+v));return b.build()
def louvre():
    b=B('louvre')
    for i in range(18):x=-.665+i*.0744;b.box(x,x+.022,-.13,.13,ZT+.002,ZT+.026,'qff_slat','tns')
    return b.build()
def tubes():
    """translucent tube of the wave lamp, bottom at z=2.2 (moved up and down as a whole)"""
    b=B('tubes');r=.06
    for z0,z1,m in((2.2,2.42,'qff_t3'),(2.42,2.66,'qff_t2'),(2.66,2.95,'qff_t1')):b.box(-r,r,-r,r,z0,z1,m,'tbns');b.box(-r,r,-r,r,z0,z1,m+'s','tbwe')
    b.face([(-r,-r,2.3),(-r,r,2.3),(r,r,2.3),(r,-r,2.3)],'qff_t2');return b.build()
# ================================================================== furniture
def loft(b,path,sec,m,smooth=True,caps=True):
    """sec(i) -> ring of points (closed), consecutive rings joined"""
    S=[sec(i) for i in path];n=len(S[0])
    for p,q in zip(S,S[1:]):
        for k in range(n):l=(k+1)%n;b.face([p[k],p[l],q[l],q[k]],m,None,smooth)
    if caps:b.face(S[0][::-1],m);b.face(S[-1],m)
def cushion(b,x0,x1,y0,y1,z0,z1,m,e=.02):
    b.box(x0,x1,y0,y1,z0,z1-e,m,'tb');A=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];I=[(x0+e,y0+e),(x1-e,y0+e),(x1-e,y1-e),(x0+e,y1-e)]
    for i in range(4):j=(i+1)%4;b.face([(*A[i],z1-e),(*A[j],z1-e),(*I[j],z1),(*I[i],z1)],m)
    b.face([(*p,z1) for p in I],m)
def chair():
    """round-back armchair, oak with a black seat [w_01 w_03]; faces +y"""
    b=B('chair')
    for s in(-1,1):
        b.tube((s*.268,.20,0),(s*.262,.165,.665),.0165,OAK,6,.020);b.tube((s*.225,-.235,0),(s*.215,-.165,.66),.0165,OAK,6,.019)
        b.box(s*.262-.011,s*.262+.011,-.16,.17,.365,.425,OAK,'t')
    b.box(-.25,.25,.158,.182,.365,.425,OAK,'t');b.box(-.21,.21,-.20,-.178,.365,.425,OAK,'t');cushion(b,-.262,.262,-.185,.205,.42,.468,'qff_seat',.018)
    def sec(t):   # arms flat, the back a standing board
        a=PI*t;k=max(0,math.sin(a))**1.7;x=.30*math.copysign(abs(math.cos(a))**.72,math.cos(a));y=.21-.46*max(0,math.sin(a))**.62 if .001<t<.999 else .24
        c,s=math.cos(a),-math.sin(a);l=math.hypot(c/.30,s/.46);nx,ny=c/.30/l,s/.46/l;w=.030*(1-k)+.013*k;h=.0125*(1-k)+.050*k;z=.678+.045*k
        return [(x+nx*w,y+ny*w,z-h),(x+nx*w,y+ny*w,z+h),(x-nx*w,y-ny*w,z+h),(x-nx*w,y-ny*w,z-h)]
    loft(b,[0,.06,.13,.21,.29,.37,.44,.5,.56,.63,.71,.79,.87,.94,1],sec,OAK,False);return b.build()
def cchair():
    """side chair of the coffee zone: wooden seat, one bent back board [w_04]"""
    b=B('cchair')
    for s in(-1,1):
        b.tube((s*.20,.20,0),(s*.19,.18,.43),.016,OAK,6);b.tube((s*.205,-.235,0),(s*.19,-.19,.45),.017,OAK,6);b.tube((s*.19,-.19,.45),(s*.205,-.255,.79),.017,OAK,6,.013);b.box(s*.19-.009,s*.19+.009,-.18,.18,.38,.42,OAK)
    b.box(-.19,.19,.172,.19,.38,.42,OAK);b.box(-.19,.19,-.20,-.182,.38,.42,OAK);cushion(b,-.22,.22,-.215,.215,.425,.45,OAK,.01)
    loft(b,[-1,-.5,0,.5,1],lambda t:[(t*.215,-.272+.045*t*t-.0,z) if e else (t*.215,-.250+.045*t*t,z) for e,z in((0,.70),(0,.80),(1,.80),(1,.70))],OAK,False);return b.build()
def shell():
    """white shell armchair on wooden legs [ad_12 ad_13]; faces +y"""
    b=B('shell');n,k=20,6
    K=[(0,.245,.425),(.10,.25,.428),(.185,.24,.445),(.25,.215,.51),(.295,.165,.605),(.322,.09,.655),(.325,0,.668),(.30,-.09,.685),(.25,-.17,.725),(.15,-.24,.78),(0,-.268,.80)]      # front, arm, back [ad_13]
    def pt(i,j):
        j%=n;r=i/k;X,Y,Z=K[min(j,n-j)];X=X if j<=10 else -X;q=r**.82;return (X*q,.01+(Y-.01)*q,.405+(Z-.405)*r**2.7)
    for i in range(1,k):
        for j in range(n):b.face([pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)],'qff_shell',None,True)
    for j in range(n):b.face([(0,.01,.405),pt(1,j),pt(1,j+1)],'qff_shell',None,True)
    L=[(s*.115,t*.10) for s in(-1,1) for t in(-1,1)]
    for x,y in L:X,Y=x*2.1,y*2.35;b.tube((x,y,.395),(x+(X-x)*.36,y+(Y-y)*.36,.25),.0145,'qff_shell',6);b.tube((X,Y,0),(x+(X-x)*.36,y+(Y-y)*.36,.25),.0095,OAK,6,.0145)
    P=[(x*1.35,y*1.42,.26) for x,y in L];Q=[(x*1.0,y*1.0,.385) for x,y in L]
    for i,j in((0,1),(2,3),(0,2),(1,3)):b.tube(P[i],Q[j],.0035,'qff_black',3);b.tube(P[j],Q[i],.0035,'qff_black',3)
    return b.build()
def cloth(b,w,d,drop=.23,legs=True,z=.748):
    """table with the old-rose cloth (scalloped hem) and its glass plate [w_01 w_02]"""
    w/=2;d/=2;P=[]
    for (ax,ay),(bx,by) in(((-w,-d),(w,-d)),((w,-d),(w,d)),((w,d),(-w,d)),((-w,d),(-w,-d))):
        L=math.hypot(bx-ax,by-ay);n=round(L/.075);nx,ny=(by-ay)/L,-(bx-ax)/L
        for i in range(n):t=i/n;o=.012+.010*math.sin(t*L*17+ax*9);c=max(0,1-min(t,1-t)*L/.09);P.append((ax+(bx-ax)*t,ay+(by-ay)*t,nx*(o+.02*c),ny*(o+.02*c),drop+.045*c,t==0))
    n=len(P)
    for i in range(n):
        p,q=P[i],P[(i+1)%n];f=lambda s,h:(s[0]+s[2]*h/drop,s[1]+s[3]*h/drop,z-h) if not s[5] else (s[0]+(.035 if s[0]>0 else -.035)*h/drop,s[1]+(.035 if s[1]>0 else -.035)*h/drop,z-h)
        A,C=V(f(p,p[4])),V(f(q,q[4]));b.face([(p[0],p[1],z),tuple(A)]+[tuple(A.lerp(C,t)-V((0,0,e))) for t,e in((.18,.017),(.5,.025),(.82,.017))]+[tuple(C),(q[0],q[1],z)],'qff_cloth')
    g=.006;b.box(-w+g,w-g,-d+g,d-g,z,z+.009,'qff_glassrim','tb');b.face([(-w+g,-d+g,z+.009),(w-g,-d+g,z+.009),(w-g,d-g,z+.009),(-w+g,d-g,z+.009)],'qff_glasstop')
    if legs:
        for x in(-w+.035,w-.085):
            for y in(-d+.035,d-.085):b.box(x,x+.05,y,y+.05,0,z-.02,OAK,'tb')
def table():b=B('table');cloth(b,1.05,1.5);return b.build()
def table1():b=B('table1');cloth(b,1.16,.72);return b.build()
def btable():b=B('btable');cloth(b,1.16,.60);return b.build()      # booths
def ctable():b=B('ctable');cloth(b,.80,.80);return b.build()
def otable():
    """bare oak table [ad_14]"""
    b=B('otable');b.box(-.6,.6,-.37,.37,.715,.745,OAK);b.box(-.56,.56,-.34,.34,.64,.715,OAK,'tb');[b.box(x,x+.06,y,y+.06,0,.72,OAK,'tb') for x in(-.59,.53) for y in(-.36,.30)];return b.build()
def pot(b,x,y,z,k=1.):
    b.lathe([(.040*k,z),(.046*k,z+.02),(.043*k,z+.085*k),(.028*k,z+.10*k),(.011*k,z+.112*k),(.013*k,z+.128*k),(0,z+.134*k)],'qff_chrome',10,x,y);b.tube((x+.035*k,y,z+.03),(x+.082*k,y,z+.095*k),.009,'qff_chrome',5,.006)
    for p,q in(((-.042,.085),(-.075,.08)),((-.075,.08),(-.075,.035)),((-.075,.035),(-.042,.025))):b.tube((x+p[0]*k,y,z+p[1]*k),(x+q[0]*k,y,z+q[1]*k),.0045,'qff_chrome',4)
def caddy():
    """steel tray with two pots and the toothpicks, marble tissue box, purple notice [w_01 w_08]"""
    b=B('caddy');z=.0;b.box(-.15,.15,-.10,.10,z,z+.006,'qff_steel','b')
    for q in((-.155,.155,-.105,-.098),(-.155,.155,.098,.105),(-.155,-.148,-.098,.098),(.148,.155,-.098,.098)):b.box(*q,z,z+.016,'qff_steel','b')
    pot(b,-.075,.01,z+.006,1.05);pot(b,.06,.02,z+.006,.85);b.cyl(.022,z+.006,z+.085,'qff_jar',.0,-.06,8);b.cyl(.025,z+.075,z+.10,'qff_wood2',.0,-.06,8)
    with b.at(.26,.02,0,6):
        b.box(-.07,.07,-.065,.065,z,z+.085,'qff_marble','b');b.face([(-.035,-.012,z+.085),(.035,-.012,z+.085),(.05,.01,z+.15),(-.03,.0,z+.165)],'qff_paper');b.face([(-.035,.012,z+.085),(-.03,.0,z+.165),(.05,.01,z+.15),(.035,.012,z+.085)],'qff_paper')
        b.box(-.05,.05,.075,.081,z,z+.19,'qff_frost','b');b.face([(-.05,.0735,z+.03),(.05,.0735,z+.03),(.05,.0735,z+.19),(-.05,.0735,z+.19)],G_+'stand',[(0,0),(1,0),(1,1),(0,1)]);b.face([(.05,.0825,z+.03),(-.05,.0825,z+.03),(-.05,.0825,z+.19),(.05,.0825,z+.19)],G_+'stand',[(0,0),(1,0),(1,1),(0,1)])
    return b.build()
def tissue():
    b=B('tissue');b.box(-.07,.07,-.065,.065,0,.085,'qff_marble','b');b.face([(-.035,-.012,.085),(.035,-.012,.085),(.05,.01,.15),(-.03,0,.165)],'qff_paper');b.face([(-.035,.012,.085),(-.03,0,.165),(.05,.01,.15),(.035,.012,.085)],'qff_paper');return b.build()
def sofa():
    """two-seat sofa, grey cushions in an oak frame with a slatted back [w_06]; faces +y, 1.3 wide"""
    b=B('sofa');w=.66
    for s in(-1,1):
        x=s*(w-.02);b.tube((x,.33,0),(x,.30,.60),.022,OAK,4);b.tube((x,-.34,0),(x,-.24,.40),.022,OAK,4);loft(b,[0,1,2,3],lambda i:[(x+a*.024,[-.40,-.20,.10,.34][i],[.80,.66,.61,.60][i]+c*.018) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],OAK,False)
    b.box(-w,w,.27,.315,.24,.31,OAK);b.box(-w,w,-.30,-.26,.20,.27,OAK);b.box(-w,w,-.425,-.385,.755,.835,OAK)
    for i in range(6):x=-w+.10+i*(2*w-.2)/5;b.face([(x-.028,-.30,.26),(x-.028,-.425,.76),(x+.028,-.425,.76),(x+.028,-.30,.26)],OAK);b.face([(x-.028,-.28,.26),(x-.028,-.405,.76),(x-.028,-.425,.76),(x-.028,-.30,.26)],OAK);b.face([(x+.028,-.30,.26),(x+.028,-.425,.76),(x+.028,-.405,.76),(x+.028,-.28,.26)],OAK)
    for s in(-1,1):
        a,c=(.008,w-.05) if s>0 else (-w+.05,-.008);cushion(b,a,c,-.24,.34,.29,.45,'qff_sofa',.035)
        P=lambda x,q,z:(x,-.245-.20*(z-.42)/.45+q,z);e=.03
        F=[(a+e,.13,.45),(c-e,.13,.45),(c-e,.12,.84),(a+e,.12,.84)];K=[(a,.05,.43),(c,.05,.43),(c,.05,.88),(a,.05,.88)];H=[(a+e,-.01,.44),(c-e,-.01,.44),(c-e,-.01,.87),(a+e,-.01,.87)]
        F,K,H=[[P(*p) for p in q] for q in(F,K,H)];b.face(F[::-1],'qff_sofa');b.face(H,'qff_sofa')
        for i in range(4):j=(i+1)%4;b.face([F[i],F[j],K[j],K[i]],'qff_sofa',None,True);b.face([K[i],K[j],H[j],H[i]],'qff_sofa',None,True)
    return b.build()
def rtable():b=B('rtable');b.lathe([(0,.715),(.30,.715),(.30,.74),(0,.74)],'qff_top',20,smooth=False);b.cyl(.03,.02,.715,'qff_steel',0,0,8,False);b.lathe([(.21,0),(.21,.012),(.03,.03)],'qff_steel',16);return b.build()
def stool():b=B('stool');b.lathe([(.16,.70),(.165,.74),(.15,.755),(0,.76)],'qff_shell',14);[b.tube((.20*math.cos(a),.20*math.sin(a),0),(.10*math.cos(a),.10*math.sin(a),.70),.012,OAK,5) for a in(PI/4,PI*.75,PI*1.25,PI*1.75)];b.lathe([(.158,.28),(.166,.29),(.158,.30)],'qff_steel',12);return b.build()
# ---- plants
def leaf(b,p,d,L,w,m,droop=.6,seg=2):
    """bent blade from p in direction d"""
    p=V(p);d=V(d).normalized();s=d.cross(V((0,0,1)));s=s.normalized() if s.length>.05 else V((1,0,0));A=[]
    for i in range(seg+1):t=i/seg;q=p+d*L*t+V((0,0,-droop*L*t*t));k=w*(math.sin(PI*(.12+.82*t))**.8 if i<seg else .06);A.append((q-s*k,q+s*k))
    for (a,c),(e,f) in zip(A,A[1:]):b.face([a,c,f,e],m,None,True)
def pothos():
    b=B('pothos');rd=random.Random(4);b.lathe([(.055,0),(.075,.13),(.08,.135),(.07,.125),(0,.12)],'qff_pot',10)
    for i in range(84):
        a=rd.random()*6.28;e=rd.uniform(-.15,1.45);r=rd.uniform(.05,.17);b_=(r*math.cos(a)*math.cos(e*.6),r*math.sin(a)*math.cos(e*.6),.14+r*math.sin(e)*1.1);leaf(b,b_,(math.cos(a+rd.uniform(-.6,.6)),math.sin(a+rd.uniform(-.6,.6)),rd.uniform(-.1,.7)),rd.uniform(.08,.13),.035,rd.choice(('qff_leaf','qff_leaf2','qff_leaf')),.5)
    return b.build()
def bed():
    """planting at the foot of the glass screen, 0.9 m long [w_03 w_05]"""
    b=B('bed');rd=random.Random(9)
    for i in range(60):
        x=rd.uniform(-.42,.42);y=rd.uniform(-.13,.13);a=rd.random()*6.28;leaf(b,(x,y,.17),(math.cos(a)*.6,math.sin(a)*.6,rd.uniform(.7,2.4)),rd.uniform(.18,.40),rd.uniform(.024,.046),rd.choice(('qff_leaf','qff_leaf2','qff_leaf3')),.45)
    for i in range(5):b.ball(.022,rd.uniform(-.35,-.05),rd.uniform(-.1,.1),rd.uniform(.42,.52),'qff_flower',5)
    return b.build()
def dracaena():
    """blades in a white pot, behind the glass front [w_06]"""
    b=B('dracaena');rd=random.Random(2);b.lathe([(.075,0),(.10,.22),(.09,.21),(0,.20)],'qff_pot',10)
    for i in range(20):a=i*2.4;e=rd.uniform(.9,2.6);leaf(b,(.03*math.cos(a),.03*math.sin(a),.20+rd.random()*.12),(math.cos(a),math.sin(a),e),rd.uniform(.38,.62),.036,rd.choice(('qff_leaf3','qff_leaf')),.35,4)
    return b.build()
def palm():
    """tall potted palm beside the columns and at the windows [w_01 w_02]"""
    b=B('palm');rd=random.Random(7);b.lathe([(.14,0),(.19,.34),(.175,.33),(0,.31)],'qff_pot',14)
    for i in range(19):
        a=i*2.39996;e=rd.uniform(1.9,5.5);d=V((math.cos(a),math.sin(a),e)).normalized();L=rd.uniform(1.05,1.65);p0=V((.05*math.cos(a),.05*math.sin(a),.32));Q=[p0+d*L*t+V((0,0,-.16*L*t*t))+V((math.cos(a),math.sin(a),0))*.20*t*t for t in [k/6 for k in range(7)]]
        for p,q in zip(Q,Q[1:]):b.tube(p,q,.007,'qff_stem',3)
        for k in range(2,7):
            h=(Q[k]-Q[k-1]).normalized();s=h.cross(V((0,0,1))).normalized()
            for sg in(-1,1):
                for t in(0,.5):leaf(b,Q[k-1].lerp(Q[k],t),h*.75+s*sg,.33-.02*k,.024,rd.choice(('qff_leaf','qff_leaf3')),.4)
    return b.build()
def bamboo():
    """lucky bamboo woven to a vase shape in a red trough [w_04 w_07]"""
    b=B('bamboo');rd=random.Random(1);b.box(-.20,.20,-.15,.15,0,.20,'qff_potred','t');b.face([(-.19,-.14,.18),(.19,-.14,.18),(.19,.14,.18),(-.19,.14,.18)],'qff_soil');r=lambda z:.085+.055*math.sin((z-.18)*4.6);n=9
    for s in(-1,1):
        for i in range(n):
            P=[]
            for k in range(7):z=.18+k*.13;a=2*PI*i/n+s*k*.36;P.append((r(z)*math.cos(a)*1.25,r(z)*math.sin(a),z))
            for p,q in zip(P,P[1:]):b.tube(p,q,.009,'qff_stem',4)
    for i in range(190):a=rd.random()*6.28;h=rd.uniform(.80,1.22);leaf(b,(.14*math.cos(a),.12*math.sin(a),h),(math.cos(a+rd.uniform(-.5,.5)),math.sin(a+rd.uniform(-.5,.5)),rd.uniform(-.1,1.7)),rd.uniform(.20,.36),.017,rd.choice(('qff_leaf','qff_leaf3','qff_leaf')),.45)
    return b.build()
# ---- food pick-up side
def post(b,x=0,y=0,h=1.55):
    b.box(x-.075,x+.075,y-.075,y+.075,0,h,'qff_steel','b')
    for s in(-1,1):
        b.box(x-.018,x+.018,y+s*.076,y+s*.0785,0,h,'qff_wood2','tb'+('n' if s<0 else 's'));b.box(x+s*.076,x+s*.0785,y-.018,y+.018,0,h,'qff_wood2','tb'+('e' if s<0 else 'w'))
        for c in(-.05,.05):b.box(x+c-.006,x+c+.006,y+s*.076,y+s*.0785,0,h,'qff_steeld','tb'+('n' if s<0 else 's'));b.box(x+s*.076,x+s*.0785,y+c-.006,y+c+.006,0,h,'qff_steeld','tb'+('e' if s<0 else 'w'))
    b.box(x-.085,x+.085,y-.085,y+.085,h,h+.015,'qff_pot','b')
def screen(bed=True):
    """one bay of the glass screen: post, striped glass, rail and planting trough on the dining side (-x); 1.8 m along y [w_01 w_03]"""
    b=B('screen' if bed else 'screenr');bed and post(b);b.box(-.035,.035,.075,1.725,.62,.69,'qff_steel');b.box(-.012,.012,.075,1.725,.40,.42,'qff_steel');rd=random.Random(6)
    b.face([(0,.075,.70),(0,1.725,.70),(0,1.725,1.48),(0,.075,1.48)],'in_glass');z=.73
    while z<1.46:
        y=.075+rd.random()*.5
        while y<1.6:
            L=min(rd.uniform(.25,.9),1.725-y);h=rd.choice((.014,.022,.03));b.box(-.004,.004,y,y+L,z,z+h,'qff_frost','ns');y+=L+rd.uniform(.05,.5)
        z+=rd.uniform(.055,.085)
    if not bed:return b.build()
    b.box(-.52,-.12,-.0,1.8,0,.16,'qff_pot','bt');b.face([(-.50,0,.145),(-.14,0,.145),(-.14,1.8,.145),(-.50,1.8,.145)],'qff_soil');b.box(-.52,-.50,0,1.8,.16,.165,'qff_pot','b');return b.build()
def screenr():return screen(False)      # the return beside the entrance, no planting
def endpost():b=B('endpost');post(b);return b.build()
def counter():
    """serving counter, 2.4 m along y: black granite top with induction plates, steel body, lamp shelf on posts [w_03 w_08]"""
    b=B('counter');b.box(-.42,.42,-1.2,1.2,.10,.80,'qff_blackwall','bt');b.box(-.40,.40,-1.2,1.2,0,.10,'qff_black','bt');b.box(-.46,.46,-1.2,1.2,.80,.85,'qff_granite','');b.box(-.462,-.455,-1.2,1.2,.795,.853,'qff_steel');b.box(-.424,-.42,-1.15,1.15,.13,.21,'qff_redfront','e')
    for y in(-.78,0,.78):
        b.box(-.24,.24,y-.30,y+.30,.85,.856,'qff_steeld','b');b.lathe([(.17,.857),(.20,.90),(.205,.905),(.18,.90),(0,.875)],'qff_steel',16,0,y);b.lathe([(.178,.885),(.09,.905),(0,.912)],('qff_leaf2','qff_orange','qff_jar')[int(y*2)%3],12,0,y,smooth=True)
    for y in(-1.12,1.12):b.tube((.36,y,.85),(.36,y,1.42),.016,'qff_steel',8)
    b.box(.10,.42,-1.2,1.2,1.42,1.46,'qff_steel','b');b.box(.14,.38,-1.15,1.15,1.41,1.42,'qff_strip','t');b.face([(-.02,-1.15,1.40),(-.02,1.15,1.40),(-.36,1.15,1.12),(-.36,-1.15,1.12)],'in_glass');return b.build()
def sideboard():
    """steel table along the wall with cutlery racks, 1.8 m along y [w_03]"""
    b=B('sideboard');b.box(-.28,.28,-.9,.9,.08,.84,'qff_steel','b');b.box(-.30,.30,-.92,.92,.84,.87,'qff_steel','');
    for i in(-1,0,1):b.box(-.284,-.28,i*.59-.28,i*.59+.28,.12,.80,'qff_metalplate','e');b.box(-.30,-.284,i*.59+.18,i*.59+.20,.40,.56,'qff_steel')
    for y in(-.55,0,.55):
        b.box(-.14,.14,y-.19,y+.19,.87,1.07,'qff_orange','b')
        for i in range(5):b.box(-.142,-.12,y-.15+i*.062,y-.115+i*.062,.90,1.13,'qff_paper','b')
    return b.build()
def fridge():
    b=B('fridge');b.box(-.33,.33,-.36,.36,.05,1.95,'qff_pot','b');b.box(-.345,-.33,-.36,.36,1.68,1.95,'qff_screen','');b.box(-.34,-.33,-.33,.33,.38,1.66,'qff_fridge','e');rd=random.Random(3)
    for k in range(5):
        z=.40+k*.25;b.box(-.352,-.341,-.33,.33,z,z+.012,'qff_frost','e')
        for i in range(8):y=-.29+i*.082;c=rd.choice(('qff_orange','qff_leaf','qff_red','qff_jar','qff_paper'));b.box(-.350,-.341,y,y+.052,z+.012,z+rd.uniform(.13,.18),c,'e')
    for q in((-.36,-.33),(.33,.36)):b.box(-.365,-.33,*q,.33,1.68,'qff_pot','e')
    b.box(-.365,-.33,-.33,.33,.33,.38,'qff_pot','e');b.box(-.385,-.365,.27,.29,.8,1.2,'qff_steeld');b.box(-.345,-.33,-.30,.30,.10,.28,'qff_steeld','e');return b.build()
def cart():
    """steel tray trolley [w_01 w_03]"""
    b=B('cart');b.box(-.52,.52,-.35,.35,.17,1.22,'qff_steel','b');b.box(-.54,.54,-.37,.37,1.22,1.25,'qff_steel','b');b.box(-.545,.545,-.375,.375,.13,.17,'qff_steeld','')
    for x in(-.44,.44):
        for y in(-.28,.28):b.tube((x-.02,y,.055),(x+.02,y,.055),.055,'qff_pot',10);b.box(x-.03,x+.03,y-.02,y+.02,.10,.14,'qff_steeld')
    for z in(.55,.95):b.tube((-.565,-.1,z),(-.565,.1,z),.011,'qff_steel',6)
    return b.build()
def kiosk():b=B('kiosk');b.box(-.17,.17,-.14,.14,0,.03,'qff_black','b');b.box(-.035,.035,-.02,.02,.03,1.12,'qff_steel','b');b.face([(-.15,-.07,1.08),(.15,-.07,1.08),(.15,.07,1.42),(-.15,.07,1.42)],'qff_screen');b.face([(.15,-.055,1.08),(-.15,-.055,1.08),(-.15,.085,1.42),(.15,.085,1.42)],'qff_steeld');return b.build()
def easel_(b,sg,w,h):
    a=.17;P=lambda x,z,o=0:(x,-.16+a*(z)/1.0*.62-o,z)
    for x in(-.20,.20):b.tube((x*1.35,-.18,0),(x*.9,.10,1.42),.016,OAK,4)
    b.tube((0,.62,0),(0,.10,1.40),.015,OAK,4);b.tube((0,-.12,.55),(0,.13,1.95),.019,OAK,4);b.box(-.30,.30,-.20,-.04,.66,.70,OAK);b.box(-.06,.06,.085,.13,1.86,1.94,OAK)
    q=lambda x,z,o:(x,-.10+(z-.70)*.17-o,z);z0,z1=.705,.705+h
    for x0,x1,a0,a1 in((-w/2,w/2,z0,z0+.05),(-w/2,w/2,z1-.05,z1),(-w/2,-w/2+.05,z0+.05,z1-.05),(w/2-.05,w/2,z0+.05,z1-.05)):b.face([q(x0,a0,.035),q(x1,a0,.035),q(x1,a1,.035),q(x0,a1,.035)],'qff_picframe')
    c=[(-w/2,z0),(w/2,z0),(w/2,z1),(-w/2,z1)]
    for i in range(4):j=(i+1)%4;b.face([q(*c[i],0),q(*c[j],0),q(*c[j],.035),q(*c[i],.035)],'qff_picframe')
    b.face([q(x,z,.028) for x,z in((-w/2+.045,z0+.045),(w/2-.045,z0+.045),(w/2-.045,z1-.045),(-w/2+.045,z1-.045))],G_+sg,[(0,0),(1,0),(1,1),(0,1)]);b.face([q(x,z,-.002) for x,z in c][::-1],OAK)
def easel1():b=B('easel1');easel_(b,'photo1',.72,.96);return b.build()
def easel2():b=B('easel2');easel_(b,'photo2',.96,.72);return b.build()
def pendant():b=B('pendant');b.tube((0,0,2.62),(0,0,3.9),.004,'qff_pot',4);b.lathe([(.11,2.38),(.03,2.58),(.018,2.60)],'qff_pot',16);b.lathe([(.018,2.60),(.016,2.66),(0,2.665)],OAK,8);b.lathe([(0,2.385),(.10,2.39)],'qff_pend',14);return b.build()
def wlight():b=B('wlight');b.box(0,.09,-.045,.045,1.70,1.80,'qff_pot','w');return b.build()       # small white boxes on the piers [ad_14]
def exits():b=B('exits');b.box(-.17,.17,-.02,.02,0,.17,'qff_black');[b.face([(-s*.165,-s*.0215,.005),(s*.165,-s*.0215,.005),(s*.165,-s*.0215,.165),(-s*.165,-s*.0215,.165)],G_+'exit',[(0,0),(1,0),(1,1),(0,1)]) for s in(-1,1)];b.tube((-.12,0,.17),(-.12,0,.40),.004,'qff_steel',4);b.tube((.12,0,.17),(.12,0,.40),.004,'qff_steel',4);return b.build()
def upl():b=B('upl');b.face([(-.09,0,ZT),(.09,0,ZT),(.12,-.16,ZT+.12),(-.12,-.16,ZT+.12)][::-1],'qff_lip');b.face([(-.09,0,ZT),(-.12,-.16,ZT+.12),(-.10,0,ZT+.12)],'qff_lip');b.face([(.09,0,ZT),(.10,0,ZT+.12),(.12,-.16,ZT+.12)],'qff_lip');return b.build()   # little lamp boxes at the lunettes [ad_03]
ITEMS={f.__name__:f for f in(lunette,lunette_s,soffit_w,soffit_e,soffit_n,fascia,louvre,tubes,chair,cchair,shell,table,table1,btable,ctable,otable,caddy,tissue,sofa,rtable,stool,pothos,bed,dracaena,palm,bamboo,screen,screenr,endpost,counter,sideboard,fridge,cart,kiosk,easel1,easel2,pendant,wlight,exits,upl)}
# ================================================================== the shaped tables of the west zone, traced from ad_20: outline, hole
AM=[([(-15.45,34.22),(-14.8,34.1),(-14.12,33.81),(-13.55,33.4),(-13.4,32.9),(-13.55,32.4),(-13.95,32.0),(-14.4,31.72),(-14.62,31.35),(-14.6,30.95),(-14.2,30.73),(-13.81,30.6),(-13.9,30.36),(-14.2,30.27),(-14.5,30.46),(-14.93,30.47),(-15.2,30.15),(-15.38,29.65),(-15.65,29.35),(-15.95,29.6),(-15.75,30.2),(-15.42,30.93),(-15.5,31.45),(-15.95,32.11),(-16.25,32.7),(-16.25,33.4),(-15.95,33.94)],
  [(-14.97,33.87),(-14.4,33.68),(-13.96,33.26),(-13.84,32.8),(-14.02,32.42),(-14.4,32.08),(-14.75,31.95),(-15.19,32.25),(-15.5,32.7),(-15.53,33.3),(-15.32,33.7)]),
 ([(-15.04,23.48),(-14.5,23.42),(-14.15,23.05),(-13.95,22.5),(-13.82,21.9),(-13.82,21.2),(-13.95,20.55),(-14.2,19.96),(-14.6,19.27),(-15.1,18.65),(-15.5,18.03),(-15.73,17.47),(-15.92,17.18),(-16.15,17.6),(-16.31,18.3),(-16.2,18.92),(-15.75,19.3),(-15.4,19.65),(-15.36,20.15),(-15.5,20.58),(-15.82,20.85),(-16.2,21.13),(-16.5,21.5),(-16.55,21.95),(-16.35,22.5),(-15.9,23.05),(-15.45,23.35)],
  [(-15.1,20.75),(-14.75,20.6),(-14.4,20.76),(-14.2,21.1),(-14.13,21.7),(-14.25,22.29),(-14.6,22.65),(-15.1,22.77),(-15.6,22.6),(-15.95,22.25),(-16.08,21.75),(-15.95,21.42),(-15.62,21.2),(-15.35,20.95)]),
 ([(-14.93,11.28),(-14.4,11.2),(-14.0,10.95),(-13.82,10.5),(-13.76,9.9),(-13.9,9.35),(-14.28,9.05),(-14.7,8.85),(-14.92,8.35),(-14.8,7.95),(-14.45,7.68),(-14.1,7.62),(-13.8,7.5),(-13.85,7.28),(-14.15,7.24),(-14.57,7.28),(-14.9,7.05),(-15.2,6.6),(-15.45,6.05),(-15.8,5.73),(-16.15,5.7),(-16.32,6.1),(-16.15,6.68),(-15.7,7.15),(-15.42,7.6),(-15.42,8.1),(-15.65,8.55),(-16.05,8.95),(-16.36,9.5),(-16.4,10.1),(-16.15,10.72),(-15.55,11.16)],
  [(-14.96,10.95),(-14.5,10.77),(-14.27,10.3),(-14.25,9.85),(-14.5,9.38),(-14.97,9.15),(-15.45,9.12),(-15.85,9.3),(-16.08,9.65),(-16.06,10.1),(-15.82,10.55),(-15.4,10.85)]),
 ([(-14.15,28.04),(-13.93,27.95),(-13.84,27.55),(-13.8,27.1),(-13.78,26.7),(-13.97,26.37),(-14.34,26.2),(-14.75,26.09),(-15.02,26.17),(-15.06,26.6),(-14.89,27.08),(-14.6,27.55),(-14.32,27.92)],[(-14.38,27.2),(-14.08,27.05),(-14.03,26.75),(-14.24,26.56),(-14.5,26.58),(-14.70,26.8),(-14.62,27.08)]),
 ([(-14.25,16.23),(-14.03,16.08),(-13.95,15.6),(-13.93,15.1),(-13.97,14.55),(-14.2,14.13),(-14.75,14.01),(-15.35,14.05),(-15.64,14.25),(-15.55,14.72),(-15.22,15.26),(-14.86,15.69),(-14.5,16.08)],[(-14.6,15.12),(-14.34,14.95),(-14.3,14.65),(-14.49,14.41),(-14.8,14.36),(-15.07,14.55),(-15.08,14.9),(-14.88,15.1)]),
 ([(-14.35,3.86),(-14.12,3.7),(-13.99,3.3),(-13.96,2.85),(-14.03,2.38),(-14.3,2.1),(-14.86,1.91),(-15.4,1.93),(-15.67,2.12),(-15.53,2.55),(-15.23,3.01),(-14.82,3.48),(-14.55,3.76)],[(-14.65,3.17),(-14.35,3.03),(-14.22,2.75),(-14.39,2.45),(-14.75,2.37),(-15.03,2.55),(-15.05,2.88),(-14.88,3.1)])]
SH=[(-15.85,1.45),(-13.55,2.29),(-16.12,2.39),(-15.66,3.15),(-13.55,3.25),(-15.2,3.75),(-13.84,4.1),(-14.67,4.2),(-16.09,5.17),(-16.72,5.78),(-14.87,6.21),(-16.65,6.7),(-16.05,7.37),(-13.88,7.95),(-15.9,8.18),(-14.43,8.32),(-16.5,8.87),(-13.4,9.31),(-15.45,9.62),(-14.87,9.67),(-16.72,9.9),(-13.35,10.2),(-14.74,10.33),(-13.55,11.12),(-15.26,11.65),(-14.33,11.65),
 (-14.53,13.52),(-15.55,13.61),(-13.65,13.87),(-16.12,14.23),(-13.5,14.87),(-15.86,14.98),(-13.5,15.76),(-14.95,16.25),(-14.25,16.71),(-16.5,17.22),(-16.72,18.09),(-16.55,19.23),(-13.85,19.35),(-15.8,19.89),(-13.5,20.28),(-14.72,21.03),(-13.4,21.08),(-14.55,21.85),(-13.4,21.95),(-13.55,22.83),(-16.38,23.18),(-15.65,23.75),(-14.8,23.92),
 (-15.35,25.75),(-13.35,26.59),(-15.5,26.67),(-15.2,27.38),(-13.4,27.39),(-14.74,28.05),(-13.55,28.15),(-14.14,28.55),(-15.9,28.9),(-14.95,29.37),(-16.4,29.73),(-16.15,30.53),(-14.1,31.24),(-15.98,31.34),(-16.4,31.99),(-14.73,32.45),(-16.7,32.74),(-12.95,32.83),(-15.17,32.84),(-16.7,33.56),(-13.15,33.75),(-13.88,34.25),(-16.2,34.4)]
def curve(P,k=4):
    """closed Catmull-Rom"""
    n=len(P);o=[]
    for i in range(n):
        a,p,q,c=[V((*P[(i+j)%n],0)) for j in(-1,0,1,2)]
        for s in range(k):t=s/k;v=.5*((2*p)+(q-a)*t+(2*a-5*p+4*q-c)*t*t+(3*p-a-3*q+c)*t**3);o.append((v.x,v.y))
    A=sum(o[i][0]*o[(i+1)%len(o)][1]-o[(i+1)%len(o)][0]*o[i][1] for i in range(len(o)));return o if A>0 else o[::-1]
def doorw(b,x0,x1,z,m='qff_door',fr='qff_frame',leaves=2,w=.07,dep=.05,push=None):
    """closed door on the wall y=0 of the current frame, wall face looks to -y"""
    b.box(x0-w,x0,-dep,0,0,z+w,fr,'nb');b.box(x1,x1+w,-dep,0,0,z+w,fr,'nb');b.box(x0,x1,-dep,0,z,z+w,fr,'n')
    n=leaves
    for i in range(n):
        a,c=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;b.box(a+.004,c-.004,-.022,0,.006,z-.004,m,'nb');h=(c-.09 if i==0 and n==2 else a+.09);s=-1 if i==0 and n==2 else 1
        b.box(h-.022,h+.022,-.026,-.022,.96,1.12,'qff_steel','n');b.box(min(h,h+s*.12),max(h,h+s*.12),-.06,-.045,1.035,1.055,'qff_steel');b.box(h-.008,h+.008,-.046,-.026,1.035,1.055,'qff_steel','n')
def build():
    R=Room('qingfen_faculty','清芬园教师餐厅',spawn=(-1.25,2.0,0,0));rd=random.Random(12)
    # ---------------------------------------------------------------- floor
    b=B('floor');E=[(-17.7,0),(-1.94,0),(1.14,0),(EW,0),(EW,41.4),(9.5,41.4),(9.5,47.9),(10.1,47.9),(10.1,49.6),dg(21.25,DC),dg(DL,DC),dg(DL,0),DO,(-17.7,35.2)]
    b.fill([(x,y,0) for x,y in E],FLOOR);b.fill([(-1.94,-3.3,0),(1.14,-3.3,0),(1.14,0,0),(-1.94,0,0)],STONE);R.add(b)
    # ---------------------------------------------------------------- vaults, troughs, ledge
    b=B('vaults');rad=1.70
    def vault(ya,yb,r,n=20):
        c=(ya+yb)/2;pr=[(c-r,ZT+.05),(c-r,ZT+.25)]+[(c-r*math.cos(PI*i/n),ZT+.25+r*math.sin(PI*i/n)) for i in range(1,n)]+[(c+r,ZT+.25),(c+r,ZT+.05)];L=0
        for (p,u),(q,v) in zip(pr,pr[1:]):
            d=math.hypot(q-p,v-u);b.face([(XW,p,u),(XE,p,u),(XE,q,v),(XW,q,v)],CRUST,[(0,L),(XE-XW,L),(XE-XW,L+d),(0,L+d)],True);L+=d
    for a,c in zip(TR,TR[1:]):vault(a,c,rad)
    vault(30.6,33.05,1.04,14);R.add(b)
    b=B('troughs')
    for k,y in enumerate(TR):
        h=.31;g=.135
        for s in(-1,1):
            q=lambda o,z:[(XW,y+s*o,z),(XE,y+s*o,z)]
            for (o0,z0),(o1,z1),m in(((g,ZT),(h,ZT),'qff_trough'),((h,ZT),(h,ZT+.115),'qff_tlip'),((h,ZT+.115),(h-.02,ZT+.13),'qff_tlip'),((h-.02,ZT+.13),(.17,ZT+.05),'qff_ceil'),((g,ZT+.10),(g,ZT),'qff_trough')):
                a,c=q(o0,z0),q(o1,z1);f=[a[0],a[1],c[1],c[0]];b.face(f if s>0 else f[::-1],m)
        S=[XW,XW+3.9,XW+4.2,XE-3.0,XE-2.7,XE]     # louvre fields with two breaks (sprinkler and spot) [ad_03]
        for i,(p,q) in enumerate(zip(S,S[1:])):
            if i%2:
                b.face([(p,y-g,ZT+.03),(p,y+g,ZT+.03),(q,y+g,ZT+.03),(q,y-g,ZT+.03)],'qff_steeld');b.lathe([(.0,ZT+.012),(.055,ZT+.012),(.07,ZT+.004),(.075,ZT+.03)],'qff_steel',12,(p+q)/2,y,smooth=False);b.face([(p+.03,y-.01,ZT+.0),(p+.03,y+.01,ZT+.0),(p+.03,y+.01,ZT+.03),(p+.03,y-.01,ZT+.03)],'qff_steel')
            else:b.face([(p,y-g,ZT+.10),(p,y+g,ZT+.10),(q,y+g,ZT+.10),(q,y-g,ZT+.10)],'qff_louvre');n=round((q-p)/1.34);[R.put('louvre',p+(q-p)*(j+.5)/n,y,0,0) for j in range(n)]
    # end trough at the north, half
    y=YN;b.face([(XW,y-.24,ZT),(XW,y,ZT),(XE,y,ZT),(XE,y-.24,ZT)],'qff_trough');b.face([(XW,y-.24,ZT),(XE,y-.24,ZT),(XE,y-.24,ZT+.12),(XW,y-.24,ZT+.12)],'qff_tlip');b.face([(XW,y-.24,ZT+.12),(XE,y-.24,ZT+.12),(XE,y-.1,ZT+.05),(XW,y-.1,ZT+.05)],'qff_ceil')
    # ledge round the field: a pale moulding between soffit and lunettes
    for x0,x1,s in((XW-.10,XW+.10,1),(XE-.10,XE+.10,-1)):
        q=x1 if s>0 else x0;b.box(x0,x1,.29,YN,ZS-.02,ZT-.07,'qff_lip','ns'+('w' if s>0 else 'e'));b.box(x0,x1,.29,YN,ZT-.055,ZT-.002,'qff_lip','ns'+('w' if s>0 else 'e'));r=q-s*.018;b.face([(r,.29,ZT-.07),(r,YN,ZT-.07),(r,YN,ZT-.055),(r,.29,ZT-.055)][::s],'qff_void')
    b.box(XW+.1,XE-.1,YN-.02,YN+.1,ZS-.02,ZT,'qff_lip','ewn');b.box(XW+.1,XE-.1,0,.31,ZS,ZT,'qff_lip','ewst');b.face([(XW-.1,0,ZS),(XW-.1,.29,ZS),(XW+.1,.29,ZS),(XW+.1,0,ZS)],'qff_lip');b.face([(XE-.1,0,ZS),(XE-.1,.29,ZS),(XE+.1,.29,ZS),(XE+.1,0,ZS)],'qff_lip')
    R.add(b)
    # voids behind the block screens: grey below, high windows above
    b=B('voids')
    for x,s in((XW,-1),(XE,1)):
        X=x+s*.85;f=lambda z0,z1,m:b.face([(X,.3,z0),(X,YN,z0),(X,YN,z1),(X,.3,z1)][::s],m);f(ZT,ZT+1.15,'qff_lvoid');f(ZT+1.15,ZT+2.05,'in_sky')
        for y in(.3,YN):b.face([(x+s*.0,y,ZT),(X,y,ZT),(X,y,ZT+2.05),(x+s*.0,y,ZT+2.05)],'qff_lvoid')
        for y in TR:b.box(min(x+s*.12,X),max(x+s*.12,X),y-.08,y+.08,ZT+.7,ZT+2.05,'qff_lvoid','tew')
        b.face([(x,.3,ZT+.004),(X,.3,ZT+.004),(X,YN,ZT+.004),(x,YN,ZT+.004)],'qff_void');b.face([(x,.3,ZT+2.05),(X,.3,ZT+2.05),(X,YN,ZT+2.05),(x,YN,ZT+2.05)],'qff_lvoid')
        R.window([(x-s*.04,.8,ZT+.35),(x-s*.04,YN-.4,ZT+.35),(x-s*.04,YN-.4,ZT+1.4),(x-s*.04,.8,ZT+1.4)][::s],.45)
    z=ZS+.20
    b.fill([(WX0,0,z),(XW,0,z),(XW,35.2,z),(WX0,35.2,z)],'qff_void');b.fill([(XE,0,z),(EW,0,z),(EW,35.2,z),(XE,35.2,z)],'qff_void');b.fill([(XW,YN,z),(XE,YN,z),(XE,35.2,z),(XW,35.2,z)],'qff_void');b.face([(WX0+.2,0,ZS),(WX0+.2,35.2,ZS),(WX0+.2,35.2,ZH),(WX0+.2,0,ZH)],'qff_void');R.add(b)
    for i in range(8):
        y=(TR[i]+TR[i+1])/2;R.put('lunette',XW-.01,y,0,-90);R.put('lunette',XE+.01,y,0,90);R.put('upl',XW+.12,y,0,90);R.put('upl',XE-.12,y,0,-90)
    R.put('lunette_s',XW-.01,31.83,0,-90);R.put('lunette_s',XE+.01,31.83,0,90)
    k=35.2/9
    for i in range(9):y=(i+.5)*k;R.put('soffit_w',(WX0+XW)/2,y,0,0,1);R.put('soffit_e',(XE+EW)/2,y,0,0,1);R.put('fascia',WX0,y,0,0,1)
    for i in range(4):R.put('soffit_n',XW+(i+.5)*3.16,(YN+35.2)/2)
    # ---------------------------------------------------------------- west zone: folded ceiling, piers, windows, slots
    b=B('west');X0=-17.75
    for ys,yn,yd in BAY:
        A,Bn,C,D=(WP-.06,ys,ZL-.02),(WP-.06,yn,ZL-.02),(WX0,yn,ZH),(WX0,yd,ZH);b.face([A,Bn,C,D],CRUST,[(p[1],p[0]*1.06) for p in(A,Bn,C,D)]);b.face([(WP-.06,yn,ZL-.02),(WP-.06,yn,ZH),(WX0,yn,ZH)],'qff_wall');b.face([(WP-.06,ys,ZL-.02),(WX0,yd,ZH),(WP-.06,ys,ZH)],'qff_wall');b.face([(WP-.06,ys,ZH),(WX0,yd,ZH),(WX0,ys,ZH)],'qff_ceil')
        # light shelf over the windows
        pr=[(WP-.02,2.28),(WP+.20,2.28),(WP+.20,2.34),(WP+.25,2.35),(WP+.27,2.41),(WP+.27,2.45),(WP+.245,2.45),(WP+.23,2.38),(WP-.06,2.38),(WP-.06,ZL-.02)]
        for (p,u),(q,v) in zip(pr,pr[1:]):b.face([(p,ys,u),(p,yn,u),(q,yn,v),(q,ys,v)][::-1],'qff_ceil')
        for y in(ys,yn):b.fill([(p,y,z) for p,z in pr],'qff_ceil')
    for y0,y1 in SLOT:
        b.face([(X0,y0,ZH),(X0,y1,ZH),(WX0,y1,ZH),(WX0,y0,ZH)],'qff_ceil')
        for y in(y0,y1):b.face([(X0+.1,y,0),(WP,y,0),(WP,y,ZH),(X0+.1,y,ZH)],'qff_wall')
    b.face([(X0,0,ZH),(X0,.06,ZH),(WX0,.06,ZH),(WX0,0,ZH)],'qff_ceil')
    PIER=[(1.36,2.0),(3.95,4.7),(11.45,12.15),(13.3,13.95),(19.0,19.7),(23.6,24.3),(25.35,26.0),(34.05,35.2)]
    for y0,y1 in PIER:b.face([(WP,y0,0),(WP,y1,0),(WP,y1,2.29),(WP,y0,2.29)][::-1],'qff_wall');b.box(WP,WP+.012,y0,y1,0,.10,'qff_skirt','wb')
    for y0,y1 in WIN:
        zt,zi=2.16,2.29;b.face([(WP,y0,zi),(WP,y1,zi),(X0,y1,zt),(X0,y0,zt)],'qff_wall');b.box(X0,X0+.10,y0,y1,0,.10,'qff_black','bwns')
        for y in(y0,y1):b.face([(X0,y,0),(WP,y,0),(WP,y,zi),(X0,y,zt)],'qff_wall')
        n=round((y1-y0)/.82);P=[y0+(y1-y0)*i/n for i in range(n+1)];x=X0+.02;K='qff_black'
        for z0,z1 in((.10,.16),(.90,.985),(zt-.06,zt)):b.box(x,x+.075,y0,y1,z0,z1,K,'wns')
        for i,p in enumerate(P):q=.03 if i in(0,n) else .042;b.box(x,x+.08,max(y0,p-q),min(y1,p+q),.10,zt,K,'wbt')
        for i in range(n):
            a,c=P[i]+.042,P[i+1]-.042;b.face([(x+.03,a,.16),(x+.03,c,.16),(x+.03,c,.90),(x+.03,a,.90)],'in_glass');b.face([(x+.03,a,.985),(x+.03,c,.985),(x+.03,c,zt-.06),(x+.03,a,zt-.06)],'in_glass')
            if i%2:    # opening light: a second frame and its handle
                for q in((a,a+.05,.985,zt-.06),(c-.05,c,.985,zt-.06),(a+.05,c-.05,.985,1.035),(a+.05,c-.05,zt-.11,zt-.06)):b.box(x+.04,x+.105,*q[:2],*q[2:],K,'w')
                b.box(x+.105,x+.125,a+.012,a+.036,1.42,1.50,K,'w');b.box(x+.125,x+.14,a+.012,a+.036,1.36,1.50,K)
        y=y0+.05;o=0
        while y<y1:
            for w in(.235,):t=.10 if o%2 else -.02;b.face([(X0-.34-t,y,-.3),(X0-.34+t,y+w,-.3),(X0-.34+t,y+w,2.5),(X0-.34-t,y,2.5)],G_+'perf',[(0,0),(1,0),(1,1),(0,1)])
            y+=.39;o+=1
        R.window([(X0+.12,y1,.16),(X0+.12,y0,.16),(X0+.12,y0,zt-.05),(X0+.12,y1,zt-.05)][::-1],.8);R.window([(X0-.12,y1,.0),(X0-.12,y0,.0),(X0-.12,y0,zt),(X0-.12,y1,zt)],.35)
    for y0,y1 in SLOT:    # full-height slots: black frame, dark brick lattice outside
        x=X0+.10;K='qff_black';z=ZH
        for q in((y0,y0+.07,0,z),(y1-.07,y1,0,z),(y0+.07,y1-.07,0,.10),(y0+.07,y1-.07,z-.06,z),(y0+.07,y1-.07,.86,.95),(y0+.07,y1-.07,1.86,1.96)):b.box(x,x+.08,*q[:2],*q[2:],K,'w')
        b.face([(x+.03,y0+.07,.1),(x+.03,y1-.07,.1),(x+.03,y1-.07,z-.06),(x+.03,y0+.07,z-.06)],'in_glass');lattice(b,y1-y0+.3,4.4,5,24,lambda u,v,d:(x-.22-d,y0-.15+u,v-.1),'qff_brick',.10,None,.5);R.window([(x+.1,y1-.1,.1),(x+.1,y0+.1,.1),(x+.1,y0+.1,z-.1),(x+.1,y1-.1,z-.1)][::-1],.5)
    b.face([(-18.75,-7,-1.6),(-18.75,43,-1.6),(-18.75,43,5),(-18.75,-7,5)][::-1],'in_sky')
    for i in range(5):b.face([(-18.68,-7+i*10,-1.6),(-18.68,3+i*10,-1.6),(-18.68,3+i*10,2.8),(-18.68,-7+i*10,2.8)][::-1],G_+'trees',[(0,0),(1,0),(1,1),(0,1)][::-1])
    # air outlets on the high ceiling [ad_13]
    for x,y in((-13.6,3.2),(-13.3,5.2),(-13.6,15.2),(-13.3,17.3),(-13.6,27.3),(-13.3,29.6)):
        with b.at(x,y,ZH-.012,38):b.box(-.42,.42,-.42,.42,-.02,.012,'qff_grille','t');b.box(-.26,.26,-.26,.26,-.024,-.02,'qff_grilled','t');[b.box(-.26,.26,-.24+i*.08,-.225+i*.08,-.034,-.024,'qff_grille','t') for i in range(7)]
    R.add(b)
    # ---------------------------------------------------------------- columns
    b=B('cols')
    for y in COLS[:4]:
        b.prism([(-10.95,y-.48),(-10.2,y-.48),(-10.2,y+.48),(-10.95,y+.48)],0,ZS+.05,'qff_wall',False);b.prism([(-10.965,y-.495),(-10.185,y-.495),(-10.185,y+.495),(-10.965,y+.495)],0,.10,'qff_skirt',True)
        if y>15:   # hydrant cabinets on the hall side [ad_03 ad_01]
            b.box(-10.2,-10.155,y-.30,y+.34,.42,1.86,'qff_frame','w');b.box(-10.155,-10.145,y-.25,y+.29,.80,1.80,'qff_firebox','w');b.box(-10.155,-10.145,y-.25,y+.29,.47,.75,'qff_firebox','w')
            for i in range(14):a,c=2*PI*i/14,2*PI*(i+1)/14;b.face([(-10.142,y+.02+.045*math.cos(t)*k_,1.52+.045*math.sin(t)*k_) for t,k_ in((a,.7),(a,4.4),(c,4.4),(c,.7))],'qff_reel')
    b.prism([(-2.83,34.07),(-2.17,34.07),(-2.17,34.73),(-2.83,34.73)],0,ZS+.05,'qff_wall',False)
    b.box(-12.2,-10,33.72,35.2,0,ZS+.05,'qff_wall','ntb')
    with b.at(-11.1,33.72):doorw(b,-.42,.42,2.08,leaves=1)
    for i in range(8):
        x,y=dg(3.5+2.55*i,DC)
        with b.at(x,y,0,DA):b.box(-.25,.25,-.30,.30 if i<4 else .02,0,3.9,'qff_wall','tb');b.box(-.262,.262,-.312,.312 if i<4 else .02,0,.10,'qff_skirt','b');(b.box(.255,.265,-.11,.11,.32,.40,'qff_pot','w') if i<4 else None)
    R.add(b)
    # ---------------------------------------------------------------- east wall: boards of different depth
    b=B('boards');DR=[(5.35,.72,2.12,2),(13.8,.72,2.12,2),(27.9,.72,2.12,2),(32.5,.65,2.12,2)];h=.075;n=int(ZS/h)
    rows=[]
    for j in range(n+1):
        z0,z1=j*h,min((j+1)*h,ZS+.02);cut=[(y-w-.07,y+w+.07) for y,w,t,_ in DR if z0<t+.06];y=0.;S=[]
        edges=[0.]+[q for c in cut for q in c]+[41.45]
        for a,c in zip(edges[::2],edges[1::2]):
            y=a
            while y<c-.01:L=rd.uniform(.9,4.2);e=c if c-y-L<.8 else y+L;S.append((y,e,rd.choice((0,.0,.012,.012,.026,.042))));y=e
        rows.append((z0,z1,S))
    g=lambda S,y:next((d for a,c,d in S if a-1e-6<=y<=c+1e-6),None)
    for j,(z0,z1,S) in enumerate(rows):
        for a,c,d in S:
            x=EW-d;b.face([(x,c,z0),(x,a,z0),(x,a,z1),(x,c,z1)],WOOD)
            if d>0:
                b.face([(x,a,z0),(x,c,z0),(EW,c,z0),(EW,a,z0)],WOOD);b.face([(x,a,z1),(EW,a,z1),(EW,c,z1),(x,c,z1)],WOOD);b.face([(x,a,z0),(EW,a,z0),(EW,a,z1),(x,a,z1)],WOOD);b.face([(x,c,z0),(x,c,z1),(EW,c,z1),(EW,c,z0)],WOOD)
    b.face([(EW,41.45,ZS),(EW,35.2,ZS),(EW,35.2,4.75),(EW,41.45,4.75)],'qff_void')
    for y,w,t,l in DR:
        with b.at(EW-.03,y,0,-90):doorw(b,-w,w,t,leaves=l,dep=.07)
        with b.at(EW,y,0,-90):b.face([(-w-.07,0,t+.05),(w+.07,0,t+.05),(w+.07,0,t+.16),(-w-.07,0,t+.16)],WOOD);(b.box(-.15,.15,-.06,-.05,t+.08,t+.16,'qff_paper',''),[b.box(-.125+k*.065,-.075+k*.065,-.062,-.06,t+.095,t+.145,'qff_red','s') for k in range(4)]) if y==27.9 else None
    R.add(b)
    # ---------------------------------------------------------------- south wall: gallery door, black panel, tray return, door of the stair
    b=B('south');W='qff_wall';Z=ZS+.02
    f=lambda x0,x1,z0,z1,m=W,y=0:b.face([(x1,y,z0),(x0,y,z0),(x0,y,z1),(x1,y,z1)],m)
    f(-17.75,-17.05,0,ZH);f(-16.1,-10,0,Z);f(-17.05,-16.1,2.1,ZH);f(-16.1,WX0+.2,Z,ZH);f(-10,-6.73,2.45,Z);f(-6.73,-6.46,0,Z);f(-2.95,-1.94,0,Z);f(-1.94,1.14,2.9,Z);f(1.14,EW,0,Z)
    with b.at(-16.575,0,0,180):doorw(b,-.475,.475,2.1,leaves=1)
    for x0,x1 in((-16.1,-10),(-2.95,-1.94),(1.14,EW)):b.box(x0,x1,0,.012,0,.10,'qff_skirt','sb')
    f(-6.46,-2.95,0,Z,'qff_blackwall',.012)
    # return hatch [w_01]
    for q in((-10,-9.85,0,2.45),(-6.88,-6.73,0,2.45),(-9.85,-6.88,2.35,2.45)):b.box(q[0],q[1],-.1,.02,q[2],q[3],'qff_black','sb')
    b.face([(-9.85,-1.3,0),(-9.85,0,0),(-9.85,0,2.35),(-9.85,-1.3,2.35)],'qff_blackwall');b.face([(-6.88,0,0),(-6.88,-1.3,0),(-6.88,-1.3,2.35),(-6.88,0,2.35)],'qff_blackwall');b.face([(-9.85,-1.3,2.35),(-9.85,0,2.35),(-6.88,0,2.35),(-6.88,-1.3,2.35)],'qff_blackwall');b.face([(-9.85,-1.3,.0),(-6.88,-1.3,.0),(-6.88,0,.0),(-9.85,0,.0)],STONE)
    f(-9.85,-6.88,0,.95,'qff_blackwall',-1.3);f(-7.68,-6.88,.95,2.35,'qff_blackwall',-1.3);f(-9.4,-7.68,.95,2.35,'qff_hatch',-1.3);f(-9.85,-9.4,.95,2.35,'qff_blackwall',-1.3);b.box(-9.85,-6.88,-.75,-.02,.0,.88,'qff_steel','bs');b.box(-9.85,-6.88,-.78,.03,.88,.92,'qff_steel','b')
    # glass-fronted steel cabinet before the black panel
    b.box(-6.0,-4.1,.02,.62,.08,1.95,'qff_steel','bs');b.box(-5.9,-4.2,.62,.632,1.05,1.88,'qff_steeld','s');[b.box(-5.9,-4.2,.632,.64,z,z+.02,'qff_steel','s') for z in(1.33,1.60)];b.box(-5.07,-5.03,.632,.645,.12,1.9,'qff_steel','s')
    # gallery door: white frames, side lights, both leaves open to the outside [w_05]
    F='qff_frame'
    for x in(-1.94,-1.43,.44,1.08):b.box(x,x+.06,-.05,.05,0,2.9,F,'b')
    b.box(-1.88,1.08,-.05,.05,2.84,2.9,F,'');b.box(-1.37,.44,-.05,.05,2.42,2.48,F,'')
    for a,c in((-1.88,-1.43),(.50,1.08)):b.box(a,c,-.04,.04,0,.10,F,'b');b.face([(a,0,.1),(c,0,.1),(c,0,2.84),(a,0,2.84)],'in_glass')
    b.face([(-1.37,0,2.48),(.44,0,2.48),(.44,0,2.84),(-1.37,0,2.84)],'in_glass')
    for x,s,r in((-1.37,1,-124),(.44,-1,124)):
        with b.at(x,-.05,0,r):
            L=.90*s;q=lambda u0,u1,z0,z1,m=F,d=.022:b.box(u0*L,u1*L,-d,d,z0,z1,m,'')
            q(0,.09,0,2.40);q(.91,1,0,2.40);q(.09,.91,0,.14);q(.09,.91,2.30,2.40);b.face([(.09*L,0,.14),(.91*L,0,.14),(.91*L,0,2.30),(.09*L,0,2.30)],'in_glass')
            for t in(-1,1):p=[(0,1.0),(L,1.0),(L,1.10),(0,1.10)];p=p if t*s<0 else [p[1],p[0],p[3],p[2]];b.face([(u,t*.027,z) for u,z in p],G_+'band',[(0,0),(1,0),(1,1),(0,1)])
            b.box(.93*L-.008,.93*L+.008,-.06,.06,1.02,1.08,'qff_steel')
    # stub of the gallery, daylight at its end
    b.face([(-1.93,-2.35,1.15),(-1.93,-1.75,1.15),(-1.93,-1.75,2.1),(-1.93,-2.35,2.1)][::1],G_+'poster',[(0,0),(1,0),(1,1),(0,1)])
    for x,s in((-1.94,1),(1.14,-1)):b.face([(x,-3.3,0),(x,0,0),(x,0,2.9),(x,-3.3,2.9)][::-s],W)
    b.face([(-1.94,-3.3,2.9),(-1.94,0,2.9),(1.14,0,2.9),(1.14,-3.3,2.9)],'qff_ceil');f(-1.94,1.14,0,2.9,'qff_gal',-3.3)
    for x in(-1.94,-.93,.07,1.08):b.box(x,x+.06,-3.28,-3.2,0,2.9,F,'bts')
    for z in(0,.85,2.3,2.84):b.box(-1.88,1.08,-3.28,-3.2,z,z+.06,F,'sew')
    R.window([(1.0,-3.15,.2),(-1.8,-3.15,.2),(-1.8,-3.15,2.7),(1.0,-3.15,2.7)],.3);R.window([(-7.8,-1.2,1.),(-9.3,-1.2,1.),(-9.3,-1.2,2.3),(-7.8,-1.2,2.3)],.8)
    # notices: red switches, sockets
    b.box(-10.9,-10.78,0,.02,1.25,1.40,'qff_red','s');b.box(-11.3,-11.06,0,.015,1.18,1.26,'qff_steel','s')
    R.add(b)
    # ---------------------------------------------------------------- north: end wall, diagonal glass front, coffee zone
    b=B('north');b.fill([(-17.75,35.2,0),(-17.75,35.2,ZH),(WX0+.2,35.2,ZH),(WX0+.2,35.2,ZS+.05),(DO[0],35.2,ZS+.05),(DO[0],35.2,0)][::-1],W);b.box(-10,DO[0],35.188,35.2,0,.10,'qff_skirt','nb');b.box(WP,-12.2,35.188,35.2,0,.10,'qff_skirt','nb')
    ZA=3.9;H=[(-2.76,35.2),(EW,35.2),(EW,43.9),(3.82,43.9)]
    A=[(-5.9,35.2),(-2.76,35.2),(3.82,43.9),(EW,43.9),(EW,41.4),(9.5,41.4),(9.5,47.9),(10.1,47.9),(10.1,49.6),dg(21.25,DC),dg(DL,DC),dg(DL,0)];b.fill([(x,y,ZA) for x,y in A][::-1],'qff_ceil')
    b.fill([(x,y,4.75) for x,y in H][::-1],'qff_void');b.face([(-5.9,35.2,ZS),(-2.76,35.2,ZS),(-2.76,35.2,ZA),(-5.9,35.2,ZA)][::-1],'qff_ceil')
    for p,q,z in((H[0],H[1],ZS),(H[1],H[2],ZA),(H[2],H[3],ZA),(H[3],H[0],ZA)):
        if p[0]==q[0]:p=(EW,41.45)
        b.face([(*p,z),(*q,z),(*q,4.75),(*p,4.75)],'qff_void')
    with b.at(DO[0],DO[1],0,DA):
        n=11;K='qff_mull';b.box(0,DL,-.05,.06,0,.12,K,'bn');b.box(0,DL,-.05,.06,ZA-.10,ZA,K,'tn');b.box(0,DL,-.05,.04,2.55,2.61,K,'n');b.face([(0,.05,.12),(DL,.05,.12),(DL,.05,ZA-.1),(0,.05,ZA-.1)],'in_glass')
        for i in range(n+1):
            x=min(max(i*DL/n,.09),DL-.09);b.box(x-.085,x+.085,-.22,.06,0,ZA,K,'btn')
            if i<n:
                x+=DL/n/2;b.box(x-.03,x+.03,-.07,.06,.12,ZA-.1,K,'btn')
                for q in(.33,.98):b.face([(i*DL/n+q-.16,.50,-.2),(i*DL/n+q+.16,.44,-.2),(i*DL/n+q+.16,.44,ZA),(i*DL/n+q-.16,.50,ZA)],G_+'perf',[(0,0),(1,0),(1,1),(0,1)])
        b.face([(-.6,1.1,-1.6),(DL+4,1.1,-1.6),(DL+4,1.1,5),(-.6,1.1,5)],'in_sky');b.face([(-.05,.06,-1.6),(-.6,1.1,-1.6),(-.6,1.1,5),(-.05,.06,5)],'in_sky');b.face([(DL+4,1.1,-1.6),(DL+.05,.06,-1.6),(DL+.05,.06,5),(DL+4,1.1,5)],'in_sky');[b.face([(-.55+i*6,1.04,-1.0),(5.45+i*6,1.04,-1.0),(5.45+i*6,1.04,1.7),(-.55+i*6,1.04,1.7)],G_+'trees',[(0,0),(1,0),(1,1),(0,1)]) for i in range(3)]
        for y in(0,):b.face([(DL,0,0),(DL,DC-.02,0),(DL,DC-.02,ZA),(DL,0,ZA)][::-1],W);b.face([(DL,DC,0),(21.25,DC,0),(21.25,DC,ZA),(DL,DC,ZA)],W)
        # slatted steel boxes with plants along the glass [w_06]
        for i in range(10):
            x=.55+i*1.31;b.box(x-.50,x+.50,-.29,-.25,.70,.75,'qff_planter');b.box(x-.50,x+.50,-.29,-.25,.05,.10,'qff_planter');b.box(x-.48,x+.48,-.25,-.245,.06,.72,'qff_black','ns');b.face([(x-.48,-.25,.66),(x+.48,-.25,.66),(x+.48,-.05,.66),(x-.48,-.05,.66)],'qff_soil')
            for j in range(9):q=x-.46+j*.115;b.box(q-.036,q+.036,-.295,-.27,.10,.70,'qff_planter','bt')
    # end of the arm: closed double doors to the stair and to the service corridor
    p=dg(21.25,DC);L=math.hypot(10.1-p[0],49.6-p[1]);a=math.degrees(math.atan2(49.6-p[1],10.1-p[0]))
    with b.at(p[0],p[1],0,a):b.face([(0,0,0),(L,0,0),(L,0,ZA),(0,0,ZA)],W);doorw(b,L/2-.72,L/2+.72,2.1)
    with b.at(10.1,48.75,0,-90):b.face([(-.85,0,0),(.85,0,0),(.85,0,ZA),(-.85,0,ZA)],W);doorw(b,-.62,.62,2.1)
    b.face([(9.5,47.9,0),(10.1,47.9,0),(10.1,47.9,ZA),(9.5,47.9,ZA)][::-1],W);b.face([(9.5,47.9,0),(9.5,41.4,0),(9.5,41.4,ZA),(9.5,47.9,ZA)],W);b.face([(4.84,41.4,0),(9.5,41.4,0),(9.5,41.4,ZA),(4.84,41.4,ZA)][::-1],WOOD);b.box(4.78,4.90,41.4,41.47,0,ZA,'qff_wall','bt')
    # rounded coffee counter and the shelf with stools [ad_20]
    C=[(9.5,43.7),(6.0,43.7)]+[(6.0-1.02*math.sin(PI/2*i/8),42.68+1.02*math.cos(PI/2*i/8)) for i in range(1,9)]+[(4.98,41.4)];c=[(x,y) for x,y in C]
    N=[(9.5,43.1),(6.0,43.1)]+[(6.0-.42*math.sin(PI/2*i/8),42.68+.42*math.cos(PI/2*i/8)) for i in range(1,9)]+[(5.58,41.4)]
    for (p,q),(r,s) in zip(zip(C,C[1:]),zip(N,N[1:])):
        b.face([(*q,.09),(*p,.09),(*p,1.02),(*q,1.02)],'qff_top');b.face([(*q,0),(*p,0),(*p,.09),(*q,.09)],'qff_black');b.face([(*r,0),(*s,0),(*s,1.02),(*r,1.02)],'qff_steel');b.face([(*p,1.06),(*q,1.06),(*s,1.06),(*r,1.06)],'qff_granite');b.face([(*q,1.02),(*p,1.02),(*p,1.06),(*q,1.06)],'qff_granite');b.face([(*r,1.02),(*s,1.02),(*s,1.06),(*r,1.06)],'qff_granite')
    b.box(6.2,8.2,41.4,41.95,0,.90,'qff_steel','bs');b.box(6.2,8.2,41.4,41.97,.90,.94,'qff_granite','bs');b.box(6.5,7.2,41.5,41.9,.94,1.36,'qff_steeld','b');b.box(7.5,7.72,41.5,41.8,.94,1.42,'qff_black','b')
    b.box(8.95,9.5,43.9,47.4,1.0,1.04,OAK,'e');b.box(9.0,9.04,43.95,47.35,0,1.0,OAK,'t')
    # ceiling cassette in the wave lamp
    with b.at(2.3,38.6,3.36,52.8-90):b.box(-.45,.45,-.45,.45,0,.30,'qff_grille','');b.box(-.27,.27,-.27,.27,-.006,0,'qff_grilled','t');[b.box(-.27,.27,-.25+i*.07,-.235+i*.07,-.016,-.006,'qff_grille','t') for i in range(8)]
    b.box(2.0,2.05,36.,42.,4.35,4.40,'qff_steeld');b.box(3.4,3.45,36.,43.5,4.35,4.40,'qff_steeld');b.tube((-1.0,37,4.5),(4.8,37,4.5),.03,'qff_steel',6);b.tube((1.5,40.2,4.5),(4.8,40.2,4.5),.03,'qff_steel',6)
    R.add(b)
    # wave lamp: some 800 tubes [w_04]
    y=35.42
    while y<43.75:
        x=EW-.14
        while x>-2.6:
            t=((y-35.2)/.797,)[0];xe=-2.76+(y-35.2)*(3.82+2.76)/8.7
            if x>xe+.12 and not(1.75<x<2.85 and 38.05<y<39.15):
                z=2.74+.27*math.sin(x*1.25+y*.55+.6)+.16*math.sin(y*1.05-x*.35);R.put('tubes',x,y,z-2.2+rd.uniform(-.05,.05))
            x-=.17
        y+=.30
    # ---------------------------------------------------------------- west tables
    b=B('amoeba')
    for o,h in AM:
        o,h=curve(o),curve(h,3);z0,z1=.705,.742;b.fill([(x,y,z1) for x,y in o],'qff_top',[[(x,y,z1) for x,y in h]]);n=len(o)
        for i in range(n):p,q=o[i],o[(i+1)%n];b.face([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],'qff_top')
        n=len(h)
        for i in range(n):p,q=h[i],h[(i+1)%n];b.face([(*q,z0),(*p,z0),(*p,z1),(*q,z1)],'qff_top')
        # legs in the middle of the ring
        for j in range(0,len(h),max(1,len(h)//4)):
            p=V((*h[j],0));q=min((V((*w,0)) for w in o),key=lambda w:(w-p).length);m=(p+q)/2;b.cyl(.035,0,z0,'qff_top',m.x,m.y,10,False)
        if len(o)>70:
            for t in((-15.5,6.2),(-14.2,7.45)) if o[0][1]<13 else ((-15.9,18.4),(-15.1,19.4)) if o[0][1]<25 else ((-15.6,29.9),(-14.1,30.5)):b.cyl(.035,0,z0,'qff_top',*t,10,False)
    R.add(b);O_=[curve(o,3) for o,_ in AM]
    for x,y in SH:q=min((p for o in O_ for p in o),key=lambda p:(p[0]-x)**2+(p[1]-y)**2);R.put('shell',x,y,0,math.degrees(math.atan2(-(q[0]-x),q[1]-y))+rd.uniform(-9,9))
    for i,y in enumerate((13.6,14.35,15.45,16.2,20.55,21.75,22.95,23.7,27.95,29.1,29.85,31.4,32.55)):
        R.put('table1',-11.42,y,0);R.put('chair',-12.30+rd.uniform(-.03,.02),y,0,-90+rd.uniform(-6,6));
        if not any(abs(y-c)<.86 for c in COLS):R.put('chair',-10.54,y,0,90+rd.uniform(-6,6))
        if i%3==0:R.put('caddy',-11.42,y+.2,.758,90)
    for y in(9.6,7.3,2.3):R.put('sofa',-10.55,y,0,90);R.put('rtable',-11.45,y+.05);R.put('shell',-12.15,y+.5,0,-120);R.put('shell',-12.15,y-.5,0,-60)
    # ---------------------------------------------------------------- hall today: rows running north-south [w_01 w_03]
    for x,Y in((-3.0,[8.2+1.95*i for i in range(10)]+[27.36]),(-5.70,[4.1+1.95*i for i in range(15)]),(-8.33,[4.3+1.95*i for i in range(15)])):
        for y in Y:
            R.put('table',x,y,0);R.put('caddy',x+rd.uniform(-.08,.08),y+rd.uniform(.05,.25),.758,rd.choice((0,180))+rd.uniform(-8,8))
            for s in(-1,1):
                for d in(-.36,.36):R.put('chair',x+s*(.80+rd.uniform(0,.06)),y+d+rd.uniform(-.02,.02),0,s*90+rd.uniform(-5,5))
    # glass screen with planting, counters, trolleys, desk
    for i in range(12):
        y=4.9+i*1.8;R.put('screen',-.3,y,0);R.put('pothos',-.3,y,1.565,i*77,1.3);R.put('bed',-.62,y+.45,0,0);R.put('bed',-.62,y+1.35,0,180)
    R.put('endpost',-.3,26.5,0);R.put('pothos',-.3,26.5,1.565,30,1.3);R.put('screenr',-.3,4.9,0,90);R.put('endpost',-2.1,4.9,0);R.put('pothos',-2.1,4.9,1.565,120,1.3)
    for i in range(8):R.put('counter',3.0,8.0+i*2.44,0)
    for y in(8.2,10.4,16.6,18.8,23.8):R.put('sideboard',4.46,y,0)
    R.put('fridge',4.42,22.45,0);R.put('fridge',4.42,11.95,0)
    for x in(-3.4,-4.5,-5.65,-6.78):R.put('cart',x,1.85,0,rd.uniform(-2,2))
    for y in(29.25,30.42):R.put('cart',4.38,y,0,90)
    b=B('desk');b.box(-.78,.12,1.5,2.0,0,1.10,'qff_desk','b');b.face([(-.67,1.495,.03),(.01,1.495,.03),(.01,1.495,1.0),(-.67,1.495,1.0)],G_+'notice',[(0,0),(1,0),(1,1),(0,1)])
    b.box(-1.70,-.90,4.55,4.60,.15,1.62,'qff_pot','');b.face([(-1.61,4.545,.55),(-.99,4.545,.55),(-.99,4.545,1.55),(-1.61,4.545,1.55)],G_+'poster',[(0,0),(1,0),(1,1),(0,1)]);[b.box(x,x+.03,4.42,4.74,0,.16,'qff_steeld','b') for x in(-1.60,-1.03)]
    b.box(4.42,EW-.045,27.0,27.38,.02,.80,OAK,'b');[b.box(4.412,4.42,27.02,27.36,.05+k*.185,.215+k*.185,OAK,'e') for k in range(4)];[b.box(4.404,4.412,27.14,27.24,.13+k*.185,.142+k*.185,'qff_steeld','e') for k in range(4)]
    # hanging signs
    for x,y,r,n in((1.25,3.2,0,'pick'),(-5.65,3.0,0,'dine'),(-8.2,1.0,0,'cart'),(3.3,30.6,90,'cart')):
        with b.at(x,y,2.24,r):
            b.box(-.6,.6,-.02,.02,0,.27,'qff_pot')
            for s in(-1,1):b.face([(-s*.6,-s*.0215,0),(s*.6,-s*.0215,0),(s*.6,-s*.0215,.27),(-s*.6,-s*.0215,.27)],G_+n,[(0,0),(1,0),(1,1),(0,1)]);b.tube((s*.5,0,.27),(s*.5,0,ZS+.05-2.24),.003,'qff_steel',4)
    # cameras under the soffit
    for x,y in((-9.9,4.9),(-9.9,12.6),(4.3,24.0),(-1.6,33.9)):b.lathe([(0,ZS-.13),(.045,ZS-.115),(.06,ZS-.07)],'qff_black',12,x,y);b.lathe([(.06,ZS-.07),(.075,ZS-.06),(.075,ZS+.01)],'qff_cam',12,x,y)
    R.add(b);R.put('kiosk',.33,1.72,0,0,1)
    # ---------------------------------------------------------------- arm: booths, small tables, stools
    for i in range(6):
        for t,k,r in((.735,'sofa',-90),(1.40,'btable',0),(2.065,'sofa',90)):x,y=dg(.25+i*2.24-.0+t-.35,-1.02);R.put(k,x,y,0,DA+(r if k=='sofa' else 90))
        x,y=dg(.25+i*2.24+1.05,-.75);R.put('tissue',x,y,.758,DA);x,y=dg(.25+i*2.24+1.05,-1.0);R.put('pendant',x,y,0)
    for i in range(10):x,y=dg(.55+i*1.31,-.14);R.put('dracaena',x,y,.44,i*50,1.1);x,y=dg(.90+i*1.31,-.16);R.put('dracaena',x,y,.44,i*50+90,1.0)
    for x,y in((4.2,36.3),(2.2,36.2),(4.2,38.3),(.6,37.4),(2.7,37.6),(1.55,39.25),(4.2,40.35)):
        R.put('ctable',x,y,0,0);R.put('tissue',x+.15,y+.1,.758,20);S=((.62,0,90),(-.62,0,-90)) if x in(.6,2.7) else ((0,.62,180),(0,-.62,0))
        for dx,dy,r in S:R.put('cchair',x+dx,y+dy,0,r+rd.uniform(-8,8))
    for x,y in((7.75,46.75),(7.0,44.7)):
        R.put('rtable',x,y);[R.put('shell',x+.62*math.cos(a),y+.62*math.sin(a),0,math.degrees(a)+90) for a in(1.6,3.0,4.4)]
    for i in range(4):R.put('stool',8.65,44.5+i*.8)
    # easels with old photographs, palms, bamboo
    for i,(x,y,r) in enumerate(((-9.3,34.55,0),(-7.6,34.55,0))):R.put('easel1',x,y,0,r)
    R.put('bamboo',-8.45,34.66,0,0,1.25);R.put('bamboo',-6.4,34.62,0,0,1.25);R.put('bamboo',4.18,33.5,0,90,1.3);R.put('bamboo',4.18,34.5,0,90,1.3)
    for y in(11.6,24.0,25.75):R.put('easel2',-16.55,y,0,90)
    for x,y,k in((-9.88,8.45,.85),(-16.2,4.33,.62),(-12.85,34.5,.72),(-2.5,.8,.72),(2.2,.85,.72)):R.put('palm',x,y,0,x*40,k)
    for y0,y1 in PIER:R.put('wlight',WP,(y0+y1)/2,0)
    R.put('exits',-11.6,12.7,ZS-.40,90);R.put('exits',-.45,.16,ZS-.40,0);R.put('exits',4.3,32.5,ZS-.40,90);R.put('exits',-16.5,1.0,2.6,0);R.put('exits',-10.3,33.3,ZS-.40,0)
    # ---------------------------------------------------------------- light
    L=XE-XW-.3;cx=(XE+XW)/2
    for y in TR:
        R.lamp((cx,y,ZT-.02),88,(L,.24),5000,'area',color=(1.,.94,.86))
        for s in(-1,1):
            if (y<1 and s<0):continue
            R.lamp((cx,y+s*.235,ZT+.14),72 if not(y>30 and s>0) else 36,(L,.07),4700,'area',(0,s*.30,1),color=(1.,.935,.85))
    R.lamp((cx,YN-.17,ZT+.14),32,(L,.07),4700,'area',(0,-.3,1),color=(1.,.935,.85))
    for ys,yn,_ in BAY:R.lamp((WP+.12,(ys+yn)/2,2.43),165,(yn-ys-.2,.10),3800,'area',(.8,0,1),color=(1.,.90,.76))
    for y in(4.3,12,20,28):R.lamp((-11.6,y,ZS-.03),26,(1.1,5.),3600,'area',color=(1.,.92,.81))
    for y in(3,14,25):R.lamp((4.05,y,ZS-.03),12,(.6,7.),3500,'area',color=(1.,.90,.78))
    R.lamp((1.6,37.6,2.25),34,(3.6,3.6),5200,'area',color=(.92,1.,.97));R.lamp((3.6,41.0,2.25),22,(2.,3.),5200,'area',color=(.92,1.,.97))
    for t in(3.5,10):R.lamp((*dg(t,-1.1),2.35),13,(4.,.5),3800,'area',(0,0,-1),color=(1.,.93,.83))
    R.lamp((7.4,45.6,3.8),85,(2.5,2.5),4000,'area',color=(1.,.95,.88));R.lamp((-.4,-1.6,2.85),6,(1.4,1.4),4500,'area')
    x,y=dg(0,-.32);x2,y2=dg(DL,-.32);R.window([(x,y,.2),(x2,y2,.2),(x2,y2,3.7),(x,y,3.7)][::-1],.5);x,y=dg(0,.2);x2,y2=dg(DL,.2);R.window([(x,y,0),(x2,y2,0),(x2,y2,3.7),(x,y,3.7)],.3)
    # ---------------------------------------------------------------- way out, views
    R.exit(-1.35,.42,0,.6)
    R.view('拱顶大厅',(-2.75,3.25,1.6),(-8.0,10.1,2.55),58)
    R.view('中轴',(-4.35,15.6,1.6),(-12,15.6,2.3),72)
    R.view('南望',(-4.4,26.6,1.6),(-5.4,10,1.5),64)
    R.view('窗边',(-16.0,12.7,1.6),(-14.2,22,1.6),58)
    R.view('折面顶',(-12.9,26.2,1.6),(-15.6,17.5,1.75),58)
    R.view('取餐台',(1.0,27.9,1.62),(4.0,21.5,1.55),60)
    R.view('灯阵',(-1.0,37.3,1.45),(4.8,37.0,2.05),64)
    return R
