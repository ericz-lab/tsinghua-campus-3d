"""紫荆园一层: foyer between the two towers, snack hall (purple) of the round front, snack counters along the north side.
Written in the house frame of b_taoli_zijing.py (origin = centre of the round front, x right seen from the front, y into the house); the room frame is that plus OY.
Measured: camera fit of photos 01 and 10 together (column grid 8.4 m with x = 0, 8.4, 16.8; fascia line 9.1, end parts set back to 10.2), 07 (foyer 7.3 m wide, 3.9 high, opening 2.25 beside the lilac wall),
06 (glass wall, escalator going up to the east, corner of the core), evacuation plan in ref/in_zijing_f3/01.jpg (bands of seats, stairs in both towers). See research/in_zijing_f1.md.
Pictures (textures, lettering): run this file with a python that has numpy and PIL."""
if __name__=='__main__':
    import sys,os,math,glob,numpy as np;from PIL import Image,ImageDraw,ImageFont,ImageFilter
    T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex/');rng=np.random.default_rng(4)
    PF=[f for f in glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font8/*/AssetData/PingFang.ttc')][0];names={}
    for i in range(60):
        try:f=ImageFont.truetype(PF,20,index=i);names[f.getname()]=i
        except Exception:break
    cjk=lambda s,w='Semibold':ImageFont.truetype(PF,s,index=names[('PingFang SC',w)])
    def lat(s,w=700):
        f=ImageFont.truetype('/System/Library/Fonts/SFNSRounded.ttf',s)
        try:f.set_variation_by_axes([w])
        except Exception:pass
        return f
    def save3(n,c,h,r,k):
        gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;N=np.dstack([-gx,gy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
        Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(f'{T}in_zijing_f1_{n}_c.jpg',quality=92);Image.fromarray(((N*.5+.5)*255).astype('u1')).save(f'{T}in_zijing_f1_{n}_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(f'{T}in_zijing_f1_{n}_r.jpg',quality=92)
    def noise(s,scales):
        o=np.zeros((s,s))
        for a,(kx,ky) in scales:
            q=rng.standard_normal((s,s));F=np.fft.fft2(q);fx=np.fft.fftfreq(s)*s;fy=np.fft.fftfreq(s)*s;F*=np.exp(-(fx[None]/kx)**2-(fy[:,None]/ky)**2);q=np.fft.ifft2(F).real;o+=a*q/q.std()
        return o
    # polished cream tiles .8 m, 4 x 4 on 3.2 m
    s=1024;n=noise(s,[(.5,(5,5)),(.5,(20,20))]);c=np.ones((s,s,3))*np.array([.865,.825,.765]);t=rng.normal(0,.006,(4,4));c*=(1+.008*n+np.kron(t,np.ones((256,256))))[...,None]
    i=np.arange(s)%256;j=((i<1)|(i>254)).astype(float);J=np.maximum(j[None],j[:,None]);c=c*(1-J[...,None]*.10);save3('tile',c,-J*1.,.055+.012*n*.3+J*.3,.35)
    # light oak, grain along u, 1.2 m
    for nm,col in(('oak',(.84,.69,.49)),('panel',(.83,.665,.43)),('sill',(.87,.79,.64)),('board',(.50,.255,.105))):
        n=noise(s,[(.6,(5,70)),(.4,(14,260)),(.35,(3,12))]);c=np.array(col)*(1+.055*n)[...,None];save3(nm,c,n*.2,.42+.03*n,.25)
    # white wall tiles .30 x .10, running bond, 1.2 m (4 x 12)
    s=1020;y,x=np.mgrid[0:s,0:s];row=y//85;xx=(x+(row%2)*127)%s;a=xx%255;b=y%85;J=((a<4)|(b<4)).astype(float);h=1-np.array(Image.fromarray((J*255).astype('u1')).filter(ImageFilter.GaussianBlur(2)))/255.
    tv=rng.normal(0,.012,(12,4))[row,xx//255];c=np.array([.90,.89,.865])*(1+tv)[...,None];c=c*(1-J[...,None]*.13);save3('brick',c,h,.16+.5*J,1.2)
    s=2
    # what one sees outside the windows (01, 03): blocks of flats, bare and evergreen trees, a hedge below the sill; 14 x 6.1 m, foot .7 m under the floor; the sky is cut out
    from random import Random
    def outside(n,seed):
        r=Random(seed);K=2;W_,H_=1024*K,448*K;m=H_/6.1;im=Image.new('RGBA',(W_,H_),(196,204,206,0));d=ImageDraw.Draw(im);Y=lambda z:int(H_-(z+.7)*m)
        def wrap(f):
            for o in(-W_,0,W_):f(o)
        for x0,w0,h0,c in((.3,3.6,4.3,(172,170,166)),(4.6,2.6,3.5,(186,158,136)),(7.6,3.4,4.7,(156,166,176)),(11.5,2.1,3.7,(190,186,178))):
            x0+=r.uniform(-.3,.3)
            def blk(o):
                d.rectangle((o+x0*m,Y(h0),o+(x0+w0)*m,H_),fill=(*c,255));dk=tuple(int(v*.88) for v in c)
                for z in np.arange(-.2,h0-.3,.62):
                    d.rectangle((o+x0*m,Y(z)-3,o+(x0+w0)*m,Y(z)+3),fill=(*dk,255))
                    for x in np.arange(x0+.15,x0+w0-.35,.52):d.rectangle((o+x*m,Y(z+.48),o+(x+.32)*m,Y(z+.1)),fill=(104,116,126,255));d.rectangle((o+(x+.15)*m,Y(z+.48),o+(x+.17)*m,Y(z+.1)),fill=(206,210,212,255))
            wrap(blk)
        im=im.filter(ImageFilter.GaussianBlur(5));d=ImageDraw.Draw(im)
        def dots(cx,cz,rx,rz,k,cols,q):
            for _ in range(k):
                a=r.uniform(0,6.283);t=r.random()**.6;x=(cx+rx*t*math.cos(a))*m;y=Y(cz+rz*t*math.sin(a));e=r.uniform(.4,1.)*q;c=cols[r.randrange(len(cols))]
                wrap(lambda o:d.ellipse((o+x-e,y-e*.7,o+x+e,y+e*.7),fill=(*c,255)))
        def branch(x,z,a,l,w):
            x1,z1=x+l*math.sin(a),z+l*math.cos(a);wrap(lambda o:d.line((o+x*m,Y(z),o+x1*m,Y(z1)),fill=(104,92,80,255),width=max(2,int(w))))
            if l>.22:
                for _ in range(3 if l>.7 else 2):branch(x1,z1,a+r.uniform(-.62,.62),l*r.uniform(.62,.82),w*.62)
        for q_,x in enumerate((1.2,4.0,6.6,9.6,12.4)):
            x+=r.uniform(-.6,.6)
            if q_%2==0:branch(x,-.7,r.uniform(-.06,.06),1.9,16);dots(x,3.6,1.1,1.2,420,((150,138,96),(166,150,104),(128,126,88)),6)
            else:branch(x,-.7,0,1.7,20);[dots(x+r.uniform(-1,1)*(1.25-.25*z),z,.8,.42,300,((78,100,66),(104,124,84),(58,78,54),(140,152,108)),6) for z in np.arange(1.2,4.6,.27)]
        for i in range(56):
            z=1.05+.45*math.sin(i*.45+seed)+r.uniform(-.2,.2);dots(i*.25,z-.5,.36,.95,420,((98,122,72),(126,148,92),(78,98,60),(158,172,122),(140,132,96)),5)
        d.rectangle((0,Y(-.15),W_,H_),fill=(100,114,84,255));im=im.filter(ImageFilter.GaussianBlur(2.6)).resize((1024,448),3);A=np.array(im);A[...,3]=np.where(A[...,3]>110,255,0);A[...,:3]=np.where(A[...,3:]>0,A[...,:3],(196,204,206));Image.fromarray(A).save(f'{T}ins_zijing_f1_{n}.png')
    outside('outa',3);outside('outb',8)
    def sign(n,w,h):im=Image.new('RGBA',(w,h),(0,0,0,0));return im,ImageDraw.Draw(im),lambda i=im,n=n:i.save(f'{T}ins_zijing_f1_{n}.png')
    def fill0(im,rgb):
        """colour of the transparent part = colour of the letters, no dark fringe"""
        a=np.array(im);m=a[:,:,3]==0;a[m]=(*rgb,0);return Image.fromarray(a)
    W=(246,244,248,255)
    N=dict(cake=('西饼糕点','Cakes'),snack=('中式小吃','Chinese Snacks'),roast=('港式烧腊',''),canton=('广东风味','Guangdong Cuisine'),huai=('淮扬风味','Huaiyang Cuisine'),hu=('上海风味',''),sea=('东南亚风味','Southeast Asian Cuisine'),mala=('麻辣香锅','Spicy Stir-fry Pot'),setm=('中式套餐','Set Meal'),drink=('冷热饮','Hot & Cold Drinks'),jelly=('烧仙草','Herbal Jelly'))
    for k,(z,e) in N.items():
        im,d,_=sign(k,640,224);d.text((320,80),z,font=cjk(116),fill=W,anchor='mm');q=52
        while lat(q,800).getlength(e)>500:q-=1
        d.text((320,180),e,font=lat(q,800),fill=W,anchor='mm');fill0(im,W[:3]).save(f'{T}ins_zijing_f1_{k}.png')
    # ZIJING, drawn after photo 10: strokes of one width (the two small squares over the G in photos 02 and 10 are sockets); reads bottom to top
    def zj(n,col):
        H=200;w=34;im=Image.new('RGBA',(1024,240),(*col,0));d=ImageDraw.Draw(im);x=14;y0,y1=20,220;r=lambda a,b,c,e:d.rectangle((a,b,c,e),fill=(*col,255))
        def Z(x):r(x,y0,x+150,y0+w);r(x,y1-w,x+150,y1);d.polygon([(x+108,y0+w),(x+150,y0+w),(x+44,y1-w),(x,y1-w)],fill=(*col,255));return x+150
        def I(x):r(x,y0,x+w,y1);return x+w
        def J(x):r(x+116-w,y0,x+116,y1-w);r(x,y1-w,x+116-w,y1);d.pieslice((x+116-2*w,y1-2*w,x+116,y1),0,90,fill=(*col,255));return x+116
        def Nn(x):r(x,y0,x+w,y1);r(x+140-w,y0,x+140,y1);d.polygon([(x,y0),(x+w+6,y0),(x+140,y1),(x+140-w-6,y1)],fill=(*col,255));return x+140
        def G(x):
            d.rounded_rectangle((x,y0,x+162,y1),70,fill=(*col,255),corners=(True,False,False,True));d.rounded_rectangle((x+w,y0+w,x+162-w,y1-w),40,fill=(*col,0),corners=(True,False,False,True));d.rectangle((x+162-w-1,y0+w,x+163,y0+76),fill=(*col,0));r(x+84,y0+76,x+162,y0+76+w);return x+162
        for f in(Z,I,J,I,Nn,G):x=f(x)+34
        im=im.crop((0,0,x-20,240));im.rotate(90,expand=True).resize((240,1024)).save(f'{T}ins_zijing_f1_{n}.png')
    zj('zjw',(240,238,243));zj('zjp',(116,58,106))
    # logo: petals after photo 07
    def logo(d,ox,oy,k,cols):
        P=[((45,22),(52,60),(40,104),(36,110),(28,78),(8,72),(22,44)),((0,85),(24,88),(38,122),(50,158),(28,142),(8,116)),((48,80),(57,112),(52,148),(45,118)),((38,22),(62,0),(98,24),(86,48),(98,82),(92,118),(68,158),(76,110),(76,70),(60,40)),((102,28),(133,52),(129,78),(108,86),(98,112),(104,74),(92,48)),((141,84),(136,114),(112,142),(72,157),(94,126),(114,92))]
        for p,c in zip(P,cols):d.polygon([(ox+x*k,oy+y*k) for x,y in p],fill=c)
    PU,OR,YE,GR=(104,14,102,255),(226,128,44,255),(232,160,0,255),(90,164,24,255)
    im=Image.new('RGBA',(1024,360),(124,40,122,0));d=ImageDraw.Draw(im);logo(d,8,10,2.12,(PU,PU,GR,YE,OR,YE))
    for i,z in enumerate('紫荆园'):d.text((470+i*216,122),z,font=cjk(170),fill=PU,anchor='mm')
    e='ZIJINGYUAN'
    for i,z in enumerate(e):d.text((400+i*61.5+10,284),z,font=lat(80,600),fill=PU,anchor='mm')
    im.save(f'{T}ins_zijing_f1_logo.png')
    # frosted band of the glass walls with white logos (1.66 x .18 m, 06)
    im=Image.new('RGBA',(1024,112),(186,190,194,205));d=ImageDraw.Draw(im);w=(246,247,250,240)
    for x0 in(40,381,722):
        logo(d,x0,15,.52,(w,)*6)
        for i,z in enumerate('紫荆园'):d.text((x0+118+i*50,43),z,font=cjk(42),fill=w,anchor='mm')
        for i,z in enumerate(e):d.text((x0+99+i*13.4,82),z,font=lat(19,700),fill=w,anchor='mm')
    im.save(f'{T}ins_zijing_f1_band.png')
    # 美食从这里开始 with the list of floors (photo 08)
    im=Image.new('RGBA',(720,1024),(124,40,122,0));d=ImageDraw.Draw(im);pu=(96,8,72,255)
    for i,z in enumerate('美食从这里开始'):d.text((56,58+i*103),z,font=cjk(92),fill=pu,anchor='mm')
    d.rectangle((122,0,131,1023),fill=(158,24,98,255));q=Image.new('RGBA',(640,48),(150,40,110,0));ImageDraw.Draw(q).text((0,22),'Food trail starts from here',font=lat(46,600),fill=(158,40,112,255),anchor='lm');q=q.rotate(-90,expand=True);im.alpha_composite(q,(142,408))
    for i,(f,z,e2,c) in enumerate((('4F','川湘风味','Spicy Cuisine',(222,112,0)),('3F','特色风味','Special Flavors',(20,104,20)),('2F','基本大伙','Basic Meals',(222,150,0)),('1F','风味小吃','Local Snacks',(76,14,50)),('B1','清青披萨','QingQing Pizza',(212,92,10)))):
        y=175+i*176;c=(*c,255);d.text((222,y+22),f,font=lat(92,600),fill=c,anchor='lm');d.text((350,y),z,font=cjk(78),fill=c,anchor='lm');d.text((350,y+66),e2,font=lat(42,600),fill=c,anchor='lm')
    im.save(f'{T}ins_zijing_f1_list.png')
    # wooden board QINGQING PIZZA: only the black print, the board itself is wood
    im=Image.new('RGBA',(1024,480),(30,20,14,0));d=ImageDraw.Draw(im);k=(34,22,15,255)
    for s0,s1 in((20,300),(724,1004)):
        for y,h in((226,10),(248,4)):d.rectangle((s0,y,s1,y+h),fill=k)
    tx='QINGQING PIZZA'
    for i,z in enumerate(tx):
        a=math.radians(-74+148*i/(len(tx)-1));q=Image.new('RGBA',(90,90),(30,20,14,0));ImageDraw.Draw(q).text((45,45),z,font=lat(66,800),fill=k,anchor='mm');q=q.rotate(-math.degrees(a),resample=3);im.alpha_composite(q,(int(512+205*math.sin(a))-45,int(268-205*math.cos(a))-45))
    for a in(-62,-38,-14,14,38,62):
        a=math.radians(a);d.line((512+88*math.sin(a),268-88*math.cos(a),512+140*math.sin(a),268-140*math.cos(a)),fill=k,width=5)
    d.polygon([(512,215),(452,350),(572,350)],fill=k);d.pieslice((436,290,588,412),20,160,fill=k)
    for x,y,r in((505,290,9),(490,325,12),(530,322,11)):d.ellipse((x-r,y-r,x+r,y+r),fill=(30,20,14,0))
    im.save(f'{T}ins_zijing_f1_pizza.png')
    # hanging sign, one face (photo 09)
    im=Image.new('RGBA',(1024,236),(244,243,242,255));d=ImageDraw.Draw(im);k=(40,36,40,255)
    d.text((22,48),'1F',font=lat(66,600),fill=k,anchor='lm');d.text((104,52),'风味小吃',font=cjk(32,'Medium'),fill=k,anchor='lm');d.text((240,58),'Local Snacks',font=lat(19,500),fill=k,anchor='lm')
    d.text((512,48),'2F',font=lat(66,600),fill=k,anchor='lm');d.text((596,52),'基本大伙',font=cjk(32,'Medium'),fill=k,anchor='lm');d.text((732,58),'Basic Meals',font=lat(19,500),fill=k,anchor='lm')
    for x0,L in((22,(('地方风味','Local Cuisine'),('中式小吃','Chinese Snacks'),('西式糕点','Western Cakes & Pastries'),('特色香锅','Stir-fry Pot'),('水吧','Soft Drinks'),('东南亚风味','Southeast Asian Cuisine'))),(512,(('中式炒菜','Chinese Stir-fries'),('中式主食','Chinese Staple Food'),('水吧','Soft Drinks'),('特色铁板','Skillet Stir-Fry'),('名厨推荐',"Chef's Recommendation"),None))):
        for i,q in enumerate(L):
            if not q:continue
            x=x0+(0,142,284)[i%3]+(14 if x0>500 and i%3 else 0);y=110+(i//3)*66;d.ellipse((x,y-2,x+16,y+14),fill=(122,42,100,255));d.text((x+22,y),q[0],font=cjk(25,'Medium'),fill=k,anchor='lm');d.text((x+22,y+24),q[1],font=lat(12,500),fill=k,anchor='lm')
    d.line((500,20,500,216),fill=(222,220,222,255),width=2);im.save(f'{T}ins_zijing_f1_hang.png')
    im=Image.new('RGBA',(128,256),(240,238,240,0));d=ImageDraw.Draw(im);d.text((64,60),'1',font=lat(110,800),fill=(244,240,244,255),anchor='mm');logo(d,36,150,.4,((240,236,240,255),)*6);im.save(f'{T}ins_zijing_f1_one.png')
    # exit sign
    for n,fl in(('exr',0),('exl',1)):
        im=Image.new('RGBA',(256,112),(10,60,34,255));d=ImageDraw.Draw(im);g=(190,255,205,255);d.rectangle((3,3,252,108),outline=(20,92,54,255),width=3)
        d.text((10 if not fl else 180,36),'安全出口',font=cjk(17),fill=g,anchor='lm');d.text((10 if not fl else 180,66),'EXIT',font=lat(26,800),fill=g,anchor='lm')
        X=100;d.rectangle((X,16,X+58,96),fill=g);k=(10,60,34,255);d.ellipse((X+30,24,X+42,36),fill=k);d.line((X+34,38,X+24,60),fill=k,width=10);d.line((X+24,58,X+40,70,X+36,88),fill=k,width=7);d.line((X+24,58,X+16,74,X+4,78),fill=k,width=7);d.line((X+34,42,X+48,52),fill=k,width=5)
        a=[(176,50),(214,50),(214,36),(242,56),(214,76),(214,62),(176,62)];d.polygon(a if not fl else [(256-x,y) for x,y in a],fill=g);im.save(f'{T}ins_zijing_f1_{n}.png')
    # menu screen: only colour blocks, the menus cannot be read
    im=Image.new('RGBA',(512,300),(255,255,255,0));d=ImageDraw.Draw(im);d.rectangle((0,0,511,40),fill=(238,246,255,230));d.rectangle((16,10,150,30),fill=(60,110,190,255));d.ellipse((26,70,226,240),fill=(222,214,200,255));d.ellipse((56,95,196,215),fill=(150,110,70,255))
    for i in range(7):
        for x in(256,390):d.rectangle((x,62+i*32,x+100,80+i*32),fill=(244,250,255,235));d.rectangle((x+6,67+i*32,x+60,74+i*32),fill=(90,130,190,255))
    im.save(f'{T}ins_zijing_f1_menu.png')
    sys.exit()
from inkit import *
import random
OY=31.;_T='in_zijing_f1_';SIZE.update({_T+'tile':3.2,_T+'oak':1.2,_T+'panel':1.2,_T+'brick':1.2,_T+'sill':1.2,_T+'board':1.2});TI,OA,PA,BR,SI,BO=(_T+n for n in('tile','oak','panel','brick','sill','board'))
PLAIN.update(zf1_white=((.80,.765,.67),.7,0),zf1_ceil=((.82,.80,.73),.75,0),zf1_soff=((.86,.85,.81),.6,0),zf1_purple=((.185,.030,.135),.28,0),zf1_fascia=((.170,.025,.128),.3,0),zf1_seatp=((.235,.024,.190),.38,0),zf1_seatw=((.80,.79,.765),.38,0),
  zf1_lilac=((.560,.488,.665),.75,0),zf1_black=((.016,.017,.019),.42,0),zf1_top=((.84,.81,.76),.33,0),zf1_edge=((.50,.31,.14),.5,0),zf1_grey=((.30,.29,.28),.35,0),zf1_strip=((.17,.17,.17),.3,0),zf1_steel=((.42,.42,.415),.30,.85),zf1_stone=((.42,.40,.36),.4,0),
  zf1_frame=((.007,.0075,.0085),.45,0),zf1_film=((.60,.68,.74),.6,0),zf1_lawn=((.09,.13,.045),.9,0),zf1_door=((.27,.27,.27),.33,.8),zf1_groove=((.62,.60,.52),.8,0),zf1_f1=((.42,.26,.075),.5,0),zf1_f2=((.085,.13,.035),.45,0),zf1_f3=((.17,.06,.022),.4,0),zf1_f4=((.60,.54,.42),.6,0),zf1_lcd=((.30,.62,.10),.4,0),zf1_void=((.10,.10,.10),.9,0),zf1_dark=((.022,.022,.023),.9,0),zf1_leaf=((.050,.150,.028),.5,0),zf1_leaf2=((.120,.270,.055),.5,0),zf1_corian=((.84,.83,.81),.28,0),zf1_screen=((.012,.013,.015),.12,0),zf1_step=((.10,.10,.105),.5,.4),zf1_skirt=((.33,.33,.31),.3,.6),zf1_legs=((.60,.39,.17),.5,0),zf1_yellow=((.75,.48,.03),.5,0),
  zf1_red=((.55,.03,.02),.45,0),zf1_blue=((.10,.17,.22),.5,0),zf1_duct=((.82,.80,.735),.6,0),zf1_dimgrey=((.30,.30,.28),.8,0),zf1_blind=((.42,.56,.68),.6,0),zf1_wood=((.40,.20,.075),.5,0))
EMIT.update(zf1_bar=((1,.97,.91),7.),zf1_dome=((1,.96,.88),5.),zf1_spot=((1,.96,.88),9.),zf1_niche=((1,.97,.92),2.2),zf1_tv=((.42,.68,1.),1.15),zf1_kitchen=((.45,.70,.85),.45))
# ---------------------------------------------------------------- furniture
def _shell(b,m,x,y,zs,w,back,flip,depth=.42,t=.012):
    """plastic seat: one sheet running from the front edge over the seat and up the back; flip 1: back towards +y"""
    k=back/.40;P=[(0,-.035),(.03,-.004),(.12,0),(.26,-.012),(.36,.0),(.42,.05*k),(.452,.13*k),(.472,.24*k),(.484,.33*k),(.490,.372*k),(.493,.392*k),(.494,.40*k)]
    W=[.86,.95,1.,1.,.98,.97,.98,1.,.985,.94,.86,.70];C=[.0,.0,.004,.008,.012,.02,.028,.028,.022,.018,.015,.012];n=6
    def g(k,j,o):
        u=-1+2*j/n;a=P[max(k-1,0)];c=P[min(k+1,len(P)-1)];d=V((c[0]-a[0],c[1]-a[1])).normalized();p=P[k];q=C[k]*u*u;s=p[0]-depth/2-d.y*(o+q)*1.;z=zs+p[1]+d.x*(o+q);return (x+flip*-1*u*W[k]*w/2,y+flip*s,z)
    for k in range(len(P)-1):
        for j in range(n):
            b.face([g(k,j,0),g(k,j+1,0),g(k+1,j+1,0),g(k+1,j,0)][::-1],m,smooth=True);b.face([g(k,j,-t),g(k,j+1,-t),g(k+1,j+1,-t),g(k+1,j,-t)],m,smooth=True)
        for j,r in((0,0),(n,1)):q=[g(k,j,0),g(k+1,j,0),g(k+1,j,-t),g(k,j,-t)];b.face(q[::-1] if r==0 else q,m)
    for k in(0,len(P)-1):
        for j in range(n):q=[g(k,j,0),g(k,j+1,0),g(k,j+1,-t),g(k,j,-t)];b.face(q if k==0 else q[::-1],m)
def _unit(a,c):
    def f():
        b=B('unit');bl='zf1_black'
        b.box(-.6,.6,-.325,.325,.742,.752,'zf1_top');b.box(-.602,.602,-.327,.327,.722,.742,'zf1_edge')
        for x in(-.36,.36):
            b.box(x-.03,x+.03,-.66,.66,.355,.405,bl);b.box(x-.03,x+.03,-.03,.03,.405,.70,bl);b.box(x-.025,x+.025,-.27,.27,.695,.722,bl)
            for y in(-.54,.54):b.lathe([(.078,0),(.078,.012),(.028,.30),(.03,.355)],bl,10,x,y);b.box(x-.05,x+.05,y-.16,y+.16,.405,.432,bl)
        b.box(-.36,.36,-.025,.025,.36,.40,bl);b.lathe([(.075,0),(.075,.012),(.026,.30),(.03,.36)],bl,10)
        for y in(-.36,.36):b.box(.598,.612,y*.5-.012,y*.5+.012,.64,.722,bl)
        for x in(-.29,.29):_shell(b,a,x,-.54,.445,.45,.41,-1);_shell(b,c,x,.54,.445,.45,.41,1)
        return b.build()
    return f
def _barstool(m):
    def f():
        """high plastic stool, back towards +y"""
        b=B('stool');_shell(b,m,0,0,.735,.43,.255,1,.42,.018)
        for sx in(-1,1):
            for sy in(-1,1):
                p=lambda z,o=0:(sx*(.165+.055*(1-z/.73)+o),sy*(.15+.06*(1-z/.73)+o)+.005);w=.017
                L=[[(x+dx,y+dy,z) for dx,dy in((-w,-w),(w,-w),(w,w),(-w,w))] for z in(0,.725) for x,y in[p(z)]]
                for i in range(4):j=(i+1)%4;b.face([L[0][i],L[0][j],L[1][j],L[1][i]],m)
        for z in(.26,):
            e=.165+.055*(1-z/.73);q=.15+.06*(1-z/.73)
            b.box(-e,e,-q-.012,-q+.012,z,z+.03,m);b.box(-e,e,q-.012,q+.012,z,z+.03,m);b.box(-e-.012,-e+.012,-q,q,z,z+.03,m);b.box(e-.012,e+.012,-q,q,z,z+.03,m)
        b.box(-.175,.175,-.165,.165,.69,.722,m,'t');return b.build()
    return f
def round_stool():
    b=B('rs');b.lathe([(0,.615),(.165,.615),(.172,.625),(.172,.64),(.165,.65),(0,.65)],'zf1_seatw',20)
    for i in range(4):a=math.pi*(i+.5)/2;b.tube((.21*math.cos(a),.21*math.sin(a),0),(.12*math.cos(a),.12*math.sin(a),.615),.014,'zf1_legs',8,.018)
    b.lathe([(.165,.2),(.185,.2),(.185,.225),(.165,.225),(.165,.2)],'zf1_seatw',20);return b.build()
def high_table():
    """module 1.6 x .8, long side along x"""
    b=B('ht');b.box(-.8,.8,-.4,.4,.93,1.05,OA);q=.06;bl='zf1_black'
    for x in(-.76,.70):
        for y in(-.37,.31):b.box(x,x+q,y,y+q,0,.93,bl,'tb')
        b.box(x+.004,x+q-.004,-.31,.31,.16,.21,bl);b.box(x+.002,x+q-.002,-.31,.31,.88,.93,bl,'t')
    for y in(-.366,.314):b.box(-.70,.70,y,y+.052,.88,.93,bl,'t')
    b.box(-.70,.70,-.03,.03,.162,.208,bl);return b.build()
def _dome(m):
    def f():
        """bottom at z=0, neck on top; the wire is part of the shell"""
        b=B('dome');b.lathe([(.196,.012),(.206,0),(.212,.006),(.214,.05),(.205,.09),(.17,.128),(.12,.148),(.04,.162),(.022,.166)],m,28);b.lathe([(.022,.166),(.018,.22),(.006,.235),(0,.236)],'zf1_wood',10)
        b.lathe([(0,.012),(.196,.012)],'zf1_dome',28);return b.build()
    return f
def cyl_lamp():
    b=B('cyl');b.lathe([(.058,0),(.062,.004),(.062,.2),(0,.202)],'zf1_seatw',16);b.lathe([(0,.006),(.058,.006)],'zf1_spot',16);b.lathe([(.058,.006),(.058,.0)],'zf1_seatw',16);return b.build()
def led():
    b=B('led');b.box(-.6,.6,-.04,.04,.004,.075,'zf1_seatw');b.box(-.6,.6,-.036,.036,0,.004,'zf1_bar','t');return b.build()
def pothos():
    """a metre of the plant trough"""
    b=B('pothos');r=random.Random(5)
    for i in range(210):
        x=r.uniform(-.5,.5);y=r.uniform(-.15,.15);z=r.uniform(.0,.15)-abs(y)*.35;a=r.uniform(0,6.283);t=r.uniform(-.5,.9);l=r.uniform(.07,.12);w=l*.42;M=Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-t,4,'Y');m='zf1_leaf2' if r.random()<.42 else 'zf1_leaf'
        P=[M@V(p) for p in((0,0,0),(l*.35,-w,.012),(l,0,-.012),(l*.35,w,.012),(l*.4,0,-.008))];b.face([P[0],P[1],P[4]],m);b.face([P[1],P[2],P[4]],m);b.face([P[2],P[3],P[4]],m);b.face([P[3],P[0],P[4]],m)
    b.box(-.5,.5,-.13,.13,-.03,.02,'zf1_dark','bnsew');return b.build()
def _tv(on):
    def f():
        """hangs under a fascia: origin at its upper edge, screen towards -y, tilted down"""
        b=B('tv');b.push(Matrix.Rotation(math.radians(-14),4,'X'));b.box(-.55,.55,0,.05,-.64,0,'zf1_screen');q=[(-.53,-.004,-.62),(.53,-.004,-.62),(.53,-.004,-.02),(-.53,-.004,-.02)]
        if on:b.face(q,'zf1_tv');b.face([(x,-.008,z) for x,_,z in q],'ins_zijing_f1_menu',[(0,0),(1,0),(1,1),(0,1)])
        b.pop();b.box(-.03,.03,.02,.06,-.05,.06,'zf1_black');return b.build()
    return f
def scale():
    """scales with a display on the glass shelf"""
    b=B('scale');b.box(-.13,.13,-.04,.05,0,.10,'zf1_steel');b.push(Matrix.Translation((0,-.045,.1))@Matrix.Rotation(math.radians(-18),4,'X'));b.box(-.14,.14,-.02,.05,-.08,.07,'zf1_steel');b.box(-.12,.03,-.024,-.02,-.04,.05,'zf1_screen','n');b.box(.045,.125,-.024,-.02,-.05,.05,'zf1_grey','n');b.box(-.10,.01,-.0255,-.024,.005,.035,'zf1_lcd','n');b.pop();return b.build()
def pos():
    """black card terminal beside the scales (10, 11)"""
    b=B('pos');b.box(-.09,.09,-.05,.09,0,.02,'zf1_black','b');b.box(-.02,.02,.02,.05,.02,.12,'zf1_black','bt');b.push(Matrix.Translation((0,0,.21))@Matrix.Rotation(math.radians(-14),4,'X'));b.box(-.15,.15,-.02,.02,-.11,.11,'zf1_black');b.box(-.138,.138,-.022,-.02,-.098,.098,'zf1_screen','n');b.pop();return b.build()
def grille():
    b=B('grille');b.box(-.28,.28,-.28,.28,-.03,0,'zf1_soff','t')
    for i in range(7):b.box(-.23,.23,-.225+i*.068,-.225+i*.068+.034,-.034,-.0305,'zf1_dark','t')
    return b.build()
def _exit(n):
    def f():
        """green sign on two rods, origin at the lower edge, both faces along y"""
        b=B('exit');b.box(-.18,.18,-.012,.012,0,.16,'zf1_black');u=[(0,0),(1,0),(1,1),(0,1)];b.face([(-.178,-.016,.002),(.178,-.016,.002),(.178,-.016,.158),(-.178,-.016,.158)],'ins_zijing_f1_'+n,u);b.face([(.178,.016,.002),(-.178,.016,.002),(-.178,.016,.158),(.178,.016,.158)],'ins_zijing_f1_'+('exl' if n=='exr' else 'exr'),u)
        for x in(-.12,.12):b.box(x-.004,x+.004,-.004,.004,.16,.75,'zf1_black','bt')
        return b.build()
    return f
def kdoor():
    """stainless double door to the kitchen, one leaf open; stands in an opening 1.5 x 2.1, front y=0"""
    b=B('kdoor');s='zf1_door'
    b.box(-.81,-.75,-.03,.1,0,2.1,s,'bt');b.box(.75,.81,-.03,.1,0,2.1,s,'bt');b.box(-.81,.81,-.03,.1,2.1,2.16,s)
    def leaf():
        b.box(0,.74,0,.045,.01,2.09,s);b.box(.24,.50,-.004,0,1.15,1.80,'zf1_blue','n');b.box(.24,.50,.045,.049,1.15,1.80,'zf1_blue','s');b.box(.62,.70,-.05,-.03,.98,1.01,s);b.box(.64,.66,-.03,0,.98,1.01,s)
    with b.at(-.75,0,0,-104):leaf()
    with b.at(.75,.05,0,180-12):leaf()
    return b.build()
def trays():
    b=B('trays');r=random.Random(3)
    for i in range(9):o=r.uniform(-.01,.01);b.box(-.20+o,.20+o,-.14,.14,i*.026,i*.026+.018,'zf1_steel')
    return b.build()
def pans():
    """four food pans let into the counter, filled as in 10 and 11"""
    b=B('pans');r=random.Random(9)
    for i in range(4):
        x=-.78+i*.4;b.box(x,x+.37,-.26,.26,0,.03,'zf1_steel','b');m=('zf1_f1','zf1_f2','zf1_f4','zf1_f3')[i];u=6;v=8
        P=[[(x+.025+.32*j/u,-.235+.47*k/v,.031+(0 if j in(0,u) or k in(0,v) else r.uniform(.022,.042))) for j in range(u+1)] for k in range(v+1)]
        for k in range(v):
            for j in range(u):b.face([P[k][j],P[k][j+1],P[k+1][j+1],P[k+1][j]],m,smooth=True)
    return b.build()
ITEMS=dict(unit_w=_unit('zf1_seatw','zf1_seatw'),unit_p=_unit('zf1_seatp','zf1_seatp'),unit_m=_unit('zf1_seatw','zf1_seatp'),stool_p=_barstool('zf1_seatp'),stool_w=_barstool('zf1_seatw'),round_stool=round_stool,high_table=high_table,dome_p=_dome('zf1_seatp'),dome_w=_dome('zf1_seatw'),cyl_lamp=cyl_lamp,led=led,pothos=pothos,tv_on=_tv(1),tv_off=_tv(0),scale=scale,pos=pos,grille=grille,exit_r=_exit('exr'),exit_l=_exit('exl'),kdoor=kdoor,trays=trays,pans=pans)
# ---------------------------------------------------------------- the room
RW=27.1;HC=3.6;SL=4.85;U01=[(0,0),(1,0),(1,1),(0,1)]
def at(t,r=RW):a=math.radians(t);return (-r*math.sin(a),-r*math.cos(a))      # signed angle from the front, west positive
LK,WK,WO=.44,.40,.27      # lamps, daylight, daylight on the trees outside
def build():
    R=Room('zijing_f1','紫荆园一层',spawn=(0,1.9,0,-14));sh=B('shell');sh.at(0,OY);b=sh;W,CE,SO='zf1_white','zf1_ceil','zf1_soff';bl='zf1_black';FB='zf1_frame'
    put=lambda n,x,y,z=0,r=0:R.put(n,x,y+OY,z,r);lamp=lambda x,y,z,p,s,k=4600,d=(0,0,-1),kind='area':R.lamp((x,y+OY,z),p*LK,s,k+1200,kind,d)
    def win(M,pts):R.window([tuple(M@V(p)) for p in pts],WK)
    def q(p,m,uv=None):b.face(p,m,uv)
    def sign(n,x0,x1,z0,z1,y):q([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],'ins_zijing_f1_'+n,U01)       # seen from -y
    def wx(x,y0,y1,z0,z1,m,e):q([(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)][::-1 if e<0 else 1] if e>0 else [(x,y1,z0),(x,y0,z0),(x,y0,z1),(x,y1,z1)],m)      # wall at x, seen from +x (e=1) or -x
    def wy(y,x0,x1,z0,z1,m,e):q([(x1,y,z0),(x0,y,z0),(x0,y,z1),(x1,y,z1)] if e>0 else [(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)                          # wall at y, seen from +y (e=1) or -y
    # ---- floor and slab
    arc=[at(t,27.3) for t in range(-110,111,6)];east=(25.7,12.6);out=[(-3.75,-31.1),(3.75,-31.1),(3.75,-22.1),(8.0,-22.1),(8.1,-26.1)]+[at(-t,27.3) for t in range(20,110,6)]+[(25.8,9.6),(25.8,12.7),(-31.1,12.7),(-31.1,5.2),(-27.1,5.2)]+[at(t,27.3) for t in range(92,19,-6)]+[(-8.1,-26.1),(-8.0,-22.1),(-3.75,-22.1)]
    b.fill([(*p,0) for p in out],TI)
    hx0,hx1,hy0,hy1=-1.7,5.4,-14.2,-11.75
    hall=[p for p in out if p[1]>-26.05 and not(p[1]<-22 and abs(p[0])<8.05)];hall=[(8.1,-26.05)]+[p for p in hall if p[0]>0]+[p for p in hall if p[0]<=0]+[(-8.1,-26.05),(-8.1,-19.8),(8.1,-19.8)]
    b.fill([(*p,SL) for p in hall][::-1],CE,[[(hx0,hy0,SL),(hx1,hy0,SL),(hx1,hy1,SL),(hx0,hy1,SL)]])
    # ---- curved windows: three lights between the round columns, black frames
    rnd=random.Random(2)
    GR=[]
    def group(t0,t1,full=1,bar=1,x0=0):
        GR.append((t0,t1))
        p0,p1=V(at(t0)),V(at(t1));L=(p1-p0).length;d=(p1-p0)/L;a=math.degrees(math.atan2(d.y,d.x))
        with b.at(p0.x,p0.y,0,a):
            M=b.M[-1].copy();w=L/3;z0,zt,z1=.97,2.45,3.98;F=.12
            win(M,[(.1,-.03,z0),(L-.1,-.03,z0),(L-.1,-.03,z1),(.1,-.03,z1)]);R.window([tuple(M@V(p)) for p in((L+.2,.34,-.5),(-.2,.34,-.5),(-.2,.34,5.2),(L+.2,.34,5.2))],WO)          # the second one lights the trees outside
            if not full:q([(0,.10,z0),(L,.10,z0),(L,.10,zt),(0,.10,zt)],'zf1_film')
            q([(0,0,z1),(0,.31,z1),(L,.31,z1),(L,0,z1)],CE);q([(0,0,z0),(L,0,z0),(L,.31,z0),(0,.31,z0)],'zf1_stone');wx(0,0,.31,z0,z1,W,1);wx(L,0,.31,z0,z1,W,-1)
            b.box(0,L,0,F,z0-.02,z0+.09,FB,'b');b.box(0,L,0,F,z1-.08,z1,FB,'t');b.box(0,L,.0,F,zt-.05,zt+.05,FB)
            for i in range(4):
                x=i*w;b.box(max(0,x-.10),min(L,x+.10),-.02,F,z0,z1,FB,'bt');b.box(x-.006,x+.006,-.025,-.0201,z0,z1,'zf1_grey','bt') if 0<i<3 else None
            for i in range(3):
                x=(i+1)*w-.10;b.box(x-.56,x-.48,-.01,F,z0+.09,zt-.05,FB,'bt');b.box(x-.48,x-.43,-.03,.06,z0+.09,zt-.05,FB,'bt');b.box(x-.05,x,-.03,.06,z0+.09,zt-.05,FB,'bt');b.box(x-.43,x-.05,-.03,.06,zt-.12,zt-.05,FB);b.box(x-.43,x-.05,-.03,.06,z0+.09,z0+.17,FB);b.box(x-.47,x-.445,-.07,-.03,1.62,1.82,'zf1_steel')
            # sill of grey stone, wood panel below, white wall above
            b.box(0,L,-.30,.0,z0-.055,z0-.02,'zf1_stone','n');q([(0,-.24,0),(L,-.24,0),(L,-.24,z0-.055),(0,-.24,z0-.055)],SI if full else W,[(0,0),(L/1.2,0),(L/1.2,.76),(0,.76)]);b.box(0,L,-.252,-.24,0,.10,'zf1_stone','bn')
            q([(0,0,z1),(L,0,z1),(L,0,SL),(0,0,SL)],CE)
            if bar:
                y1,y0=-.27,-.70;b.box(x0+.12,L-.1,y0,y1,.985,1.0,'zf1_top');b.box(x0+.118,L-.098,y0-.002,y1,.945,.985,'zf1_edge');n=max(2,round((L-x0)/1.35))
                for i in range(n+1):
                    x=x0+.3+(L-x0-.6)*i/n;b.box(x-.02,x+.02,y0+.03,y0+.07,0,.945,bl,'bt');b.box(x-.02,x+.02,y1-.05,y1-.01,0,.945,bl,'bt');b.box(x-.018,x+.018,y0+.07,y1-.05,.78,.83,bl);b.box(x-.035,x+.035,y0+.015,y0+.085,0,.012,bl,'b')
                b.box(x0+.3,L-.3,y0+.035,y0+.06,.62,.66,bl);m=int((L-x0-.5)/.62)
                for i in range(m):
                    x=x0+.55+(L-x0-1.1)*i/(m-1)+rnd.uniform(-.05,.05);p=M@V((x,y0-.16+rnd.uniform(-.05,.05),0));R.put('round_stool',p.x,p.y,0,a+rnd.uniform(0,90))
                m=max(2,round((L-x0)/.95))
                for i in range(m):
                    x=x0+.5+(L-x0-1.)*i/(m-1);p=M@V((x,-.55,2.42));R.put('dome_w',p.x,p.y,p.z,0);b.box(x-.004,x+.004,-.554,-.546,2.65,SL,bl,'bt')
    CO=(16.8,32.4,48.,63.6,79.2,94.8)
    for s in(1,-1):
        for i in range(1,5):
            g=sorted((s*CO[i],s*CO[i+1]));group(*g,bar=i<4,x0=2.3 if (i==1 and s==1) else 0)
        g=sorted((s*17.45,s*32.4));group(*g,full=0,bar=0)
        for t in CO[1:]:x,y=at(s*t,27.0);b.cyl(.34,0,SL,W,x,y,28,False);b.lathe([(.352,0),(.352,.1),(.34,.1)],'zf1_stone',28,x,y)
        # beam over the windows and the curved duct before it
        P=[at(s*t,26.62) for t in np.linspace(19,96 if s>0 else 112,28)];P=P if s>0 else P[::-1];n=len(P)
        b.sweep(P,[(.36,3.96),(.36,SL),(-.30,SL),(-.30,3.96),(.36,3.96)],CE)
        P=[at(s*t,24.75) for t in np.linspace(41,88,18)];P=P if s>0 else P[::-1];b.sweep(P,[(.36,3.62),(.36,4.12),(-.36,4.12),(-.36,3.62),(.36,3.62)],'zf1_duct')
        for t in np.linspace(43,86,14):
            x,y=at(s*t,24.75);
            with b.at(x,y,0,-s*t if 0 else 90-0):pass
    group(-108.6,-94.8,bar=0)
    # trees and houses on a ring 1.7 m outside the glass, sky behind
    ro,rs=28.8,29.3;zo,zu=-.7,5.4
    for t0,t1 in((-112.,-14.),(14.,98.)):
        n=round((t1-t0)/7.);st=(t1-t0)/n;wd=math.radians(st)*ro/14.;P=lambda t,r,z:(*at(t,r),z)
        for i in range(n):
            a,c=t0+i*st,t0+(i+1)*st;pic='ins_zijing_f1_'+('outa','outb')[(i//2)%2];u0=(i%2)*.5;u1=u0+wd
            q([P(c,ro,zo),P(a,ro,zo),P(a,ro,zu),P(c,ro,zu)],pic,[(u0,0),(u1,0),(u1,1),(u0,1)]);q([P(c,rs,zo),P(a,rs,zo),P(a,rs,zu),P(c,rs,zu)],'in_sky')
            q([P(c,27.3,zo),P(a,27.3,zo),P(a,rs,zo),P(c,rs,zo)][::-1],'zf1_lawn');q([P(c,27.3,zu),P(a,27.3,zu),P(a,rs,zu),P(c,rs,zu)],'in_sky')
        for t,e in((t0,1),(t1,-1)):q([P(t,27.35,zo),P(t,rs,zo),P(t,rs,zu),P(t,27.35,zu)],W)
    x,y=at(-110.4,27.);b.cyl(.34,0,SL,W,x,y,24,False)
    # ---- west side room (inside the rear wing) and end walls
    p=at(94.8);b.box(p[0]-.1,p[0]+.02,p[1],5.32,0,SL,W,'bts');wy(5.3,-31,p[0]-.1,0,SL,W,1);wx(-31,5.3,7.2,0,SL,W,1);wx(-31,9.8,12.5,0,SL,W,1);wx(-31,7.2,9.8,0,1.,W,1);wx(-31,7.2,9.8,3.9,SL,W,1)
    wx(-31.25,7.2,9.8,1.,3.9,'in_sky',1);R.window([(-31.1,9.8+OY,1.),(-31.1,7.2+OY,1.),(-31.1,7.2+OY,3.9),(-31.1,9.8+OY,3.9)][::-1])
    q([(-31.26,7.2,1.),(-31.,7.2,1.),(-31.,9.8,1.),(-31.26,9.8,1.)],'zf1_stone');q([(-31.26,7.2,3.9),(-31.26,9.8,3.9),(-31.,9.8,3.9),(-31.,7.2,3.9)],W);wy(7.2,-31.26,-31.,1.,3.9,W,1);wy(9.8,-31.26,-31.,1.,3.9,W,-1)
    for y in(7.2,8.46,9.72):b.box(-31.12,-31.0,y,y+.08,1.,3.9,bl,'bt')
    for z in(1.,2.45,3.82):b.box(-31.12,-31.002,7.2,9.8,z,z+.08,bl)
    for i in range(9):b.box(-31.2,-31.16,7.28,9.72,1.2+i*.29,1.2+i*.29+.12,'zf1_blind','b')
    wy(12.5,-31,-28.05,0,SL,W,-1)
    def door(x0,x1,h=2.1,m='zf1_corian'):
        """closed door in a wall seen from -y, wall at y=0"""
        c=(x0+x1)/2;b.box(x0-.06,x0,-.03,.0,0,h+.06,m,'nb');b.box(x1,x1+.06,-.03,0,0,h+.06,m,'nb');b.box(x0,x1,-.03,0,h,h+.06,m,'n')
        for u0,u1,k in((x0,c-.003,1),(c+.003,x1,-1)):b.box(u0,u1,-.015,0,.01,h,m,'nb');b.box((u0+u1)/2-.09,(u0+u1)/2+.09,-.018,-.015,1.25,1.85,'zf1_blue','n');h0=u1-.09 if k>0 else u0+.05;b.box(h0,h0+.04,-.07,-.05,.95,1.1,'zf1_steel');b.box(h0+.01,h0+.03,-.05,-.015,1.,1.03,'zf1_steel')
    with b.at(0,12.5):door(-30.3,-28.9)
    # east end: last piece of wall beside the window, set meal counter runs against it
    p=at(-108.6);
    wx(25.45,p[1]-.0,12.5,0,SL,W,-1);wy(p[1],25.45,26.2,0,SL,W,-1)
    # ---- counters on the north side: main part, both ends set back 1.1 m
    FA='zf1_fascia'
    def run(x0,x1,yf,yb,names,tv,doors,ends=''):
        """fascia at yf, tiled wall at yb"""
        b.box(x0,x1,yf,yf+.30,2.45,3.02,FA,'t'+ends)
        n=max(1,round((x1-x0)/2.55));J0=names[0][1]+1.275
        for i in range(-16,17):
            x=J0+2.55*i
            if x0+.2<x<x1-.2:b.box(x-.003,x+.003,yf-.0015,yf,2.45,3.0,'zf1_dark','bnt')
        q([(x0,yf+.3,2.52),(x0,yb,2.52),(x1,yb,2.52),(x1,yf+.3,2.52)],SO);wy(yf+.30,x0,x1,2.45,2.52,FA,1)
        n=round((x1-x0)/2.7)
        for i in range(n):          # downlights that draw arcs of light on the tiles (10, 11)
            x=x0+(x1-x0)*(i+.5)/n;b.lathe([(0,2.515),(.055,2.515)],'zf1_spot',10,x,yb-.40);b.lathe([(.055,2.514),(.07,2.514)],'zf1_steel',10,x,yb-.40);R.lamp((x,yb-.40+OY,2.50),SP*LK,.05,5000,'spot',(0,.22,-1),angle=125)
        # tiled back wall with openings to the kitchen
        O=[rect(x-.75,x+.75,0,2.1) for x in doors];b.fill([(x,yb,z) for x,z in rect(x0,x1,0,2.52)],BR,[[(x,yb,z) for x,z in o] for o in O])
        for x in doors:
            put('kdoor',x,yb);b.box(x-.75,x+.75,yb,yb+1.0,0,2.1,'zf1_blue','sbt') if 0 else None;wy(yb+.9,x-.75,x+.75,0,2.1,'zf1_blue',-1);q([(x-.75,yb,0),(x+.75,yb,0),(x+.75,yb+.9,0),(x-.75,yb+.9,0)],'zf1_grey');wx(x-.75,yb,yb+.9,0,2.1,W,1);wx(x+.75,yb,yb+.9,0,2.1,W,-1);q([(x-.75,yb+.9,2.1),(x-.75,yb,2.1),(x+.75,yb,2.1),(x+.75,yb+.9,2.1)][::-1],W);[b.box(x-.60+k*.42,x-.26+k*.42,yb+.86,yb+.89,1.25,1.80,'zf1_kitchen','n') for k in range(3)]
        # counter: white stone, lit niches with trays, food pans, glass shelf on posts
        c0,c1=yf-.40,yf+.55;N=[];k=max(1,int((x1-x0)/3.4));
        for i in range(k):xm=x0+(x1-x0)*(i+.5)/k;N.append(rect(xm-1.15,xm+1.15,.34,.66))
        b.fill([(x,c0,z) for x,z in rect(x0,x1,.08,.86)],'zf1_corian',[[(x,c0,z) for x,z in o] for o in N]);b.box(x0,x1,c0+.05,c0+.06,0,.08,'zf1_grey','nbtew');b.box(x0,x1,c0-.03,c1,.86,.90,'zf1_corian','');wy(c1,x0,x1,0,.86,'zf1_corian',1);wx(x0,c0,c1,0,.86,'zf1_corian',-1);wx(x1,c0,c1,0,.86,'zf1_corian',1)
        for o in N:
            a,c=o[0][0],o[1][0];wy(c0+.32,a,c,.34,.66,'zf1_corian',-1);q([(a,c0,.34),(c,c0,.34),(c,c0+.32,.34),(a,c0+.32,.34)],'zf1_corian');q([(a,c0,.66),(a,c0+.32,.66),(c,c0+.32,.66),(c,c0,.66)],'zf1_corian');wx(a,c0,c0+.32,.34,.66,'zf1_corian',1);wx(c,c0,c0+.32,.34,.66,'zf1_corian',-1);b.box(a+.05,c-.05,c0+.03,c0+.06,.635,.655,'zf1_niche')
            if rnd.random()<.75:
                for u in((.45,.95),(1.35,1.85),(.3,1.75))[rnd.randrange(3)]:put('trays',a+u,c0+.19,.342)
        m=max(2,round((x1-x0)/1.75))
        for i in range(m+1):
            x=min(max(x0+(x1-x0)*i/m,x0+.05),x1-.05);b.box(x-.025,x+.025,c0+.38,c0+.42,.9,1.27,'zf1_steel','bt')
            if i<m:
                put('scale',x+.62,c0+.40,1.292,0)
                if i%2==0:put('pos',x+.24,c0+.42,1.292,rnd.uniform(-8,8))
                put('pans',x+.88,c0+.62,.90)
        b.box(x0,x1,c0+.385,c0+.415,1.25,1.278,'zf1_steel');b.box(x0,x1,c0+.18,c0+.60,1.278,1.292,'in_glass');b.box(x0,x1,c0+.175,c0+.18,1.274,1.296,'zf1_steel','n')
        for z,x in names:sign(z,x-.66,x+.66,2.52,2.98,yf-.005)
        for x in tv:put('tv_on',x,yf+.42,2.46)
        for x in(range(int(x0)+2,int(x1)-1,5)):
            for u in(.55,.95):b.box(x-1.2,x+1.2,c0-u-.08,c0-u+.08,.0,.0015,'zf1_strip','b')
    XW,XE,SP=17.9,17.0,250;YF_,YR=9.1,10.2;P7=[-15.95+5.1*i for i in range(7)]
    run(-XW,XE,YF_,11.7,list(zip(('snack','roast','canton','huai','hu','sea','mala'),P7)),[x-1.6 for x in P7],[x+.25 for x in P7])
    run(-28.,-XW,YR,12.45,[('cake',-22.9)],[-24.5,-19.4],[-25.4,-20.6],'');run(XE,25.45,YR,12.45,[('setm',19.35)],[17.75,22.3],[20.1,23.6])
    for s,XS in((1,XE),(-1,XW)):
        wx(s*XS,11.7,12.45,0,2.52,BR,s);b.box(s*XS-.0 if s>0 else -XS-.12,s*XS+.12 if s>0 else -XS,YF_+.55,YR+.55,0,.9,'zf1_corian','b')
        b.box(*sorted((s*XS,s*(XS+.01))),YF_,YR+.3,2.45,3.02,FA,'t')
    b.cyl(.36,0,SL,W,-28.1,10.45,24,False);wx(-28.05,10.4,12.5,0,SL,W,-1);wx(-28.0,10.4,12.5,0,2.6,W,1)
    # white soffit over the queue, dark void above it
    YS=5.35;x0,x1=-28.3,25.4;q([(x0,YS,3.0),(x0,YR+.02,3.0),(x1,YR+.02,3.0),(x1,YS,3.0)],SO);b.box(x0,x1,YS-.06,YS,3.0,3.34,SO,'n');b.box(x0-.06,x0,YS-.06,YR+.4,2.98,3.42,SO);q([(x0,YS,3.34),(x1,YS,3.34),(x1,8.4,3.34),(x0,8.4,3.34)],'zf1_void');wy(8.4,x0,x1,3.34,SL,'zf1_void',-1);q([(x0,YS+.25,4.845),(x0,8.4,4.845),(x1,8.4,4.845),(x1,YS+.25,4.845)],'zf1_void');wx(x0+.0,YS,8.4,3.34,SL,'zf1_void',1);wx(x1,YS,8.4,3.34,SL,'zf1_void',-1);wx(x0-.06,YS,12.5,3.34,SL,W,-1)
    for y,z in((6.9,4.0),(7.3,3.75),(7.7,4.25),(6.8,4.5)):
        b.box(x0,x1,y,y+.28,z,z+.02,'zf1_duct','we')
        for i in range(27):b.box(x0+1+i*2,x0+1.02+i*2,y+.13,y+.15,z,4.84,'zf1_grey','bt')
    for i in range(33):
        x=-26.6+i*1.6
        for y in(6.35,8.05):b.lathe([(0,2.995),(.075,2.995)],'zf1_spot',10,x,y);b.lathe([(.075,2.994),(.092,2.994)],'zf1_grey',10,x,y)
        if i%4==1:put('grille',x+.8,7.2,3.0)
        if i%5==2:b.lathe([(.05,2.95),(.055,3.0)],'zf1_seatw',10,x+.5,6.9);b.lathe([(.0,2.93),(.045,2.95)],'zf1_screen',10,x+.5,6.9)
    # ---- square columns on the 8.4 m grid
    def col(x,y,kind,h=.36,r=.05):
        pr=[(h-r+r*math.cos(a),h-r+r*math.sin(a)) for a in(0,math.pi/4,math.pi/2)];pts=[]
        for k in range(4):
            c,s=((1,0),(0,1),(-1,0),(0,-1))[k];pts+=[(x+u*c-v*s,y+u*s+v*c) for u,v in pr]
        b.prism(pts,0,3.0,'zf1_purple' if kind=='P' else W,top=True,mt='zf1_purple' if kind=='P' else W);b.box(x-.30,x+.30,y-.30,y+.30,3.0,SL,W,'tb')
        if kind in 'PL':
            n='ins_zijing_f1_'+('zjw' if kind=='P' else 'zjp')
            for e in(1,-1):X=x+e*(h+.004);q([(X,y-e*.20,1.05),(X,y+e*.20,1.05),(X,y+e*.20,2.62),(X,y-e*.20,2.62)],n,U01)
    for x in(-16.8,-8.4,0,8.4,16.8):
        for y in(-12.,-HC,4.8):col(x,y,'P' if (x,y) in((-16.8,-12.),(16.8,4.8)) else 'L' if (x,y) in((-16.8,-HC),(16.8,-HC),(-16.8,4.8),(16.8,-12.)) else 'W')
    b.lathe([(.09,0),(.09,.03),(0,.05)],'zf1_seatw',14) if 0 else None
    for u in(-.03,.09):b.box(17.16,17.172,4.8+u-.043,4.8+u+.043,2.65,2.74,'zf1_seatw','w');b.box(17.172,17.1735,4.8+u-.012,4.8+u+.012,2.68,2.71,'zf1_dark','w')
    for x,y in((-16.8,-12.),(16.8,4.8)):b.tube((x-.1,y-.36,2.62),(x-.1,y-.40,2.62),.09,'zf1_seatw',16);b.box(x-.02,x+.2,y-.364,y-.36,1.9,2.12,'zf1_seatw','n');b.box(x+.0,x+.18,y-.366,y-.364,2.07,2.10,'zf1_grey','n')
    # ---- beams, ducts, pipes: all sprayed white
    lim=lambda y,r=26.3:math.sqrt(max(r*r-y*y,0))
    for y in(-12.,-HC,4.8):
        a=lim(y);S=[(-a,a)] if y!=-12. else [(-a,hx0-.1),(hx1+.1,a)]
        if y==4.8:S=[(-27,25.4)]
        for u,v in S:b.box(u,v,y-.17,y+.17,4.12,SL,CE,'twe')
    for y in(-7.8,.6,-16.2,-19.6):
        a=lim(y)
        for u,v in([(-a,-5.5),(5.5,a)] if y<-14 else [(-a,a)]):b.box(u,v,y-.12,y+.12,4.38,SL,CE,'twe')
    for x in(-25.2,-16.8,-8.4,0,8.4,16.8,25.2):
        a=-lim(x) if abs(x)>5.5 else -11.7;b.box(x-.17,x+.17,a,5.0,4.124,SL,CE,'tns')
    for x in(-21,-12.6,-4.2,4.2,12.6,21):b.box(x-.12,x+.12,-lim(x) if abs(x)>5.5 else -11.7,5.0,4.384,SL,CE,'tns')
    def duct(x0,x1,y0,y1,z0,z1,ax):
        D='zf1_duct';b.box(x0,x1,y0,y1,z0,z1,D);n=int(((x1-x0) if ax=='x' else (y1-y0))/1.25);e=.022
        for i in range(1,n+1):
            t=i*1.25
            if ax=='x' and x0+t<x1-.1:b.box(x0+t-.02,x0+t+.02,y0-e,y1+e,z0-e,z1+e,D)
            if ax=='y' and y0+t<y1-.1:b.box(x0-e,x1+e,y0+t-.02,y0+t+.02,z0-e,z1+e,D)
            if i%2:
                for u in(0,1):
                    X,Y=((x0+t+.3,(y0-.03,y1+.03)[u]) if ax=='x' else ((x0-.03,x1+.03)[u],y0+t+.3))
                    if (X<x1 and Y<y1+.1):b.box(X-.006,X+.006,Y-.006,Y+.006,z0-.03,SL,D,'bt')
            
    duct(-21,21,1.35,2.25,3.52,3.98,'x');duct(-20.5,20.5,-9.6,-8.9,3.58,3.98,'x')
    for x in(-18.9,-14.7,-10.5,-6.3,-2.1,2.1,6.3,10.5,14.7,18.9):
        duct(x-.26,x+.26,-8.9,-4.4,3.68,3.96,'y') if abs(x)<19 else None;duct(x-.24,x+.24,2.25,4.9,3.66,3.92,'y');duct(x-.24,x+.24,-1.9,1.35,3.70,3.94,'y')
        put('grille',x,-4.9,3.68);put('grille',x,-7.6,3.68);put('grille',x,3.9,3.66);put('grille',x,-1.3,3.70)
    for s in(1,-1):
        for t in(46,58,70,82):x,y=at(s*t,24.75);put('grille',x,y,3.62,-s*t if s>0 else -s*t)
        duct(*sorted((s*11.2,s*12.0)),-17.8,-10.2,3.66,4.02,'y');put('grille',s*11.6,-16.6,3.66);put('grille',s*11.6,-13.4,3.66)
    duct(17.5,24.6,3.55,4.45,3.50,3.96,'x');duct(20.1,20.9,-9.,3.55,3.43,3.86,'y');duct(-20.9,-20.1,-14.2,4.4,3.43,3.86,'y');duct(-25.4,-20.9,3.2,4.0,3.47,3.9,'x')
    for x,y in((18.6,4.0),(22.6,4.0),(-23.2,3.6)):put('grille',x,y,3.50 if x>0 else 3.47)
    for x,y in((20.5,2.6),(20.5,-3.),(20.5,-6.8),(-20.5,-12.6),(-20.5,-6.6),(-20.5,-1.2)):put('grille',x,y,3.43)
    for s in(1,-1):
        for x in(12.6,15.1,17.6,22.6):
            a=lim(x,24.6);b.tube((s*x,-a,4.06),(s*x,4.6,4.06),.022,'zf1_duct',6)
            for k in range(int((a+4)/3)):y=-a+1.2+k*3.;b.tube((s*x,y,3.72),(s*x,y,4.06),.011,'zf1_duct',5);b.lathe([(.0,3.69),(.022,3.695),(.012,3.72)],'zf1_steel',6,s*x,y)
    for u,v in((-26.,-19.6),(-15.2,-4.4),(-1.2,8.8),(12.2,23.6)):duct(u,v,5.62,6.7,3.72,4.36,'x')
    for u in(-17.4,-2.8,10.5):duct(u-.35,u+.35,5.0,8.3,3.6,4.0,'y')
    for y in(-10.6,-6.6,-2.6,-.5,3.3):
        a=lim(y,24.5);b.tube((-a,y,4.02),(a,y,4.02),.028,'zf1_duct',6)
        x=-a+1
        while x<a-1:b.tube((x,y,3.86),(x,y,4.02),.012,'zf1_duct',5);b.lathe([(.0,3.83),(.022,3.835),(.012,3.86)],'zf1_steel',6,x,y);x+=3.
    for y in(-5.9,-1.0):b.box(-19,19,y,y+.2,4.0,4.06,'zf1_duct')
    # ---- LED bars in rows along the hall
    n=0
    for k,y in enumerate((3.05,.0,-2.6,-5.0,-8.0,-10.7)):
        a=min(lim(y)-2.2,23.5);x=-a+(k%2)*1.2
        while x<a:
            put('led',x,y,3.12)
            for u in(-.45,.45):b.box(x+u-.0035,x+u+.0035,y-.0035,y+.0035,3.195,SL,'zf1_grey','bt')
            x+=2.55
        for i in range(2):lamp(-11.+i*22.,y,3.10,430,(19.5,.12),4900)
    for x in(-10.,10.):lamp(x,-3.2,3.30,370,(17.,13.),4900,(0,0,1))                                                     # light thrown back to the white ceiling
    for s in(1,-1):
        for y,X in((-13.3,(10.4,13.,15.6)),(-15.6,(9.4,12.,14.6))):
            for x in X:
                put('led',s*x,y,3.12)
                for u in(-.45,.45):b.box(s*x+u-.0035,s*x+u+.0035,y-.0035,y+.0035,3.195,SL,'zf1_grey','bt')
        lamp(s*14.,-14.5,3.05,150,(8.,.3),4700);x,y=at(s*60,25.6);lamp(x,y,2.38,120,(1.2,1.2),4300);x,y=at(s*80,25.);lamp(x,y,2.38,80,(1.2,1.2),4300)
    # ---- fixed four seat units
    def unit(x,y,r,k):put(('unit_w','unit_p','unit_m')[k],x,y,0,r)
    for j,y in enumerate((3.40,1.67,-.06,-1.79,-5.45,-7.18,-8.91)):
        for i in range(7):
            for s in(1,-1):unit(s*(1.95+2.08*i),y,0 if (i+j)%2 else 180,(0,1,2,1,0,1,1)[(i*2+j+(s<0)*3)%7])
    for s in(1,-1):
        for j,y in enumerate((-12.2,-13.93)):
            for i in range(3):unit(s*(10.35+2.05*i),y,0,((1,1,0),(0,0,1))[j][i])
        for i in range(12):
            t=39.5+i*4.35
            if t>(90 if s>0 else 74):continue
            x,y=at(s*t,24.1);unit(x,y,-s*t+90,(2,1,0,1)[i%4])
        for j,y in enumerate((3.1,1.3)):
            for x in(18.6+.35,21.0+.35):unit(s*(x-.0),y,0,(j+int(x))%2) if s<0 else None
    # ---- partitions with plants, high tables with stools behind them
    def part(x,y0,y1,s):
        """s: side of the shelf and the high tables"""
        b.box(x-.17,x+.17,y0,y1,0,1.25,PA,'tb');b.box(x-.185,x+.185,y0,y1,1.25,1.27,'zf1_edge','');n=4
        for i in range(1,n):
            y=y0+(y1-y0)*i/n
            for e in(1,-1):b.box(x+e*.1702-.0008,x+e*.1702+.0008,y-.003,y+.003,.0,1.25,'zf1_dark','bt')
        m=int((y1-y0));
        for i in range(m):put('pothos',x,y0+(y1-y0)*(i+.5)/m,1.28,90+180*(i%2))
        X0,X1=sorted((x+s*.17,x+s*.60));b.box(X0,X1,y0+.1,y1-.1,.97,1.05,OA);xe=x+s*.55
        for i in range(5):y=y0+.25+(y1-y0-.5)*i/4;b.box(xe-.03,xe+.03,y-.03,y+.03,0,.97,bl,'bt');b.box(*sorted((x+s*.17,xe)),y-.028,y+.028,.90,.97,bl)
        b.box(xe-.025,xe+.025,y0+.25,y1-.25,.17,.215,bl)
        for i in range(12):put('stool_p' if (i//2)%3!=1 else 'stool_w',x+s*(.62+rnd.uniform(.0,.12)),y0+.55+(y1-y0-1.1)*i/11,0,-90*s+rnd.uniform(-6,6))
    def tables(xa,y,s,k):
        for i in range(2 if s>0 or k==2 else 1):
            x=xa+s*(.8+1.6*i);put('high_table',x,y)
            for j,u in enumerate((-.38,.36)):
                for e in(1,-1):put('stool_w' if (i+j*0+k+(e<0))%3==0 else 'stool_p',x+u+rnd.uniform(-.03,.03),y+e*(.47+rnd.uniform(0,.1)),0,(0 if e>0 else 180)+rnd.uniform(-7,7))
    part(-16.8,-12+.36,-HC-.36,-1);part(16.8,-HC+.36,4.8-.36,1)
    for k,y in enumerate((-10.3,-7.9,-5.5)):tables(-18.55,y,-1,k)
    for k,y in enumerate((2.95,.45,-2.05)):tables(18.55,y,1,k)
    for s,Y in((-1,(-10.3,-7.9,-5.5)),(1,(2.95,.45,-2.05))):
        for j,y in enumerate(Y):
            for i in range(3):
                x=s*(18.7+i*1.35);z=2.55;put('dome_p' if (i+j)%2==0 else 'dome_w',x,y+(.25 if i%2 else -.25),z);yy=y+(.25 if i%2 else -.25);b.box(x-.004,x+.004,yy-.004,yy+.004,z+.23,SL,bl,'bt')
        lamp(s*20,Y[1],2.5,170,(3.,5.),4200)
    # white lamps over the end zones
    for s in(1,-1):
        for t in range(44,88,7):
            x,y=at(s*t,24.1);put('dome_w',x,y,2.7);b.box(x-.004,x+.004,y-.004,y+.004,2.93,3.62,bl,'bt')
    # ---- drinks (west) and herbal jelly (east) in front of the windows beside the towers
    def booth(o,t,name,L,far):
        """origin = near corner seen from the hall at its left, local -y = hall"""
        with b.at(o[0],o[1],0,180-t):
            M=b.M[-1].copy();P=lambda n,x,y,z=0,r=0:(lambda p:R.put(n,p.x,p.y,p.z,r+180-t))(M@V((x,y,z)))
            b.box(0,L,0,.26,2.45,3.05,FA);[b.box(x-.003,x+.003,-.0015,0,2.45,3.05,'zf1_dark','nbt') for x in(L*.25,L*.5,L*.75)]
            sign(name,L*.5-.70,L*.5+.70,2.50,2.99,-.005);[P('tv_off',x,.14,2.44) for x in(L*.30,L*.72)]
            b.box(0,L,-.12,.62,1.0,1.04,'zf1_corian');b.box(0,L,-.09,-.06,.08,1.0,'zf1_corian','tb');b.box(0,L,-.05,-.04,0,.08,'zf1_grey','ntb');wy(.60,0,L,0,1.,'zf1_corian',1);wx(.0,-.09,.6,0,1.,'zf1_corian',-1);wx(L,-.09,.6,0,1.,'zf1_corian',1)
            for i in range(1,6):b.box(L*i/6-.003,L*i/6+.003,-.0915,-.09,.08,1.,'zf1_grey','nbt')
            for x,w,h in((.8,.5,.42),(1.5,.26,.22),(L-1.,.55,.36),(L-1.7,.24,.20)):b.box(x-w/2,x+w/2,.15,.52,1.04,1.04+h,'zf1_steel' if w>.4 else 'zf1_grey','b')
            for x in(1.2,2.8,4.4,5.8):b.box(x-.65,x+.65,2.2,2.8,0,.88,'zf1_steel','b')
            b.box(3.2,3.6,2.3,2.7,.88,1.5,'zf1_seatw','b')
            for i in range(5):
                x=.7+i*1.4;P('cyl_lamp',x,-.45,2.95);b.box(x-.003,x+.003,-.453,-.447,3.15,SL,bl,'bt')
            # pier, open shelf and return wall at the end away from the tower
            e=1 if far>0 else -1;X=L if e>0 else 0;b.box(*sorted((X,X+e*.35)),-.12,.35,0,3.05,W,'b')
            u0,u1=sorted((X+e*.35,X+e*1.75));b.box(u0,u1,.24,.27,0,2.05,'zf1_corian','n')
            for i in range(6):b.box(u0,u1,-.02,.24,.05+i*.4,.08+i*.4,'zf1_corian')
            for i in range(6):x=u0+(u1-u0-.03)*i/5;b.box(x,x+.03,-.02,.24,.0,2.08,'zf1_corian','b')
            wx(X+e*1.75,-.02,4.1 if 0 else 2.7,0,2.08,W,e);wx(X+e*1.72,-.02,2.7,0,2.08,W,-e);b.box(*sorted((X+e*1.72,X+e*1.75)),-.02,2.7,2.08,2.09,W,'b')
            p=M@V((L/2,-.3,2.9));R.lamp(tuple(p),110*LK,(L*.8,.2),4500,'area')
    d=math.radians(25);L=6.9;booth((-8.05,-22.05),25,'drink',L,1);booth((8.05+L*math.cos(d),-22.05+L*math.sin(d)),-25,'jelly',L,-1)
    # ---- towers seen from inside: wall with the stair opening, stairs up to a closed door
    GZ='zf1_stone';yT=-22.05
    for s in(1,-1):
        X=lambda a,c:tuple(sorted((s*a,s*c)))
        a0,a1=X(5.0,6.9);xa,xb=X(3.80,8.05);H=2.55
        for u0,u1,z0,z1 in((xa,a0,0,SL),(a1,xb,0,SL),(a0,a1,H,SL)):wy(yT,u0,u1,z0,z1,W,1)
        b.box(a0-.05,a0,yT-.18,yT+.012,0,H+.05,'zf1_steel','b');b.box(a1,a1+.05,yT-.18,yT+.012,0,H+.05,'zf1_steel','b');b.box(a0,a1,yT-.18,yT+.012,H,H+.05,'zf1_steel')
        for u0,u1 in((xa,a0-.05),(a1+.05,xb)):b.box(u0,u1,yT,yT+.012,0,.1,GZ,'bs')
        wx(s*8.05,-25.9,yT,0,SL,W,s)
        # stairwell x 3.83-8.02, y -30.35 .. -22.2: flight 1 at the inner side going south, flight 2 back north at the outer side
        yi=yT-.18;xo0,xo1=X(3.83,5.85);xi0,xi1=X(6.0,8.02);xm,xn=X(3.83,8.02);N=15;r=5./30;g=.27;y1=-23.55;y2=y1-N*g;w0,w1=X(5.85,6.0)
        b.fill([(xm,-30.35,0),(xn,-30.35,0),(xn,yT,0),(xm,yT,0)],TI)
        for i in range(N):b.box(xo0,xo1,y1-g*(i+1),y1-g*i,i*r,(i+1)*r,GZ,'bsew');b.box(xi0,xi1,y2+g*i,y2+g*(i+1),2.5+i*r,2.5+(i+1)*r,GZ,'bnew')
        q([(xm,-30.35,2.5),(xn,-30.35,2.5),(xn,y2,2.5),(xm,y2,2.5)],GZ);q([(xm,y1,5.),(xn,y1,5.),(xn,yi,5.),(xm,yi,5.)],GZ);q([(xm,y1,4.8),(xm,yi,4.8),(xn,yi,4.8),(xn,y1,4.8)],W);wy(y1,xo0,xo1,4.8,5.,W,-1)
        for x,e in((s*8.02,-s),(s*3.83,s)):wx(x,-30.35,yi,0,7.9,W,e)
        for z0,z1 in((0,4.8),(5.,7.9)):b.box(xm,a0-.05,yi,yT,z0,z1,W,'btnwe') if z0==0 else None;b.box(a1+.05,xn,yi,yT,z0,z1,W,'btnwe') if z0==0 else None
        b.box(a0-.05,a1+.05,yi,yT,H+.05,4.8,W,'btnwe')
        # solid white wall between the flights, handrails
        for x,e in((w0,-1),(w1,1)):
            F=[(x,y1+.05,0),(x,y1+.05,5.98),(x,y2,3.48),(x,y2,0)];q(F if e>0 else F[::-1],W)
        b.box(w0,w1,y1+.049,y1+.05,0,4.8,W,'sbt');b.box(w0,w1,y1+.049,y1+.05,5.,5.98,W,'sb');b.box(w0,w1,y1,yi,5.,5.98,W,'bn') if 0 else None;b.box(w0,w1,y2-.05,y2,2.5,3.48,W,'b');b.box(xo0,xo1,y1+.01,y1+.06,5.,5.98,W,'b')
        q([(w0,y2,3.48),(w1,y2,3.48),(w1,y1+.05,5.98),(w0,y1+.05,5.98)],W)
        b.tube((s*5.78,y1,1.02),(s*5.78,y2,3.52),.025,'zf1_steel',8);b.tube((s*6.07,y1,6.02),(s*6.07,y2,3.52),.025,'zf1_steel',8)
        q([(xi0,y2,2.42),(xi0,y1,4.80),(xi1,y1,4.80),(xi1,y2,2.42)],W);wy(y2,xi0,xi1,2.42,2.5,W,1);wy(y1,xi0,xi1,0,4.8,W,-1);wy(y1+.02,*X(6.0,8.02),0,4.8,W,1)                                                                       # store under flight 2, closed
        F=[(s*3.836,y1+.9,.62),(s*3.836,y1+.9,1.42),(s*3.836,y2,4.55),(s*3.836,y2,3.75)];q(F if s>0 else F[::-1],'zf1_purple')      # purple band on the wall, parallel to the flight
        # end wall with the two windows of the tower, top closed by a door
        cx=s*7.05;ops=[rect(cx-.9,cx+.9,z0,z0+1.82) for z0 in(3.4,5.9)];b.fill([(x,-30.35,zz) for x,zz in rect(xm,xn,0,7.9)][::-1],W,[[(x,-30.35,zz) for x,zz in o] for o in ops])
        for o in ops:
            u0,u1,z0,z1=o[0][0],o[1][0],o[0][1],o[2][1];wy(-30.55,u0,u1,z0,z1,'in_sky',1);R.window([(u1,-30.45+OY,z0),(u0,-30.45+OY,z0),(u0,-30.45+OY,z1),(u1,-30.45+OY,z1)])
            for a,c in((u0,u0+.07),(u1-.07,u1),((u0+u1)/2-.035,(u0+u1)/2+.035)):b.box(a,c,-30.5,-30.34,z0,z1,bl,'bt')
            for a in(z0,z1-.07,z0+.8):b.box(u0,u1,-30.5,-30.342,a,a+.07,bl)
        wy(yi,xm,xn,5.,7.9,W,-1);q([(xm,-30.35,7.9),(xm,yi,7.9),(xn,yi,7.9),(xn,-30.35,7.9)],SO)
        with b.at(0,yi-.004,5.):door(*sorted((s*6.3,s*7.7)))
        lamp(s*5.9,-26.5,7.8,260,(1.5,2.),4500);b.box(s*5.9-.6,s*5.9+.6,-26.6,-26.4,7.85,7.9,'zf1_bar','t')
    # ---- foyer: 7.3 m between the towers
    FX,CH,yL=3.65,3.9,-19.8;yo=yT
    for s in(1,-1):
        wx(s*FX,-31.05,yo,0,CH,W,-s);b.box(*sorted((s*FX,s*(FX-.012))),-30.95,yo,0,.12,GZ,'b');b.box(*sorted((s*FX,s*3.83)),yo-.0,yo+.001,0,3.,W,'b')
        wx(s*FX,yo,yL,3.0,CH,W,-s);q([(s*FX,yo,3.0),(s*FX,yL,3.),(s*8.1,yL,3.),(s*8.1,yo,3.)][::1 if s>0 else -1][::-1 if 0 else 1],SO)
        wx(s*8.1,yo,yL+.12,3.0,SL,W,s);wy(yL+.12,*sorted((s*5.45,s*8.1)),3.0,SL,W,1);q([(s*5.45,yL,3.0),(s*5.45,yL+.12,3.0),(s*8.1,yL+.12,3.0),(s*8.1,yL,3.0)][::1 if s>0 else -1],SO)
        wy(yL,*sorted((s*FX,s*5.45)),0,3.0,W,-1);b.box(*sorted((s*FX,s*5.45)),yL-.012,yL,0,.12,GZ,'bn')
        # smoke curtain of glass across the passage
        b.box(*sorted((s*5.50,s*5.512)),yo,yL,2.55,3.0,'in_glass');b.box(*sorted((s*5.495,s*5.517)),yo,yL,2.54,2.552,'zf1_steel')
        for x in(4.6,6.6):b.lathe([(0,2.995),(.075,2.995)],'zf1_spot',10,s*x,-20.9)
        lamp(s*5.8,-20.9,2.95,75,(3.,1.),4300)
    wy(yL,-FX,FX,0,CH,'zf1_lilac',-1);b.box(-FX,FX,yL-.012,yL,0,.12,GZ,'bn')
    q([(-FX,-31.05,CH),(-FX,yL,CH),(FX,yL,CH),(FX,-31.05,CH)],SO)
    # grooves with light bars, grilles, downlights
    for i,x in enumerate((-3.05,-1.85,-.65,.65,1.85,3.05)):
        y0,y1=-30.6,(-21.1,-20.95,-20.6,-20.6,-20.8,-20.95)[i];b.box(x-.05,x+.05,y0,y1,CH-.004,CH-.0005,'zf1_groove','t')
        for k,y in enumerate(((-29.4,-26.6,-22.6),(-28.9,-25.2),(-29.6,-26.2,-23.4),(-28.6,-25.6),(-29.6,-26.4,-23.6),(-28.8,-25.0))[i]):b.box(x-.04,x+.04,y,y+1.2,CH-.009,CH-.004,'zf1_bar','t')
    for x in(-2.55,-.25,.9,2.45):b.box(x-.3,x+.3,-20.75,-20.45,CH-.012,CH,SO,'t');[b.box(x-.27,x+.27,-20.72+i*.05,-20.695+i*.05,CH-.0135,CH-.012,'zf1_dark','t') for i in range(5)]
    for i in range(6):x=-3.1+i*1.24;b.lathe([(0,CH-.003),(.05,CH-.003)],'zf1_spot',10,x,-20.15)
    for y in(-28.6,-25.8,-22.8):lamp(0,y,CH-.05,82,(5.6,.5),4300)
    # television, logo, list of floors, pizza board, second television, sign, cameras
    b.box(-2.82,-.70,yL-.07,yL,1.13,2.38,'zf1_screen','n');b.box(-2.86,-.66,yL-.035,yL,1.09,2.42,bl,'n');b.box(-2.70,-.82,yL-.0712,yL-.07,1.25,2.26,'zf1_blue','n') if 0 else None
    sign('logo',.47,2.56,1.22,1.955,yL-.006);sign('list',-5.30,-4.02,1.28,3.0-.0,yL-.006) if 0 else sign('list',-5.24,-4.10,1.30,2.92,yL-.006)
    x=-FX;b.box(x,x+.05,-23.40,-22.09,1.50,2.13,BO,'w');q([(x+.055,-23.40,1.50),(x+.055,-22.09,1.50),(x+.055,-22.09,2.13),(x+.055,-23.40,2.13)],'ins_zijing_f1_pizza',U01)
    with b.at(FX-.30,-22.75,2.55,-90):
        b.push(Matrix.Rotation(math.radians(-12),4,'X'));b.box(-.83,.83,-.03,.03,-.47,.47,'zf1_screen');b.box(-.85,.85,-.02,.04,-.49,.49,bl);b.pop();b.box(-.12,.12,.04,.26,-.10,.10,bl)
    put('exit_r',-.35,-22.0,2.75,95)
    for x,y in((-3.45,-22.6),(3.2,-20.0)):b.tube((x,y,3.28),(x,y+.0,3.42),.03,'zf1_seatw',8);b.tube((x-.04,y+.05,3.26),(x+.12,y-.13,3.2),.04,'zf1_screen',8)
    b.box(-FX,-FX+.012,-22.62,-22.52,3.3,CH,'zf1_seatw','w');b.box(-FX,-FX+.01,-23.9,-23.78,.36,.48,'zf1_seatw','w')
    # entrance: dark metal, eight leaves under a hood, tall panes above; daylight outside
    y0=-31.;ya,yb_=y0-2.6,y0-3.1          # the terrace in front of the doors with trees behind it
    q([(-6,yb_,0),(6,yb_,0),(6,y0+.05,0),(-6,y0+.05,0)],'zf1_stone');wy(yb_,-6,6,0,5.4,'in_sky',1);q([(6,ya,-.35),(-6,ya,-.35),(-6,ya,4.9),(6,ya,4.9)],'ins_zijing_f1_outa',[(.98,.05),(.12,.05),(.12,.91),(.98,.91)]);q([(-6,y0+.02,5.4),(6,y0+.02,5.4),(6,yb_,5.4),(-6,yb_,5.4)],'in_sky');wx(-6,yb_,y0,0,5.4,W,1);wx(6,yb_,y0,0,5.4,W,-1);wy(y0-.01,-6,-FX,0,5.4,W,-1);wy(y0-.01,FX,6,0,5.4,W,-1);wy(y0-.01,-FX,FX,CH,5.4,W,-1)
    R.window([(-4,y0-.05+OY,.1),(4,y0-.05+OY,.1),(4,y0-.05+OY,5.),(-4,y0-.05+OY,5.)],WO);R.window([(FX,y0+.02+OY,0),(-FX,y0+.02+OY,0),(-FX,y0+.02+OY,CH),(FX,y0+.02+OY,CH)],.28)
    b.box(-FX,FX,y0,y0+.14,2.42,2.62,bl);b.box(-FX,FX,y0,y0+.14,CH-.08,CH,bl,'t')
    for x in(-FX,-3.05,-1.52,0,1.52,3.05,FX):b.box(max(-FX,x-.05),min(FX,x+.05),y0,y0+.13,2.62,CH-.08,bl,'bt')
    for i in range(9):
        x=-FX+7.3*i/8;b.box(max(-FX,x-.05),min(FX,x+.05),y0,y0+.13,0,2.42,bl,'bt')
        if i<8:
            u=x+7.3/8;wy(y0+.06,x+.05,u-.05,.14,2.34,'in_glass',1);b.box(x+.05,u-.05,y0+.03,y0+.09,0,.14,bl,'b');b.box(x+.05,u-.05,y0+.03,y0+.09,2.34,2.42,bl,'t');h=u-.13 if i%2==0 else x+.10
            b.box(h,h+.035,y0+.12,y0+.155,.8,1.7,'zf1_steel');[b.box(h+.005,h+.03,y0+.09,y0+.12,z,z+.03,'zf1_steel') for z in(.9,1.58)]
    b.box(-3.3,3.3,-30.7,-28.9,0,.006,'zf1_grey','b')                                                          # door mat
    for x in(-1.9,1.9):put('exit_l' if x<0 else 'exit_r',x,-30.75,2.66) if 0 else None
    # ---- core behind the lilac wall and the escalator beside the glass wall
    CX,yN=5.45,-14.3
    for s in(1,-1):wx(s*CX,yL,yN,0,SL,W,s);b.box(*sorted((s*CX,s*(CX+.012))),yL,yN,0,.1,GZ,'b')
    wy(yN,-CX,CX,0,SL,W,1)
    with b.at(-CX,-17.,0,90):door(-.7,.7)
    with b.at(CX,-17.,0,-90):door(-.7,.7) if 0 else None
    g=.346;xs=-4.45;n=25
    b.box(-6.1,xs,-13.95,-12.7,0,.008,'zf1_step','b');b.box(-5.6,-5.5,-13.95,-12.7,.008,.0095,'zf1_yellow','b')
    for i in range(n):b.box(xs+g*i,xs+g*(i+1),-13.95,-12.7,max(0,(i+1)*.2-.62),(i+1)*.2,'zf1_step','ns' if i else 'nsb');b.box(xs+g*i,xs+g*i+.02,-13.95,-12.7,(i+1)*.2,(i+1)*.2+.002,'zf1_yellow','b')
    xe=xs+g*n;zt=5.
    q([(xe,-13.95,5.),(7.0,-13.95,5.),(7.0,-12.7,5.),(xe,-12.7,5.)],'zf1_step')
    for y0_,y1_ in((-12.70,-12.52),(-14.13,-13.95)):
        k=.2/g;pr=[(-5.55,0),(xe,0),(xe,.0+4.6),(xe+.9,4.6),(xe+.9,5.16),(xe,5.16),(xs-.2,.20),(-5.55,.20)]
        b.xz(pr,y0_,y1_,'zf1_skirt');ym=(y0_+y1_)/2;H_=[(-5.55,.24),(-5.74,.32),(-5.83,.48),(-5.84,.66),(-5.76,.82),(-5.6,.91),(-5.4,.93),(xs-.2,.93),(xe,5.89),(xe+.9,5.89)]
        for (a,c),(d_,e_) in zip(H_,H_[1:]):b.tube((a,ym,c),(d_,ym,e_),.042,FB,8)
        gl=[(-5.55,.22),(xs-.2,.22),(xe,5.18),(xe+.9,5.18),(xe+.9,5.87),(xe,5.87),(xs-.2,.91),(-5.4,.91),(-5.6,.89),(-5.74,.80),(-5.81,.66),(-5.81,.48),(-5.72,.33)]
        if y0_>-13:b.fill([(x,ym,z) for x,z in gl][::-1],'in_glass')
        T_=[(-5.55,.20),(xs-.2,.20),(xe,5.16)]
        for (a,c),(d_,e_) in zip(T_,T_[1:]):[b.tube((a,y,c),(d_,y,e_),.02,'zf1_corian',6) for y in(y0_,y1_)]
        if y0_>-13:b.box(-5.35,-5.12,ym-.012,ym+.012,.34,.74,'zf1_stone')
        for x in(-3.2,-1.2,.8,2.8):z_=(x-xs)*k;[b.box(x-.004,x+.004,y-.002,y+.002,0,z_+.2,'zf1_dark','bt') for y in(y0_,y1_)]
    # opening in the ceiling with the light of the next floor
    for y,e in((hy0,1),(hy1,-1)):wy(y,hx0,7.0,SL,8.,W,e)
    wx(hx0,hy0,hy1,SL,8.,W,1);wx(7.0,hy0,hy1,SL,8.,W,-1);q([(hx0,hy0,8.),(hx0,hy1,8.),(7.,hy1,8.),(7.,hy0,8.)],SO);q([(hx1,hy0,5.0),(7.,hy0,5.0),(7.,-13.95,5.),(hx1,-13.95,5.)],GZ);q([(hx1,-12.7,5.0),(7.,-12.7,5.0),(7.,hy1,5.),(hx1,hy1,5.)],GZ);wx(hx1,hy0,hy1,SL,5.,W,-1)
    with b.at(7.0-.004,(hy0+hy1)/2,5.,-90):door(-.6,.6)
    b.box(1.5,2.7,-13.1,-13.02,7.9,7.95,'zf1_bar');b.box(4.,5.2,-13.1,-13.02,7.9,7.95,'zf1_bar');lamp(2.7,-13.,7.8,190,(5.,.6),4600)
    wx(CX,yN,-12.4,0,SL,W,1);wx(CX-.05,yN,-12.4,0,SL,W,-1);b.box(CX-.05,CX,-12.41,-12.4,0,SL,W,'s')
    lamp(-6.7,-15.8,3.4,90,(1.4,4.),4500);[put('led',-6.7,y,3.35,90) for y in(-18.2,-15.8,-13.6)];lamp(7.,-15.8,3.4,80,(1.4,4.),4500);[put('led',7.,y,3.35,90) for y in(-18.2,-15.8,-13.6)]
    for s in(-1,1):
        for y in(-18.2,-15.8,-13.6):[b.box(s*6.85-.15*(1 if s<0 else -1)*-1-.0035,s*6.85-.15*(1 if s<0 else -1)*-1+.0035,y+u-.0035,y+u+.0035,3.42,SL,'zf1_grey','bt') for u in(-.45,.45)]
    # glass wall in white frames with the frosted band, a glazed door at either end
    yg=-11.6;w=.045;FR='zf1_corian'
    for s in(-1,1):
        X=[8.04,7.0,5.25,3.5,1.75,.36] if 1 else 0
        for i,(a,c) in enumerate(zip(X,X[1:])):
            u0,u1=sorted((s*a,s*c));dr=i==0
            b.box(u0-.0,u0+w,yg-.04,yg+.04,0,4.12,FR,'bt');b.box(u1-w,u1,yg-.04,yg+.04,0,4.12,FR,'bt');b.box(u0+w,u1-w,yg-.04,yg+.04,4.04,4.12,FR);b.box(u0+w,u1-w,yg-.04,yg+.04,0,.07,FR,'b') if not dr else b.box(u0+w,u1-w,yg-.04,yg+.04,2.22,2.30,FR)
            z0=.07 if not dr else .12
            if dr:
                b.box(u0+w,u0+w+.12,yg-.025,yg+.025,.01,2.22,FR,'t');b.box(u1-w-.12,u1-w,yg-.025,yg+.025,.01,2.22,FR,'t');b.box(u0+w+.12,u1-w-.12,yg-.025,yg+.025,.01,.2,FR);b.box(u0+w+.12,u1-w-.12,yg-.025,yg+.025,2.08,2.22,FR,'t');b.box(u0+w+.12,u1-w-.12,yg-.004,yg+.004,.2,2.08,'in_glass','tbwes');wy(yg,u0+w,u1-w,2.30,4.04,'in_glass',1)
                h=u0+w+.05 if s<0 else u1-w-.08;b.box(h,h+.03,yg+.05,yg+.07,1.0,1.03,'zf1_steel');b.box(h-.06,h+.03,yg+.06,yg+.075,1.0,1.02,'zf1_steel');b.box(h-.0,h+.03,yg+.025,yg+.05,1.,1.03,'zf1_steel')
                b.box(u0+.25,u0+.55,yg+.025,yg+.07,2.12,2.18,'zf1_steel')
            else:wy(yg,u0+w,u1-w,.07,4.04,'in_glass',1);q([(u1-w,yg+.006,1.25),(u0+w,yg+.006,1.25),(u0+w,yg+.006,1.43),(u1-w,yg+.006,1.43)],'ins_zijing_f1_band',U01)
    # ---- hanging signs, exit signs, small things
    def hang(x,y,r):
        with b.at(x,y,0,r):
            PU='zf1_purple';b.box(-1.05,1.05,-.035,.035,2.56,3.09,PU);u0,u1=-1.02,.80
            q([(u0,-.04,2.59),(u1,-.04,2.59),(u1,-.04,3.06),(u0,-.04,3.06)],'ins_zijing_f1_hang',U01);q([(-u0-.0,.04,2.59),(-u1,.04,2.59),(-u1,.04,3.06),(-u0,.04,3.06)],'ins_zijing_f1_hang',U01)
            b.box(-1.05,-.82,.0,.036,2.56,3.09,PU) if 0 else None;b.lathe([(0,2.50),(.105,2.50),(.12,2.52),(.12,3.13),(.105,3.15),(0,3.15)],PU,20,.98,0)
            q([(.90,-.122,2.6),(1.06,-.122,2.6),(1.06,-.122,3.05),(.90,-.122,3.05)],'ins_zijing_f1_one',U01)
            for a in(-.8,.75):b.box(a-.007,a+.007,-.007,.007,3.09,SL,PU,'bt')
    hang(-10.2,-18.6,62);hang(9.3,-19.0,195);hang(-23.2,2.0,20)
    for n,x,y,z,r in(('exit_l',-13.4,-15.,2.75,-40),('exit_r',13.5,-15.6,2.75,20),('exit_r',-19.4,-1.9,2.75,45),('exit_r',17.6,5.9,2.55,45),('exit_r',9.4,6.3,2.5,45),('exit_l',-6.,6.3,2.5,0),('exit_r',-6.4,-2.7,2.7,90),('exit_r',22.4,-7.4,2.75,60),('exit_l',-22.4,5.0,2.7,90)):put(n,x,y,z,r)
    for x,y,e in((-5.45,-15.4,-1),(5.45,-15.4,1)):b.box(*sorted((x,x+e*.03)),y-.06,y+.06,1.35,1.47,'zf1_red')
    for s in(1,-1):b.box(*sorted((s*7.45,s*7.57)),yT,yT+.03,1.3,1.42,'zf1_red','s');b.box(*sorted((s*4.35,s*4.75)),yT,yT+.18,.0,.62,'zf1_red','s') if s<0 else None
    b.box(-4.71,-4.39,yT+.18,yT+.184,.05,.57,'zf1_seatw','s');b.box(-4.70,-4.40,yT+.184,yT+.186,.06,.56,'zf1_red','s');b.box(-4.45,-4.43,yT+.186,yT+.20,.26,.38,'zf1_steel','s')
    for x,y in((-8.4,-HC),(8.4,-HC),(0,4.8)):b.box(x-.10,x+.10,y-.364,y-.36,1.60,1.88,'zf1_seatw','n');b.box(x-.10,x+.10,y-.366,y-.364,1.84,1.88,'zf1_purple','n');[b.box(x-.08,x+.08-.03*(k%2),y-.3655,y-.364,z,z+.012,'zf1_grey','n') for k,z in enumerate((1.80,1.77,1.74,1.71))]
    for s in(1,-1):                                                                                                # two bins beside the columns
        for i in range(2):b.box(s*(9.1+i*.5)-.2,s*(9.1+i*.5)+.2,-4.05,-3.6,0,.78,'zf1_grey','b') if 0 else None
    # ---- light of the counters and the ends
    for i in range(5):lamp(-21.5+i*10.7,6.9,2.96,170,(9.,1.6),4900)
    lamp(-29.4,9.,3.2,60,(1.5,3.),4500)
    b.pop();R.add(b);R.exit(-3.5,3.5,.15,.75)
    def view(n,x,y,h,hd,pitch,fov):a,p=math.radians(hd),math.radians(pitch);R.view(n,(x,y+OY,h),(x+math.sin(a)*math.cos(p),y+OY+math.cos(a)*math.cos(p),h+math.sin(p)),fov)
    view('用餐区',-11.6,-17.0,1.6,311.7,-6.8,59);view('窗口',23.9,1.5,1.6,319,4,56);view('门厅',2.43,-27.1,1.6,338.7,2.,55.4);view('高桌',23.1,-.85,1.6,309,-9,56);view('窗边',-18.3,-17.4,1.6,320,-7,42);view('扶梯',-1.95,-9.95,1.6,220,-6,50.7);view('烧仙草',12.4,-11.2,1.6,199,-2,40)
    assert len(R.lamps)<=60,len(R.lamps)
    return R
