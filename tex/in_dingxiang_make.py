"""textures and signs of the round hall (blender/in_dingxiang.py)"""
import numpy as np,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
T=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';rng=np.random.default_rng(8)
def noise(n,o0=2,o1=7,p=.6,ax=1,ay=1):
    a=np.zeros((n,n));w=1
    for o in range(o0,o1+1):
        c=2**o;h=max(1,int(c*ay));k=max(1,int(c*ax));g=rng.random((h,k));g=np.pad(g,((1,2),(1,2)),mode='wrap');y=np.arange(n)/n*h;x=np.arange(n)/n*k;i=y.astype(int);j=x.astype(int);fy=(y-i)[:,None];fx=(x-j)[None];fy=fy*fy*(3-2*fy);fx=fx*fx*(3-2*fx);G=lambda q,r:g[np.ix_(i+1+q,j+1+r)]
        a+=w*((G(0,0)*(1-fx)+G(0,1)*fx)*(1-fy)+(G(1,0)*(1-fx)+G(1,1)*fx)*fy);w*=p
    return (a-a.min())/(a.max()-a.min())
def save(name,c,h,r,k=1.5):
    n=h.shape[0];dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k*n/512;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k*n/512;N=np.dstack([-dx,dy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True);p=T+f'in_dingxiang_{name}'
    Image.fromarray(np.clip(c,0,255).astype('u1')).save(p+'_c.jpg',quality=90);Image.fromarray(((N*.5+.5)*255).astype('u1')).save(p+'_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(p+'_r.jpg',quality=88)
C=lambda *c:np.array(c,float)[None,None];n=1024;yy,xx=np.mgrid[0:n,0:n]/n
# terrazzo, brown-olive with light and dark grains, 1.6 m
im=Image.new('RGB',(n,n),(128,112,82));d=ImageDraw.Draw(im)
for i in range(30000):
    a,b=rng.random(2)*n;r=rng.choice([1.,1.6,2.5,3.6],p=[.42,.35,.17,.06]);t=rng.random();q=[(152,134,100),(102,86,60),(190,174,140),(66,57,44),(142,106,68),(120,108,86)][rng.choice(6,p=[.25,.25,.13,.14,.13,.1])]
    for ox in(-n,0,n):
        for oy in(-n,0,n):
            if -5<a+ox<n+5 and -5<b+oy<n+5:d.ellipse([a+ox-r,b+oy-r*(.6+.4*t),a+ox+r,b+oy+r*(.6+.4*t)],fill=q)
im=np.asarray(im.filter(ImageFilter.GaussianBlur(.6)),float);m=noise(n,1,5);save('terrazzo',im+((m-.5)*16)[...,None],0*m,.20+.13*m)
# vertical timber slats, 16 to the metre
k=16;u=(xx*k)%1;i=(xx*k).astype(int);R=rng.random((k,3));gap=np.clip(1-np.minimum(u,1-u)/.10,0,1)**.7;g=noise(n,2,8,.75,1.,.10);g2=noise(n,4,9,.7,1.,.05)
v=(R[i,0]-.5)*26+(g-.5)*30+(g2-.5)*16;c=C(142,92,62)+v[...,None]*C(1,.85,.7);c=c*(1-gap[...,None]*.78);save('slat',c,(1-gap)*1.,.5+.15*g,2.2)
# white kitchen tiles, 1.6 m = 8 x 8
def tiles(name,base,k,j,var,r0,jc,mort=1):
    a=(xx*k)%1;b=(yy*k)%1;d=np.minimum(np.minimum(a,1-a),np.minimum(b,1-b));J=np.clip(1-d/j,0,1);I=rng.random((k,k,3))[(yy*k).astype(int),(xx*k).astype(int)];m=noise(n,2,6);c=C(*base)+((I[...,0]-.5)*var+(m-.5)*8)[...,None];c=c*(1-J[...,None])+C(*jc)*J[...,None];save(name,c,(1-J)*.6,r0+J*.5,1.2)
tiles('tilew',(210,213,210),8,.022,8,.18,(172,172,166));tiles('tiled',(66,60,56),4,.02,14,.3,(40,37,34));tiles('tileb',(140,112,88),4,.008,8,.24,(118,95,75));tiles('tiler',(96,44,42),4,.02,16,.28,(58,40,38))
# aluminium slat ceiling of the kitchens
u=(xx*10)%1;gap=np.clip(1-np.minimum(u,1-u)/.07,0,1);save('lam',C(196,196,190)*(1-gap[...,None]*.55)+((noise(n,2,5)-.5)*6)[...,None],(1-gap),.4+0*u,1.6)
# honey-coloured seat ply
g=noise(n,2,8,.75,1.,.12);g2=noise(n,3,9,.7,1.,.05);save('ply',C(198,122,46)+((g-.5)*34+(g2-.5)*20)[...,None]*C(1,.85,.6),g*.1,.34+.12*g,.6)
# worn stainless steel: soft upright streaks and smears
# the grey runs softly from dark at the foot to light under the edge, as steel mirrors floor and room (one repeat = 1.4 m, foot at v=.07)
g=noise(n,1,3,.5,.8,1.);g2=noise(n,6,9,.8,.10,1.);h_=1-yy;p=np.interp(h_,[0,.07,.20,.36,.52,.60,.72,1],[104,96,92,112,134,140,124,104]);save('inox',C(1.0,.995,.965)*(p+(g-.5)*30+(g2-.5)*5)[...,None],g2*.03,.20+.16*noise(n,1,5,.6),.3)
# ------------------------------------------------ signs, 260 px to the metre
A='/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/';F1=lambda p:sorted(glob.glob(A+p))[0]
LH=(F1('Lantinghei.ttc'),2);WEI=(F1('WeibeiSC-Bold.otf'),0);YUAN=(F1('Yuanti.ttc'),1);HEI=('/System/Library/Fonts/Hiragino Sans GB.ttc',2);SONG=('/System/Library/Fonts/Supplemental/Songti.ttc',0)
fo=lambda f,s:ImageFont.truetype(f[0],s,index=f[1]);RED=(196,24,38,255);WH=(250,248,244,255);NAVY=(24,40,104,255);K=260
def out(im,name):
    s=1024/max(im.size)
    if s<1:im=im.resize((int(im.width*s),int(im.height*s)),3)
    im.save(T+f'ins_dingxiang_{name}.png')
def word(name,s,w,h,f=WEI,col=RED,rim=WH,px=None,bold=0):
    """characters spread over w metres, h metres high (letters fill the height), pale rim"""
    W,H=int(w*K),int(h*K);im=Image.new('RGBA',(W,H),(*rim[:3],0));d=ImageDraw.Draw(im);q=int(H*.80);ft=fo(f,q);st=max(3,int(H*.045));m=len(s);st0=(W-q*1.12)/(m-1) if m>1 else 0
    for i,ch in enumerate(s):
        x=q*.56+i*st0 if m>1 else W/2
        d.text((x,H/2),ch,font=ft,fill=rim,anchor='mm',stroke_width=st+bold,stroke_fill=rim)
        d.text((x,H/2),ch,font=ft,fill=col,anchor='mm',stroke_width=bold,stroke_fill=col)
    out(im,name)
def plate(name,w,h,bg,items,r=0):
    im=Image.new('RGBA',(int(w*K),int(h*K)),bg);d=ImageDraw.Draw(im)
    for t in items:
        if t[0]=='t':_,s,x,y,z,f,c=t;d.text((x*im.width,y*im.height),s,font=fo(f,int(z*im.height)),fill=c,anchor='mm')
        elif t[0]=='r':_,x0,y0,x1,y1,c=t;d.rectangle([x0*im.width,y0*im.height,x1*im.width,y1*im.height],fill=c)
        elif t[0]=='p':d.polygon([(x*im.width,y*im.height) for x,y in t[1]],fill=t[2])
    out(im,name)
for nm,s,w in(('w1','河南风味',2.0),('w2','老碗鱼',1.7),('w3','老碗鱼冒菜',2.0),('w4','烤肉拌饭',1.9),('w5','广东风味',1.9),('w6','香锅',1.1),('w7','家常菜',1.5),('w8','点菜',1.2),('w9','精品小炒',1.8),('w10','各种小吃',1.8)):word(nm,s,w,.40,bold=1)
word('w2b','杂粮煎饼',1.4,.28,bold=2);word('w5b','煲仔饭肠粉',1.3,.22,bold=1)
for nm,s in(('jiang','酱'),('huo','货'),('leng','冷'),('hun','荤')):word(nm,s,.42,.42,WEI,bold=5)
for nm,s in(('su','素菜'),('da','大菜'),('zhu','主食')):word(nm,s,1.25,.46,WEI,bold=5)
word('mai','小卖部',1.55,.44,LH,bold=1);word('yin','冷饮',.75,.28,LH,bold=1)
for nm,s in(('1','1'),('2','2'),('3','3'),('4','4'),('5','5'),('6','6'),('7','7'),('8','8'),('9','9')):word('n'+nm,s,.17,.22,SONG,NAVY,bold=1)
for nm,s in(('16','16'),):word('n'+nm,s,.36,.22,SONG,NAVY,bold=1)
word('bei','北门',1.0,.38,WEI,(24,84,210,255),bold=3);word('nan','南门',1.0,.38,WEI,(24,84,210,255),bold=3)
G=(36,160,84,255);GD=(20,112,62,255)
arrow=lambda s:[(.5+s*(x-.5),y) for x,y in((.12,.68),(.34,.50),(.34,.60),(.86,.60),(.86,.78),(.34,.78),(.34,.88))]
for nm,s in(('exitl',1),('exitr',-1)):plate(nm,.95,.62,G,[('t','餐厅出口',.5,.27,.24,HEI,WH),('p',arrow(s),WH),('t','出口',.5+s*.1,.69,.15,HEI,G)])
plate('special',1.15,.50,(224,104,52,255),[('t','特色窗口',.5,.64,.30,HEI,WH),('r',.1,.18,.9,.30,(240,190,160,255))])
def banner(name,t,z):
    W,H=1024,372;a=np.zeros((H,W,4));u=np.linspace(0,1,W)[None];v=np.linspace(0,1,H)[:,None];q=np.clip(.65*u+.5*v-.1,0,1)[...,None];a[...,:3]=np.array((44,164,92))*(1-q)+np.array((8,84,58))*q;a[...,3]=255;im=Image.fromarray(a.astype('u1'),'RGBA');d=ImageDraw.Draw(im);d.text((W/2,H*.50),t,font=fo(HEI,z),fill=WH,anchor='mm',stroke_width=2,stroke_fill=WH);out(im,name)
banner('combo1','优惠套餐窗口',158);banner('combo2','优惠套餐',210)
plate('menu',.36,.62,(14,74,52,255),[('t','套餐菜谱',.5,.08,.085,HEI,WH)]+[('r',.10+.21*(i%4),.20+.115*(i//4),.27+.21*(i%4),.28+.115*(i//4),(150,196,160,255)) for i in range(24)])
plate('six',.50,.18,WH,[('t','6元优惠套餐',.5,.5,.42,HEI,(30,30,34,255))])
plate('two',.27,.24,WH,[('t','温馨提示',.5,.20,.15,HEI,(40,40,46,255)),('t','取餐后请在2',.5,.48,.15,HEI,(40,40,46,255)),('t','小时内食用完',.5,.74,.15,HEI,(40,40,46,255))])
plate('zhushi',.36,.26,WH,[('t','主食',.5,.5,.6,SONG,(20,20,20,255))])
plate('clean',.22,.18,G,[('t','准清洁',.5,.32,.32,HEI,WH),('t','操作区',.5,.70,.32,HEI,WH)]);plate('room',.22,.10,WH,[('t','操作间',.5,.5,.55,HEI,(180,40,50,255))])
plate('acnote',.30,.19,WH,[('t','空调已调好',.5,.32,.30,HEI,(200,40,50,255)),('t','请勿动手',.5,.70,.30,HEI,(200,40,50,255))])
plate('tray',1.75,1.0,(232,232,236,255),[('t','请把托盘',.42,.13,.13,HEI,(20,120,90,255)),('t','Please leave your tray here, thank you',.56,.25,.062,HEI,(20,120,90,255)),('p',[(.07,.08),(.19,.08),(.16,.20),(.10,.20)],(20,120,90,255)),('r',.09,.215,.17,.23,(20,120,90,255)),('p',[(.12,.27),(.14,.27),(.14,.36),(.155,.36),(.13,.41),(.105,.36),(.12,.36)],(20,120,90,255))])
# notices whose words cannot be read: colour blocks only
grey=(150,150,158,255);PU=(84,48,130,255)
plate('note1',.30,.40,WH,[('r',.12,.14+.09*i,.88-.1*(i%3),.18+.09*i,grey) for i in range(8)])
plate('note2',.24,.34,PU,[('r',.06,.18,.94,.94,WH),('r',.3,.26,.7,.52,(190,150,140,255))]+[('r',.16,.60+.08*i,.84,.63+.08*i,grey) for i in range(4)])
plate('note3',.42,.30,(24,60,140,255),[('r',.05,.62,.95,.93,WH),('r',.4,.12,.6,.52,WH)])
plate('board',1.5,1.05,(150,196,60,255),[('r',.36,.07,.64,.11,(200,60,40,255))]+[('r',.08+.45*(i%2),.18+.05*(i//2),.46+.45*(i%2),.195+.05*(i//2),(96,140,40,255)) for i in range(28)])
plate('green',.46,.60,(238,238,232,255),[('r',0,0,1,.86,(44,150,64,255)),('r',0,0,1,.40,(28,96,84,255)),('r',.0,.62,1,.86,(120,190,70,255)),('r',.1,.90,.9,.96,(90,90,90,255))])
plate('sheet',.36,.56,(236,232,240,255),[('r',.1,.06+.055*i,.9-.14*(i%3),.085+.055*i,grey) for i in range(16)])
plate('violet',.56,.80,(104,96,176,255),[('r',.2,.12,.8,.17,(200,196,230,255)),('r',.1,.24,.9,.26,(200,196,230,255))]+[('r',.35,.38+.13*i,.65,.45+.13*i,(190,186,226,255)) for i in range(3)])
plate('duty',.52,.36,(188,204,208,255),[('r',0,0,1,.08,(50,60,66,255)),('r',.08,.16,.28,.55,(44,48,56,255))]+[('r',.4,.2+.14*i,.92-.1*(i%2),.25+.14*i,(140,156,164,255)) for i in range(5)])
plate('poster2',.54,.36,(98,24,104,255),[('t','丁香园',.5,.26,.19,HEI,WH),('t','今日已消毒',.5,.55,.19,HEI,WH),('r',.12,.76,.88,.86,(222,206,236,255))])
plate('stand',1.08,.96,(226,232,228,255),[('r',.04,.04,.96,.13,(92,84,130,255)),('r',.04,.17,.96,.26,(120,196,206,255))]+[('r',.05+.31*(k%3),.31+.32*(k//3),.33+.31*(k%3),.59+.32*(k//3),[(240,240,236,255),(196,214,200,255),(238,232,206,255)][k%3]) for k in range(6)]+[('r',.08+.31*(k%3),.35+.32*(k//3)+.045*i,.30+.31*(k%3)-.03*(i%2),.365+.32*(k//3)+.045*i,grey) for k in range(6) for i in range(5)])
im=Image.new('RGBA',(1024,190),(255,255,255,0));d=ImageDraw.Draw(im)   # price cards on a string: violet head, white below
for i in range(12):
    x=6+i*85.;d.rectangle([x,4,x+66,186],fill=(240,240,246,255));d.rectangle([x,4,x+66,52],fill=PU);[d.rectangle([x+26,66+k*22,x+40,80+k*22],fill=(120,120,150,255)) for k in range(5)]
im.save(T+'ins_dingxiang_cards.png');im=Image.new('RGBA',(1024,190),(255,255,255,0));d=ImageDraw.Draw(im)
for i in range(12):
    x=10+i*85.;c=(236,150,190,255) if i%5 not in(0,3) else (130,214,90,255);d.rectangle([x,4,x+44,180],fill=c);[d.rectangle([x+14,24+k*40,x+30,50+k*40],fill=(90,50,70,255)) for k in range(3+i%2)]
im.save(T+'ins_dingxiang_cards2.png')
# what the back windows show: leaves and branches, soft
N=512;a=noise(N,2,8,.78);b=noise(N,4,9,.9);e=noise(N,1,4);v=np.mgrid[0:N,0:N][0]/N
col=np.dstack([(30+90*b*b+26*e)*.9,66+150*b*b+40*e,14+40*b*b,np.clip((a*.75+e*.5-.40+.10*np.sin(v*3))*5,0,1)*250]);im=Image.fromarray(np.clip(col,0,255).astype('u1'),'RGBA').filter(ImageFilter.GaussianBlur(2.2));d=ImageDraw.Draw(im)
im.save(T+'ins_dingxiang_trees.png')
