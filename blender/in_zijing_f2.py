"""紫荆园二层 基本大伙 (lemon yellow floor), state since Nov 2021.  Facts: research/in_zijing_f2.md (and the common shell in in_zijing_f1.md), photos ref/in_zijing_f2/.
Frame: x east, y north, y=0 is the glass front between the two towers, z=0 the floor (5 m above the terrace); centre of the round front at (0,27.5).
Run with a Python that has pillow and no bpy, this file draws its own textures and signs: python blender/in_zijing_f2.py"""
import os,sys
try:import bpy
except ImportError:
    import numpy as np;from PIL import Image,ImageDraw,ImageFont
    T=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../tex')+'/';N=1024;rg=np.random.default_rng(5)
    def noise(sx,sy):
        fx,fy=np.fft.fftfreq(N)[None]*N,np.fft.fftfreq(N)[:,None]*N;q=np.fft.ifft2(np.fft.fft2(rg.normal(size=(N,N)))*np.exp(-(fx/sx)**2-(fy/sy)**2)).real;return q/q.std()
    def save(n,c,h,r,k):
        c=np.clip(c,0,255).astype('u1');Image.fromarray(c).save(T+f'in_zijing_f2_{n}_c.jpg',quality=93);gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;v=np.dstack([-gx,gy,np.ones_like(h)]);v/=np.linalg.norm(v,axis=2,keepdims=True)
        Image.fromarray(((v*.5+.5)*255).astype('u1')).save(T+f'in_zijing_f2_{n}_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(T+f'in_zijing_f2_{n}_r.jpg',quality=92)
    yy,xx=np.mgrid[0:N,0:N]
    # polished cream tile .8 m, four by four
    p=N//4;e=np.minimum(np.minimum(xx%p,p-1-xx%p),np.minimum(yy%p,p-1-yy%p));j=np.clip((e-1)/1.5,0,1);t=rg.normal(size=(4,4))[yy//p,xx//p]
    save('tile',np.array([232,228,217.])*(1+.007*t+.005*noise(9,7)+.003*noise(60,50))[...,None]*(.93+.07*j)[...,None],j,.13+.25*(1-j)+.012*noise(12,12),.2)
    # glazed white tile .30 x .10 in brick bond, 1.2 m
    bh=N/12;bw=N/4;r_=np.floor(yy/bh);X=(xx+(r_%2)*bw/2)%bw;Y=yy%bh;e=np.minimum(np.minimum(X,bw-X),np.minimum(Y,bh-Y));j=np.clip((e-1.2)/3,0,1);t=rg.normal(size=(12,8))[r_.astype(int),(np.floor((xx+(r_%2)*bw/2)/bw)%4).astype(int)]
    save('brick',np.array([238,235,228.])*(1+.010*t)[...,None]*(.978+.022*j)[...,None],j,.2+.15*(1-j),.45)
    def wood(n,c0,c1,k,rough,vert):
        g=.55*noise(3,70)+.35*noise(6,220)+.5*noise(2,14)*.6+.22*noise(14,430);g=g.T if vert else g;g=g/g.std()
        m=1/(1+np.exp(-g*k))[...,None];save(n,np.array(c0)*(1-m)+np.array(c1)*m,g*.02,rough+.03*g,1.)
    wood('maple',(208,168,110.),(230,197,142.),.9,.36,False);wood('oak',(170,124,68.),(206,160,98.),.8,.48,True)
    # ---- signs
    H='/System/Library/Fonts/Hiragino Sans GB.ttc';A='/System/Library/Fonts/Avenir Next.ttc';h=lambda s:ImageFont.truetype(H,s,index=2);h3=lambda s:ImageFont.truetype(H,s,index=0);a=lambda s,i=0:ImageFont.truetype(A,s,index=i)
    def new(w,q,bg=(0,0,0,0)):im=Image.new('RGBA',(w,q),bg);return im,ImageDraw.Draw(im)
    out=lambda im,n:im.save(T+f'ins_zijing_f2_{n}.png');tx=lambda d,x,y,s,f,c,an='mm':d.text((x,y),s,font=f,fill=c,anchor=an)
    def petal(cx,cy,r,a0,w,l0,l1,lean=0):
        """leaf shape from the root (cx,cy) in direction a0"""
        P=[]
        for sg in(1,-1):
            for i in range(17):
                u=i/16 if sg>0 else 1-i/16;s=l0+(l1-l0)*u;q=sg*w*np.sin(np.pi*u**.8)+lean*u*u;ca,sa=np.cos(a0),np.sin(a0);P.append((cx+r*(s*sa+q*ca),cy-r*(s*ca-q*sa)))
        return P
    def logo(im,cx,cy,r,c):   # bud of two tall petals with a slit, two low leaves outside; drawn four times too large
        q=Image.new('L',(r*16,r*16),0);d=ImageDraw.Draw(q);R=r*4;x0,y0=R*2,R*2
        def bz(P,n=16):   # closed outline of cubic curves
            o=[]
            for i in range(0,len(P)-1,3):
                a,b,c,e=P[i:i+4]
                for k in range(n):t=k/n;u=1-t;o.append(tuple(u*u*u*a[j]+3*u*u*t*b[j]+3*u*t*t*c[j]+t*t*t*e[j] for j in(0,1)))
            return [(x0+R*x,y0+R*y) for x,y in o]
        gap=lambda P:d.line(bz(P),fill=0,width=int(R*.13),joint='curve')
        L=[(-1.04,-.28),(-.74,-.22),(-.42,.2),(-.02,1.02),(-.62,.92),(-1.04,.42),(-1.04,-.28)];d.polygon(bz(L),fill=255);d.polygon(bz([(-x,y) for x,y in L]),fill=255)
        A_=[(-.10,-1.06),(-.62,-.62),(-.92,-.05),(-.06,1.0),(-.22,.45),(-.42,-.05),(.02,-.42),(.10,-.62),(.06,-.86),(-.10,-1.06)];gap(A_);d.polygon(bz(A_),fill=255)
        B_=[(.26,-.92),(.86,-.5),(.92,.2),(.08,1.0),(-.02,.6),(-.18,.1),(.16,-.32),(.30,-.5),(.32,-.72),(.26,-.92)];gap(B_);d.polygon(bz(B_),fill=255)
        q=q.resize((r*4,r*4),Image.LANCZOS);im.paste(Image.new('RGBA',q.size,c),(int(cx-r*2),int(cy-r*2)),q)
    import glob   # round-ended bold face, nearest to the canteen's own
    YT=(glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Yuanti.ttc') or [None])[0]
    def yt(s):
        for i in range(12):
            try:f=ImageFont.truetype(YT,s,index=i)
            except Exception:break
            if f.getname()==('Yuanti SC','Bold'):return f
        return h(s)
    ar_=lambda s:ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf',s)
    W=(255,255,255,255);G=(76,146,84,255);K=(62,62,64,255);Y=(236,172,24,255)
    for i,(c,e) in enumerate([('涮羊肉','Instant-boiled Mutton'),('小铁板','Skillet Stir-Fry'),('精品菜','Traditional Stir-fries'),('名厨推荐',"Chef's Recommendation"),('中式炒菜','Chinese Stir-fries'),('中式主食','Chinese Staple Food'),('水吧','Soft Drinks')]):
        im,d=new(1024,256);[tx(d,512+(k-(len(c)-1)/2)*150,88,q,yt(138),W) for k,q in enumerate(c)];f=ar_(58);w=int(d.textlength(e,font=f));t=Image.new('RGBA',(w+8,80));ImageDraw.Draw(t).text((4,40),e,font=f,fill=W,anchor='lm',stroke_width=1,stroke_fill=W);t=t.resize((int(w*1.08),80),Image.LANCZOS);im.alpha_composite(t,(512-t.width//2,172));out(im,f'name{i}')
    for n,c in(('zjw',W),('zjy',(238,190,30,255))):
        im,d=new(1024,256);x=30
        for q in 'ZIJING':
            f=a(236,0);w=d.textlength(q,font=f);d.text((x,128),q,font=f,fill=c,anchor='lm');x+=w+30
        im=im.crop((0,0,x,256)).resize((1024,256));im.rotate(90,expand=True).save(T+f'ins_zijing_f2_{n}.png')
    im,d=new(1024,80,(172,184,184,240))
    for i in range(4):x=128+i*256-70;logo(im,x,41,27,W);[tx(d,x+42+k*34,32,q,h(27),W,'lm') for k,q in enumerate('紫荆园')];[tx(d,x+47+k*10.2,58,q,a(13,2),W) for k,q in enumerate('ZIJINGYUAN')]
    out(im,'band')
    im,d=new(512,256,(10,22,14,255));g=(120,255,150,255);tx(d,130,92,'安全出口',h(56),g);tx(d,130,166,'EXIT',a(52,0),g);d.rectangle((262,40,392,216),fill=g);k=(10,22,14,255)
    d.ellipse((316,56,344,84),fill=k);d.line((330,92,322,140),fill=k,width=24);d.line((326,100,296,120),fill=k,width=11);d.line((334,100,362,122),fill=k,width=11);d.line((322,140,352,164,344,204),fill=k,width=13);d.line((320,140,300,170,276,176),fill=k,width=13);d.line((410,128,486,128),fill=g,width=14);d.polygon([(500,128),(464,96),(464,160)],fill=g);out(im,'exit')
    im,d=new(1024,250,(247,246,240,255));tx(d,78,138,'2',a(170,5),K);tx(d,150,84,'F',a(66,5),K);d.line((230,0,150,250),fill=Y,width=6)
    ar=lambda x,s:(d.line((x-s*48,125,x+s*48,125),fill=K,width=9),d.line((x+s*12,82,x+s*50,125,x+s*12,168),fill=K,width=9));ar(270,-1);ar(950,1)
    def st(x,esc):
        d.rounded_rectangle((x-46,40,x+46,140),8,fill=Y)
        if esc:d.line((x-34,120,x-14,120,x+16,84,x+34,84),fill=W,width=8);d.ellipse((x-14,52,x+2,68),fill=W);d.line((x-6,74,x-2,100),fill=W,width=8)
        else:
            q=[(x-34,124)]
            for i in range(4):q+=[(x-34+i*17,124-i*20),(x-17+i*17,124-i*20)]
            d.line(q,fill=W,width=7)
        tx(d,x,166,'电动扶梯' if esc else '楼梯',h(25),K);tx(d,x,196,'Escalator' if esc else 'Stairs',a(21,5),K)
    st(380,0);st(716,0);st(828,1)
    for i in range(2):
        for k in range(2):x,y=476+i*88,40+k*88;d.rectangle((x,y,x+76,y+76),outline=Y,width=4)
    d.rectangle((492,64,526,86),fill=Y);d.line((572,98,630,58),fill=Y,width=6);d.line((582,84,622,84),fill=Y,width=7);[(d.ellipse((x-6,138,x+6,150),fill=Y),d.line((x,154,x,190),fill=Y,width=12)) for x in(500,530)];[d.arc((602-r,150-r+20,602+r,150+r+20),225,315,fill=Y,width=6) for r in(12,24,36)];tx(d,602,190,'Wi-Fi',a(20,0),Y);out(im,'hang')
    im,d=new(1024,214,(238,236,228,255))
    for x,r,c,e in((66,54,'告别浪费','Goodbye waste'),(948,64,'珍惜食物','Cherish food')):d.ellipse((x-r,107-r,x+r,107+r),fill=G);tx(d,x,97,c,h(int(r*.42)),W);tx(d,x,124,e,a(int(r*.24),2),W)
    d.line((160,132,262,132),fill=G,width=4);d.pieslice((184,62,238,126),0,180,fill=G);d.rectangle((188,72,234,80),fill=G);d.line((170,66,170,126),fill=G,width=4);d.line((248,60,248,126),fill=G,width=3);d.line((212,144,212,172),fill=G,width=4);d.line((200,160,212,173,224,160),fill=G,width=4)
    tx(d,574,86,'请把托盘放到这里，谢谢!',h3(54),G);tx(d,574,140,'Please leave your tray here, thank you!',a(35,5),G);out(im,'tray')
    im,d=new(256,214,(238,236,228,255));tx(d,128,66,'光盘行动',h3(42),G);tx(d,128,116,'从我做起',h3(42),G);tx(d,128,158,'Clean Plate Campaign',a(18,5),G);tx(d,128,180,'Starts From Me',a(18,5),G);out(im,'tray2')
    im,d=new(700,600,(244,243,240,255));d.ellipse((212,34,488,310),fill=(240,176,30,255));d.ellipse((222,44,478,300),fill=(250,249,246,255));d.ellipse((234,56,466,288),fill=(240,176,30,255));d.ellipse((300,92,346,160),fill=W);d.line((323,150,323,250),fill=W,width=13);d.line((376,96,376,252),fill=W,width=6);d.line((390,96,390,252),fill=W,width=6)
    tx(d,350,362,'餐具已消毒，请放心使用。',h3(29),K);tx(d,350,398,'Disinfected tableware for your use.',a(23,5),K);tx(d,350,468,'请在此按需取用餐具',h3(60),K);tx(d,350,532,'Please pick up your cutlery here',a(37,5),K);out(im,'cutlery')
    print('drawn');sys.exit()
from inkit import *
import random
hx=lambda h:tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in(0,2,4)])
TI,BR,MA,OA=('in_zijing_f2_'+q for q in('tile','brick','maple','oak'))
kit.SIZE.update({TI:3.2,BR:1.2,MA:1.2,OA:1.2})
PLAIN.update(zj2_white=(hx('F1EEE5'),.55,0),zj2_ceil=(hx('F8F6F0'),.85,0),zj2_duct=(hx('F5F3EC'),.6,0),zj2_col=(hx('F2F1EC'),.3,0),zj2_yel=((.83,.55,.0),.36,0),zj2_seat=((.86,.55,.001),.40,0),zj2_wseat=(hx('EFEEEA'),.38,0),zj2_top=(hx('F0EEE8'),.22,0),zj2_blk=(hx('1B1D20'),.42,.1),zj2_frame=(hx('15181A'),.35,.2),
  zj2_stone=(hx('8F8B84'),.45,0),zj2_corian=(hx('F0EEE9'),.18,0),zj2_strip=(hx('A3A29C'),.2,0),zj2_ss=(hx('B9BABA'),.28,.85),zj2_ssd=(hx('9BA09F'),.4,.15),zj2_pan=(hx('4A4C4D'),.35,.7),zj2_dark=(hx('16171A'),.9,0),zj2_screen=(hx('0B0C0E'),.18,0),zj2_amber=(hx('CE8210'),.35,0),zj2_lwhite=(hx('EDEBE5'),.4,0),zj2_neck=(hx('C39A62'),.5,0),
  zj2_clad=(hx('ABA79C'),.32,.35),zj2_hood=(hx('A7B5B4'),.12,.15),zj2_joint=(hx('3C3B39'),.5,.3),zj2_leaf=(hx('3F8A2B'),.45,0),zj2_leaf2=(hx('62A83C'),.45,0),zj2_soil=(hx('1C2A14'),.95,0),zj2_plate=(hx('6F7172'),.45,.6),zj2_step=(hx('35373A'),.5,.4),zj2_green=(hx('4C9254'),.5,0),zj2_brown=(hx('6B584C'),.5,0),zj2_stoolw=(hx('C99A5C'),.45,0),zj2_kglass=(hx('8FC0D6'),.08,0),zj2_grille=(hx('9A9891'),.6,0),zj2_red=(hx('C22A20'),.5,0),zj2_blind=(hx('D7D5CC'),.7,0),zj2_slab=(hx('DAD7CB'),.9,0),zj2_o1=(hx('DCDADB'),.9,0),zj2_o2=(hx('B9BCC4'),.9,0),zj2_o3=(hx('6E7888'),.3,0),zj2_o4=(hx('EFEFEF'),.8,0),zj2_o5=(hx('8E9A8A'),.95,0),zj2_o6=(hx('A9C6D2'),.5,0))
EMIT.update(in_sky=((.80,.90,1.),2.6),zj2_led=((1,.97,.92),9.),zj2_down=((1,.95,.86),9.),zj2_dome=((1,.96,.88),6.),zj2_lcd=((.35,.62,.45),.8))
C=(0,27.5);RW=28.75;rad=math.radians
def P(r,t):return (r*math.sin(rad(t)),27.5-r*math.cos(rad(t)))
def hw(y,r=28.5):return r if y>=27.5 else math.sqrt(max(0,r*r-(27.5-y)**2))
# ================================================================== furniture
def grid(b,F,nu,nv,m,smooth=True,flip=False):
    for i in range(nu):
        for j in range(nv):
            q=[F(i/nu,j/nv),F((i+1)/nu,j/nv),F((i+1)/nu,(j+1)/nv),F(i/nu,(j+1)/nv)];b.face(q[::-1] if flip else q,m,smooth=smooth)
def shell(b,prof,half,m,t=.008,bow=.03):
    """moulded seat: prof [(y,z,half width)] from the front lip over the seat up the back; two skins and a rim"""
    n=len(prof)-1;U=[-1,-.93,-.6,0,.6,.93,1]
    def F(i,j,o):
        y,z,w=prof[j];a=prof[max(0,j-1)];c=prof[min(n,j+1)];ty,tz=c[0]-a[0],c[1]-a[1];l=math.hypot(ty,tz) or 1;u=U[i];d=o+bow*u*u;return (u*w,y-tz/l*d,z+ty/l*d)
    for j in range(n):
        for i in range(6):
            b.face([F(i,j,0),F(i+1,j,0),F(i+1,j+1,0),F(i,j+1,0)],m,smooth=True);b.face([F(i,j,-t),F(i,j+1,-t),F(i+1,j+1,-t),F(i+1,j,-t)],m,smooth=True)
    R=[(i,0) for i in range(7)]+[(6,j) for j in range(1,n+1)]+[(i,n) for i in range(5,-1,-1)]+[(0,j) for j in range(n-1,0,-1)]
    for a,c in zip(R,R[1:]+R[:1]):b.face([F(*a,-t),F(*c,-t),F(*c,0),F(*a,0)],m)
def unit(m):
    b=B('unit')
    b.box(-.6,.6,-.325,.325,.715,.738,MA,'t');b.box(-.6,.6,-.325,.325,.738,.745,'zj2_top','b')
    k='zj2_blk'
    for x in(-.3,.3):
        b.box(x-.025,x+.025,-.025,.025,.28,.69,k,'tb');b.box(x-.03,x+.03,-.27,.27,.69,.715,k,'t');b.box(x-.022,x+.022,-.7,.7,.335,.385,k)
        b.lathe([(.075,0),(.028,.29)],k,10,x,0)
    for s in(-1,1):
        b.box(-.42,.42,s*.66-.03,s*.66+.03,.33,.392,k)
        for x in(-.36,.36):b.lathe([(.088,0),(.036,.33)],k,12,x,s*.66)
        for x in(-.3,.3):
            with b.at(x,s*.62,0,180 if s>0 else 0):
                # local: the sitter looks to +y
                b.box(-.10,.10,-.12,.10,.392,.418,k,'tb')
                shell(b,[(.215,.418,.175),(.205,.436,.205),(.10,.437,.215),(-.06,.425,.215),(-.155,.437,.212),(-.20,.485,.208),(-.222,.57,.205),(-.245,.70,.200),(-.262,.79,.185),(-.266,.815,.155)],0,m)
    for x in(-.52,.52):b.tube((x,.22,.715),(x,.22,.665),.004,k,4);b.tube((x,.22,.665),(x,.25,.655),.004,k,4)
    return b.build()
def unit_y():return unit('zj2_seat')
def unit_w():return unit('zj2_wseat')
def hitable():
    b=B('hi');k='zj2_blk'
    for x0,x1 in((-1.4,-.002),(.002,1.4)):
        b.box(x0,x1,-.4,.4,.935,1.05,MA);
        for x in(x0+.005,x1-.065):
            for y in(-.395,.335):b.box(x,x+.06,y,y+.06,0,.88,k,'tb')
            b.box(x+.005,x+.055,-.335,.335,.2,.25,k,'sn')
        b.box(x0+.005,x1-.005,-.395,.395,.88,.935,k,'t')
        b.box(x0+.065,x1-.065,-.025,.025,.2,.25,k,'we')
    return b.build()
def bstool(m):
    """one-piece plastic bar stool: the hind legs run up into the sides of the low bowed back; the sitter looks to +y"""
    b=B('bs')
    def leg(Q):   # Q: (x,y,z,half x,half y) from the floor up
        for (x0,y0,z0,a0,c0),(x1,y1,z1,a1,c1) in zip(Q,Q[1:]):
            q0=[(x0-a0,y0-c0),(x0+a0,y0-c0),(x0+a0,y0+c0),(x0-a0,y0+c0)];q1=[(x1-a1,y1-c1),(x1+a1,y1-c1),(x1+a1,y1+c1),(x1-a1,y1+c1)]
            for i in range(4):j=(i+1)%4;b.face([(*q0[i],z0),(*q0[j],z0),(*q1[j],z1),(*q1[i],z1)],m)
    for s in(-1,1):
        leg([(s*.222,-.242,0,.015,.017),(s*.198,-.196,.60,.023,.024),(s*.187,-.186,.69,.028,.019),(s*.184,-.212,.80,.028,.012)])
        leg([(s*.212,.215,0,.014,.015),(s*.180,.180,.648,.023,.022)])
    for z,y in((.24,-.226),(.24,.202)):x=.207;b.box(-x,x,y-.010,y+.010,z,z+.028,m,'we')
    for s in(-1,1):x=s*.208;b.box(x-.010,x+.010,-.22,.20,.19,.218,m,'sn')
    # seat: thin shell with rolled edge, a little hollow
    S=[(-.214,-.15),(-.19,-.19),(.19,-.19),(.214,-.15),(.206,.17),(.196,.198),(.165,.212),(-.165,.212),(-.196,.198),(-.206,.17)];S2=[(x*.93,y*.93) for x,y in S];n=len(S);z0=.632
    b.face([(x,y,z0) for x,y in S[::-1]],m)
    for i in range(n):
        j=(i+1)%n;b.face([(*S[i],z0),(*S[j],z0),(*S[j],.668),(*S[i],.668)],m,smooth=True);b.face([(*S[i],.668),(*S[j],.668),(*S2[j],.682),(*S2[i],.682)],m,smooth=True);b.face([(*S2[i],.682),(*S2[j],.682),(0,.0,.668)],m,smooth=True)
    # back: two bowed skins, wide round corners above, arched lower edge between the legs
    def F2(u,v,o):
        u=u*2-1;u=math.copysign(1-(1-abs(u))**1.7,u);lo=.668;top=.985-.030*abs(u)**7;z=lo+(top-lo)*v;w=.216-.010*v-.012*max(0,(v-.8)/.2)**2;return (u*w,-.193-.062*v+.018*u*u-o*(1-.35*v),z)
    n,k=12,5
    for o in(0,.026):grid(b,lambda u,v:F2(u,v,o),n,k,m,flip=not o)
    for j in range(k):
        for u in(0,1):q=[F2(u,j/k,0),F2(u,j/k,.026),F2(u,(j+1)/k,.026),F2(u,(j+1)/k,0)];b.face(q if u else q[::-1],m)
    for i in range(n):
        b.face([F2(i/n,1,0),F2((i+1)/n,1,0),F2((i+1)/n,1,.026),F2(i/n,1,.026)],m,smooth=True);b.face([F2(i/n,0,0),F2(i/n,0,.026),F2((i+1)/n,0,.026),F2((i+1)/n,0,0)],m)
    return b.build()
def bstool_y():return bstool('zj2_seat')
def bstool_w():return bstool('zj2_wseat')
def rstool():
    b=B('rs');b.lathe([(0,.6),(.15,.6),(.165,.61),(.165,.63),(.155,.64),(0,.64)],'zj2_wseat',18)
    for i in range(4):
        a=rad(45+90*i);c,s=math.cos(a),math.sin(a);b.tube((.19*c,.19*s,0),(.105*c,.105*s,.6),.015,'zj2_stoolw',7,.018)
    b.lathe([(.155,.2),(.185,.2),(.185,.215),(.155,.215),(.155,.2)],'zj2_wseat',16);return b.build()
def pend(m,r=.21):
    """z=0 is the rim"""
    b=B('pd');k=r/.21;b.lathe([(.21*k,0),(.213*k,.03*k),(.208*k,.075*k),(.185*k,.115*k),(.14*k,.14*k),(.06*k,.155*k),(.024*k,.165*k),(.02*k,.2*k)],m,24);b.lathe([(0,.10*k),(.15*k,.085*k),(.197*k,.05*k),(.207*k,0)],'zj2_dome',24)
    b.cyl(.013,.2*k,.2*k+.1,'zj2_neck',seg=8);return b.build()
def pend_y():return pend('zj2_amber')
def pend_w():return pend('zj2_lwhite')
def pend_s():return pend('zj2_lwhite',.15)
def led():
    """1.2 m along x, z=0 the light face"""
    b=B('led');b.box(-.6,.6,-.04,.04,0,.075,'zj2_lwhite','b');b.face([(-.6,-.04,0),(-.6,.04,0),(.6,.04,0),(.6,-.04,0)],'zj2_led')
    return b.build()
def cylp():
    b=B('cy');b.lathe([(.06,0),(.06,.22),(0,.22)],'zj2_lwhite',14);b.lathe([(0,.012),(.052,.012),(.06,0)],'zj2_down',14);return b.build()
def pothos():
    """1 m of plants, z=0 the rim of the box"""
    b=B('po');r=random.Random(7);b.box(-.5,.5,-.11,.11,-.02,.09,'zj2_soil','bwe')
    for i in range(150):
        x=r.uniform(-.5,.5);y=r.uniform(-.13,.13);z=r.uniform(.05,.2);L=r.uniform(.09,.15);w=L*.42;out=math.atan2(y,.02 if x<0 else .02);h=rad(90 if y>0 else -90)+r.uniform(-1.4,1.4);t=r.uniform(-.75,.6);dx,dy=math.cos(h),math.sin(h);ct,st=math.cos(t),math.sin(t)
        Q=lambda s,u,d=0:(x+dx*s*ct-dy*u,y+dy*s*ct+dx*u,z+s*st-d);a=Q(0,0);c=Q(L*.5,0,-.004);e=Q(L,0,.018);m='zj2_leaf' if r.random()<.62 else 'zj2_leaf2'
        for sg in(1,-1):
            p=Q(L*.18,sg*w*.85,-.012);q=Q(L*.6,sg*w*.8,-.006);b.face([a,p,c] if sg<0 else [a,c,p],m);b.face([p,q,c] if sg<0 else [p,c,q],m);b.face([q,e,c] if sg<0 else [q,c,e],m)
    return b.build()
def scale_():
    b=B('sc');b.box(-.13,.13,-.07,.09,0,.05,'zj2_ss','b')
    b.face([(-.12,-.07,.05),(.12,-.07,.05),(.12,-.02,.18),(-.12,-.02,.18)],'zj2_ss');b.face([(.12,.07,.05),(-.12,.07,.05),(-.12,-.02,.18),(.12,-.02,.18)],'zj2_ss')
    for s in(-1,1):b.face([(s*.12,-.07,.05),(s*.12,.07,.05),(s*.12,-.02,.18)],'zj2_ss')
    b.face([(-.10,-.0668,.07),(.05,-.0668,.07),(.05,-.0318,.162),(-.10,-.0318,.162)],'zj2_screen');b.face([(-.09,-.0635,.10),(.04,-.0635,.10),(.04,-.0465,.145),(-.09,-.0465,.145)],'zj2_lcd');b.face([(.06,-.0668,.07),(.11,-.0668,.07),(.11,-.0318,.162),(.06,-.0318,.162)],'blue');return b.build()
def exits(b):
    b.box(-.18,.18,-.02,.02,0,.17,'zj2_dark')
    for y,s in((-.022,1),(.022,-1)):b.face([(-.175*s,y,.005),(.175*s,y,.005),(.175*s,y,.165),(-.175*s,y,.165)],'ins_zijing_f2_exit',[(0,0),(1,0),(1,1),(0,1)])
    for x in(-.12,.12):b.box(x-.004,x+.004,-.004,.004,.17,1.3,'steel','tb')
def balu():
    """1 m of steel railing along x, close bars; rail_: open field"""
    b=B('ba');b.box(-.5,.5,-.022,.022,1.02,1.06,'zj2_ss','we');b.box(-.5,.5,-.012,.012,.12,.145,'zj2_ss','we');b.box(-.022,.022,-.022,.022,0,1.02,'zj2_ss','tb')
    for i in range(8):x=-.4375+i*.125;b.box(x-.007,x+.007,-.007,.007,.145,1.02,'zj2_ss','tb')
    return b.build()
def rail_():
    b=B('rl');b.box(-.5,.5,-.022,.022,1.02,1.06,'zj2_ss','we');b.box(-.022,.022,-.022,.022,0,1.02,'zj2_ss','tb')
    for z in(.3,.62):b.box(-.5,.5,-.01,.01,z,z+.02,'zj2_ss','we')
    return b.build()
def slat(b):
    """one slat of the screen, floor to ceiling"""
    b.box(-.03,.03,-.06,.06,0,3.05,OA,'tb')
def grille(b):
    b.box(-.3,.3,-.3,.3,0,.03,'zj2_duct','tb')
    for k in range(5):
        r=.3-k*.055;q=r-.035;z=.0+.004*k
        for a in range(4):
            with b.at(0,0,0,90*a):b.face([(-r,-r,0),(-q,-q,.02),(q,-q,.02),(r,-r,0)],'zj2_duct');b.face([(-q,-q,.02),(-q+.02,-q+.02,.02),(q-.02,-q+.02,.02),(q,-q,.02)],'zj2_joint')
    b.face([(-.05,-.05,.01),(-.05,.05,.01),(.05,.05,.01),(.05,-.05,.01)],'zj2_duct')
def tv(b):
    """hangs from z=0, screen leans to -y"""
    for x in(-.2,.2):b.box(x-.015,x+.015,.0,.03,-.25,.15,'zj2_blk','t')
    b.push(Matrix.Translation((0,0,-.22))@Matrix.Rotation(rad(-22),4,'X'));b.box(-.5,.5,-.03,.03,-.58,0,'zj2_blk','s');b.face([(-.5,-.03,-.58),(.5,-.03,-.58),(.5,-.03,0),(-.5,-.03,0)],'zj2_screen');b.pop()
def dorm():
    """one bay of the dormitory across the road, scale about 1:2.2; origin at the foot of the wall, the front looks to +y"""
    b=B('dorm');w=1.45;y=-.55
    b.face([(-w,1.9,0),(w,1.9,0),(w,y,0),(-w,y,0)][::-1],'zj2_o5')
    for k in range(7):
        z=1.38*k;o=lambda x0,x1,z0,z1,q,m:b.face([(x1,q,z+z0),(x0,q,z+z0),(x0,q,z+z1),(x1,q,z+z1)],m)
        # recessed balcony strip on one side, plain wall with a window on the other
        o(-w,-.12,0,1.38,y-.5,'zj2_o2');b.face([(-.12,y,z),(-.12,y-.5,z),(-.12,y-.5,z+1.38),(-.12,y,z+1.38)],'zj2_o1')
        b.box(-w,-.12,y-.5,y,z,z+.10,'zj2_o1','we');b.box(-w,-.12,y-.03,y,z+.10,z+.50,'zj2_o4','web')
        o(-1.25,-.72,.12,1.05,y-.49,'zj2_o3');o(-.62,-.30,.45,1.05,y-.49,'zj2_o3')
        o(-.12,w,0,1.38,y,'zj2_o1');b.box(.28,1.02,y,y+.03,z+.42,z+1.12,'zj2_o4','');o(.31,.64,.46,1.08,y+.034,'zj2_o3');o(.67,.99,.46,1.08,y+.034,'zj2_o3');b.box(1.08,1.36,y,y+.16,z+.28,z+.46,'zj2_o4','')
    return b.build()
ITEMS=dict(dorm=dorm,unit_y=unit_y,unit_w=unit_w,hitable=hitable,bstool_y=bstool_y,bstool_w=bstool_w,rstool=rstool,pend_y=pend_y,pend_w=pend_w,pend_s=pend_s,led=led,cylp=cylp,pothos=pothos,scale=scale_,balu=balu,rail=rail_)
UV=[(0,0),(1,0),(1,1),(0,1)]
def sign(b,n,x0,x1,z0,z1,y):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],'ins_zijing_f2_'+n,UV)      # faces -y
def hole(b,X0,X1,Y0,Y1,z,m,holes=(),up=True):
    """horizontal plane with rectangular holes, cut in strips"""
    xs=sorted({X0,X1,*[q for h in holes for q in h[:2]]});ys=sorted({Y0,Y1,*[q for h in holes for q in h[2:]]})
    for y0,y1 in zip(ys,ys[1:]):
        run=None
        for x0,x1 in list(zip(xs,xs[1:]))+[(None,None)]:
            ok=x0 is not None and not any(h[0]<=x0 and x1<=h[1] and h[2]<=y0 and y1<=h[3] for h in holes)
            if ok:run=(run[0] if run else x0,x1)
            elif run:q=[(run[0],y0,z),(run[1],y0,z),(run[1],y1,z),(run[0],y1,z)];b.face(q if up else q[::-1],m);run=None
def rcol(b,x,y,w,z0,z1,m,r=.09,n=3):
    h=w/2;L=[]
    for cx,cy,a0 in((h-r,h-r,0),(-h+r,h-r,90),(-h+r,-h+r,180),(h-r,-h+r,270)):L+=[(x+cx+r*math.cos(rad(a0+90*i/n)),y+cy+r*math.sin(rad(a0+90*i/n))) for i in range(n+1)]
    b.prism(L,z0,z1,m)
# ================================================================== escalator
TN=math.tan(rad(35))
def escalator(b,xc,d,yc,z,steps=True,stop=None):
    """xc: comb plate at the foot, d: +1 rises to +x; rise 5.0. Clad truss, steps, glass, black hand rails"""
    X=lambda s:xc+d*s;S0,S1=.62,.62+5/TN;SE=S1+.62;A,Z=-1.32,SE+1.32
    H=lambda s:max(0,min(5,(s-S0)*TN));bot=[(Z,4.2),(S1+.28,4.2),(S0+.55,-.7),(A,-.7)]
    for sg in(-1,1):
        y=yc+sg*.85;top=[(A,.2),(S0,.2),(S1,5.2),(Z,5.2)]
        q=[(X(s),y,z+h) for s,h in top+bot];b.fill(q,'zj2_clad')
        for s in(2.4,4.6,6.8,9.0):h0,h1=H(s)+.2,max(-.7,(s-S0-.55)*TN-.7);b.box(X(s)-.006,X(s)+.006,y,y+sg*.004,z+h1+.02,z+h0-.02,'zj2_joint','tb')
        # deck and inner skirt
        for (s0,h0),(s1,h1) in zip(top,top[1:]):
            b.face([(X(s0),y,z+h0),(X(s1),y,z+h1),(X(s1),yc+sg*.52,z+h1),(X(s0),yc+sg*.52,z+h0)],'zj2_ss');b.face([(X(s0),yc+sg*.52,z+h0-.3),(X(s1),yc+sg*.52,z+h1-.3),(X(s1),yc+sg*.52,z+h1),(X(s0),yc+sg*.52,z+h0)],'zj2_ssd')
        # glass and rail
        rail=[(-.62+.40*math.cos(a)-.0,.56+.40*math.sin(a)) for a in [rad(q) for q in(262,235,205,180,155,130,108,90)]]
        low=[(-.62,.96)]+[(S0-.35,.96),(S0+.1,1.0),(S0+.5,1.0+.5*TN-.06)];up=[(S1-.5,5.96-.5*TN+.06+.0),(S1-.1,5.90),(S1+.35,5.96),(SE+.62,5.96)]
        end=[(SE+.62+.40*math.cos(a),5.56+.40*math.sin(a)) for a in [rad(q) for q in(72,50,25,0,-25,-55,-82)]];R=rail+low[1:]+up+end;yr=yc+sg*.68
        for p,q in zip(R,R[1:]):b.tube((X(p[0]),yr,z+p[1]),(X(q[0]),yr,z+q[1]),.034,'zj2_blk',8)
        F=[p for p in rail[2:]]+low[1:]+up+end[:-2]
        for p,q in zip(F,F[1:]):
            g=lambda s:H(min(max(s,A),Z))+.2 if s<S1 else 5.2
            if abs(p[0]-q[0])>.02:b.face([(X(p[0]),yr,z+g(p[0])),(X(q[0]),yr,z+g(q[0])),(X(q[0]),yr,z+q[1]),(X(p[0]),yr,z+p[1])],'in_glass')
    for s in(A,Z):  # ends of the side boxes
        h=0 if s<0 else 5
        for sg in(-1,1):b.face([(X(s),yc+sg*.52,z+h),(X(s),yc+sg*.85,z+h),(X(s),yc+sg*.85,z+h+.2),(X(s),yc+sg*.52,z+h+.2)],'zj2_ss')
    b.fill([(X(s),yc-.85,z+h) for s,h in((S0+.55,-.7),(S1+.28,4.2))]+[(X(s),yc+.85,z+h) for s,h in((S1+.28,4.2),(S0+.55,-.7))],'zj2_clad');b.face([(X(S1+.28),yc-.85,z+4.2),(X(Z),yc-.85,z+4.2),(X(Z),yc+.85,z+4.2),(X(S1+.28),yc+.85,z+4.2)],'zj2_clad')
    # plates and steps (rise .25, so that nobody walks up out of the room)
    pl=lambda s0,s1,h,m:b.face([(X(s0),yc-.52,z+h),(X(s1),yc-.52,z+h),(X(s1),yc+.52,z+h),(X(s0),yc+.52,z+h)],m)
    pl(A,0,.004,'zj2_plate');pl(0,S0,.004,'zj2_step');n=20;run=(S1-S0)/n
    for i in range(n):
        s=S0+i*run;h=.25*(i+1);b.face([(X(s),yc-.52,z+h-.25),(X(s),yc+.52,z+h-.25),(X(s),yc+.52,z+h),(X(s),yc-.52,z+h)],'zj2_step');pl(s,s+run,h,'zj2_step');b.box(X(s),X(s)+d*.02,yc-.5,yc+.5,z+h,z+h+.004,'yellow','bnwe') if i in(0,n-1) else None
    pl(S1,SE,5.004,'zj2_step');pl(SE,Z,5.004,'zj2_plate')
YS,YN=9.72,11.62;XF,XG=5.47,-4.1                                                                 # lanes of the escalator pair, foot of the flights
# ================================================================== counters
CX0,CX1,CF=-20.9,20.,33.4;YB,YE=CF+2.5,CF-3.1                                          # counter: ends, front; kitchen wall; wall of the north-east corner
def niche(b,x0,x1,L):
    """front of the counter with lit tray niches L=[(xa,xb)], facing -y at y=0"""
    xs=x0;W='zj2_corian'
    for a,c in L:
        b.face([(xs,0,.08),(a,0,.08),(a,0,.86),(xs,0,.86)],W);b.face([(a,0,.08),(c,0,.08),(c,0,.27),(a,0,.27)],W);b.face([(a,0,.68),(c,0,.68),(c,0,.86),(a,0,.86)],W)
        b.face([(a,.34,.27),(c,.34,.27),(c,.34,.68),(a,.34,.68)],W);b.face([(a,0,.27),(c,0,.27),(c,.34,.27),(a,.34,.27)],W);b.face([(a,0,.68),(a,.34,.68),(c,.34,.68),(c,0,.68)],W);b.face([(a,0,.27),(a,.34,.27),(a,.34,.68),(a,0,.68)],W);b.face([(c,.34,.27),(c,0,.27),(c,0,.68),(c,.34,.68)],W)
        xs=c
    b.face([(xs,0,.08),(x1,0,.08),(x1,0,.86),(xs,0,.86)],W);b.face([(x0,.05,0),(x1,.05,0),(x1,.05,.08),(x0,.05,.08)],'zj2_stone');b.face([(x0,0,.08),(x0,.05,.08),(x1,.05,.08),(x1,0,.08)],W)
def glassshelf(b,x0,x1,R,put=None):
    n=max(1,round((x1-x0)/2.35));w=(x1-x0)/n
    b.box(x0,x1,.42,.80,1.29,1.302,'in_glass');b.box(x0,x1,.40,.425,1.275,1.315,'zj2_ss');b.box(x0,x1,.60,.63,1.245,1.288,'zj2_ss','we')
    for i in range(n+1):
        x=min(max(x0+i*w,x0+.04),x1-.04);b.box(x-.03,x+.03,.55,.68,.9,1.288,'zj2_ss','tb');b.box(x-.05,x+.05,.50,.73,1.303,1.32,'zj2_ss')
def sdoor(b,x,y,w=1.5,h=2.12):
    """stainless double door, both leaves with a narrow window, facing -y"""
    b.box(x-w/2-.07,x+w/2+.07,y-.05,y,0,h+.07,'zj2_ss','bn');
    for s in(-1,1):
        a,c=(x-w/2,x-.006) if s<0 else (x+.006,x+w/2);b.box(a,c,y-.075,y-.05,.02,h,'zj2_ss','bn');m=(a+c)/2;b.box(m-.13,m+.13,y-.082,y-.075,1.15,1.78,'zj2_blk','n');b.face([(m-.095,y-.084,1.19),(m+.095,y-.084,1.19),(m+.095,y-.084,1.74),(m-.095,y-.084,1.74)],'zj2_kglass')
        b.tube((x+s*.08,y-.12,1.0),(x+s*.22,y-.12,.98),.011,'zj2_ss',6);b.box(m-.12,m+.18,y-.13,y-.075,h-.13,h-.07,'zj2_ssd','')
def door(b,x,y,w=.95,h=2.1,two=False,m='zj2_blind'):
    """painted door in a wall facing -y"""
    W=w*(2 if two else 1);b.box(x-W/2-.06,x+W/2+.06,y-.03,y,0,h+.06,'zj2_white','bn');
    for i in range(2 if two else 1):
        a=x-W/2+i*w;b.box(a+.004,a+w-.004,y-.045,y-.03,.01,h,m,'bn');s=a+w-.1 if i==0 else a+.1;b.tube((s,y-.09,1.02),(s+(-.12 if i==0 else .12),y-.09,1.02),.011,'zj2_ss',6);b.box(s-.02,s+.02,y-.09,y-.045,.98,1.06,'zj2_ss')
    if two:sign(b,'exit',x-.2,x+.2,h+.14,h+.34,y-.006)
# ================================================================== the room
def fix(b,f,x,y,z,rot=0):
    with b.at(x,y,z,rot):f(b)
def hang(R,b,n,x,y,z):
    """a lamp with its cables up to the slab"""
    R.put(n,x,y,z);t=dict(led=.075,cylp=.22,pend_s=.243).get(n,.3)
    for u in((-.5,.5) if n=='led' else (0,)):b.box(x+u-.0025,x+u+.0025,y-.0025,y+.0025,z+t,4.6,'steel','tb')
FLO=(0,);SOFF=2.95
def build():
    R=Room('zijing_f2','紫荆园二层',spawn=(-5.2,9.75,0,308));rn=random.Random(3)
    b=B('shell');W='zj2_white'
    # ---------------------------------------------------------------- floor, slab
    wells=[(-2.9,3.05,YS-.85,YS+.85),(XG+2.45,XG+8.37,YN-.85,YN+.85)];hole(b,-29.4,29.4,-.1,38,0,TI,wells);hole(b,-29.4,29.4,-.1,29.5,4.6,'zj2_slab',[(-8.1,8.1,-.1,13.0)],False)
    hole(b,-29.4,29.4,29.5,33.6,4.58,'zj2_dark',(),False)
    for x0,x1,y0,y1 in wells:   # edge of the slab
        for q in([(x0,y0),(x1,y0)],[(x1,y0),(x1,y1)],[(x1,y1),(x0,y1)],[(x0,y1),(x0,y0)]):b.face([(*q[1],-1.),(*q[0],-1.),(*q[0],0),(*q[1],0)],W)
        for y in(y0,y1):b.box(x0,x1,y-.03,y+.03,0,.012,'zj2_ss','b')
    # floor below and shaft above
    b.face([(-9,6.8,-5),(9,6.8,-5),(9,14,-5),(-9,14,-5)],TI)
    for q in([(-9,14),(9,14)],[(9,6.8),(-9,6.8)],[(-9,6.8),(-9,14)],[(9,14),(9,6.8)]):b.face([(*q[0],-5),(*q[1],-5),(*q[1],-1),(*q[0],-1)],W)
    hole(b,-9,9,6.8,14,-1.0,W,wells,False);UPH=(-5.6,6.95,7.85,12.86);u0,u1,v0,v1=UPH;ZP=3.25
    for q in([(u0,v1),(u1,v1)],[(u1,v0),(u0,v0)],[(u0,v0),(u0,v1)],[(u1,v1),(u1,v0)]):b.face([(*q[0],ZP),(*q[1],ZP),(*q[1],8),(*q[0],8)],W)
    b.face([(u0,v0,8),(u0,v1,8),(u1,v1,8),(u1,v0,8)],'zj2_ceil')
    # ---------------------------------------------------------------- round wall with the ribbon of windows
    ts=[16.36]+[15.4+4.4*k for k in range(1,17)]+[90.];SEG=[]
    for a,c in zip(ts,ts[1:]):SEG.append((P(RW,-c),P(RW,-a)));SEG.append((P(RW,a),P(RW,c)))
    for k in range(3):y0=27.5+k*5.7/3;SEG.append(((-RW,y0+1.9),(-RW,y0)))
    for k in range(2):y0=27.5+k*1.4;SEG.append(((RW,y0),(RW,y0+1.4)))
    FR='zj2_frame'
    for (p,q) in SEG:
        L=math.dist(p,q);t=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
        with b.at(p[0],p[1],0,t):
            o=lambda x0,x1,z0,z1,y,m:b.face([(x1,y,z0),(x0,y,z0),(x0,y,z1),(x1,y,z1)],m)
            o(0,L,.1,1.11,0,MA);b.box(0,L,0,.012,0,.1,'zj2_stone','bswe');b.box(0,L,-.26,.05,1.11,1.15,'zj2_stone','bswe');o(0,L,4.13,4.6,0,W);b.face([(0,-.26,4.13),(L,-.26,4.13),(L,0,4.13),(0,0,4.13)],W)
            o(0,L,1.15,4.13,-.2,'in_sky')
            b.box(0,.12,-.2,-.05,1.15,4.13,FR,'stbw');b.box(L-.12,L,-.2,-.05,1.15,4.13,FR,'stbe');
            for z,h in((1.15,.07),(2.64,.14),(4.06,.07)):b.box(.12,L-.12,-.2,-.06,z,z+h,FR,'swe')
            u=L*.66;b.box(u-.045,u+.045,-.2,-.06,1.22,2.64,FR,'stb')      # casement
            for x in(u+.045,L-.18):b.box(x,x+.06,-.2,-.1,1.22,2.64,FR,'stb')
            b.box(u+.105,L-.18,-.2,-.1,1.22,1.28,FR,'swe');b.box(u+.105,L-.18,-.2,-.1,2.58,2.64,FR,'swe');b.box(u+.0,u+.02,-.06,-.035,1.7,1.86,'zj2_blk')
    for sg in(-1,1):
        for k in range(6):
            a,c=16.6+k*12.2,16.6+(k+1)*12.2;a+=.4;c-=.4;p,q=P(RW-.12,a if sg>0 else -c),P(RW-.12,c if sg>0 else -a);R.window([(*q,1.2),(*p,1.2),(*p,4.1),(*q,4.1)],.26)
    R.window([(-28.6,27.6,1.2),(-28.6,33.1,1.2),(-28.6,33.1,4.1),(-28.6,27.6,4.1)],.26);R.window([(28.6,30.2,1.2),(28.6,27.6,1.2),(28.6,27.6,4.1),(28.6,30.2,4.1)],.26)
    # round columns and the curved beam over them
    b.sweep([P(28.74,t) for t in range(-90,-15,5)]+[P(28.74,-16.4)],[(0,4.6),(0,4.14),(-.55,4.14),(-.55,4.6)],'zj2_ceil');b.sweep([P(28.74,16.4)]+[P(28.74,t) for t in range(20,91,5)],[(0,4.6),(0,4.14),(-.55,4.14),(-.55,4.6)],'zj2_ceil')
    for sg in(-1,1):
        for t in(16.8+1.2,32.4,48.,63.6,79.2):
            x,y=P(28.5,sg*t);b.lathe([(.31,0),(.31,3.05),(.285,3.05),(.285,4.14)],'zj2_col',24,x,y,smooth=True)
    # ---------------------------------------------------------------- towers and glass front between them
    for sg in(-1,1):
        X=lambda v:sg*v;f=lambda q:b.face(q if sg>0 else q[::-1],W)
        f([(X(3.65),.6,0),(X(3.65),0,0),(X(3.65),0,3.05),(X(3.65),.6,3.05)]);f([(X(5),.6,0),(X(3.65),.6,0),(X(3.65),.6,3.05),(X(5),.6,3.05)]);f([(X(5),6.7,0),(X(5),.6,0),(X(5),.6,3.05),(X(5),6.7,3.05)]);f([(X(8.1),6.7,0),(X(5),6.7,0),(X(5),6.7,ZP),(X(8.1),6.7,ZP)]);f([(X(8.1),-.3,0),(X(8.1),6.7,0),(X(8.1),6.7,4.6),(X(8.1),-.3,4.6)])
        b.box(X(4.98),X(5),.6,6.7,0,.1,'zj2_stone','b');b.box(X(5),X(8.1),6.7,6.715,0,.1,'zj2_stone','bs');b.box(X(8.1),X(8.115),0,6.7,0,.1,'zj2_stone','b')
        with b.at(X(6.3),6.7,0,180):door(b,0,0);b.box(-.75,-.63,-.012,0,1.3,1.42,'zj2_red','n')
    n=6;w=7.3/n;
    b.face([(3.65,.0,0),(-3.65,0,0),(-3.65,0,3.05),(3.65,0,3.05)],'in_glass');YO=-7.2;b.face([(29,YO,-3),(-29,YO,-3),(-29,YO,16),(29,YO,16)],'in_sky');[b.face([(x,YO,-3),(x,-.3,-3),(x,-.3,16),(x,YO,16)],'in_sky') for x in(-29,29)]
    for i in range(20):R.put('dorm',-27.55+2.9*i,-5.9,-2.6)
    R.window([(-26,-.6,3.6),(26,-.6,3.6),(26,-.6,8.),(-26,-.6,8.)],.6)
    R.window([(3.6,.12,.1),(-3.6,.12,.1),(-3.6,.12,3.),(3.6,.12,3.)],.5)
    for i in range(n+1):x=-3.65+i*w;b.box(max(x-.05,-3.65),min(x+.05,3.65),0,.17,0,3.05,FR,'stb')
    for i in range(n):
        x=-3.65+i*w
        for z,h in((0,.08),(2.06,.1),(2.97,.08)):b.box(x+.05,x+w-.05,0,.12,z,z+h,FR,'swe')
    for i in range(5):x=-3.55+i*1.775;b.box(x-.025,x+.025,.52,.57,0,1.03,'zj2_blk','b');b.box(x-.025,x+.025,.17,.52,.98,1.03,'zj2_blk','sn');b.box(x-.02,x+.02,.17,.52,.2,.24,'zj2_blk','sn')
    b.box(-3.65,3.65,.17,.58,1.03,1.07,'zj2_blk','we')                                       # narrow black shelf at the glass, round stools under it
    for z in(.2,.44,.68):b.box(-3.65,3.65,.19,.205,z,z+.014,'zj2_blk','we')
    # ceiling of that zone: white frame, light wood slats, flush strips; plain white over the passage
    ZC=3.05;X0,X1,Y0,Y1=-4.5,4.5,.85,5.3;hole(b,-5,5,0,6.7,ZC,W,[(X0,X1,Y0,Y1)],False);hole(b,-8.1,8.1,6.7,13.,ZP,'zj2_ceil',[UPH],False);b.face([(-5,6.7,ZC),(5,6.7,ZC),(5,6.7,ZP),(-5,6.7,ZP)][::-1],W);b.face([(X0,Y0,ZC+.2),(X0,Y1,ZC+.2),(X1,Y1,ZC+.2),(X1,Y0,ZC+.2)],'zj2_brown')
    for q in([(X0,Y0),(X1,Y0)],[(X1,Y0),(X1,Y1)],[(X1,Y1),(X0,Y1)],[(X0,Y1),(X0,Y0)]):b.face([(*q[0],ZC),(*q[1],ZC),(*q[1],ZC+.2),(*q[0],ZC+.2)],W)
    ST=[(-2.9,1.6),(-.3,1.6),(2.3,1.6),(-1.9,3.2),(.7,3.2),(3.3,3.2),(-2.9,4.85),(-.3,4.85),(2.3,4.85)]
    k=0;y=Y0+.05
    while y<Y1-.06:
        cuts=sorted((sx-.62,sx+.62) for sx,sy in ST if abs(sy-y-.031)<.10);xa=X0
        for c0,c1 in cuts+[(X1,X1)]:
            if c0>xa:b.box(xa,c0,y,y+.062,ZC-.005,ZC+.07,MA,'twe' if not cuts else 't')
            xa=c1
        y+=.135
    for sx,sy in ST:b.box(sx-.6,sx+.6,sy-.06,sy+.06,ZC,ZC+.08,'zj2_lwhite','bt');b.face([(sx-.6,sy-.06,ZC),(sx-.6,sy+.06,ZC),(sx+.6,sy+.06,ZC),(sx+.6,sy-.06,ZC)],'zj2_led')
    R.lamp((0,3.4,3.0),115,(5.6,3.),5600,'area')
    x=-4.93
    while x<2.83:fix(b,slat,x,5.5,0);x+=.128
    b.box(-5,2.85,5.43,5.57,0,.02,MA,'b')
    # ---------------------------------------------------------------- escalators, railings, glass partition
    e=B('esc');escalator(e,XF,-1,YS,0);escalator(e,XG,1,YN,0);escalator(e,XF,-1,YS,-5);escalator(e,XG,1,YN,-5);R.add(e)
    for i in range(11):R.put('balu' if i in(0,9,10) else 'rail',XG-.8+i,12.6);R.put('balu' if i in(0,1,10) else 'rail',-3.7+i,8.76)
    for y,xs in((12.6,(XG-1.3,XG+9.7)),(8.76,(-4.2,6.8))):
        for x in xs:b.lathe([(.03,0),(.03,1.08),(0,1.08)],'zj2_ss',10,x,y)
    GF='zj2_lwhite';YG=13.;ZG=3.35
    b.box(-8.1,8.1,YG-.1,YG+.1,ZG,4.6,W,'t');b.box(-8,8,YG-.09,YG+.09,ZG-.1,ZG,GF,'t')
    G=[-7.52,-5.19,-2.81,-.48,.48,2.81,5.19,7.52]
    for i,x in enumerate(G):b.box(x-.06,x+.06,YG-.08,YG+.08,0,ZG-.1,GF,'tb')
    def pane(L,z0,z1,band=True):   # local: x along, 0..L, y=0
        b.face([(0,0,z0),(L,0,z0),(L,0,z1),(0,0,z1)],'in_glass')
        for s in(-1,1) if band else ():b.face([(0 if s<0 else L,s*.006,1.17),(L if s<0 else 0,s*.006,1.17),(L if s<0 else 0,s*.006,1.345),(0 if s<0 else L,s*.006,1.345)],'ins_zijing_f2_band',UV)
        b.box(0,L,-.04,.04,0,.1,GF,'bwe')
    for i,(x0,x1) in enumerate(zip(G,G[1:])):
        if i==3:continue
        with b.at(x0+.06,YG):pane(x1-x0-.12,.1,ZG-.1)
    for sg in(-1,1):
        x=sg*8.0;b.box(x-.1,x+.1,6.7,YG,ZG,4.6,W,'tsn');b.box(x-.08,x+.08,6.7,YG-.1,ZG-.1,ZG,GF,'tsn')
        for y in(6.76,8.6,10.4,12.5):b.box(x-.07,x+.07,y-.06,y+.06,0,ZG-.1,GF,'tb')
        b.box(x-.04,x+.04,8.66,10.34,2.2,2.28,GF,'sn');b.face([(x,8.66,2.28),(x,10.34,2.28),(x,10.34,ZG-.1),(x,8.66,ZG-.1)],'in_glass')
        for y0,y1 in((6.82,8.54),(10.46,12.44)):
            with b.at(x,y0,0,90):pane(y1-y0,.1,ZG-.1)
    YH=7.7;b.box(-7.92,7.92,YH-.07,YH+.07,ZP-.09,ZP,GF,'twe');H=[-7.92,-6.8,-4.,-1.2,1.6,4.4,7.2,7.92]
    for x in H[1:-1]:b.box(x-.055,x+.055,YH-.065,YH+.065,0,ZP-.09,GF,'tb')
    for i,(x0,x1) in enumerate(zip(H,H[1:])):
        if i==3:b.box(x0+.055,x1-.055,YH-.04,YH+.04,2.2,2.28,GF,'we');b.face([(x0+.055,YH,2.28),(x1-.055,YH,2.28),(x1-.055,YH,ZP-.09),(x0+.055,YH,ZP-.09)],'in_glass');continue
        with b.at(x0+.055,YH):pane(x1-x0-.11,.1,ZP-.09,x1-x0>2)
    for x in(-4.2,4.2):R.lamp((x,7.25,3.2),38,(5.,.8),5600,'area')
    for x in(-7.3,-4.8,-2.4,0,2.4,4.8,7.3):b.lathe([(0,3.244),(.07,3.244),(.085,3.25)],'zj2_down',14,x,7.28)
    R.lamp((1.3,10.6,7.7),75,(8.,2.4),5600,'area');R.lamp((-7.6,10.5,-1.2),40,(1.,3.),5600,'area')
    # ---------------------------------------------------------------- square columns
    YC,YQ=21.4,29.8;COL=[(x,y) for y in(YG,YC,YQ) for x in(-24,-16,-8,0,8,16,24) if not(y==YG and abs(x)==24) and not(y==YQ and x==24)];FULL={(16,YG),(-8,YC),(16,YQ)}
    for x,y in COL:
        full=(x,y) in FULL;zt=2.95 if y==YQ else 3.05;rcol(b,x,y,.86,0,zt,'zj2_yel' if full else 'zj2_col')
        if y<YQ:rcol(b,x,y,.7,3.05,4.6,W,.03,1);b.face([(x-.43,y-.43,3.05),(x+.43,y-.43,3.05),(x+.43,y+.43,3.05),(x-.43,y+.43,3.05)],'zj2_yel' if full else 'zj2_col')
        for a in((180,) if y==YG and abs(x)<9 else (0,180) if y<YQ else (0,)):
            with b.at(x,y,0,a):b.face([(-.2,-.435,1.35),(.2,-.435,1.35),(.2,-.435,2.95),(-.2,-.435,2.95)],'ins_zijing_f2_'+('zjw' if full else 'zjy'),UV)
    for x in(-8,8):
        with b.at(x,YQ,0,-90):sign(b,'cutlery',-.22,.22,1.35,1.727,-.436)
    # ---------------------------------------------------------------- beams, ducts, pipes: all sprayed white
    c=B('ceil');K='zj2_ceil';D='zj2_duct'
    for x in(-24,-16,-8,0,8,16,24):
        y0=13.1 if abs(x)<9 else 27.5-math.sqrt(27.3**2-x*x);c.box(x-.2,x+.2,y0,29.5,3.98,4.6,K,'t')
    for y in(4.6,13.,21.4,29.3):
        h=hw(y,27.4)
        for x0,x1 in((-h,-8.2),(8.2,h)) if y<14 else ((-h,h),):c.box(x0,x1,y-.18,y+.18,4.04,4.6,K,'twe')
    for y in(7.4,10.2,15.8,18.6,24.0,26.7):
        h=hw(y,27.4)
        for x0,x1 in((-h,-8.2),(8.2,h)) if y<13 else ((-h,h),):c.box(x0,x1,y-.1,y+.1,4.27,4.6,K,'twe')
    def duct(x0,y0,x1,y1,w,z0,z1,every=1.22):
        L=math.hypot(x1-x0,y1-y0)
        with c.at(x0,y0,0,math.degrees(math.atan2(y1-y0,x1-x0))):
            c.box(0,L,-w/2,w/2,z0,z1,D);n=int(L/every)
            for i in range(1,n+1):s=L*i/(n+1);c.box(s-.035,s+.035,-w/2-.03,w/2+.03,z0-.03,z1+.03,D);[c.box(s-.006,s+.006,sg*(w/2+.05)-.006,sg*(w/2+.05)+.006,z0-.03,4.6,D,'tb') for sg in(-1,1)] if i%2 else None
    for y in(17.2,25.3):duct(-23.5,y,23.5,y,.95,3.52,3.94)
    for x in(-19,-11,-3.4,4.6,11,19):duct(x,17.7,x,24.8,.55,3.56,3.9)
    for x in(-13.2,13.2):duct(x,4.8,x,16.7,.7,3.55,3.92)
    for sg in(-1,1):
        T=[24,33,42,51,60,69,78]
        for a,q in zip(T,T[1:]):p0,p1=P(24.6,sg*a),P(24.6,sg*q);duct(*p0,*p1,.6,3.55,3.9,1.5)
    for y in(14.4,19.8,22.6,27.6):
        h=hw(y,26.8);c.tube((-h,y,3.86),(h,y,3.86),.028,D,6)
        for i in range(int(2*h/3.2)):x=-h+1.6+i*3.2;c.box(x-.012,x+.012,y-.012,y+.012,3.62,3.86,D,'t');c.lathe([(0,3.6),(.03,3.6),(.03,3.62)],D,6,x,y)
    for x in(-22.4,-14.2,-9.4,-1.6,2.6,9.4,14.4,22.2):
        y0=13.2 if abs(x)<8.2 else 27.5-math.sqrt(26.6**2-x*x);c.tube((x,y0,4.18),(x,29,4.18),.05,D,7)
    for x in(-10.6,6.4):c.box(x-.11,x+.11,13.2,28.9,3.92,3.97,D);c.box(x-.12,x-.11,13.2,28.9,3.92,4.02,D);c.box(x+.11,x+.12,13.2,28.9,3.92,4.02,D)
    for y,w,z0 in((30.6,.7,3.55),(32.0,.5,3.8)):c.box(-26,26,y-w/2,y+w/2,z0,z0+.45,'zj2_brown','we')
    for x in(-20,-12.3,-4,4.4,12.,19.):c.box(x-.2,x+.2,29.6,33,3.9,4.5,'zj2_brown','n')
    R.add(c)
    for x,y in [(x,17.2) for x in(-21.4,-14.9,-6.2,1.4,8.4,20.6)]+[(x,25.3) for x in(-20.6,-13.4,-6.6,1.8,8.6,16.)]:fix(b,grille,x,y,3.47)
    # ---------------------------------------------------------------- lower ceiling over the queue aisle
    b.face([(-28.75,28.9,SOFF),(-28.75,33.5,SOFF),(28.75,33.5,SOFF),(28.75,28.9,SOFF)],'zj2_ceil');b.box(-28.75,28.75,28.87,28.9,SOFF,3.32,'zj2_ceil','we');b.face([(-28.75,28.9,3.32),(28.75,28.9,3.32),(28.75,33.5,3.32),(-28.75,33.5,3.32)],'zj2_dark');b.face([(-28.75,33.4,3.32),(28.75,33.4,3.32),(28.75,33.4,4.58),(-28.75,33.4,4.58)],'zj2_dark')
    b.face([(CX0-4.1,CF+.1,2.94),(CX0-4.1,YB,2.94),(22.2,YB,2.94),(22.2,CF+.1,2.94)],'zj2_ceil');b.face([(20.1,YE,2.94),(20.1,CF+.1,2.94),(22.2,CF+.1,2.94),(22.2,YE,2.94)],'zj2_ceil')
    for i in range(23):
        x=-27.6+i*2.4
        for y in((CF-2.6,CF-.75) if x<19.6 else (YE-.7,)):b.lathe([(0,SOFF-.004),(.065,SOFF-.004),(.085,SOFF-.001)],'zj2_down',12,x,y)
        if i%3==1 and x<19:fix(b,grille,x+1.2,CF-1.5,SOFF-.035)
    for i in range(9):R.lamp((-24.5+i*5.4,CF-1.9,2.88),58,(4.6,1.6),5600,'area')
    # ---------------------------------------------------------------- counter line
    q=B('cnt');Y='zj2_yel'
    q.box(CX0,CX1+.15,CF+.06,CF+.22,2.35,SOFF,Y,'tw');q.box(CX1,CX1+.15,YE,CF+.06,2.35,SOFF,Y,'tn')
    x=CX0+3.93   # joints of the panels: one between the first two names, one just right of 小铁板 (photo 03)
    while x<CX1-1:q.box(x-.004,x+.004,CF+.057,CF+.06,2.35,SOFF,'zj2_brown','ntb');x+=2.83
    NX=[-18.2,-14.7,-9.9,-4.8,.8,7.0,12.7]
    for i,x in enumerate(NX):sign(q,f'name{i}',x-1.05,x+1.05,2.40,2.925,CF+.053)
    for i,x in enumerate(NX[:5]):
        for d in(-1.35,1.3):R.lamp((x+d,CF-.28,2.9),14,.04,4300,'spot',(0,.28,-1),angle=85)
    NI=[(-20.6,-18.6),(-17.25,-14.25)]+[(a,a+2.9) for a in(-12.6,-8.9,-5.2,-1.5,2.2,5.9,9.6,13.3)]+[(17.0,19.2)]
    with q.at(0,CF):niche(q,CX0,CX1,NI);glassshelf(q,CX0+1.0,-17.1,R);glassshelf(q,-16.3,CX1-.3,R)
    q.box(CX0,CX1+.6,CF-.03,CF+.55,.86,.90,'zj2_corian','wn');q.box(CX0,CX1+.6,CF+.55,CF+1.25,.80,.84,'zj2_ss','bws')
    q.face([(CX0,CF+.55,.84),(CX1,CF+.55,.84),(CX1,CF+.55,.9),(CX0,CF+.55,.9)],'zj2_ss')
    x=CX0+2.2
    while x<CX1-1.5:
        for i in range(3):q.box(x+i*.52,x+i*.52+.46,CF+.66,CF+1.16,.842,.846,'zj2_pan','b');q.box(x+i*.52+.03,x+i*.52+.43,CF+.69,CF+1.13,.846,.85,'zj2_ssd','b')
        x+=2.35
    with q.at(CX1,CF,0,-90):niche(q,0,3.1,[(.45,2.7)]);glassshelf(q,.5,3.0,R)
    q.box(CX1-.03,CX1+.55,YE,CF-.03,.86,.90,'zj2_corian','ne');q.box(CX1+.55,CX1+1.2,YE,CF+.55,.80,.84,'zj2_ss','b')
    # back of the kitchens' side: brick bond tile, doors, windows, hood
    q.face([(CX0-4.1,YB,0),(22.2,YB,0),(22.2,YB,2.94),(CX0-4.1,YB,2.94)],BR);q.face([(22.2,YB,0),(22.2,YE,0),(22.2,YE,2.94),(22.2,YB,2.94)],BR);q.box(CX0-.7,CX0,CF-.2,CF+.4,0,SOFF,W,'tb');q.face([(CX0-4.1,YB,0),(CX0-4.1,CF+.0,0),(CX0-4.1,CF+.0,2.94),(CX0-4.1,YB,2.94)],BR);q.face([(CX0-.7,CF-.17,0),(CX0-4.1,CF-.17,0),(CX0-4.1,CF-.17,2.94),(CX0-.7,CF-.17,2.94)],W)
    for x in(-14.3,-5.4,3.4,12.8):sdoor(q,x,YB)
    q.box(21.4,22.2,YE+.8,YE+2.8,.95,2.1,'zj2_blk','e');q.face([(21.39,YE+2.7,1.0),(21.39,YE+.9,1.0),(21.39,YE+.9,2.05),(21.39,YE+2.7,2.05)],'zj2_kglass')
    for x,w,z0,z1 in((-19.5,1.1,.95,2.05),(-17.75,.4,1.2,1.42),(-16.9,.55,.98,1.42),(-8.6,.62,.95,1.4),(.6,.62,.95,1.4),(9.4,1.1,.95,2.05)):q.box(x-w/2-.06,x+w/2+.06,YB-.05,YB,z0-.06,z1+.06,'zj2_ss','n');q.face([(x-w/2,YB-.055,z0),(x+w/2,YB-.055,z0),(x+w/2,YB-.055,z1),(x-w/2,YB-.055,z1)],'zj2_kglass')
    for x0,x1 in((-17.9,-16.2),(5.4,7.3)):   # extraction hood with glass skirts
        q.box(x0,x1,CF+0.85,CF+2.20,2.62,2.94,'zj2_ss','t');
        for s in((x0,x1,CF+0.85,CF+0.86),(x0,x0+.01,CF+0.86,CF+2.20),(x1-.01,x1,CF+0.86,CF+2.20)):q.box(*s,2.02,2.62,'zj2_hood','tb')
        q.box(x0-.02,x1+.02,CF+0.82,CF+2.22,1.96,2.02,'zj2_ss','');q.box(x1-.05,x1+.01,CF+0.84,CF+0.90,2.02,2.62,'zj2_ss');q.box(x0-.01,x0+.05,CF+0.84,CF+0.90,2.02,2.62,'zj2_ss')
    for i in range(3):q.box(-23.5+i*.72,-23.5+i*.72+.70,YB-.8,YB,.0,2.05,'zj2_ssd','bn');q.box(-23.5+i*.72+.6,-23.5+i*.72+.63,YB-.83,YB-.8,.95,1.15,'zj2_ss')
    q.box(-23.5,-21.34,YB-.78,YB,2.05,2.36,'zj2_duct','bn');q.box(-22.75,-22.25,YB-.6,YB,2.36,2.94,'zj2_duct','bnt');R.lamp((-22.6,CF+.9,2.86),22,(2.4,.8),5600,'area')
    q.box(-20.8,-20.1,CF+.45,CF+1.,.9,1.42,'zj2_ss','b');q.box(-20.72,-20.2,CF+.445,CF+.45,1.18,1.36,'zj2_screen','n')
    for i in range(4):q.box(-20.66+i*.13,-20.62+i*.13,CF+.435,CF+.445,1.25,1.29,'zj2_lcd','n')
    q.box(-18.6,-17.1,CF+1.8,CF+2.4,.86,.90,'zj2_ss');[q.box(-18.55+i*.36,-18.22+i*.36,CF+1.85,CF+2.25,.9,.9+.05*n_,'zj2_wseat','b') for i,n_ in enumerate((8,9,7,5))];[q.box(x-.02,x+.02,CF+1.82,CF+1.86,0,.86,'zj2_ss','tb') for x in(-18.55,-17.15)]
    for i in range(7):R.lamp((-17.8+i*6.1,CF+1.45,2.86),42,(4.8,.8),5600,'area')
    for i in range(16):q.lathe([(0,2.935),(.065,2.935),(.085,2.938)],'zj2_down',12,-19.6+i*2.6,CF+1.8)
    for x in(-18.4,-12.6,-7.4,-2.0,3.6,10.4,16.8):fix(q,tv,x,CF+.5,2.78)
    R.add(q)
    for i in range(17):
        x=-18.3+i*2.27
        if i%3!=1:R.put('scale',x,CF+.60,1.303)
    for k,(x0,x1,y) in enumerate([(-21+i*5.3+(k_*2.4),-21+i*5.3+1.9+k_*2.4,CF-1.15-k_*.95) for i in range(8) for k_ in range(2)]):
        if x1<19.6:b.box(x0,x1,y-.14,y+.14,0,.003,'zj2_strip','b')
    # ---------------------------------------------------------------- closed ends of the north side
    b.face([(-28.75,CF-.2,0),(CX0-.7,CF-.2,0),(CX0-.7,CF-.2,SOFF),(-28.75,CF-.2,SOFF)],W);b.box(-28.75,CX0,CF-.215,CF-.2,0,.1,'zj2_stone','bn')
    b.face([(CX1+.55,YE,0),(28.75,YE,0),(28.75,YE,4.6),(CX1+.55,YE,4.6)],W);b.box(CX1+.55,28.75,YE-.015,YE,0,.1,'zj2_stone','bn');b.box(CX1,CX1+.56,YE-.02,YE,0,.86,'zj2_corian','n')
    for x,y in((-27.0,CF-.2),(27.3,YE)):b.box(x-.3,x+.3,y-.22,y,.02,.62,'zj2_red','bn');b.box(x-.27,x+.27,y-.226,y-.22,.05,.56,'zj2_lwhite','n');b.box(x-.12,x-.02,y-.232,y-.226,.12,.5,'zj2_red','n');b.box(x+.04,x+.14,y-.232,y-.226,.12,.5,'zj2_red','n')
    door(b,-24.4,CF-.2,two=True);door(b,24.9,YE,two=True)
    b.box(-22.6,-22.35,CF-.22,CF-.2,1.35,1.6,'zj2_red','n');b.box(22.3,22.55,YE-.02,YE,1.35,1.6,'zj2_red','n')
    # ---------------------------------------------------------------- shelf along the windows, stools, small domes
    RC=[P(28.5,sg*t) for sg in(-1,1) for t in(18.,32.4,48.,63.6,79.2)];clear=lambda x,y,d:all(math.hypot(x-a,y-c)>d for a,c in RC)
    for (p,q_) in SEG:
        if abs(p[0]-q_[0])<1e-6 and p[0]>0:continue
        L=math.dist(p,q_);t=math.degrees(math.atan2(q_[1]-p[1],q_[0]-p[0]))
        with b.at(p[0],p[1],0,t):
            d0=.05 if abs(p[0]-q_[0])>1e-6 else 0;b.box(-.0+.017*0,L,.05,.47,.955,.995,MA,'we');b.box(.02,.05,.40,.43,0,.955,'zj2_blk','tb');b.box(.02,.05,.012,.40,.90,.935,'zj2_blk','sn');b.box(.02,.05,.012,.40,.62,.65,'zj2_blk','sn')
        a=rad(t);ca,sa=math.cos(a),math.sin(a);T_=lambda x,y:(p[0]+ca*x-sa*y,p[1]+sa*x+ca*y)
        for i in range(3 if L>1.5 else 1):x,y=T_(L*(i+.5)/(3 if L>1.5 else 1)+rn.uniform(-.06,.06),.62+rn.uniform(-.05,.08));R.put('rstool',x,y,0,rn.uniform(0,90)) if clear(x,y,.52) else None
        for f in(.25,.75):x,y=T_(L*f,.34);hang(R,b,'pend_s',x,y,2.62) if clear(x,y,.5) else None
    # round stools before the glass front
    for i in range(10):R.put('rstool',-3.2+i*.7,.66+rn.uniform(-.04,.04))
    # ---------------------------------------------------------------- tray return at the east end
    with b.at(28.7,YE-.02,0,-90):   # local x runs south, -y into the room ... facing the hall
        S_='zj2_ss';TL=3.0;b.box(0,TL,-.85,-.1,0,.86,S_,'bn');b.box(0,TL,-.85,-.78,.86,.87,S_)
        b.face([(0,-.85,.86),(TL,-.85,.86),(TL,-.45,1.02),(0,-.45,1.02)],S_);b.box(0,TL,-.45,-.1,1.02,1.03,S_);b.face([(TL,-.85,.86),(TL,-.1,.86),(TL,-.1,1.02),(TL,-.45,1.02)],S_)
        for i in range(6):x=.27+i*.49;b.face([(x-.12,-.78,.893),(x+.12,-.78,.893),(x+.12,-.56,.981),(x-.12,-.56,.981)],'zj2_dark');b.box(x-.2,x+.2,-.865,-.85,.1,.78,'zj2_green' if i%3 else 'zj2_brown','n');b.box(x-.1,x+.1,-.87,-.865,.5,.62,'zj2_lwhite','n')
        for x in(.05,TL-.15):b.box(x,x+.1,-.62,-.52,1.02,1.68,S_,'tb');b.box(x,x+.1,-.3,-.2,1.02,1.68,S_,'tb')
        b.box(0,TL,-.62,-.2,1.24,1.30,S_);b.box(0,TL,-.66,-.16,1.68,2.32,'zj2_lwhite')
        b.face([(0,-.664,1.682),(TL,-.664,1.682),(TL,-.664,2.312),(0,-.664,2.312)],'ins_zijing_f2_tray',UV);b.face([(TL+.004,-.66,1.7),(TL+.004,-.16,1.7),(TL+.004,-.16,2.12),(TL+.004,-.66,2.12)],'ins_zijing_f2_tray2',UV)
    # ---------------------------------------------------------------- planters
    def planter(x0,x1,y0,y1):
        b.box(x0,x1,y0,y1,.06,1.12,MA,'bt');b.box(x0+.02,x1-.02,y0+.02,y1-.02,0,.06,'zj2_stone','bt');al=x1-x0>y1-y0;L=(x1-x0) if al else (y1-y0);n=round(L);b.face([(x0,y0,1.12),(x1,y0,1.12),(x1,y1,1.12),(x0,y1,1.12)],MA)
        for i in range(n):
            s=(i+.5)*L/n
            if i:(b.box(x0+i*L/n-.003,x0+i*L/n+.003,y0-.002,y1+.002,.06,1.121,'zj2_brown','bt') if al else b.box(x0-.002,x1+.002,y0+i*L/n-.003,y0+i*L/n+.003,.06,1.121,'zj2_brown','bt')) if i%2==0 else None
            R.put('pothos',x0+s if al else (x0+x1)/2,(y0+y1)/2 if al else y0+s,1.12,(0 if al else 90)+180*(i%2))
    planter(-23.5,-16.5,YC-.18,YC+.18);planter(16.5,23.5,YC-.18,YC+.18)
    # ---------------------------------------------------------------- tables: lines running to the counters, colours by line
    US=[]
    def units(xs,ys,k0,ok=lambda x,y:True):
        for i,x in enumerate(xs):
            for y in ys:
                if ok(x,y):R.put('unit_w' if (i+k0)%2 else 'unit_y',x,y,0,180*rn.randint(0,1));US.append((x,y))
    RY=[16.2,18.3,20.4,23.0,25.1,27.2];near=lambda x,y:any(abs(x-cx)<1.08 and abs(y-cy)<1.4 for cx,cy in COL)
    inr=lambda x,y,m=1.4:math.hypot(abs(x)+.6,27.5-y+.9)<28.3-m
    units([7.6-1.7*i for i in range(9)],RY,1,lambda x,y:not near(x,y))
    units([-10.,-11.7,-13.4,-17.2,-18.9,-20.6,-23.1,-24.8],[4.6,6.7,8.8,10.9,14.4,16.5,18.6],0,lambda x,y:inr(x,y) and not near(x,y))
    units([10.4,12.1,13.8,17.6,19.3,21.0,23.7],[23.6,25.7],0,lambda x,y:inr(x,y) and not near(x,y))
    HT=[]
    def hi(x,y,rot=0,k=0):
        HT.append((x,y));R.put('hitable',x,y,0,rot);a=rad(rot);ca,sa=math.cos(a),math.sin(a)
        for i,u in enumerate((-1.05,-.38,.38,1.05)):
            for s in(-1,1):
                c_=(i//2+(s>0)*0+k)%2;v=s*(.42+rn.uniform(-.03,.05));uu=u+rn.uniform(-.04,.04);R.put('bstool_w' if c_ else 'bstool_y',x+ca*uu-sa*v,y+sa*uu+ca*v,0,rot+(0 if s<0 else 180)+rn.uniform(-7,7))
    for x,y in((1.1,1.62),(-1.72,1.62),(.85,3.55),(-1.97,3.55)):hi(x,y,0,1)
    k=0
    for y in(3.4,5.8,8.2,10.6,14.6,17.0,19.4):
        for x in(11.2,14.02,18.5,21.32):
            if x==14.02 and 11<y<14.5:continue
            if math.hypot(x+1.5,27.5-y+.9)<27.2:hi(x,y,0,k%2)
        k+=1
    for x in(-10.9,-13.72,-18.4,-21.22,-25.2):
        for y in(23.4,26.0):
            if math.hypot(abs(x)+1.5,27.5-y+.9)<27.6:hi(x,y,0,1 if x>-15 else 0)
    # ---------------------------------------------------------------- lamps
    for y in(14.2,18.3,20.4,23.6,27.0):
        for i in range(8):hang(R,b,'led',-6.8+i*2.5,y,3.12)
    for y in(5.6,8.8,11.8,15.0,19.6,23.4,27.6):
        for x in(-24.4,-21.6,-18.6,-14.6,-11.6,11.6,14.6,18.6,21.6,24.4):
            if math.hypot(abs(x)+.7,27.5-y)<26.2:hang(R,b,'led',x,y,3.2)
    for x,y in HT:
        if y<6 and abs(x)<5:continue
        for u in(-.75,.75):hang(R,b,'pend_y' if (round(x*3)+round(y)+(u>0))%4 else 'pend_w',x+u+rn.uniform(-.15,.15),y+rn.uniform(-.35,.35),2.5+rn.choice((0,.14,.26)))
    for i,x in enumerate((-6.0,-2.6,.8,4.2,7.6)):
        for y in(19.4,22.2,25.6):hang(R,b,'pend_w',x+rn.uniform(-.1,.1),y,2.62+.12*((i+int(y))%2))
    for x,y in((-11.7,16.),(-13.4,9.8),(-18.9,14.4),(-22.,18.4),(-18.9,18.6),(-11.7,5.6),(12.1,24.6),(18.4,24.6),(22.4,24.6)):hang(R,b,'pend_w',x,y,2.62)
    for x,y in((25.4,24.2),(26.0,26.6),(24.6,28.3),(22.6,28.3),(-25.4,28.3),(-22.4,28.3),(9.4,3.),(-9.2,3.)):hang(R,b,'cylp',x,y,3.1)
    for x,y,p,s in [(x,y,88,(5.6,3.4)) for x in(-6.6,.5,7.4) for y in(15.9,20.6,25.6)]+[(sg*x,y,p,(4.2,3.4)) for sg in(-1,1) for x,y,p in((13.4,6.,56),(19,9.4,54),(13,12.4,56),(22.6,15.4,52),(16,18.,58),(12.6,24.8,62),(21.8,25.4,62))]:R.lamp((x,y,3.08),p,s,5600,'area')
    for x,y in((-17,19),(-13,10),(0,20.5),(13,10),(17,19)):R.lamp((x,y,3.3),16,(9.,7.),5600,'area',(0,0,1))   # what the bars and white tables throw up to the white ceiling
    for x,y,r in((-3.0,28.5,0),(9.6,28.5,0),(-13.,28.5,0),(9.2,9.4,90),(-9.2,9.4,90),(-9.0,20.,0)):fix(b,exits,x,y,2.5,r)
    R.add(b);s=B('hang')
    for x,y,r in((-9.3,12.4,90),(10.2,21.9,0)):
        with s.at(x,y,2.42,r):
            s.box(-.72,.72,-.05,.05,0,.38,'zj2_yel')
            for sg in(-1,1):s.face([(-.68*sg*-1*-1,-.054*sg,.03),(.68*sg,-.054*sg,.03),(.68*sg,-.054*sg,.35),(-.68*sg,-.054*sg,.35)],'ins_zijing_f2_hang',UV)
            for u in(-.5,.5):s.box(u-.008,u+.008,-.008,.008,.38,2.1,'zj2_yel','tb')
    R.add(s)
    # ---------------------------------------------------------------- ways out: heads of the two flights that lead down
    R.exit(-3.45,-2.85,YS-.5,YS+.5);R.exit(XG+8.32,XG+8.92,YN-.5,YN+.5)
    R.view('大厅',(9.2,14.3,1.6),(-4,31,1.3),54);R.view('档口',(-12.2,29.05,1.45),(-16.55,34.38,1.72),40);R.view('滚梯',(8.0,20.3,1.5),(3.31,10.3,1.47),32);R.view('木格栅',(4.4,7.05,1.5),(1.05,3.33,1.40),41.5);R.view('高桌',(20.7,11.85,1.6),(22.7,20,.95),46);R.view('绿植',(-13.2,12.75,1.5),(-17.6,30,1.6),48);R.view('窗边',(-16.88,5.5,1.6),(*P(28.2,-70),1.25),46)
    return R
