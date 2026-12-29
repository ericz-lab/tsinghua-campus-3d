"""观畴园二层 (万人食堂, self-service hall): landing with the drinks bar, seating belt round the servery, view into the foyer.
Frame: building frame of b_guanchou.py moved to the head of the stair: x = u-29.7 (east), y = v-13.4 (north), z=0 the second floor (5.8 above the forecourt). One comes up the stair, which climbs north.
Measured: cameras of photos 03, 07, 08, 23 solved from the window bays (7.04 m) of the north and south walls (rms 1 px); from them the plan of the slate and pebble bands, first column, 入口 column, posts, discs,
lamps, grid, fascia curve, slots, tables. What is inferred is listed in research/in_guanchou_f2.md.
Pictures (textures, lettering): run this file with a python that has numpy and PIL."""
if __name__=='__main__':
    import sys,os,math,glob,numpy as np;from random import Random;from PIL import Image,ImageDraw,ImageFont,ImageFilter
    T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex/');rng=np.random.default_rng(7);only=sys.argv[1:]
    want=lambda n:not only or n in only
    PF=glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font8/*/AssetData/PingFang.ttc')[0];names={}
    for i in range(60):
        try:f=ImageFont.truetype(PF,20,index=i);names[f.getname()]=i
        except Exception:break
    cjk=lambda s,w='Semibold':ImageFont.truetype(PF,int(s),index=names[('PingFang SC',w)])
    def af(n,s,i=0):
        g=glob.glob(f'/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/{n}');return ImageFont.truetype(g[0],int(s),index=i)
    xk=lambda s:af('Xingkai.ttc',s)
    def noise(s,sc):
        o=np.zeros((s,s))
        for a,(kx,ky) in sc:
            F=np.fft.fft2(rng.standard_normal((s,s)));f=np.fft.fftfreq(s)*s;F*=np.exp(-(f[None]/kx)**2-(f[:,None]/ky)**2);q=np.fft.ifft2(F).real;o+=a*q/q.std()
        return o
    def save3(n,c,h,r,k):
        if not want(n):return
        gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;N=np.dstack([-gx,gy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True);p=f'{T}in_guanchou_f2_{n}_'
        Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(p+'c.jpg',quality=91);Image.fromarray(((N*.5+.5)*255).astype('u1')).save(p+'n.png');Image.fromarray((np.clip(r*np.ones_like(h),0,1)*255).astype('u1')).save(p+'r.jpg',quality=88)
    s=1024
    # polished cream tiles, .8 m, 4 x 4 on 3.2 m
    if want('tile'):
        n=noise(s,[(.5,(6,6)),(.4,(40,40)),(.3,(200,200))]);t=np.kron(rng.normal(0,.007,(4,4)),np.ones((256,256)));c=np.array([.845,.825,.78])*(1+.010*n+t)[...,None];i=np.arange(s)%256;j=((i<1)|(i>254)).astype(float);J=np.maximum(j[None],j[:,None]);c=c*(1-J[...,None]*.20);save3('tile',c,-J*.6,.12+.008*n+J*.3,.3)
    # slate in irregular courses, 2.4 m
    if want('slate'):
        r=Random(3);h=np.zeros((s,s));c=np.zeros((s,s,3));y=0;rows=[]
        while y<s:
            d=r.choice((64,78,94,112));d=s-y if s-y<d+60 else d;rows.append((y,d));y+=d
        n=noise(s,[(.6,(9,9)),(.5,(40,40)),(.4,(160,160))]);col=[(74,86,83),(82,93,89),(66,78,77),(86,92,84),(76,88,88),(70,81,76),(92,102,95)]
        for y,d in rows:
            x=r.randrange(200);x0=x
            while x<x0+s:
                w=r.choice((100,130,165,200,240));w=x0+s-x if x0+s-x<w+90 else w;q=np.array(r.choice(col))/255*r.uniform(.90,1.06);xs=np.arange(x+2,x+w-2)%s;ys=np.arange(y+2,y+d-2)
                c[np.ix_(ys,xs)]=q;h[np.ix_(ys,xs)]=1+r.uniform(-.25,.25);x+=w
        g=h==0;c[g]=(.235,.255,.245);h2=np.array(Image.fromarray((np.clip(h/1.5,0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(2)))/255.;save3('slate',c*(1+.075*n)[...,None],h2+.10*n,.36+.05*n+g*.2,1.4)
    # dark washed pebble, 1 m
    if want('pebble'):
        r=Random(5);im=Image.new('RGB',(s,s),(46,42,38));hh=Image.new('L',(s,s),0);d=ImageDraw.Draw(im);e=ImageDraw.Draw(hh);pal=[(112,100,86),(86,78,70),(140,128,110),(70,64,60),(158,148,130),(100,86,72),(122,116,108),(60,56,54),(176,168,150)]
        for k in range(5200):
            a=r.uniform(4,11)*(1.35 if r.random()<.12 else 1);b=a*r.uniform(.6,.95);x,y=r.randrange(s),r.randrange(s);q=r.choice(pal);u=r.uniform(.95,1.4)
            for ox in(-s,0,s):
                for oy in(-s,0,s):
                    if -20<x+ox<s+20 and -20<y+oy<s+20:
                        if r.random()<.5:a,b=b,a
                        X,Y=x+ox,y+oy;d.ellipse((X-a,Y-b,X+a,Y+b),fill=tuple(int(v*u*.72) for v in q));d.ellipse((X-a*.75,Y-b*.75,X+a*.75,Y+b*.75),fill=tuple(int(v*u) for v in q));e.ellipse((X-a,Y-b,X+a,Y+b),fill=150);e.ellipse((X-a*.6,Y-b*.6,X+a*.6,Y+b*.6),fill=235)
        save3('pebble',np.array(im.filter(ImageFilter.GaussianBlur(.8)))/255.,np.array(hh.filter(ImageFilter.GaussianBlur(1.6)))/255.,.42,2.)
    # rough stacked stone, 1.2 m (photo 21)
    if want('stone'):
        r=Random(9);c=np.zeros((s,s,3))+.22;h=np.zeros((s,s));y=0;pal=[(206,196,178),(188,170,148),(220,212,198),(196,160,132),(172,162,150),(212,186,158)];n=noise(s,[(.6,(18,18)),(.6,(70,70)),(.4,(180,180))])
        while y<s:
            d=r.choice((34,46,58,74));d=s-y if s-y<d+30 else d;x=r.randrange(150);x0=x
            while x<x0+s:
                w=r.randrange(90,260);w=x0+s-x if x0+s-x<w+80 else w;xs=np.arange(x+2,x+w-2)%s;ys=np.arange(y+2,y+d-2);c[np.ix_(ys,xs)]=np.array(r.choice(pal))/255*r.uniform(.82,1.05);h[np.ix_(ys,xs)]=r.uniform(.5,1);x+=w
            y+=d
        save3('stone',c*(1+.10*n)[...,None],np.array(Image.fromarray((h*255).astype('u1')).filter(ImageFilter.GaussianBlur(2.5)))/255.+.16*n,.85,3.)
    # thin brown brick of the landing (photos 01, foyer 16), 1.2 m: courses of 50 mm
    if want('brown'):
        r=Random(2);c=np.zeros((s,s,3))+np.array([.17,.095,.065]);h=np.zeros((s,s));d=s//24;n=noise(s,[(.5,(20,20)),(.5,(120,120))])
        for k in range(25):
            y=k*s//24;x0=(k%2)*102
            for q in range(5):
                x=x0+q*s/5;xs=np.arange(int(x)+2,int(x+s/5)-1)%s;ys=np.arange(y+3,min(s,(k+1)*s//24-2)) if k<24 else [];
                if len(ys):c[np.ix_(ys,xs)]=np.array([.415,.225,.155])*r.uniform(.86,1.10);h[np.ix_(ys,xs)]=1
        save3('brown',c*(1+.05*n)[...,None],np.array(Image.fromarray((h*255).astype('u1')).filter(ImageFilter.GaussianBlur(1.5)))/255.+.05*n,.62,1.6)
    # grey column panel, 1.2 m
    if want('grey'):n=noise(s,[(.6,(4,4)),(.5,(30,30)),(.4,(220,220))]);save3('grey',np.array([.60,.605,.585])*(1+.003*n)[...,None],n*0,.32+0*n,.1)
    # fascia washed by a row of small spots: u .82 m per lamp, v = height of the fascia
    if want('wash'):
        s2=512;y,x=np.mgrid[0:s2,0:s2]/s2;q=0
        for o in(-1,0,1):q=q+np.exp(-(((x-.5-o)*1.0)/(.12+.24*y))**2)*(1.05-.62*y)
        q=np.clip(q,0,1.05)[...,None];c=np.array([.69,.64,.55])*(1-q)+np.array([1.,.965,.86])*q;z=np.zeros((s2,s2));save3('wash',np.clip(c,0,1),z,.6,1)
    # ---------------------------------------------------------------- signs
    def out(n,im):
        im.save(f'{T}ins_guanchou_f2_{n}.png')
    def ctext(d,xy,t,f,fill,**k):d.text(xy,t,font=f,fill=fill,anchor='mm',**k)
    def dish(d,cx,cy,w,h,r,bg=True):
        """a plate of food, unreadable from more than a metre"""
        if bg:d.rounded_rectangle((cx-w/2,cy-h/2,cx+w/2,cy+h/2),6,fill=r.choice([(236,240,226),(206,190,160),(120,84,56),(226,214,190)]))
        R=min(w,h)*.42;d.ellipse((cx-R*1.25,cy-R*.95,cx+R*1.25,cy+R*.95),fill=(246,244,236),outline=(200,196,186));b=r.choice([(186,58,30),(214,130,44),(150,86,36),(98,140,46),(226,186,84),(120,52,30)])
        for _ in range(150):
            a=r.uniform(0,6.28);t=r.random()**.5*.72;q=r.uniform(.05,.17)*R;c=tuple(int(np.clip(v*r.uniform(.7,1.3)+r.uniform(-14,14),0,255)) for v in b) if r.random()<.8 else r.choice([(74,130,40),(200,30,24),(240,226,170)]);X,Y=cx+R*1.25*t*math.cos(a),cy+R*.95*t*math.sin(a);d.ellipse((X-q,Y-q*.8,X+q,Y+q*.8),fill=c)
    if want('trees'):   # dense summer trees outside the windows; 14.08 x 10 m, foot 4 m under the floor
        r=Random(11);W,H=1024,728;K=2;im=Image.new('RGBA',(W*K,H*K),(70,96,60,0));d=ImageDraw.Draw(im);m=H*K/10.;d.rectangle((0,H*K-3.9*m,W*K,H*K),fill=(30,46,24,255));q=[(0,H*K)]+[(x,H*K-(4+4.0+.5*math.sin(x/(W*K)*2*math.pi*3)+.35*math.sin(x/(W*K)*2*math.pi*11+1))*m) for x in range(0,W*K+1,12)]+[(W*K,H*K)];d.polygon(q,fill=(22,35,19,255))
        for lay,(base,k,z1) in enumerate((((22,36,20),170,6.6),((38,60,30),120,6.0),((62,90,44),70,5.4))):
            for _ in range(k):
                cx=r.uniform(0,14.08);cz=r.uniform(-3.4,z1-1.)*1.;R=r.uniform(.45,1.2)
                for _ in range(330):
                    a=r.uniform(0,6.28);t=r.random()**.5*R;x=(cx+t*math.cos(a))%14.08;z=cz+t*math.sin(a)*.8;e=r.uniform(2.5,6.5);u=r.uniform(.62,1.18)*(1+.28*math.sin(a));f=tuple(int(np.clip(v*u,0,255)) for v in base)
                    d.ellipse((x*m-e,H*K-(z+4)*m-e*.7,x*m+e,H*K-(z+4)*m+e*.7),fill=(*f,255))
            for _ in range(5 if lay==1 else 0):x=r.uniform(0,W*K);d.line((x,H*K,x+r.uniform(-80,80),H*K-7.5*m),fill=(52,44,34,255),width=r.randrange(12,26))
        im=im.filter(ImageFilter.GaussianBlur(2.2)).resize((W,H),3);a=np.array(im);a[...,3]=np.where(a[...,3]>120,255,0);out('trees',Image.fromarray(a))
    if want('band'):   # the band of blue pictures over the counters: eight panels of 1.5 x .42 m
        W,H=1024,288;r=Random(4);im=Image.new('RGB',(W,H));y,x=np.mgrid[0:H//2,0:W//4]/np.array([H/2,W/4]).reshape(2,1,1)
        for k in range(8):
            h,w=H//2,W//4;yy,xx=np.mgrid[0:h,0:w]/np.array([h,w]).reshape(2,1,1);nz=lambda kx,ky:noise(256,[(1,(kx,ky))])[:h,:w];hz=.40+.10*math.sin(k*2.1)
            sky=np.array([(14,40,190),(24,70,205),(16,26,150),(36,84,214)][k%4])/255.;sea=np.array([(12,64,150),(18,84,96),(14,40,140),(26,104,150)][(k*3)%4])/255.;cl=np.clip(nz(3,9)*.5+nz(9,22)*.3-.35,0,1)*np.clip(1-abs(yy/hz-.55)*1.6,0,1);S=sky*(.55+.75*yy/hz)[...,None]*(1-.55*cl[...,None])+np.array([.72,.80,.95])*.55*cl[...,None]
            G=sea*np.clip(1.15-.5*yy+.16*nz(5,60)+.10*nz(20,110),.2,1.8)[...,None];m_=nz(3,1)[:1]*.5+nz(14,1)[:1]*.18;hill=hz-.07*np.clip(m_+.7,0,3);L=np.array([(10,40,44),(16,40,90),(20,62,40),(24,40,96)][k%4])/255.*(1+.2*nz(20,20))[...,None]
            g=np.where((yy<hill)[...,None],S,np.where((yy<hz)[...,None],L,G));p=Image.fromarray((np.clip(g,0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(.7));d=ImageDraw.Draw(p);d.rectangle((0,0,w-1,h-1),outline=(206,212,216),width=3);im.paste(p,(k%4*w,k//4*h))
        out('band',im.convert('RGBA'))
    if want('screens'):   # six menu screens of the drinks bar, 3 x 2 of .8 x .45
        W,H=1020,384;r=Random(6);im=Image.new('RGB',(W,H),(8,8,10));d=ImageDraw.Draw(im)
        for k in range(6):
            x,y=k%3*340,k//3*192;red=(214,16,70);d.rectangle((x+5,y+5,x+334,y+186),fill=red if k in(0,1,4,5) else (244,238,236))
            if k in(2,3):
                d.rectangle((x+5,y+5,x+334,y+40),fill=(196,22,38));d.rectangle((x+110,y+17,x+230,y+28),fill=(250,220,220))
                for q in range(6):
                    Y=y+54+q*22
                    for c in(0,1):d.rectangle((x+20+c*160,Y,x+20+c*160+r.randrange(50,96),Y+7),fill=(70,56,56));d.rectangle((x+140+c*160,Y,x+158+c*160,Y+7),fill=(196,30,40))
            else:
                d.rectangle((x+5,y+60,x+334,y+186),fill=(84,16,14));dish(d,x+100,y+122,190,132,r,False);X=x+238
                for q in range(3):d.rounded_rectangle((X+q*34-14,y+64,X+q*34+14,y+160),7,fill=(120,8,16),outline=(240,220,220),width=2);d.rectangle((X+q*34-9,y+92,X+q*34+9,y+116),fill=(250,246,246))
                d.rectangle((x+20,y+20,x+200,y+34),fill=(255,236,220));d.rectangle((x+20,y+38,x+130,y+46),fill=(250,210,190))
        out('screens',im.convert('RGBA'))
    if want('notice'):   # 温馨提示, 1.0 x 1.7
        im=Image.new('RGBA',(512,870),(238,240,246,255));d=ImageDraw.Draw(im);d.rectangle((0,0,511,869),outline=(98,66,150),width=16);ctext(d,(256,120),'温馨提示',xk(92),(214,92,62));y=230;f=cjk(25,'Medium')
        for t,c in(('二层仅限刷卡',(30,30,40)),):
            d.text((70,y),t,font=f,fill=c)
        r=Random(1)
        for k in range(13):
            if k==0:d.rectangle((236,y+8,460,y+24),fill=(222,120,90));continue
            Y=y+k*44;x=46+(26 if k in(4,9) else 0);red=k in(1,2,5,6)
            while x<440:w=r.randrange(18,70);d.rectangle((x,Y+8,min(462,x+w),Y+24),fill=(222,120,90) if red and r.random()<.8 else (92,94,110));x+=w+8
        out('notice',im)
    if want('menu3'):   # upright board with dish pictures on green, .8 x 1.7
        r=Random(8);im=Image.new('RGBA',(480,1020),(150,214,222,255));d=ImageDraw.Draw(im);ctext(d,(240,50),'三层餐厅',cjk(40),(26,58,110));ctext(d,(240,104),'特色菜品推荐',cjk(40),(26,58,110))
        for j in range(6):
            for i in range(2):x,y=122+i*236,206+j*142;d.rectangle((x-113,y-64,x+113,y+56),fill=r.choice([(44,40,44),(56,44,40),(38,46,56)]));dish(d,x,y-4,226,132,r,False);d.rectangle((x-44,y+61,x+44,y+69),fill=(40,70,90))
        out('menu3',im)
    if want('menubig'):   # big menu board behind glass, 1.9 x 1.4 (photo 15)
        r=Random(12);im=Image.new('RGBA',(1024,755),(226,238,236,255));d=ImageDraw.Draw(im);d.polygon([(640,0),(1024,0),(1024,260)],fill=(120,190,160,255));ctext(d,(400,60),'清华大学观畴园特色美食导向',cjk(48),(150,40,60))
        for a,(x0,nx) in enumerate(((90,3),(360,4),(690,3))):
            for j in range(7):
                for i in range(nx):
                    if a==2 and j==4:continue
                    x,y=x0+i*(82 if a<2 else 104),150+j*84;dish(d,x,y,68 if a<2 else 90,54,r);d.rectangle((x-22,y+32,x+22,y+38),fill=(190,60,60))
        out('menubig',im)
    if want('banner'):   # 美好食光, .62 x 1.75
        im=Image.new('RGBA',(400,1128),(252,253,248,255));d=ImageDraw.Draw(im)
        for y in range(1128):
            t=max(0,1-y/330) if y<330 else 0;d.line((0,y,400,y),fill=(int(252-140*t),int(253-35*t),int(248-150*t),255))
        d.rectangle((0,0,399,1127),outline=(120,196,90),width=9);ctext(d,(200,148),'美好食光',cjk(82),(34,44,34),stroke_width=2,stroke_fill=(34,44,34));r=Random(2);y=270
        for k in range(3):
            d.rounded_rectangle((30,y,170,y+34),8,fill=(236,212,70));y+=50
            for q in range(7):d.rectangle((36,y,r.randrange(220,364),y+8),fill=(110,118,112));y+=26
            y+=44
        d.ellipse((264,330,352,418),outline=(120,130,160),width=5);d.rectangle((268,1000,350,1082),fill=(40,40,40))
        for _ in range(60):x,y=268+r.randrange(10)*8,1000+r.randrange(10)*8;d.rectangle((x,y,x+7,y+7),fill=(245,245,245))
        out('banner',im)
    if want('bread'):   # sheet on the stand: 现烤面包, .5 x .72
        im=Image.new('RGBA',(400,576),(242,214,178,255));d=ImageDraw.Draw(im);[ctext(d,(74,90+k*78),t,cjk(64),(196,82,30)) for k,t in enumerate('现烤面包')]
        for k in range(8):d.rectangle((140,60+k*34,330-(k%3)*36,70+k*34),fill=(150,110,80))
        d.pieslice((60,370,350,640),180,360,fill=(214,128,48));d.pieslice((90,400,320,620),185,300,fill=(246,214,140));d.ellipse((230,440,300,510),fill=(236,176,90));out('bread',im)
    if want('paper'):   # white sheet with violet head on the columns, .55 x .8
        im=Image.new('RGBA',(384,560),(240,242,248,255));d=ImageDraw.Draw(im);d.rectangle((0,0,383,52),fill=(98,70,170));d.rectangle((0,548,383,559),fill=(98,70,170));d.rectangle((158,82,228,166),fill=(190,40,44));d.ellipse((176,98,210,136),fill=(238,206,190));r=Random(3)
        for k in range(13):d.rectangle((40,196+k*25,r.randrange(180,344),203+k*25),fill=(132,136,156))
        out('paper',im)
    if want('blue'):   # blue sheet on the far columns
        im=Image.new('RGBA',(256,384),(26,44,108,255));d=ImageDraw.Draw(im);d.ellipse((66,40,190,164),outline=(236,240,250),width=12)
        for k in range(6):d.rectangle((40,196+k*28,216-(k%3)*30,208+k*28),fill=(226,232,246))
        out('blue',im)
    if want('entry'):   # 入口, red letters on the column
        im=Image.new('RGBA',(512,256),(190,30,36,0));d=ImageDraw.Draw(im);ctext(d,(256,128),'入口',cjk(220),(196,34,40),stroke_width=4,stroke_fill=(196,34,40));out('entry',im)
    if want('hang'):   # hanging sign of the landing, 1.1 x .5 (foyer 16)
        im=Image.new('RGBA',(704,320),(250,250,250,255));d=ImageDraw.Draw(im);d.rectangle((0,0,703,319),outline=(214,40,50),width=12);ctext(d,(440,130),'选餐入口',cjk(104),(40,40,44));d.line((90,70,90,250),fill=(214,40,50),width=16);d.line((160,70,160,250),fill=(214,40,50),width=16)
        for o in(-22,0,22):d.line((90+o,60,90+o,130),fill=(214,40,50),width=8)
        d.ellipse((140,56,180,150),fill=(214,40,50));out('hang',im)
    if want('cashout'):   # 刷卡出口 (photo 21)
        im=Image.new('RGBA',(512,192),(250,250,250,255));d=ImageDraw.Draw(im);d.rectangle((0,0,511,191),outline=(200,40,50),width=6);ctext(d,(256,96),'刷卡出口',cjk(100),(190,36,46));out('cashout',im)
    if want('dishes'):   # round dish signs hanging over the counters: eight, 1.0 x .5 each
        W,H=1024,1024;r=Random(21);im=Image.new('RGBA',(W,H),(246,247,244,255));d=ImageDraw.Draw(im);nm=['卤煮豆腐','','','','','','','']
        for k in range(8):
            x,y=k%2*512,k//2*256;d.rectangle((x+3,y+3,x+508,y+252),fill=(247,248,245),outline=(206,212,210),width=3);d.ellipse((x+22,y+20,x+70,y+68),outline=(110,60,140),width=6)
            if nm[k]:ctext(d,(x+290,y+44),nm[k],xk(58),(206,60,70))
            else:d.rectangle((x+200,y+34,x+360,y+50),fill=(206,60,70))
            c=r.choice([(40,130,140),(70,150,90),(200,90,60),(60,90,160)]);d.ellipse((x+120,y+84,x+400,y+236),fill=c);d.ellipse((x+136,y+92,x+384,y+222),fill=(240,240,232));dish(d,x+260,y+154,0,0,r)
            b=r.choice([(120,170,70),(196,70,40),(214,150,60),(170,110,60)])
            for _ in range(70):a=r.uniform(0,6.28);t=r.random()**.5;q=r.uniform(8,18);X,Y=x+260+104*t*math.cos(a),y+156+50*t*math.sin(a);d.ellipse((X-q,Y-q*.7,X+q,Y+q*.7),fill=tuple(int(np.clip(v*r.uniform(.7,1.35),0,255)) for v in b))
        out('dishes',im)
    if want('mural'):   # front of the drinks counter (photo 01): brown wall, wooden table, plates of food, two red cans, a red box; 2.0 x 1.0
        r=Random(14);W,H=1024,512;im=Image.new('RGB',(W,H),(62,30,24));d=ImageDraw.Draw(im)
        for y in range(H):
            q=(y-150)/(H-150);d.line((0,y,W,y),fill=(int(62-16*y/150),int(30-8*y/150),24) if q<0 else (int(172+34*q),int(126+30*q),int(84+24*q)))
        def food(cx,cy,R,pal,rim):
            d.ellipse((cx-R*1.02,cy-R*.36,cx+R*1.06,cy+R*.50),fill=(96,62,40));d.ellipse((cx-R,cy-R*.42,cx+R,cy+R*.42),fill=rim)
            for _ in range(420):
                a=r.uniform(0,6.28);u=r.random()**.5*.84;q=r.uniform(.03,.10)*R;c=tuple(int(np.clip(v*r.uniform(.6,1.35),0,255)) for v in r.choice(pal));X,Y=cx+R*u*math.cos(a),cy+R*.38*u*math.sin(a)-(1-u)*R*.14;d.ellipse((X-q*1.3,Y-q*.7,X+q*1.3,Y+q*.7),fill=c)
        def can(x,y,w,h):
            for k in range(w):s=math.sin(math.pi*(k+.5)/w);d.line((x+k,y+8,x+k,y+h),fill=(int(90+120*s),int(6+20*s),int(16+26*s)))
            d.ellipse((x,y+h-9,x+w,y+h+9),fill=(120,8,20));d.ellipse((x,y-4,x+w,y+18),fill=(176,178,184));d.ellipse((x+7,y,x+w-7,y+13),fill=(120,122,130));d.rectangle((x+w*.28,y+60,x+w*.72,y+82),fill=(236,216,214));d.rectangle((x+w*.34,y+92,x+w*.66,y+104),fill=(226,196,196))
        food(150,262,170,[(150,50,24),(186,84,36),(210,140,70),(96,30,18)],(196,150,110));food(800,190,190,[(120,34,20),(170,60,30),(210,150,80)],(110,66,40));food(210,440,220,[(70,96,34),(46,70,26),(120,140,60),(170,60,36)],(230,226,214));food(690,370,230,[(196,120,54),(150,54,28),(214,170,96),(90,110,44)],(234,224,206));can(326,72,112,252);can(538,156,122,330)
        d.polygon([(850,392),(1012,384),(1020,506),(856,508)],fill=(196,22,44));d.rectangle((880,424,992,446),fill=(238,214,214));d.rectangle((886,456,960,468),fill=(232,196,198));out('mural',im.filter(ImageFilter.GaussianBlur(1.6)).convert('RGBA'))
    if want('food'):   # four heaps of food for the pans, 2 x 2
        r=Random(31);im=Image.new('RGBA',(1024,1024),(60,30,12,255))
        for k,(bg,pal,lo,hi,asp) in enumerate((((70,28,8),[(156,74,26),(190,102,40),(120,46,18),(206,140,70),(84,110,36)],12,34,.45),((34,48,12),[(86,128,34),(120,156,50),(58,96,26),(150,176,84),(190,60,30)],10,40,.35),((60,16,8),[(130,38,20),(96,24,14),(160,62,30),(196,112,60),(70,100,34)],14,30,.8),((110,64,14),[(214,152,60),(232,184,96),(190,116,40),(240,214,150),(100,130,50)],8,30,.5))):
            q=Image.new('RGB',(512,512),bg);d=ImageDraw.Draw(q)
            for n in range(1700):
                x,y=r.uniform(-10,522),r.uniform(-10,522);L=r.uniform(lo,hi);w=L*asp*r.uniform(.7,1.2);a=r.uniform(0,3.14);c,s=math.cos(a),math.sin(a);u=(.45+.65*n/1700)*r.uniform(.8,1.15);col=r.choice(pal[:-1]) if r.random()<.9 else pal[-1];P=[(x+c*L/2*math.cos(g)-s*w/2*math.sin(g),y+s*L/2*math.cos(g)+c*w/2*math.sin(g)) for g in [k_*.785 for k_ in range(8)]]
                d.polygon([(X+2,Y+3) for X,Y in P],fill=tuple(int(v*.35) for v in col));d.polygon(P,fill=tuple(int(np.clip(v*u,0,255)) for v in col))
            im.paste(q.filter(ImageFilter.GaussianBlur(1.)),(k%2*512,k//2*512))
        out('food',im)
    if want('arrow'):   # green picture sticker in the shape of an arrow, 1.6 x .8
        r=Random(15);im=Image.new('RGBA',(640,320),(60,170,110,0));d=ImageDraw.Draw(im);P=[(10,80),(400,80),(400,14),(630,160),(400,306),(400,240),(10,240)];d.polygon(P,fill=(64,176,112,255));m=Image.new('L',im.size,0);ImageDraw.Draw(m).polygon([(24,94),(414,94),(414,40),(606,160),(414,280),(414,226),(24,226)],fill=255);q=Image.new('RGBA',im.size,(196,226,150,255));e=ImageDraw.Draw(q)
        for _ in range(90):x,y=r.uniform(0,640),r.uniform(0,320);w=r.uniform(12,44);e.ellipse((x-w,y-w*.6,x+w,y+w*.6),fill=r.choice([(240,240,200,255),(90,180,80,255),(230,120,70,255),(120,200,220,255),(250,250,250,255),(230,200,80,255)]))
        im.paste(q,(0,0),m);out('arrow',im)
    if want('cards'):   # violet price cards / small notices, 4 x 2
        r=Random(16);im=Image.new('RGBA',(512,256),(214,180,214,255));d=ImageDraw.Draw(im)
        for k in range(8):x,y=k%4*128,k//4*128;d.rectangle((x+2,y+2,x+125,y+125),fill=r.choice([(226,176,206),(206,170,214),(232,196,214)]));[d.rectangle((x+16,y+24+q*28,x+r.randrange(60,112),y+36+q*28),fill=(196,40,70)) for q in range(3)]
        out('cards',im)
    if want('ice'):   # front of the ice cream chests, 1.4 x .6 (photo 13)
        im=Image.new('RGBA',(700,300),(160,212,70,255));d=ImageDraw.Draw(im);d.polygon([(0,0),(700,0),(700,90),(0,150)],fill=(206,236,140,255));ctext(d,(250,90),'夏日之约',cjk(74),(70,120,30));ctext(d,(300,176),'冰爽一夏',cjk(60),(20,90,60));d.ellipse((470,60,660,280),fill=(250,250,240));d.rectangle((500,90,560,240),fill=(240,170,60));d.rectangle((580,110,634,240),fill=(230,120,130));out('ice',im)
    if want('exit'):im=Image.new('RGBA',(384,144),(20,130,70,255));d=ImageDraw.Draw(im);ctext(d,(160,72),'安全出口',cjk(60),(240,255,246));d.polygon([(300,72),(330,40),(330,60),(372,60),(372,84),(330,84),(330,104)],fill=(240,255,246));out('exit',im)
    if want('led'):    # LED board in the foyer: red dots (in_guanchou_foyer.md)
        im=Image.new('RGBA',(640,320),(14,8,8,255));d=ImageDraw.Draw(im);[ctext(d,(320,36+k*62),t,cjk(44 if k else 50),(255,60,40)) for k,t in enumerate(('观畴园','三楼：','二楼：','一楼：','欢迎光临'))];a=np.array(im);y,x=np.mgrid[0:320,0:640];a[((x%5==0)|(y%5==0))]=(14,8,8,255);out('led',Image.fromarray(a))
    sys.exit()
from inkit import *
from random import Random
def _h(h):return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in(0,2,4)])
T_='in_guanchou_f2_';S_='ins_guanchou_f2_'
kit.SIZE.update({T_+'tile':3.2,T_+'slate':2.4,T_+'pebble':1.6,T_+'stone':1.2,T_+'brown':1.2,T_+'grey':1.2,T_+'wash':.82,'gc_brick':2})
TILE,SLATE,PEB,STONE,BROWN,GREY,WASH,BRICK=[T_+n for n in('tile','slate','pebble','stone','brown','grey','wash')]+['gc_brick']
PLAIN.update({'gf_ceil':((.77,.76,.74),.85,0),'gf_wall':((.70,.69,.665),.8,0),'gf_cream':((.76,.71,.58),.7,0),'gf_void':((.004,.004,.0045),.95,0),'gf_duct':((.009,.009,.010),.8,0),'gf_bar':((.66,.62,.55),.5,0),
 'gf_cap':((.80,.79,.77),.6,0),'gf_joint':((.36,.36,.34),.6,0),'gf_frame':((.022,.020,.022),.45,0),'gf_part':((.33,.35,.355),.45,0),'gf_partt':((.42,.43,.43),.4,0),'gf_wood':((.34,.32,.285),.55,0),'gf_hole':((.04,.04,.04),.9,0),
 'gf_red':((.44,.004,.045),.38,0),'gf_blue':((.014,.017,.44),.36,0),'gf_top':((.82,.80,.70),.22,0),'gf_edge':((.018,.018,.020),.45,0),'gf_chrome':((.55,.55,.55),.25,.6),'gf_ss':((.30,.30,.295),.27,.72),'gf_ssd':((.24,.24,.24),.35,.5),
 'gf_panel':((.010,.052,.26),.4,0),'gf_mint':((.20,.50,.385),.12,0),'gf_mintd':((.15,.39,.31),.12,0),'gf_shade':((.016,.017,.019),.35,.2),'gf_shadei':((.85,.85,.82),.4,0),'gf_ac':((.78,.79,.79),.4,0),'gf_acd':((.03,.03,.035),.3,0),
 'gf_leaf':((.055,.150,.020),.6,0),'gf_leaf2':((.110,.220,.035),.6,0),'gf_leaf3':((.030,.085,.018),.6,0),'gf_culm':((.17,.23,.055),.55,0),'gf_pot':((.80,.79,.76),.3,0),'gf_soil':((.045,.034,.026),.95,0),'gf_cobble':((.105,.100,.098),.75,0),
 'gf_black':((.012,.012,.013),.3,0),'gf_tray':((.018,.014,.012),.4,0),'gf_yellow':((.80,.52,.006),.4,0),'gf_bench':((.72,.66,.42),.5,0),'gf_glassw':((.25,.33,.32),.2,0),'gf_white':((.80,.80,.79),.45,0),'gf_rail':((.78,.78,.76),.35,0),
 'gf_plank':((.32,.13,.025),.5,0),'gf_step':((.33,.27,.24),.6,0),'gf_foyer':((.30,.31,.31),.3,0),'gf_carpet':((.20,.008,.020),.95,0),'gf_wine':((.085,.022,.018),.7,0),'gf_beltr':((.60,.02,.03),.6,0),'gf_tree':((.02,.035,.012),.95,0),'gf_green':((.36,.78,.05),.4,0),'gf_pink':((.72,.36,.46),.4,0),
 'gf_f1':((.20,.045,.008),.6,0),'gf_f2':((.06,.11,.010),.6,0),'gf_f3':((.30,.12,.014),.6,0),'gf_f4':((.10,.018,.010),.6,0),'gf_rice':((.80,.78,.70),.7,0),'gf_melon':((.055,.19,.025),.35,0),'gf_melond':((.010,.05,.010),.35,0),'gf_flesh':((.62,.05,.045),.45,0),'gf_ygr':((.42,.66,.03),.35,0),'gf_crust':((.42,.17,.035),.5,0),'gf_dark':((.06,.040,.030),.6,0),'gf_vio':((.21,.10,.27),.5,0),'gf_poster':((.52,.53,.56),.5,0),'gf_purple':((.24,.05,.34),.4,0)})
EMIT.update({'gf_down':((1.,.96,.88),7.),'gf_slot':((.98,.99,1.),6.),'gf_pend':((1.,.97,.90),7.),'gf_spot':((1.,.86,.62),9.),'gf_cove':((.96,1.,.98),3.2),'gf_warm':((1.,.80,.46),4.5),'gf_gold':((1.,.50,.08),4.),'gf_case':((1.,.86,.84),.55),'gf_fridge':((.90,.96,1.),2.2),'gf_drop':((.62,.76,1.),3.),'gf_ball':((.95,1.,.98),2.5)})
XW,XE,YN,YS,XSW=-44.3,-1.7,14.6,-36.5,-30.2                 # room: west wall, wall to the foyer, north and south windows, west end of the south belt
ZO,ZI,ZB,BW,ZV=3.65,3.55,3.0,.55,4.55                         # outer ceiling, inner ceiling, foot and width of the curved bulkhead between them, black void
BX,BY,BS=-22.2,-5.0,-19.                                     # servery block: east face, north face, south face
BAYC=[24.14-29.7-7.04*k for k in range(6)];SILL,HEAD=.77,3.67
COLS=[(-9.1,0),(-16.45,0),(-16.6,-7.3),(-16.6,-14.6),(-9.1,-21.9),(-30.2,.4)]
# ---------------------------------------------------------------- the big curve: edge of the lower ceiling round the servery
CX,CY,CA,CB,CN=-31.7,-13.4,20.6,16.2,3.4
def curve(t):
    c,s=math.cos(t),math.sin(t);return (CX+CA*abs(c)**(2/CN)*(1 if c>0 else -1),CY+CB*abs(s)**(2/CN)*(1 if s>0 else -1))
def _arc():
    P=[curve(-math.pi/2+math.pi*k/1600) for k in range(1601)];P=[p for p in P if p[0]>=(XSW if p[1]<CY else XW)];P[0]=(XSW,P[0][1]);P[-1]=(XW,P[-1][1]);A=[0.]
    for p,q in zip(P,P[1:]):A.append(A[-1]+math.dist(p,q))
    return P,A
_P,_A=_arc();ARC=_A[-1]
def at(s,off=0.):
    """point of the curve s metres from its south-west end, `off` metres outwards; also the outward normal"""
    s=min(max(s,0),ARC);lo,hi=0,len(_A)-1
    while hi-lo>1:
        m=(lo+hi)//2
        if _A[m]<=s:lo=m
        else:hi=m
    f=(s-_A[lo])/(_A[hi]-_A[lo]);p,q=_P[lo],_P[hi];d=math.dist(_P[max(lo-6,0)],_P[min(hi+6,len(_P)-1)]);a,b=_P[max(lo-6,0)],_P[min(hi+6,len(_P)-1)];n=((b[1]-a[1])/d,-(b[0]-a[0])/d)
    return (p[0]+(q[0]-p[0])*f+n[0]*off,p[1]+(q[1]-p[1])*f+n[1]*off),n
def where(x=None,y=None,north=True):
    """arc length where the curve crosses x (north or south part) or y (east part)"""
    best=min(range(len(_P)),key=lambda i:(abs(_P[i][0]-x) if x is not None else abs(_P[i][1]-y))+(0 if x is None or (_P[i][1]>CY)==north else 99));return _A[best]
def strip(b,s0,s1,o0,o1,z,m,step=1.,up=True,cap=.0):
    """flat ribbon along the curve between two offsets (numbers or functions of s)"""
    f0=o0 if callable(o0) else lambda s:o0;f1=o1 if callable(o1) else lambda s:o1;n=max(1,round((s1-s0)/step))
    for i in range(n):
        a,c=s0+(s1-s0)*i/n,s0+(s1-s0)*(i+1)/n;q=[(*at(a,f0(a))[0],z),(*at(a,f1(a))[0],z),(*at(c,f1(c))[0],z),(*at(c,f0(c))[0],z)];b.face(q if up else q[::-1],m)
def inside(p,L):
    c=False
    for (x0,y0),(x1,y1) in zip(L,L[1:]+L[:1]):
        if (y0>p[1])!=(y1>p[1]) and p[0]<x0+(p[1]-y0)*(x1-x0)/(y1-y0):c=not c
    return c
# ================================================================== furniture
def pipe(b,P,r,m,seg=5):
    """bent tube through the points"""
    P=[V(p) for p in P];R=[]
    for i,p in enumerate(P):
        d=((P[i+1]-p).normalized() if i<len(P)-1 else V())+((p-P[i-1]).normalized() if i else V());d.normalize();u=d.cross(V((0,0,1)) if abs(d.z)<.9 else V((1,0,0))).normalized();w=d.cross(u);R.append([p+u*r*math.cos(2*math.pi*k/seg)+w*r*math.sin(2*math.pi*k/seg) for k in range(seg)])
    for A,C in zip(R,R[1:]):
        for k in range(seg):j=(k+1)%seg;b.face([A[k],A[j],C[j],C[k]],m,smooth=True)
def shell(b,G,t,m):
    """curved plate from a grid of points, thickness t along -normal (approx. z/y): front, back and rim"""
    n,k=len(G),len(G[0]);N=[]
    for i in range(n):
        N.append([])
        for j in range(k):
            a=V(G[min(i+1,n-1)][j])-V(G[max(i-1,0)][j]);c=V(G[i][min(j+1,k-1)])-V(G[i][max(j-1,0)]);N[-1].append(a.cross(c).normalized())
    K=[[V(G[i][j])-N[i][j]*t for j in range(k)] for i in range(n)]
    for i in range(n-1):
        for j in range(k-1):b.face([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]],m,smooth=True);b.face([K[i][j],K[i][j+1],K[i+1][j+1],K[i+1][j]],m,smooth=True)
    rim=[(i,0) for i in range(n)]+[(n-1,j) for j in range(1,k)]+[(i,k-1) for i in range(n-2,-1,-1)]+[(0,j) for j in range(k-2,0,-1)]
    for (i,j),(p,q) in zip(rim,rim[1:]+rim[:1]):b.face([G[i][j],K[i][j],K[p][q],G[p][q]],m)
def _chair(name,m):
    """plastic shell chair on a steel sled frame, sits facing +y"""
    b=B(name);X=(-.20,-.10,0,.10,.20)
    shell(b,[[(x*1.04,y,.440+.012*(abs(x)/.2)**2+(.012 if y<-.15 else 0)-(.022 if y>.19 else 0)) for y in(-.20,-.06,.10,.21)] for x in X],.014,m)
    shell(b,[[(x*1.12,-.215-.055*(z-.52)/.3-.045*(1-(x/.2)**2),z+(.03-.085*(abs(x)/.2)**2.2 if z>.75 else 0)) for z in(.535,.66,.80)] for x in X[::-1]],.012,m)
    for s in(-1,1):
        pipe(b,[(s*.215,-.265,.79),(s*.215,-.225,.47),(s*.225,-.20,.38),(s*.235,-.26,.012),(s*.235,.24,.012),(s*.215,.17,.425),(s*.19,-.18,.425)],.0095,'gf_chrome',4)
    for y in(-.20,.20):b.box(-.235,.235,y-.008,y+.008,.004,.018,'gf_chrome','b')
    return b.build()
def chair_red():return _chair('chair_red','gf_red')
def chair_blue():return _chair('chair_blue','gf_blue')
def _top(b,w,d,z=.75):
    c=.05;P=[(-w/2+c,-d/2),(w/2-c,-d/2),(w/2,-d/2+c),(w/2,d/2-c),(w/2-c,d/2),(-w/2+c,d/2),(-w/2,d/2-c),(-w/2,-d/2+c)];b.prism(P,z-.032,z-.002,'gf_edge',True,True);b.fill([(x*(1-.022/w*2),y*(1-.022/d*2),z) for x,y in P],'gf_top')
def table4():
    """1.2 x .7, four black legs with cross rails (photos 03, 20, 23)"""
    b=B('table4');_top(b,1.2,.7);l=.045
    for x in(-.54,.54):
        for y in(-.29,.29):b.box(x-l/2,x+l/2,y-l/2,y+l/2,0,.718,'gf_edge','tb')
        b.box(x-.015,x+.015,-.27,.27,.50,.54,'gf_edge','sn')
    for y in(-.29,.29):b.box(-.52,.52,y-.012,y+.012,.655,.718,'gf_edge','tew')
    b.box(-.52,.52,-.015,.015,.50,.54,'gf_edge','ew');return b.build()
def table1():
    """two-seat table on one black leg with a cross foot (photo 08)"""
    b=B('table1');_top(b,.75,.62);b.box(-.03,.03,-.03,.03,.03,.72,'gf_edge','tb')
    for a in(0,90):
        with b.at(r=a):b.xz([(-.27,.005),(.27,.005),(.27,.02),(.05,.055),(-.05,.055),(-.27,.02)],-.028,.028,'gf_edge')
    b.box(-.12,.12,-.12,.12,.70,.718,'gf_edge','t');return b.build()
def pendant():
    """dome lamp, origin at the rim"""
    b=B('pendant');b.lathe([(.205,0),(.195,.06),(.155,.13),(.085,.18),(.062,.20),(.055,.275),(.02,.30),(0,.30)],'gf_shade',14);b.lathe([(.19,.004),(.15,.10),(0,.13)][::-1],'gf_shadei',12);b.lathe([(0,.018),(.165,.018)],'gf_pend',12);b.cyl(.006,.30,1.35,'gf_shade',seg=4,cap=False);return b.build()
def down():
    b=B('down');b.lathe([(0,-.004),(.055,-.004)],'gf_down',8,smooth=False);b.lathe([(.055,-.004),(.058,-.010),(.078,-.006),(.082,0)],'gf_white',8);return b.build()
def drop():
    b=B('drop');b.lathe([(0,0),(.035,.03),(.055,.10),(.05,.20),(.02,.30),(0,.31)],'gf_drop',8);b.cyl(.004,.31,.85,'gf_shade',seg=4,cap=False);return b.build()
def ac():
    """standing air conditioner, front to -y"""
    b=B('ac');b.box(-.29,.29,-.20,.20,.06,1.85,'gf_ac','b');b.box(-.27,.27,-.17,.19,0,.06,'gf_acd','bt');b.box(-.25,.25,-.206,-.20,1.60,1.80,'gf_acd','nb');b.box(-.07,.07,-.206,-.20,1.36,1.42,'gf_ssd','n')
    for k in range(9):b.box(-.23,.23,-.205,-.20,.30+k*.07,.335+k*.07,'gf_partt','n')
    return b.build()
def rack():
    """steel tray trolley with brown trays, 1.0 x .6 (photos 06, 10)"""
    b=B('rack')
    for x in(-.5,.5):
        for y in(-.28,.28):b.box(x-.02,x+.02,y-.02,y+.02,.14,1.34,'gf_ss','b');b.cyl(.05,0,.10,'gf_black',x,y,6)
    for z in(.22,.60,.98,1.32):
        for y in(-.28,.28):b.box(-.48,.48,y-.012,y+.012,z-.015,z+.015,'gf_ss','ew')
        for x in(-.5,.5):b.box(x-.012,x+.012,-.26,.26,z-.015,z+.015,'gf_ss','sn')
    for z in(.24,.62,1.00):
        for x in(-.24,.24):b.box(x-.21,x+.21,-.25,.25,z,z+.27,'gf_tray','b')
        for k in range(4):b.box(-.46,.46,-.262,-.25,z+.045+k*.06,z+.055+k*.06,'gf_ssd','n');b.box(-.46,.46,.25,.262,z+.045+k*.06,z+.055+k*.06,'gf_ssd','s')
    return b.build()
def _leaf(b,r,p,L,w,m,dr=None):
    a=r.uniform(0,2*math.pi);e=r.uniform(-1.15,.15) if dr is None else dr;d=V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)));s=V((-math.sin(a),math.cos(a),r.uniform(-.4,.4))).normalized()*w/2;p=V(p);q=p+d*L*.42;t=p+d*L-V((0,0,L*.14));b.face([p,q-s,t,q+s],m)
def _bamboo(name,seed,h,n,leaves,sp):
    b=B(name);r=Random(seed)
    for k in range(n):
        a=r.uniform(0,6.28);d=r.uniform(.05,sp);x,y=d*math.cos(a),d*math.sin(a);H=h*r.uniform(.78,1.);tx,ty=x+r.uniform(-.16,.16)*h/3,y+r.uniform(-.16,.16)*h/3;P=[(x,y,0),((x*2+tx)/3+r.uniform(-.03,.03),(y*2+ty)/3,H*.45),(tx,ty,H)];b.tube(P[0],P[1],.013,'gf_culm',4);b.tube(P[1],P[2],.012,'gf_culm',4,.004)
        for q in range(leaves//n):
            t=r.uniform(.05,1.)**.85;f=(t-.45)/.55 if t>.45 else t/.45;A,C=(P[1],P[2]) if t>.45 else (P[0],P[1]);c=[A[i]+(C[i]-A[i])*f for i in range(3)];o=r.uniform(.02,.30);w=r.uniform(0,6.28);_leaf(b,r,(c[0]+o*math.cos(w),c[1]+o*math.sin(w),c[2]+r.uniform(-.05,.05)),r.uniform(.13,.24),r.uniform(.018,.032),r.choice(('gf_leaf','gf_leaf','gf_leaf2','gf_leaf3')))
    return b.build()
def bamboo():return _bamboo('bamboo',1,3.45,5,2300,.30)
def bamboo2():return _bamboo('bamboo2',2,2.3,6,620,.30)
def bamboo3():return _bamboo('bamboo3',5,1.7,7,420,.22)
def fern():
    b=B('fern');r=Random(4)
    for k in range(46):
        a=r.uniform(0,6.28);L=r.uniform(.22,.5);h=r.uniform(.12,.46);P=[V((L*t*math.cos(a),L*t*math.sin(a),h*math.sin(t*2.3))) for t in(0,.35,.7,1.)];s=V((-math.sin(a),math.cos(a),0))
        for (p,q),(w0,w1) in zip(zip(P,P[1:]),((.012,.030),(.030,.026),(.026,.003))):b.face([p-s*w0,q-s*w1,q+s*w1,p+s*w0],('gf_leaf','gf_leaf2','gf_leaf3')[k%3])
    return b.build()
def pot():
    b=B('pot');b.lathe([(0,0),(.13,0),(.17,.16),(.21,.38),(.225,.40),(.20,.40),(.185,.33),(0,.33)],'gf_pot',14);return b.build()
def cobbles():
    """a patch of river stones, about .9 x .45"""
    b=B('cobbles');r=Random(8)
    for k in range(34):
        x,y=r.uniform(-.43,.43),r.uniform(-.21,.21);a=r.uniform(.035,.065);s=r.uniform(0,180)
        with b.at(x,y,.012,s):b.push(Matrix.Scale(1.4,4,(1,0,0))@Matrix.Scale(.62,4,(0,0,1)));b.lathe([(a,0),(a*.72,a*.72),(0,a)],'gf_cobble',6);b.pop()
    return b.build()
def post():
    """belt post"""
    b=B('post');b.lathe([(0,.0),(.16,0),(.16,.02),(.03,.045),(.022,.06),(.022,.90),(.03,.90),(.03,.96),(0,.965)],'gf_ss',8);return b.build()
def wet():
    b=B('wet')
    for s in(-1,1):
        q=[(-.14,s*.13,0),(.14,s*.13,0),(.10,s*.012,.60),(-.10,s*.012,.60)];b.face(q if s<0 else q[::-1],'gf_yellow');q=[(-.05,s*.071,.30),(.05,s*.071,.30),(0,s*.052,.40)];b.face(q if s<0 else q[::-1],'gf_black');q=[(-.07,s*.112,.10),(.07,s*.112,.10),(.066,s*.099,.17),(-.066,s*.099,.17)];b.face(q if s<0 else q[::-1],'gf_black')
    return b.build()
def pan(m='gf_f1',seed=0,name='pan'):
    """steel food pan .33 x .50 with a heap of food, z=0 the counter sheet"""
    b=B(name);r=Random(seed);b.box(-.17,.17,-.26,.26,.0,.045,'gf_ss','bt')
    b.box(-.155,.155,-.245,.245,.012,.0121,m,'bsenw');n=6;Z=[[.012+.05*math.sin(math.pi*i/n)**.6*math.sin(math.pi*j/n)**.6*r.uniform(.5,1.25) for j in range(n+1)] for i in range(n+1)]
    for i in range(n):
        for j in range(n):
            C=((0,0),(1,0),(1,1),(0,1));u0,v0=((0,.5),(.5,.5),(0,0),(.5,0))[(seed-1)%4];b.face([(-.155+.31*(i+p)/n,-.245+.49*(j+q)/n,Z[i+p][j+q]) for p,q in C],S_+'food',[(u0+.01+.30*(i+p)/n,v0+.01+.48*(j+q)/n) for p,q in C])
    return b.build()
def pan1():return pan('gf_f1',1,'pan1')
def pan2():return pan('gf_f2',2,'pan2')
def pan3():return pan('gf_f4',3,'pan3')
def pan4():return pan('gf_f3',4,'pan4')
def loaves():
    """tray .33 x .5 of golden loaves"""
    b=B('loaves');b.box(-.165,.165,-.25,.25,0,.012,'gf_dark','b')
    for x in(-.082,.082):
        for y in(-.165,0,.165):
            with b.at(x,y,.012):b.push(Matrix.Scale(1.0,4)@Matrix.Scale(1.05,4,(0,1,0)));b.lathe([(.066,0),(.072,.03),(.056,.066),(.026,.084),(0,.088)],'gf_crust',9);b.pop()
    return b.build()
def plates():
    """tray with four plates of food on the upper shelf"""
    b=B('plates');b.box(-.24,.24,-.17,.17,0,.018,'gf_tray','b');r=Random(3)
    for k,(x,y) in enumerate(((-.12,-.08),(.12,-.08),(-.12,.09),(.12,.09))):c=('gf_yellow','gf_pink','gf_yellow','gf_white')[k];b.lathe([(.05,.018),(.105,.045)],c,10,x,y);b.lathe([(.085,.040),(.05,.062),(0,.075)],('gf_f1','gf_f3','gf_f2','gf_rice')[k],8,x,y)
    return b.build()
def stack():
    """pile of plates"""
    b=B('stack')
    for k in range(9):b.lathe([(.06,.02*k),(.11,.02*k+.022)],'gf_yellow',10)
    b.lathe([(.0,.166),(.06,.166)],'gf_yellow',10);return b.build()
def bowls():
    b=B('bowls')
    for x in(-.12,.12):
        for k in range(4+(x>0)):b.lathe([(.035,.026*k),(.075,.026*k+.045)],'gf_pink',9,x)
    return b.build()
def melon():
    b=B('melon');S=22;AN=[2*math.pi*(i//2+(.0 if i%2==0 else .60+.08*math.sin(i*2.3)))/(S/2) for i in range(S)]+[2*math.pi]
    for j in range(8):
        for i in range(S):
            a0,a1=AN[i],AN[i+1];t0,t1=math.pi*j/8,math.pi*(j+1)/8;f=lambda a,t:(.20*math.cos(t),.15*math.sin(t)*math.cos(a),.15+.15*math.sin(t)*math.sin(a));q=[f(a0,t0),f(a0,t1),f(a1,t1),f(a1,t0)]
            b.face([V(p) for p in q][::-1] if j else [q[1],q[2],q[0]][::-1],'gf_melond' if i%2 else 'gf_melon',smooth=True)
    return b.build()
def stackg():
    """pile of yellow-green plates of the fruit stand"""
    b=B('stackg')
    for k in range(12):b.lathe([(.05,.02*k),(.085,.02*k+.02)],'gf_ygr',10)
    return b.build()
def slices():
    """tray of cut water melon"""
    b=B('slices');b.box(-.24,.24,-.17,.17,0,.018,'gf_tray','b')
    for i in range(4):
        for j in range(2):
            x,y=-.17+i*.115,-.08+j*.16;b.face([(x,y-.06,.02),(x+.03,y,.13),(x,y+.06,.02)],'gf_flesh');b.face([(x+.05,y+.06,.02),(x+.03,y,.13),(x+.05,y-.06,.02)],'gf_flesh');b.box(x,x+.05,y-.06,y+.06,.018,.03,'gf_melon','b')
    return b.build()
def freezer():
    """ice cream chest 1.4 x .7 with sliding glass"""
    b=B('freezer');b.box(-.7,.7,-.35,.35,.06,.80,'gf_white','b');b.box(-.7,.7,-.35,.35,.80,.86,'gf_acd','tb');b.box(-.64,.64,-.29,.29,.805,.8051,'gf_glassw','bsenw');b.face([(-.68,-.356,.12),(.68,-.356,.12),(.68,-.356,.74),(-.68,-.356,.74)],S_+'ice',[(0,0),(1,0),(1,1),(0,1)])
    for x in(-.03,.6):b.box(x,x+.03,-.33,.33,.86,.885,'gf_ss','b')
    b.box(-.68,.68,-.33,.33,.0,.06,'gf_acd','bt');return b.build()
def ballp():
    b=B('ballp');b.ball(.085,0,0,0,'gf_ball',10);b.cyl(.03,.07,.16,'gf_shade',seg=6);return b.build()
def cart():
    """folded steel tray trolley of the landing (foyer 10)"""
    b=B('cart')
    for y in(-.26,.26):b.box(-.02,.02,y-.018,y+.018,.10,.98,'gf_ss','b');b.cyl(.045,0,.09,'gf_black',0,y,6)
    for z in(.2,.5,.8,.96):b.box(-.015,.015,-.24,.24,z,z+.03,'gf_ss','sn')
    b.box(-.035,.035,-.22,.22,.26,.74,'gf_ssd');return b.build()
def screen():
    """steel frame with grey glass: one bay 1.45 wide, 2.05 high, with ball finial at its left post"""
    b=B('screen');b.box(-.03,.03,-.03,.03,0,2.16,'gf_ss','b');b.ball(.05,0,0,2.20,'gf_ss',8);b.box(.03,1.45,-.02,.02,2.02,2.07,'gf_ss','ew');b.box(.03,1.45,-.02,.02,.92,.96,'gf_ss','ew');b.box(.03,1.45,-.02,.02,.05,.09,'gf_ss','ew');b.box(.03,1.45,-.006,.006,.96,2.02,'gf_glassw','tbew');b.box(.03,1.45,-.006,.006,.09,.92,'gf_part','tbew');return b.build()
ITEMS={f.__name__:f for f in(chair_red,chair_blue,table4,table1,pendant,down,drop,ac,rack,bamboo,bamboo2,bamboo3,fern,pot,cobbles,post,wet,pan1,pan2,pan3,pan4,loaves,plates,stack,bowls,melon,stackg,slices,freezer,ballp,cart,screen)}
# ================================================================== shell
def sign(b,name,p,w,h,face='s',uv=None):
    """picture on an upright quad, p its bottom middle, facing s, n, e, w or an angle (degrees, 0 = towards -y, counter-clockwise)"""
    a=math.radians({'s':0,'e':90,'n':180,'w':270}.get(face,face));c,s=math.cos(a)*w/2,math.sin(a)*w/2;x,y,z=p;u0,v0,u1,v1=uv or (0,0,1,1);b.face([(x-c,y-s,z),(x+c,y+s,z),(x+c,y+s,z+h),(x-c,y-s,z+h)],S_+name,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
def quad(b,x0,x1,y0,y1,z,m,up=True):
    q=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)];b.face(q if up else q[::-1],m)
def wx(b,y,x0,x1,z0,z1,m,n):
    """wall along x at y; n=+1 looks to +y, -1 to -y"""
    q=[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)];b.face(q if n<0 else q[::-1],m)
def wy(b,x,y0,y1,z0,z1,m,n):
    q=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)];b.face(q if n>0 else q[::-1],m)
def windows(R,b,y,n,cs,x0,x1,zt):
    """window wall at y looking to n (+1: seen from the south side it faces north ...); cs bay centres; brick strip and dark frames, stepped white pier heads, cupboards with holes under the sills"""
    W=2.8;f=lambda x,d,z:(x,y-n*d,z)                                   # d metres into the room; n=+1 for the north wall
    def fc(p,m,uv=None):b.face(p if n>0 else p[::-1],m,uv)
    def bx(xa,xb,d0,d1,z0,z1,m,skip=''):
        ya,yb=sorted((y-n*d0,y-n*d1));b.box(xa,xb,ya,yb,z0,z1,m,skip)
    E=sorted([x0]+[v for c in cs for v in(c-W,c+W)]+[x1]);wallm='gf_wall'
    fc([f(x0,0,HEAD),f(x1,0,HEAD),f(x1,0,zt),f(x0,0,zt)],wallm)
    for a,c in zip(E[::2],E[1::2]):
        if c-a>.05:fc([f(a,0,0),f(c,0,0),f(c,0,HEAD),f(a,0,HEAD)],wallm)
    for c in cs:
        a,e=c-W,c+W;fc([f(a,0,0),f(e,0,0),f(e,0,SILL),f(a,0,SILL)],wallm)
        D=.16;fd='gf_frame'
        fc([f(a,0,SILL),f(e,0,SILL),f(e,-D,SILL),f(a,-D,SILL)],'gf_wood')
        fc([f(a,-D,HEAD),f(e,-D,HEAD),f(e,0,HEAD),f(a,0,HEAD)],wallm);fc([f(a,0,SILL),f(a,-D,SILL),f(a,-D,HEAD),f(a,0,HEAD)],wallm);fc([f(e,-D,SILL),f(e,0,SILL),f(e,0,HEAD),f(e,-D,HEAD)],wallm)
        sk='n' if n>0 else 's'
        def bar(xa,xb,za,zb,o=0):bx(xa,xb,-D,-D+.06+o,za,zb,fd,sk)
        bar(a,e,SILL,SILL+.06);bar(a,e,HEAD-.05,HEAD);bar(a,a+.05,SILL,HEAD);bar(e-.05,e,SILL,HEAD);bar(a,e,2.71,2.78,.01);bar(a,e,2.18,2.25,.01)
        br=.36                                                         # the brick pier outside shows in the outermost light on both sides
        for xa,xb in((a,a+br),(e-br,e)):fc([f(xa,-D-.10,SILL),f(xb,-D-.10,SILL),f(xb,-D-.10,HEAD),f(xa,-D-.10,HEAD)],BRICK)
        for k,x in enumerate((a+br,a+br+(2*W-2*br)/4,c,e-br-(2*W-2*br)/4,e-br)):bar(x-.025,x+.025,SILL,HEAD,-.012)
        for x in(a+1.05,e-1.05,c+.6):bar(x-.018,x+.018,2.25,2.71,-.016)
        # cupboards with rows of holes under the sill
        bx(a-.0,e,0,.22,.0,SILL-.04,'gf_wood','b'+sk+'ew');bx(a,e,0,.26,SILL-.04,SILL,'gf_partt',sk)
        for k in range(1,6):x=a+k*2*W/6;bx(x-.004,x+.004,.22,.224,.06,SILL-.06,'gf_joint','tb'+sk)
        for k in range(12):
            for j in range(2):x=a+.25+k*(2*W-.5)/11;bx(x-.022,x+.022,.22,.2235,.38+j*.11,.424+j*.11,'gf_hole','tbew'+sk)
        o=.06;p=[f(a+.05,o,SILL+.03),f(e-.05,o,SILL+.03),f(e-.05,o,HEAD-.03),f(a+.05,o,HEAD-.03)];R.window(p if n>0 else p[::-1],.8)
        q=[f(a,-.6,SILL),f(e,-.6,SILL),f(e,-.6,HEAD+1.),f(a,-.6,HEAD+1.)];R.window(q[::-1] if n>0 else q,.45)          # daylight on the trees
    for x in sorted({round(v,2) for c in cs for v in(c-3.52,c+3.52)}):   # piers with the stepped heads
        xa,xb=max(x-.50,x0),min(x+.50,x1)
        if xb-xa<.3:continue
        bx(xa,xb,0,.34,0,2.5,'gf_wall','b'+sk)
        if xb-xa>.9:bx(x-.38,x+.38,.34,.37,0,2.5,GREY,'bt'+sk)
        for k,(z0_,z1_,g) in enumerate(((2.5,2.62,.03),(2.62,2.92,.09),(2.92,3.02,.05),(3.02,3.36,.11),(3.36,3.44,.06),(3.44,min(zt,3.9),.13))):bx(max(xa-g,x0),min(xb+g,x1),0,.34+g,z0_,z1_,'gf_cap',sk)
    # trees and sky outside
    X0,X1=min(cs)-7.04,max(cs)+7.04;k=0;x=X0;o=-2.6
    while x<X1-.01:
        q=[f(x,o,-4),f(x+7.04,o,-4),f(x+7.04,o,6),f(x,o,6)];u=[(0,0),(.5,0),(.5,1),(0,1)] if k%2==0 else [(.5,0),(1,0),(1,1),(.5,1)];b.face(q if n>0 else q[::-1],S_+'trees',u if n>0 else u[::-1]);x+=7.04;k+=1
    fc([f(X0,-4.2,-4),f(X1,-4.2,-4),f(X1,-4.2,7),f(X0,-4.2,7)],'in_sky')
    fc([f(X0,-.9,7),f(X0,-4.2,7),f(X1,-4.2,7),f(X1,-.9,7)],'in_sky')
def column(b,x,y,zt,w=.96):
    """grey panels with a joint at .95 and 2.0, white stepped head"""
    h=w/2;zc=zt-.62
    for z0,z1 in((0,.95),(.955,zc)):b.box(x-h,x+h,y-h,y+h,z0,z1,GREY,'tb')
    b.box(x-h+.004,x+h-.004,y-h+.004,y+h-.004,.95,.955,'gf_joint','tb')
    for sx in(-1,1):
        for sy in(-1,1):b.box(x+sx*(h-.02)-.026,x+sx*(h-.02)+.026,y+sy*(h-.02)-.026,y+sy*(h-.02)+.026,0,.95,'gf_ss','tb')
    for z0,z1,g in((zc,zc+.10,.05),(zc+.10,zt-.12,.12),(zt-.12,zt,.17)):b.box(x-h-g,x+h+g,y-h-g,y+h+g,z0,z1,'gf_cap','t')
def floors(b):
    # overlays 8 mm proud; the tiles below are left out where covered
    s0,s1=where(x=-27.,north=False),where(x=-20.5);tap=lambda s:min(1,(s-s0)/4+.35,(s1-s)/3+.18)
    fi=lambda s:-.55 if at(s)[0][1]<-3.4 else (.0 if at(s)[0][1]>-1 else -.55+.55*(at(s)[0][1]+3.4)/2.4);fo=lambda s:max(fi(s)+.3,2.35*tap(s))
    strip(b,s0,s1,fi,fo,.008,PEB,.7);n=70;RING=[at(s0+(s1-s0)*k/n,fi(s0+(s1-s0)*k/n))[0] for k in range(n+1)]+[at(s0+(s1-s0)*k/n,fo(s0+(s1-s0)*k/n))[0] for k in range(n,-1,-1)]
    NS=[(-1.9,5.55),(-3.2,4.6),(-4.3,4.1),(-7.0,3.75),(-9.2,3.68),(-11.2,3.8),(-13.4,4.0),(-16.,4.25),(-19.5,4.5),(-24,4.7),(-30,4.8),(-37,4.7),(-42,4.5)];NN=[(-42,5.7),(-37,6.35),(-30,6.55),(-24,6.5),(-19,6.35),(-14.8,6.1),(-12,5.95),(-8.3,5.82),(-4,5.62)]
    b.fill([(*p,.008) for p in(NS+NN)[::-1]],SLATE)
    I=[at(s,-.56)[0] for s in[where(y=-20.5)+(where(y=-3.6)-where(y=-20.5))*k/14 for k in range(15)]];ES=I+[(-18.4,-3.4),(-18.4,-20.5)];b.fill([(*p,.008) for p in ES],SLATE)
    cov=[RING,NS+NN,ES];c=1.2
    H=[(XE,YN),(XW,YN),(XW,BY),(BX,BY),(BX,BS),(XSW,BS),(XSW,YS),(XE,YS)]
    i0=int(math.floor(XW/c));
    for i in range(i0,1):
        for j in range(int(math.floor(YS/c)),int(math.ceil(YN/c))+1):
            x0,x1=max(i*c,XW),min((i+1)*c,XE);y0,y1=max(j*c,YS),min((j+1)*c,YN)
            if x1<=x0+1e-6 or y1<=y0+1e-6:continue
            parts=[(x0,x1,y0,y1)]
            if x0<BX and y0<BY and y1>BS:                         # servery block
                parts=[]
                if x1>BX:parts.append((BX,x1,y0,y1))
                if y1>BY:parts.append((x0,min(x1,BX),BY,y1))
                if y0<BS:parts.append((x0,min(x1,BX),y0,BS))
            for a,d,e,g in parts:
                if a<XSW and e<BY and g<=BS+1e-6:a=max(a,XSW)
                if a>=d-1e-6:continue
                if any(all(inside(p,L) for p in((a,e),(d,e),(d,g),(a,g),((a+d)/2,(e+g)/2))) for L in cov):continue
                quad(b,a,d,e,g,0,TILE)
    # black tiles on the way in, green arrows before the counter
    for x0,x1,y0,y1 in((-4.55,-3.35,.95,2.12),(-4.55,-3.35,2.80,3.40)):quad(b,x0,x1,y0,y1,.007,'gf_black')
    for x,y,a in((-20.6,-1.0,200),(-22.6,-1.2,172)):
        c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a));P=[(x+c_*u-s_*v,y+s_*u+c_*v,.007) for u,v in((-.8,-.4),(.8,-.4),(.8,.4),(-.8,.4))];b.face(P,S_+'arrow',[(0,0),(1,0),(1,1),(0,1)])
NEDGE=[(-1.7,4.75),(-3.0,4.15),(-4.5,3.82),(-6.5,3.66),(-9.3,3.62),(-13,3.85),(-17,4.15),(-21,4.45),(-26,4.7),(-32,4.8),(-38,4.7),(XW,4.4)]
def nedge(x):
    for (a,p),(c,q) in zip(NEDGE,NEDGE[1:]):
        if c<=x<=a:return p+(q-p)*(x-a)/(c-a)
    return NEDGE[0][1] if x>-2 else NEDGE[-1][1]
S0C,S1C=0.,where(y=-21.5)
def cres(s):
    """outer edge of the black crescent of the south belt, as an offset from the curve"""
    f=min(1,max(0,(S1C-s)/(S1C-S0C)));return 2.2+3.75*min(1,(f*1.9)**.62)
E_BLK=[[(-4.55,-.4),(-5.7,-.4),(-5.9,-9.9),(-9.9,-10.6),(-9.4,-12.6),(-6.2,-12.0),(-4.75,-12.0)]]+[[(x+.65,y+.45),(x-.65,y+.45),(x-.65,y-.45),(x+.65,y-.45)] for x,y in((-5.6,-14.6),(-5.5,-16.9),(-5.4,-19.2))]+[[(-7.9+1.15*math.cos(2*math.pi*k/24),-19.6+1.15*math.sin(2*math.pi*k/24)) for k in range(24)],[(-6.2,.55),(-7.9,.55),(-7.9,2.15),(-6.2,2.15)]]
DISCS=[(-6.05,7.15),(-9.25,10.65)]
def ceilings(R,b,g):
    C=[at(ARC*k/150)[0] for k in range(151)]
    CR_I=[at(S0C+(S1C-S0C)*k/44,2.2)[0] for k in range(45)];CR_O=[at(S0C+(S1C-S0C)*k/44,cres(S0C+(S1C-S0C)*k/44))[0] for k in range(44,-1,-1)];CR_O[-1]=(XSW,CR_O[-1][1]);CR_I[0]=(XSW,CR_I[0][1])
    # outer ceiling in two pieces: ribbon between the curve and the crescent, and the rest
    b.fill([(*p,ZO) for p in OUTER(C,CR_I,CR_O)],'gf_ceil',[[(*p,ZO) for p in h] for h in E_BLK])
    # fascia washed by spots, small shadow step above it
    n=round(ARC/1.25);H=ZO-ZI
    for k in range(n):
        for h in(0,.5,1.,1.5):
            a,c=ARC*(k+h/2)/n,ARC*(k+(h+.5)/2)/n;p,q=at(a)[0],at(c)[0];uv=[(k+h/2,.0),(k+(h+.5)/2,.0),(k+(h+.5)/2,.995),(k+h/2,.995)];b.face([(*p,ZB),(*q,ZB),(*q,ZO),(*p,ZO)],WASH,uv);p2,q2=at(a,-BW)[0],at(c,-BW)[0];b.face([(*q2,ZB),(*p2,ZB),(*p2,ZI),(*q2,ZI)],WASH,[uv[1],uv[0],uv[3],uv[2]]);b.face([(*q,ZB),(*p,ZB),(*p2,ZB),(*q2,ZB)],'gf_ceil')
        p,_n=at(ARC*(k+.5)/n,.10);g.lathe([(0,ZO-.012),(.045,ZO-.012)],'gf_spot',6,*p,smooth=False);p,_n=at(ARC*(k+.5)/n,-BW-.10);g.lathe([(0,ZI-.012),(.045,ZI-.012)],'gf_spot',6,*p,smooth=False)
    # the stepped edge of the white ceiling against the black
    def edge(L,m='gf_ceil',top=ZV):
        for (p,q) in zip(L,L[1:]):b.face([(*p,ZO),(*q,ZO),(*q,ZO+.30),(*p,ZO+.30)],m);b.face([(*p,ZO+.30),(*q,ZO+.30),(*q,top),(*p,top)],'gf_void')
    edge(NEDGE);edge(CR_I);edge(CR_O)
    for h in E_BLK:
        for p,q in zip(h,h[1:]+h[:1]):b.face([(*p,ZO),(*q,ZO),(*q,ZO+.03),(*p,ZO+.03)],'gf_ceil');b.face([(*p,ZO+.03),(*q,ZO+.03),(*q,4.2),(*p,4.2)],'gf_void')
        b.fill([(*p,4.2) for p in h],'gf_void')
    for L_,s_,t_ in((CR_I,S0C,S1C),):
        strip(b,s_,t_,1.72,2.2,ZO-.05,'gf_ceil',1.,False);[b.face([(*at(s_+(t_-s_)*k/60,1.72)[0],ZO-.05),(*at(s_+(t_-s_)*(k+1)/60,1.72)[0],ZO-.05),(*at(s_+(t_-s_)*(k+1)/60,1.72)[0],ZO),(*at(s_+(t_-s_)*k/60,1.72)[0],ZO)],'gf_ceil') for k in range(60)]
    for (p,q),(p2,q2) in zip(zip(NEDGE,NEDGE[1:]),[((a[0],a[1]-.45),(c[0],c[1]-.45)) for a,c in zip(NEDGE,NEDGE[1:])]):
        if True:b.face([(*p,ZO-.05),(*p2,ZO-.05),(*q2,ZO-.05),(*q,ZO-.05)],'gf_ceil');b.face([(*p2,ZO-.05),(*q2,ZO-.05),(*q2,ZO),(*p2,ZO)],'gf_ceil');b.face([(*p,ZO-.05),(*q,ZO-.05),(*q,ZO),(*p,ZO)],'gf_ceil')
    # the black voids
    b.fill([(*p,ZV) for p in NEDGE]+[(XW,YN,ZV),(XE,YN,ZV)],'gf_void');b.fill([(*p,ZV) for p in CR_I+CR_O],'gf_void')
    b.face([(XE,4.75,ZO),(XE,YN,ZO),(XE,YN,ZV),(XE,4.75,ZV)],'gf_void');wy(b,XW,NEDGE[-1][1],YN,ZO,ZV,'gf_void',1);wx(b,YN-.002,XW,XE,4.0,ZV,'gf_void',-1)
    for y in(7.2,11.2):b.box(XW,XE,y-.16,y+.16,4.18,ZV,'gf_duct','tew')
    for k in range(6):x=-5.56-7.04*k-3.52;b.box(x-.18,x+.18,nedge(x)+.05,YN,4.12,ZV,'gf_duct','tsn')
    b.box(XW,XE,9.35,9.75,4.05,4.35,'gf_duct','ew')
    # inner ceiling with the dark slot between the columns and the slots of light
    SL=[(-17.35,-14.0),(-16.25,-14.0),(-16.25,-7.9),(-17.35,-7.9)];CI=[at(ARC*k/150,-BW)[0] for k in range(151)];CI[0]=(XSW,CI[0][1]);CI[-1]=(XW,CI[-1][1]);inner=[(*p,ZI) for p in CI]+[(XW,BY,ZI),(BX,BY,ZI),(BX,BS,ZI),(XSW,BS,ZI)]
    b.fill(inner,'gf_ceil',[[(*p,ZI) for p in SL]]);b.fill([(*p,ZI+.7) for p in SL],'gf_void')
    for p,q in zip(SL,SL[1:]+SL[:1]):b.face([(*p,ZI),(*q,ZI),(*q,ZI+.7),(*p,ZI+.7)],'gf_void')
    for x,y in((-16.8,-9.0),(-16.8,-10.8),(-16.8,-12.6)):R.put('drop',x,y,3.0,0,1.25)
    def slots(x,y,L,n,d,along='x'):
        for k in range(n):
            if along=='x':g.box(x-L/2,x+L/2,y-k*d-.05,y-k*d+.05,ZI-.006,ZI,'gf_slot','t')
            else:g.box(x+k*d-.05,x+k*d+.05,y-L/2,y+L/2,ZI-.006,ZI,'gf_slot','t')
    slots(-14.7,-9.3,2.35,4,2.0);slots(-19.6,-7.2,2.0,6,2.0);slots(-14.6,-19.5,2.35,3,2.0)
    slots(-23.6,-1.7,1.5,4,.85);slots(-29.4,-1.7,1.5,4,.85);slots(-35.4,-1.7,1.5,4,.85);slots(-24.4,-21.6,2.35,3,2.0)
    r=Random(3);IN=[p for p in CI]+[(XW,BY),(BX,BY),(BX,BS),(XSW,BS)];OUT=OUTER(C,CR_I,CR_O)
    x=-44.
    while x<-2:
        y=-36.
        while y<7:
            p=(x+r.uniform(-.25,.25),y+r.uniform(-.25,.25));N=[(p[0]+a,p[1]+c) for a,c in((-.4,0),(.4,0),(0,-.4),(0,.4))]
            if all(inside(q,OUT) for q in N) and not any(any(inside(q,h) for q in N) for h in E_BLK):R.put('down',*p,ZO)
            elif all(inside(q,IN) for q in N) and not any(inside(q,[(-17.8,-14.4),(-15.8,-14.4),(-15.8,-7.5),(-17.8,-7.5)]) for q in N):R.put('down',*p,ZI)
            y+=1.85
        x+=1.75
def OUTER(C,CI,CO):
    """outline of the white outer ceiling: the curve, back along the south wall, the foyer wall and the edge of the north black; the crescent is cut in from the west"""
    return C+[(XW,NEDGE[-1][1])]+NEDGE[::-1][1:]+[(XE,YS),(XSW,YS)]+CO[::-1]+CI[::-1][1:]
def grid(b,R):
    """white wire net under the black: bars across the belt, bent links between them; posts with a lamp at the inner ends"""
    def run(bars,dz,links,z=3.80):
        for p,q in bars:b.tube((*p,z),(*q,z),.034,'gf_bar',5)
        for i,((p,q),(p2,q2)) in enumerate(zip(bars,bars[1:])):
            for k in range(links):
                t=(k+.55)/(links+.1);d=dz*(1 if i%2 else -1);L=lambda a,c,u:(a[0]+(c[0]-a[0])*u,a[1]+(c[1]-a[1])*u,z);b.tube(L(p,q,t-d/2),L(p2,q2,t+d/2),.012,'gf_bar',4)
    xs=[-9.45-3.55*k for k in range(10)];run([((x,nedge(x)-.15),(x-.1,nedge(x)+5.2)) for x in xs],.085,6)
    for k,x in enumerate(xs[:9]):
        y=nedge(x)-.12;b.box(x-.06,x+.06,y-.06,y+.06,0,3.84,'gf_white','tb');b.box(x-.03,x+.03,y,y+.75,2.86,2.92,'gf_white');b.box(x-.03,x+.03,y,y+.6,2.98,3.02,'gf_white');R.put('ballp',x,y+.62,2.66)
    n=15;run([(at(S0C+.9+(S1C-S0C-4)*k/n,2.35)[0],at(S0C+.9+(S1C-S0C-4)*k/n,cres(S0C+.9+(S1C-S0C-4)*k/n)-.15)[0]) for k in range(n+1)],.17,5)
    # discs with the gear-shaped fretwork
    for x,y in DISCS:
        z=3.55;o,i=1.36,.80;b.lathe([(i,z+.16),(i,z),(o,z),(o,z+.16),(i,z+.16)],'gf_ceil',40,x,y,smooth=False)
        N=12;ri=.17
        for k in range(N):
            a=2*math.pi*k/N;c,s=math.cos(a),math.sin(a);P=lambda r,t:(x+r*math.cos(t),y+r*math.sin(t),z+.08);b.tube(P(ri,a),P(i,a),.014,'gf_ceil',4)
            for r1,r2 in((.36,.42),(.56,.64)):b.tube(P(r1,a),P(r2,a+math.pi/N),.011,'gf_ceil',4);b.tube(P(r2,a+math.pi/N),P(r1,a+2*math.pi/N),.011,'gf_ceil',4)
            b.tube(P(ri,a),P(ri,a+2*math.pi/N),.013,'gf_ceil',4)
        for k in range(8):a=2*math.pi*(k+.5)/8;R.put('down',x+1.10*math.cos(a),y+1.10*math.sin(a),z)
        for dx in(-1.,1.):b.tube((x+dx,y,z+.16),(x+dx,y,ZV),.012,'gf_duct',4)
def east_wall(b,R):
    """brick piers and openings to the foyer, solid ends, door in the south-east corner"""
    t=.5;ops=[(-6.9,-.45),(-14.2,-7.85),(-21.5,-15.15),(-28.8,-22.45)];z0,z1=1.02,3.02;xf=XE+t
    # hall side
    ys=[YS]+[v for o in ops[::-1] for v in o]+[.5]
    for a,c in zip(ys[::2],ys[1::2]):wy(b,XE,a,c,0,ZO,'gf_wall',-1)
    for a,c in ops:
        wy(b,XE,a,c,0,z0,'gf_wall',-1);wy(b,XE,a,c,z1,ZO,'gf_wall',-1);b.box(XE-.03,xf+.05,a,c,z0-.05,z0,'gf_partt','sn');b.face([(XE,a,z1),(XE,c,z1),(xf,c,z1),(xf,a,z1)][::-1],BROWN)
        b.face([(XE,a,z0),(xf,a,z0),(xf,a,z1),(XE,a,z1)][::-1],BROWN);b.face([(XE,c,z0),(XE,c,z1),(xf,c,z1),(xf,c,z0)][::-1],BROWN);b.box(XE-.012,XE,a-.0,a+.16,z0,z1,BROWN,'eb');b.box(XE-.012,XE,c-.16,c,z0,z1,BROWN,'eb');b.box(XE-.02,XE,a,c,z1,z1+.14,'gf_frame','e')
        wy(b,xf,a,c,-5.15,z0-.05,BROWN,1);wy(b,xf,a,c,z1,3.3,BROWN,1)
    for a,c in zip([-28.95]+[o[1] for o in ops[::-1]],[o[0] for o in ops[::-1]]+[.5]):
        if c-a>.1:b.box(xf,xf+.14,a,c,-5.15,3.3,BROWN,'wtb')
    b.face([(XE,.5,0),(xf,.5,0),(xf,.5,2.95),(XE,.5,2.95)][::-1],BROWN)
    sign(b,'blue',(XE-.006,.02,1.35),.42,.62,'w')
    sign(b,'blue',(XE+.25,.506,1.15),.42,.72,'n')
    for y in(-7.38,-14.68,-21.98):sign(b,'blue',(XE-.006,y,1.35),.40,.60,'w')
    # exit door, closed (photo 21: a doorway with a green sign near the south windows)
    y=-31.6;b.box(XE-.05,XE,y-.62,y+.62,0,2.12,'gf_frame','eb');b.box(XE-.065,XE-.05,y-.54,y-.01,.03,2.04,'gf_wine','eb');b.box(XE-.065,XE-.05,y+.01,y+.54,.03,2.04,'gf_wine','eb');b.box(XE-.10,XE-.065,y-.10,y-.06,.9,1.2,'gf_ss','e');b.box(XE-.10,XE-.065,y+.06,y+.10,.9,1.2,'gf_ss','e');sign(b,'exit',(XE-.012,y,2.24),.42,.16,'w')
    # entrance side: beam of brown brick, end of the wall by the bar
    wy(b,XE,10.,YN,0,ZO,'gf_wall',-1);
    b.box(XE,xf,.5,10.,2.90,3.30,BROWN,'nst');b.face([(XE,.5,3.30),(XE,.5,ZO),(XE,10.,ZO),(XE,10.,3.30)],BROWN)
def foyer(b,R):
    """what one sees over the railing and through the openings: brick wall, curved glass, stair, escalator, floor below"""
    zf=-5.15;xf=XE+.5;ZL=3.30;GL=[(3.75,-28.95),(3.75,-19.9),(3.95,-18.6),(4.35,-17.2),(4.95,-15.9),(5.6,-14.8),(6.3,-13.8),(6.95,-12.6),(7.4,-11.2),(7.6,-9.6),(7.65,-8.),(7.65,7.5)]
    F=[(xf,-28.95)]+GL+[(7.65,10.),(xf,10.)];b.fill([(*p,ZL) for p in F[::-1]],'gf_ceil');b.fill([(*p,zf) for p in F],'gf_foyer');wx(b,-28.95,xf,3.75,zf,ZL,'gf_wine',1)
    A=[0.]
    for p,q in zip(GL,GL[1:]):A.append(A[-1]+math.dist(p,q))
    def g(s):
        k=max(i for i in range(len(A)-1) if A[i]<=s+1e-9);f=(s-A[k])/(A[k+1]-A[k]);return tuple(GL[k][i]+(GL[k+1][i]-GL[k][i])*f for i in(0,1))
    N=24;P=[g(A[-1]*k/N) for k in range(N+1)]
    for k,(p,q) in enumerate(zip(P,P[1:])):
        b.face([(*q,2.45),(*p,2.45),(*p,ZL),(*q,ZL)],'gf_ceil');d=math.dist(p,q);nx,ny=-(q[1]-p[1])/d,(q[0]-p[0])/d
        b.face([(*q,zf),(*p,zf),(*p,2.45),(*q,2.45)],'in_glass')
        for z in(-2.45,.15,2.40):b.tube((*p,z),(*q,z),.018,'gf_part',4)
        x,y=p[0]+nx*.35,p[1]+ny*.35
        if k%2==0 or p[1]>-1:b.cyl(.055,zf if y<0 else 0,2.6,'gf_rail',x,y,7,False)
    for k in range(0,N,2):
        p,q=P[k],P[k+2];W=[(*q,-4.9),(*p,-4.9),(*p,2.42),(*q,2.42)];d=math.dist(p,q);nx,ny=(q[1]-p[1])/d,-(q[0]-p[0])/d
        R.window([(x-nx*.12,y-ny*.12,z) for x,y,z in W],.5)
        if k%4==0 and k<N-2:pp,qq=P[k],P[min(k+4,N)];R.window([(pp[0]+.8,pp[1],-3.),(qq[0]+.8,qq[1],-3.),(qq[0]+.8,qq[1],3.),(pp[0]+.8,pp[1],3.)][::1],.38)
    y=-37.;k=0
    while y<13:b.face([(11.5,y+7.04,-5.2),(11.5,y,-5.2),(11.5,y,4.8),(11.5,y+7.04,4.8)],S_+'trees',[(.5,0),(0,0),(0,1),(.5,1)] if k%2 else [(1,0),(.5,0),(.5,1),(1,1)]);y+=7.04;k+=1
    b.face([(13,-38,-5.2),(13,13,-5.2),(13,13,8),(13,-38,8)][::-1],'in_sky');b.face([(3.8,-38,-5.2),(13,-38,-5.2),(13,13,-5.2),(3.8,13,-5.2)],'gf_foyer');b.face([(8.2,-38,8),(8.2,13,8),(13,13,8),(13,-38,8)],'in_sky')
    # landing slab, edge, stair with one short landing, escalator
    b.fill([(xf,0,0),(7.65,0,0),(7.65,10.,0),(xf,10.,0)],TILE);b.box(XE,xf,.5,10.,-.1,0,TILE,'bwens');wy(b,xf,.0,.5,0,ZL,BROWN,1)
    b.box(2.02,7.65,-.02,0,-.55,0,'gf_ceil','ntb');b.face([(xf,0,-.56),(7.65,0,-.56),(7.65,10,-.56),(xf,10,-.56)][::-1],'gf_ceil');wx(b,10.,xf,7.65,zf,-.56,BROWN,-1);wy(b,xf,0,10,zf,-.56,BROWN,1)
    x0,x1=-1.05,1.85;n=32;rise=5.15/n;y=0.;z=0.;b.box(x0,x1,-.02,0,-rise,0,'gf_step','ntb')
    for k in range(1,n):
        z-=rise;d=1.35 if k==16 else .30;b.face([(x0,y-d,z),(x1,y-d,z),(x1,y,z),(x0,y,z)],'gf_step');b.face([(x0,y-d,z-rise),(x1,y-d,z-rise),(x1,y-d,z),(x0,y-d,z)],'gf_step');b.box(x0,x1,y-d,y-d+.05,z,z+.003,'gf_wine','bn');y-=d
    ye=y;Z=lambda yy:0+(yy/.30*rise if yy>-4.5 else (-15*rise-rise if yy>-5.85 else -16*rise+(yy+5.85)/.30*rise))
    sl=lambda x,m,h0,h1,n_:[b.face(q if n_>0 else q[::-1],m) for a,c in((0,-4.5),(-4.5,-5.85),(-5.85,ye)) for q in[[(x,c,Z(c-.001)+h0 if c!=ye else zf+h0),(x,a,Z(a-.001)+h0),(x,a,Z(a-.001)+h1),(x,c,Z(c-.001)+h1 if c!=ye else zf+h1)]]]
    sl(1.90,'gf_ceil',-.45,.12,1);sl(1.86,'gf_ceil',-.02,.12,-1)
    for a,c in((0,-4.5),(-4.5,-5.85),(-5.85,ye)):b.face([(1.86,c,(Z(c-.001) if c!=ye else zf)+.12),(1.90,c,(Z(c-.001) if c!=ye else zf)+.12),(1.90,a,Z(a-.001)+.12),(1.86,a,Z(a-.001)+.12)],'gf_ceil')
    def rail(P,posts=1.3):
        for h,r in((.98,.032),(.74,.018),(.50,.018),(.26,.018)):pipe(b,[(x,y_,z_+h) for x,y_,z_ in P],r,'gf_rail',6 if r>.03 else 4)
        for p,q in zip(P,P[1:]):
            L=math.dist(p,q);n_=max(1,round(L/posts))
            for k in range(n_+1):t=k/n_;c=[p[i]+(q[i]-p[i])*t for i in range(3)];b.box(c[0]-.025,c[0]+.025,c[1]-.025,c[1]+.025,c[2],c[2]+.95,'gf_rail','tb')
    rail([(1.97,1.0,0),(1.97,0,0),(1.97,-4.5,-15*rise),(1.97,-5.85,-16*rise),(1.97,ye,zf)]);pipe(b,[(-1.0,.2,.9),(-1.0,-4.5,-15*rise+.9),(-1.0,-5.85,-16*rise+.9),(-1.0,ye,zf+.9)],.028,'gf_rail',6)
    rail([(3.95,.9,0),(3.95,.05,0),(7.25,.05,0)])
    for a,c,m_ in((-.55,-2.4,'gf_vio'),(-2.42,-4.45,'gf_poster'),(-5.95,-7.6,'gf_poster')):   # printed boards along the wall side
        for u0,u1,mm in((.35,1.35,m_),):b.face([(xf+.02,c,Z(c)+u0),(xf+.02,c,Z(c)+u1),(xf+.02,a,Z(a)+u1),(xf+.02,a,Z(a)+u0)][::-1],mm)
    ex0,ex1=2.35,3.55;L=5.15/math.tan(math.radians(30));E=lambda yy:0 if yy>-1. else max(zf,(yy+1.)*math.tan(math.radians(30)))
    b.box(ex0,ex1,-.9,1.0,.0,.006,'gf_ssd','b');m=26
    for k in range(m):
        a=-1-L*k/m;c=-1-L*(k+1)/m;b.face([(ex0+.12,c,E(c)),(ex1-.12,c,E(c)),(ex1-.12,a,E(c)),(ex0+.12,a,E(c))],'gf_black');b.face([(ex0+.12,a,E(c)),(ex1-.12,a,E(c)),(ex1-.12,a,E(a)),(ex0+.12,a,E(a))],'gf_ssd');b.box(ex0+.12,ex1-.12,c,c+.035,E(c),E(c)+.004,'gf_yellow','b')
    for x in(ex0,ex1):
        s=1 if x==ex0 else -1;Q=[(.55,0),(-1.,0),(-1-L,zf)]
        for (a,za),(c,zc) in zip(Q,Q[1:]):
            for u,v,m_ in((-.35,.16,'gf_ss'),):b.face([(x+s*.10,c,zc+v),(x+s*.10,a,za+v),(x+s*.10,a,za+u),(x+s*.10,c,zc+u)][::s],m_);b.face([(x-s*.04,c,zc+v),(x-s*.04,a,za+v),(x-s*.04,a,za-.75),(x-s*.04,c,zc-.75)][::-s],m_);b.face([(x-s*.04,c,zc+v),(x+s*.10,c,zc+v),(x+s*.10,a,za+v),(x-s*.04,a,za+v)][::s],m_)
            b.face([(x,c,zc+.16),(x,a,za+.16),(x,a,za+.86),(x,c,zc+.86)],'in_glass')
        pipe(b,[(x,.35,.12),(x,.62,.25),(x,.75,.55),(x,.62,.82),(x,.35,.92),(x,-1.,.92),(x,-1-L,zf+.92)],.035,'gf_black',6)
    quad(b,-.6,2.6,-21.5,-19.6,zf+.01,'gf_carpet')
    sign(b,'led',(xf+.16,-19.,-3.0),3.2,1.6,'e');b.box(xf,xf+.15,-20.65,-17.35,-3.05,-1.35,'gf_black','w')
    r=Random(2)
    for i in range(17):
        yy=-28.+i*2.2
        for x in(.4,3.2,6.2):
            q=(x+r.uniform(-.5,.5),yy+r.uniform(-.5,.5))
            if inside((q[0]+.4,q[1]),F) and q[1]<9.:R.put('down',*q,ZL)
def bar_counter(b,g,R):
    """drinks bar on the landing (photo 01, foyer 15, 16)"""
    y=9.99;xf=XE+.5;wx(b,y,xf,7.65,0,3.30,BROWN,-1);wy(b,7.65,7.5,10.,0,3.30,'gf_wall',-1);wy(b,7.65,7.5,10.,-5.15,-.56,'gf_wall',-1);wx(b,10.0,XE,xf,0,2.9,BROWN,-1)
    # six screens in a row
    b.box(2.10,7.64,y-.10,y,2.24,2.80,'gf_black','n')
    for k in range(6):
        x=2.57+k*.92;j=(0,1,2,3,4,5)[k];sign(b,'screens',(x,y-.104,2.265),.89,.51,'s',(j%3/3+.004,1-(j//3+1)/2+.01,(j%3+1)/3-.004,1-j//3/2-.01))
    b.box(5.0,5.6,y-.04,y,2.93,3.13,'gf_white','n')
    # fridges
    for k,(x,w) in enumerate(((5.55,1.2),(6.88,1.25))):
        b.box(x-w/2,x+w/2,y-.62,y-.02,0,2.05,'gf_red','nb');zt=1.76;b.box(x-w/2+.04,x+w/2-.04,y-.626,y-.62,.22,zt,'gf_case','n')
        for j in range(5):
            z=.28+j*.27;g.box(x-w/2+.06,x+w/2-.06,y-.632,y-.626,z+.225,z+.235,'gf_fridge','n')
            for q in range(17):c=('gf_red','gf_f4','gf_green','gf_crust','gf_panel','gf_dark')[(q//2+j*2+k)%6];xx=x-w/2+.09+q*(w-.18)/16;b.box(xx-.022,xx+.022,y-.64,y-.627,z,z+.135,c,'n');b.box(xx-.010,xx+.010,y-.64,y-.627,z+.135,z+.18,'gf_white' if q%4<2 else c,'nb')
        b.box(x-.012,x+.012,y-.645,y-.62,.22,zt,'gf_ss','n');b.box(x-w/2+.04,x+w/2-.04,y-.63,y-.62,zt+.05,2.02,'gf_wine' if k==0 else 'gf_white','n')
    # counter: L with the mural front and the glass front over the golden base
    y0=7.35;b.box(1.75,5.45,y0,y0+.55,.94,1.0,'gf_white','');b.box(1.8,5.4,y0+.40,y0+.5,0,.94,'gf_wood','tb');b.box(1.78,3.85,y0+.02,y0+.06,.0,.94,'gf_wood','bn');sign(b,'mural',(2.815,y0+.012,.03),2.02,.90);b.box(3.85,5.4,y0+.02,y0+.05,.45,.94,'gf_glassw','n');b.box(3.85,5.4,y0+.08,y0+.12,.0,.45,'gf_plank','n');g.box(3.9,5.35,y0+.05,y0+.08,.04,.075,'gf_gold','n');g.box(3.9,5.35,y0+.02,y0+.05,.41,.445,'gf_gold','n')
    with b.at(5.45,y0+.0,0,-38):b.box(0,1.95,0,.55,.94,1.001,'gf_white','');b.box(0,1.9,.02,.05,.45,.94,'gf_glassw','n');b.box(0,1.9,.08,.12,0,.45,'gf_plank','n');b.box(1.86,1.9,.05,.5,0,.94,'gf_wood')
    with g.at(5.45,y0,0,-38):g.box(0,1.86,.05,.08,.04,.075,'gf_gold','n');g.box(0,1.86,.02,.05,.41,.445,'gf_gold','n')
    b.prism([(5.45,y0),(5.789,y0+.433),(5.45,y0+.55)],.94,1.0,'gf_white',True,True);b.prism([(5.40,y0+.10),(5.47,y0+.06),(5.62,y0+.36),(5.40,y0+.40)],0,.94,'gf_wood');b.box(5.4,5.46,y0+.02,y0+.05,.45,.94,'gf_glassw','n')
    # cups and machines on the counter
    b.box(2.1,2.65,y0+.12,y0+.48,1.0,1.42,'gf_wine');b.box(3.75,4.0,y0+.15,y0+.45,1.,1.38,'gf_black');b.box(4.12,4.37,y0+.15,y0+.45,1.,1.38,'gf_black')
    for x in(3.75,4.12):g.box(x+.04,x+.21,y0+.144,y0+.15,1.22,1.34,'gf_fridge','n')
    for k in range(5):b.cyl(.04,1.0,1.18+.03*(k%3),('gf_white','gf_red','gf_glassw')[k%3],2.95+k*.095,y0+.3,7)
    # grey glass screen, its return, the boards before it
    for k in range(3):R.put('screen',-3.19+k*1.48,7.25,0,0)
    b.box(1.22,1.28,7.22,7.28,0,2.16,'gf_ss','b');b.ball(.05,1.25,7.25,2.20,'gf_ss',8);b.box(1.24,1.26,7.28,y,.96,2.05,'gf_glassw','tbn');b.box(1.24,1.26,7.28,y,.05,.92,'gf_part','tbn')
    def board(x,y_,w,h,z,name,rot,frame='gf_ss',legs=True):
        with b.at(x,y_,0,rot):
            b.box(-w/2-.03,w/2+.03,.0,.03,z-.03,z+h+.03,frame);sign(b,name,(0,-.006,z),w,h)
            if legs:
                for s in(-1,1):b.box(s*w/2-.015,s*w/2+.015,.03,.05,.02,z+h,'gf_ssd','n');b.box(s*w/2-.02,s*w/2+.02,-.2,.24,0,.025,'gf_ssd','b')
    board(-1.75,6.98,1.62,1.20,.72,'menubig',0);board(1.12,6.80,.78,1.66,.12,'menu3',2);board(-.62,5.75,.86,1.46,.16,'notice',-12,'gf_purple')
    b.box(-.38,.36,7.04,7.10,0,1.92,'gf_white','b');b.box(-.31,.29,7.034,7.04,.74,1.82,'gf_acd','n')
    R.put('wet',-.02,6.3,0,10)
    # hanging sign, television-side cupboard with ferns by the window, trolleys along the railing
    with b.at(-.2,3.2,0,0):b.box(-.56,.56,-.015,.015,2.42,2.94,'gf_white');sign(b,'hang',(0,-.021,2.43),1.10,.50);sign(b,'hang',(0,.021,2.43),1.10,.50,'n');b.tube((-.45,0,2.94),(-.45,0,3.3),.006,'gf_ss',4);b.tube((.45,0,2.94),(.45,0,3.3),.006,'gf_ss',4)
    b.box(6.75,7.25,2.2,5.6,0,.88,'gf_white','b');b.box(6.70,7.28,2.2,5.6,.88,.92,'gf_partt');g.box(6.742,6.75,4.0,5.5,.10,.13,'gf_gold','e')
    for y_ in(2.6,3.05,3.5):b.box(6.742,6.75,y_-.07,y_+.07,.42,.56,'gf_part','e')
    for y_ in(2.7,3.5,4.4):R.put('pot',7.0,y_,.92,0,.55);R.put('fern',7.0,y_,1.10,y_*70)
    for k in range(9):R.put('cart',4.5+k*.17,.62,0,0)
def servery(b,g,R):
    """glass walls, band of pictures and the serving counters"""
    zg,zb0,zb1=2.22,2.72,3.28
    def side(p,q,doors=()):
        L=math.dist(p,q);a=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]));n=round(L/1.5)
        with b.at(p[0],p[1],0,a),g.at(p[0],p[1],0,a):       # wall seen from -y of this frame
            for k in range(n):
                x0,x1=L*k/n,L*(k+1)/n
                if k in doors:b.box(x0+.12,x1-.12,.18,.20,0,2.05,'gf_panel','ntb');b.box(x0+.12,x0+.14,0,.2,0,2.05,'gf_white','tb');b.box(x1-.14,x1-.12,0,.2,0,2.05,'gf_white','tb');b.box(x0,x0+.12,0,.02,0,2.05,'gf_white','ntb');b.box(x1-.12,x1,0,.02,0,2.05,'gf_white','ntb');b.box(x0,x1,0,.2,2.05,zg,'gf_white','nt')
                else:
                    b.box(x0+.006,x1-.006,0,.02,.02,1.12,'gf_mintd','ntb');b.box(x0+.006,x1-.006,0,.02,1.13,zg,'gf_mint','ntb');b.face([(x0,.019,0),(x1,.019,0),(x1,.019,zg),(x0,.019,zg)],'gf_ssd')
                    if k%4==2:b.box(x0+.35,x0+.95,-.02,0,1.18,1.86,'gf_cream','n');
                    if k%5==3:sign(b,'cards',((x0+x1)/2+.2,-.006,1.45),.28,.42,'s',(0,0,.25,.5))
            b.box(-.5,L+.5,-.55,0,zg,zb0,'gf_wall','nt');g.box(.0,L,-.36,-.24,zg-.012,zg,'gf_cove','t');b.face([(-.5,-.55,zb0),(L+.5,-.55,zb0),(L+.1,-.10,zb0+.02),(-.1,-.10,zb0+.02)],'gf_wall');b.face([(-.1,-.10,zb1),(L+.1,-.10,zb1),(L+.1,-.10,ZI),(-.1,-.10,ZI)],'gf_wall')
            m=max(1,round(L/1.5));w=(L+.2)/m
            for k in range(m):j=(k*3+int(abs(p[0])))%8;sign(b,'band',(-.1+(k+.5)*w,-.10,zb0+.02),w,zb1-zb0-.02,'s',(j%4/4+.002,1-(j//4+1)/2+.004,(j%4+1)/4-.002,1-j//4/2-.004))
            for k in range(int(L/2.6)):
                x=1.4+k*2.6;j=k%8;b.box(x-.46,x+.46,-.60,-.585,zg+.06,zg+.52,'gf_white','');sign(b,'dishes',(x,-.606,zg+.08),.90,.43,'s',(j%2/2,1-(j//2+1)/4,(j%2+1)/2,1-j//2/4))
    side((BX,BS),(BX,BY));side((BX,BY),(-39.6,BY),(0,));side((XSW+.0,BS),(BX,BS))
    # steel counter: `c` in a frame that runs along x, guests on the -y side
    def counter(x,y,a,L,food=True,seed=0,low=False):
        r=Random(seed)
        with b.at(x,y,0,a),g.at(x,y,0,a):
            n=max(1,round(L/1.6));b.box(0,L,.18,.86,.10,.86,'gf_ss','tb');b.box(.02,L-.02,.24,.80,0,.10,'gf_ssd','tb');b.box(0,L,.12,.92,.86,.885,'gf_ss','b');b.box(0,L,-.16,.12,.80,.825,'gf_ss','')
            for k in range(1,n):b.box(L*k/n-.004,L*k/n+.004,.176,.18,.12,.84,'gf_ssd','n')
            for k in range(n+1):
                xx=min(max(L*k/n,.02),L-.02)
                b.box(xx-.015,xx+.015,.16,.19,.885,1.36,'gf_ss','tb');b.box(xx-.015,xx+.015,.62,.65,.885,1.36,'gf_ss','tb')
            b.box(0,L,.12,.68,1.345,1.36,'gf_glassw','');b.box(0,L,.10,.13,1.335,1.37,'gf_ss','');b.box(0,L,.67,.70,1.335,1.37,'gf_ss','')
            b.face([(0,.15,.93),(L,.15,.93),(L,.13,1.30),(0,.13,1.30)],'in_glass');g.box(.05,L-.05,.36,.42,1.325,1.343,'gf_warm','t')
        ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a));W=lambda u,v:(x+ca*u-sa*v,y+sa*u+ca*v)
        m=int(L/.37)
        for k in range(m):
            u=.2+k*(L-.4)/max(1,m-1);R.put(('pan1','pan2','pan3','pan4')[r.randrange(4)],*W(u,.52),.887,a) if (k%9) not in(4,) else R.put('stack',*W(u,.45),.886,a)
        for k in range(int(L/.6)):
            if r.random()<.72:R.put('plates' if r.random()<.75 else 'bowls',*W(.4+k*.6,.40),1.361,a)
        for k in range(int(L/.75)):
            u,v=W(.4+k*.75,.108);j=r.randrange(8);sign(b,'cards',(u,v,1.0),.13,.10,a,(j%4/4+.02,1-(j//4+1)/2+.03,(j%4+1)/4-.02,1-j//4/2-.03))
    counter(-19.75,-16.6,90,10.9,seed=1)               # along the east face, guests to the east
    return counter
def build():
    R=Room('guanchou_f2','观畴园二层自选餐厅',spawn=(.35,2.3,0,-68))
    b=B('floor');g=B('glow');floors(b);R.add(b)
    b=B('ceil');ceilings(R,b,g);R.add(b)
    b=B('grid');grid(b,R);R.add(b)
    b=B('win');windows(R,b,YN,1,BAYC[:6],XW,XE,4.0);windows(R,b,YS,-1,BAYC[:4],XSW,XE,ZO);R.add(b)
    b=B('walls');east_wall(b,R)
    for c in COLS:column(b,*c,ZO if c in(COLS[0],COLS[4]) else ZB if c==COLS[1] else ZI)
    x,y=COLS[1];quad(b,x-.65,x+.65,y-.65,y+.65,ZB,'gf_cap');b.box(x-.45,x+.45,y-.45,y+.45,ZB,ZI,'gf_cap','tb')
    wx(b,BY,XW,-39.0,0,ZO,'gf_wall',1);wy(b,XW,BY,YN,0,ZO,'gf_wall',1);wy(b,XSW,YS,BS,0,ZO,'gf_wall',1)
    R.add(b);b=B('foyer');foyer(b,R);bar_counter(b,g,R);R.add(b)
    b=B('serve');counter=servery(b,g,R);furnish(R,b,g,counter);R.add(b,g)
    lights(R)
    R.exit(-1.05,1.85,0,.6)
    R.view('入口北窗',(-1.15,2.85,1.6),(-10.9,4.46,.55),52);R.view('蓝椅大厅',(-13.0,-1.2,1.6),(-11.1,-10.9,1.32),50);R.view('北窗圆盘',(-3.3,3.2,1.65),(-11.03,9.55,2.02),56);R.view('选餐入口',(-10.6,.9,1.6),(-18.5,-1.6,1.45),50)
    R.view('冷饮台',(1.9,2.0,1.6),(2.05,9.9,1.72),50);R.view('打菜台',(-18.9,-.1,1.6),(-22.9,-6.2,1.72),52);R.view('南窗弧顶',(-24.6,-31.5,1.6),(-14.2,-30.5,1.95),62)
    return R
def furnish(R,b,g,counter):
    r=Random(1)
    # ---- north belt: first row along the slate, rail and partitions, then long rows up to the windows
    def tab(x,y,rot=0,col='red',sides='ew',kind='table4',n=2):
        R.put(kind,x,y,0,rot);c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot));L=1.2 if kind=='table4' else .5;D=.35 if kind=='table4' else .31
        for q in range(n):
            u=(q-(n-1)/2)*.58
            for sgn in(-1,1):
                if r.random()<.05:continue
                v=sgn*(D+.20+r.uniform(-.06,.12));uu=u+r.uniform(-.03,.03);R.put('chair_'+col,x+c*uu-s*v,y+s*uu+c*v,0,rot+(0 if sgn<0 else 180)+r.uniform(-7,7))
    k=0;x=-6.55
    while x>-42:
        tab(x,7.07,90,'red');x-=1.78
    x=-3.7;j=0
    while x>-43:
        if j in(5,10,15):x-=.95;j+=1;continue                        # cross aisles
        for y in(9.45,10.65,11.85,13.05):
            tab(x,y-.18,90,'red')
        x-=1.95;j+=1
    y=8.0                                                    # partitions with a trough, white rail between them (photos 03, 23)
    for x in(-5.95,-15.4,-24.6,-33.8,-42.):
        b.box(x-.85,x+.85,y-.11,y+.11,.12,1.13,'gf_part','b');b.box(x-.87,x+.87,y-.13,y+.13,1.13,1.17,'gf_partt','b');b.box(x-.80,x+.80,y-.08,y+.08,0,.12,'gf_hole','tb')
        for q in(-.3,.3):b.box(x+q-.003,x+q+.003,y-.113,y+.113,.14,1.12,'gf_joint','tb')
    for x0,x1 in((-11.1,-6.85),(-20.6,-16.3),(-29.8,-25.5),(-39,-34.7)):
        b.tube((x0,y,.86),(x1,y,.86),.085,'gf_white',10);b.box(x0+.12,x1-.12,y-.17,y+.17,0,.05,'gf_partt','b');b.face([(x0+.16,y-.14,.052),(x1-.16,y-.14,.052),(x1-.16,y+.14,.052),(x0+.16,y+.14,.052)],PEB)
        for q in range(5):R.put('cobbles',x0+.62+q*(x1-x0-1.24)/4,y,.045,180*(q%2),.62)
        for q in(.3,.5,.7):x=x0+(x1-x0)*q;b.box(x-.02,x+.02,y-.02,y+.02,0,.78,'gf_ss','tb')
    R.put('fern',-5.35,7.68,.02,40,1.2)
    # pendants
    for i in range(23):
        for y_ in(4.6,6.4,8.2,10.3,12.2):
            x=-2.7-i*1.80
            if y_<5 and (x>-4 or nedge(x)>4.35):continue
            z=3.18+.03*math.sin(i*2+y_)
            if any(math.dist((x,y_),d)<.45 for d in DISCS):continue
            R.put('pendant',x,y_,z)
    for d in DISCS:R.put('pendant',*d,3.08)
    for h in((-5.2,-3.),(-5.3,-7.),(-7.9,-11.5),(-5.6,-14.6),(-5.5,-16.9),(-5.4,-19.2),(-7.5,-19.3),(-8.4,-20.),(-7.05,1.35)):R.put('pendant',*h,3.3)
    n=9
    for k in range(9):
        s=S0C+1.6+(S1C-S0C-6)*k/8
        for o in((.35,.72) if k%2 else (.5,)):R.put('pendant',*at(s,2.2+(cres(s)-2.2)*o)[0],3.2)
    # air conditioners before the piers
    for x in(-9.08,-23.2,-37.2):R.put('ac',x,YN-.62,0,0)
    for x in(-9.08,-23.2):R.put('ac',x,YS+.62,0,180)
    # ---- bamboo column by the first post and its bed
    BED=[(-9.62,3.72),(-9.35,4.05),(-9.75,4.75),(-10.8,5.2),(-12.2,5.42),(-13.0,5.35),(-12.6,4.75),(-11.4,4.05)];b.prism(BED[::-1],0,.09,'gf_soil')
    for x,y_ in((-9.8,4.0),(-10.1,4.5),(-10.6,4.35),(-10.9,4.85),(-11.4,4.6),(-11.7,5.05),(-12.3,5.1)):R.put('bamboo',x,y_,.06,r.uniform(0,360),r.uniform(.93,1.02))
    for x,y_,a in((-9.55,4.35,100),(-10.3,4.95,155),(-11.4,5.28,170),(-12.7,5.1,60),(-10.5,3.85,190),(-11.9,4.35,210)):R.put('cobbles',x,y_,.09,a,.85)
    # ---- first column: papers, banner, stand, table, palm, partition with the rough stone foot
    x,y_=COLS[0];sign(b,'paper',(x+.486,y_-.05,1.32),.56,.82,'e');sign(b,'blue',(x-.05,y_+.486,1.55),.2,.28,'n')
    b.box(x+.05,x+.27,y_+.48,y_+.56,1.42,1.72,'gf_white','s')
    def stand(px,py,w,h,z,name,rot,m='gf_black'):
        with b.at(px,py,0,rot):
            b.box(-w/2,w/2,0,.02,z,z+h,'gf_white');sign(b,name,(0,-.006,z),w,h)
            for s in(-1,1):b.box(s*w*.36-.012,s*w*.36+.012,.03,.05,.02,z+.1,m,'t')
            b.box(-w*.5,w*.5,-.16,.2,0,.02,m,'b')
    stand(-7.3,.42,.62,1.75,.05,'banner',66,'gf_ss');stand(-5.5,.72,.50,.72,.95,'bread',62);R.put('table1',-7.95,.95,0,20);R.put('wet',-8.35,.82,0,70);R.put('pot',-6.25,.15);R.put('bamboo3',-6.25,.15,.30,0,.85)
    def part(p,q,h=1.12,stone=True,t=.24,bed=True):
        """low partition with a trough on top; along the bottom a strip of rough stone and pebbles on the right-hand side"""
        L=math.dist(p,q);a=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
        with b.at(*p,0,a):
            b.box(0,L,-t/2,t/2,.44 if stone else 0,h,'gf_part','b' if stone else 'b');b.box(-.015,L+.015,-t/2-.015,-t/2+.05,h,h+.035,'gf_partt','b');b.box(-.015,L+.015,t/2-.05,t/2+.015,h,h+.035,'gf_partt','b');b.box(0,L,-t/2+.05,t/2-.05,h+.0,h+.012,'gf_soil','bsnew')
            if stone:b.box(.03,L-.03,-t/2+.05,t/2-.05,0,.44,STONE,'tb');b.face([(0,-t/2,.44),(0,t/2,.44),(L,t/2,.44),(L,-t/2,.44)],'gf_part')
            for k in range(1,max(1,round(L/1.1))):x_=L*k/max(1,round(L/1.1));b.box(x_-.003,x_+.003,-t/2-.003,t/2+.003,.46,h-.02,'gf_joint','tb')
        if bed:
            c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
            for k in range(int(L/.8)):u=.45+k*.8;v=-(t/2+.16);R.put('cobbles',p[0]+c*u-s*v,p[1]+s*u+c*v,0,a,.9)
    part((-8.55,-.35),(-4.7,-.75))
    b.prism([(-8.5,-.2),(-4.75,-.6),(-4.9,.1),(-6.2,.55),(-7.6,.72),(-8.5,.62)],0,.012,'gf_soil')
    for x,y_ in((-5.1,-.15),(-5.9,.12),(-6.7,.42),(-7.4,.45),(-8.1,.42),(-8.2,.0),(-7.2,.0),(-6.3,-.1)):R.put('cobbles',x,y_,.012,x*50,.95)
    for x in(-5.3,-6.3,-7.4):R.put('fern',x,-.6,1.10,x*99,.8)
    # bed west of the column with bamboo (photos 05 to 07)
    part((-11.7,-.9),(-9.65,-.45),1.0,False,bed=False);b.prism([(-11.75,-.75),(-9.6,-.3),(-9.6,.35),(-11.2,.2)],0,.05,'gf_soil')
    for x in(-10.0,-10.6,-11.2):R.put('bamboo2',x,-.12,.04,x*80)
    # ---- east belt: seats by the openings
    for y_ in(-10.2,-17.7,-25.2):
        part((-7.9,y_),(XE-.05,y_),1.12,False,.2,False)
        for s in(-1,1):b.box(-7.0,-2.6,y_+s*.12,y_+s*.52,0,.42,'gf_bench','b');b.box(-7.0,-2.6,y_+s*.105,y_+s*.17,.42,.98,'gf_bench','b')
        R.put('fern',-7.2,y_,1.08,y_*9,.8);R.put('fern',-4.5,y_,1.08,y_*19,.7)
    for y0,n in((-2.35,5),(-11.55,4),(-19.05,4),(-26.6,2)):
        for k in range(n):
            y_=y0-k*1.62
            for x in(-3.0,-4.2,-5.4,-6.6):
                if x<-6 and y_>-3:continue
                R.put('table4',x,y_)
                for q in(-.29,.29):
                    for s in(-1,1):
                        if (k==n-1 and s<0 and y0>-26) or (k==0 and s>0 and y0<-3):continue
                        if r.random()<.05:continue
                        R.put('chair_blue',x+q+r.uniform(-.03,.03),y_+s*(.55+r.uniform(-.05,.1)),0,(0 if s<0 else 180)+r.uniform(-7,7))
    # ---- curved bar table on its low wall between pebble and slate, two-seat tables on both sides
    s0,s1=where(y=-13.2),where(y=-5.0);O=-.75;n=12
    for k in range(n):
        a,c=s0+(s1-s0)*k/n,s0+(s1-s0)*(k+1)/n;p=[at(a,O-.30)[0],at(a,O+.30)[0],at(c,O+.30)[0],at(c,O-.30)[0]]
        b.face([(*q,1.05) for q in p],'gf_top');b.face([(*q,1.015) for q in p][::-1],'gf_edge');b.face([(*p[1],1.015),(*p[2],1.015),(*p[2],1.05),(*p[1],1.05)],'gf_edge');b.face([(*p[3],1.015),(*p[0],1.015),(*p[0],1.05),(*p[3],1.05)],'gf_edge')
        p=[at(a,O-.09)[0],at(a,O+.09)[0],at(c,O+.09)[0],at(c,O-.09)[0]];b.face([(*p[1],0),(*p[2],0),(*p[2],1.015),(*p[1],1.015)],'gf_part');b.face([(*p[3],0),(*p[0],0),(*p[0],1.015),(*p[3],1.015)],'gf_part')
    for s,sg in((s0,-1),(s1,1)):
        p,q=at(s,O-.30)[0],at(s,O+.30)[0];f=[(*p,1.015),(*q,1.015),(*q,1.05),(*p,1.05)];b.face(f if sg<0 else f[::-1],'gf_edge')
    (px,py),nn=at(s1+.0,O);a=math.degrees(math.atan2(nn[1],nn[0]))
    with b.at(px,py,0,a):b.box(-.12,.12,-.0,.42,0,.20,'gf_partt','b');b.box(-.12,.12,0,.42,.20,.72,'gf_panel','tb');b.box(-.13,.13,0,.44,.72,.90,'gf_partt','')
    n=7
    for k in range(n):
        s=s0+.7+(s1-s0-.9)*k/(n-1)
        for o,sg in((O+.80,1),(O-.80,-1)):
            (x,y_),nn=at(s,o);a=math.degrees(math.atan2(nn[1],nn[0]));R.put('table1',x,y_,.008,a);t=(-nn[1],nn[0])
            for q in(-1,1):R.put('chair_blue',x+t[0]*q*.56,y_+t[1]*q*.56,.008,a+(0 if q<0 else 180)+r.uniform(-6,6))
    # ---- long rows on the inner slate
    for y_,xs in((-5.5,(-15.1,-16.3)),(-7.2,(-14.9,)),(-9.2,(-14.7,-15.9,-17.1)),(-10.75,(-14.7,-15.9,-17.1)),(-12.3,(-14.7,-15.9)),(-14.3,(-14.8,)),(-16.6,(-14.8,-16.0,-17.2)),(-18.2,(-14.8,-16.0,-17.2)),(-19.8,(-14.8,-16.0,-17.2))):
        for x in xs:
            R.put('table4',x,y_,.008)
            for q in(-.29,.29):
                for s in(-1,1):
                    if r.random()<.05:continue
                    R.put('chair_blue',x+q+r.uniform(-.03,.03),y_+s*(.55+r.uniform(-.05,.1)),.008,(0 if s<0 else 180)+r.uniform(-7,7))
    # ---- south belt: two-row seating under the crescent, partitions with stone foot along the aisle by the windows (photo 21)
    for x0,x1 in((-13.2,-9.0),(-18.9,-14.6),(-24.6,-20.3)):
        part((x0,-33.95),(x1,-33.95),1.12,True,.3);b.box(x0+.3,x1-.3,-33.78,-33.4,0,.42,'gf_bench','b');b.box(x0+.3,x1-.3,-33.79,-33.72,.42,.98,'gf_bench','b')
        for x in(x0+.7,x0+2.1,x0+3.5):R.put('table1',x,-32.92,0,0)
        for x in(x0+.7,x0+2.1,x0+3.5):[R.put('chair_blue',x+q,-32.32+r.uniform(-.04,.06),0,180+r.uniform(-8,8)) for q in(0,)]
        part((x0+.12,-33.78),(x0+.12,-32.45),1.0,False,.24,False)
        for q in(1.5,2.1,2.7,3.3):b.box(x0+q-.06,x0+q+.06,-34.106,-34.10,.72,.84,'gf_hole','n')
        R.put('fern',x0+.35,-33.95,1.1,x0*40);R.put('fern',x1-.4,-33.95,1.1,x0*70,.8)
    for i in range(7):
        x=-11.4-i*2.3
        if i<8 and x>-29:
            R.put('table4',x,-30.45,0,90)
            for q in(-.29,.29):
                for s in(-1,1):R.put('chair_blue',x-s*(.55+r.uniform(-.05,.1)),-30.45+q,0,90+(0 if s<0 else 180)+r.uniform(-7,7))
    for y_ in(-29.6,-31.2,-32.8,-34.4):
        for x in(-3.4,-4.6,-5.8):
            if y_<-33 and x>-4:continue
            R.put('table4',x,y_)
            for q in(-.29,.29):
                for s in(-1,1):R.put('chair_blue',x+q,y_+s*(.56+r.uniform(-.04,.1)),0,(0 if s<0 else 180)+r.uniform(-7,7))
    # pieces of wall under the south edge of the curve: stone inset, lattice pillar, openings to the counters (photos 20, 21)
    ysf=at(where(x=-26,north=False),-.35)[0][1]
    def piece(x0,x1,y_,n):
        b.box(x0,x1,y_-.2,y_+.2,0,ZB,'gf_wall','tb');z0,z1=1.86,2.22;w=min(1.1,x1-x0-.3);c=(x0+x1)/2;yy=y_+n*.2;b.box(c-w/2,c+w/2,min(yy,yy+n*.012),max(yy,yy+n*.012),z0,z1,STONE,'n' if n<0 else 's')
        b.box(x0,x1,y_-.21,y_+.21,0,.08,'gf_part','tb')
    def lattice(x,y_,w=.72):
        b.box(x-w/2,x+w/2,y_-.10,y_+.10,0,.35,'gf_wall','tb');b.box(x-w/2,x+w/2,y_-.10,y_+.10,2.86,ZB,'gf_wall','t');n=9;z0,z1=.35,2.86;h=(z1-z0)/n;t=.035
        for i in(0,1):xx=x-w/2+.02+i*(w-.04);b.box(xx-.02,xx+.02,y_-.07,y_+.07,z0,z1,'gf_wall','tb')
        for k in range(n):
            z=z0+k*h;o=(k%2)*w/6
            b.box(x-w/2,x+w/2,y_-.06,y_+.06,z,z+t,'gf_wall','ew')
            for q in range(3):xx=x-w/2+w*(q+.5)/3+o-w/12;b.box(xx-t/2,xx+t/2,y_-.06,y_+.06,z+t,z+h,'gf_wall','tb');b.box(xx,xx+w/6,y_-.055,y_+.055,z+h*.5,z+h*.5+t,'gf_wall','ew')
    piece(-18.6,-16.9,ysf,-1);lattice(-21.6,ysf);piece(-26.4,-24.6,ysf,-1);piece(-15.3,-13.1,ysf+1.4,-1)
    b.box(-23.75,-22.65,ysf+.5,ysf+.53,2.35,2.76,'gf_white');sign(b,'cashout',(-23.2,ysf+.494,2.36),1.08,.39)
    for x in(-23.6,-22.8):b.tube((x,ysf+.515,2.76),(x,ysf+.515,ZB),.006,'gf_ss',4)
    R.put('pot',-17.75,-21.45,0,0,1.25);R.put('bamboo2',-17.75,-21.45,.38,30,.85)
    # south room of the servery: counter before the south face, low blue counter, tables
    counter(-29.2,BS-2.4,0,6.6,seed=5)
    for y_ in(-23.6,-25.4):
        for x in(-15.4,-16.6,-17.8,-20.4,-21.6,-22.8,-25.4,-26.6,-27.8):
            R.put('table4',x,y_)
            for q in(-.29,.29):
                for s in(-1,1):R.put('chair_blue',x+q,y_+s*(.56+r.uniform(-.04,.08)),0,(0 if s<0 else 180)+r.uniform(-7,7))
    # ---- 入口 column, racks, belt
    x,y_=COLS[1];sign(b,'entry',(x+.488,y_,2.02),.52,.26,'e');sign(b,'blue',(x+.487,y_+.12,1.62),.26,.30,'e');sign(b,'paper',(x+.487,y_-.05,.82),.42,.62,'e')
    for px,py,a in((-17.6,1.0,0),(-18.75,1.0,0),(-17.6,1.72,0),(-18.75,1.72,0),(-15.0,-3.0,8),):R.put('rack',px,py,0,a)
    b.box(-15.75,-15.45,-3.35,-2.95,0,.22,'gf_partt','b');b.box(-15.75,-15.45,-3.35,-2.95,.22,.72,'gf_panel','tb');b.box(-15.76,-15.44,-3.36,-2.94,.72,1.12,'gf_partt','')
    P=[(-15.5,.85),(-15.9,2.5),(-18.2,2.6),(-20.2,2.5)]
    for p in P:R.put('post',*p)
    for p,q in zip(P,P[1:]):a=math.atan2(q[1]-p[1],q[0]-p[0]);s,c=math.sin(a)*.003,math.cos(a)*.003;b.face([(p[0]+s,p[1]-c,.86),(q[0]+s,q[1]-c,.86),(q[0]+s,q[1]-c,.92),(p[0]+s,p[1]-c,.92)],'gf_beltr')
    stand(-15.05,.35,.46,.60,.80,'notice',78,'gf_ss')
    # ---- the way along the north counters
    for x0,L,sd in((-28.2,7.6,2),(-37.4,8.2,3)):
        counter2(b,g,R,counter,x0,L,sd)
    # bread case (photos 07, 08)
    with b.at(-16.55,-14.0,0,90),g.at(-16.55,-14.0,0,90):       # long side to the north
        x0,x1,y0,y1=0,.72,0,2.1
        b.box(x0,x1,y0,y1,0,.75,'gf_edge','b');b.box(x0,x0+.03,y0,y1,.75,1.9,'gf_dark','bt');b.box(x0,x1,y0,y1,1.9,1.98,'gf_black','')
        for y_ in(y0,(y0+y1)/2-.02,y1-.04):b.box(x1-.04,x1,y_,y_+.04,.75,1.9,'gf_black','tb')
        for y_ in(y0,y1-.04):b.box(x0+.03,x0+.07,y_,y_+.04,.75,1.9,'gf_black','tb');b.face([(x0+.07,y_+.02,.75),(x1-.04,y_+.02,.75),(x1-.04,y_+.02,1.9),(x0+.07,y_+.02,1.9)],'in_glass')
        for z in(.76,1.14,1.52):b.box(x0+.03,x1-.05,y0+.045,y1-.045,z,z+.012,'gf_dark','');g.box(x1-.10,x1-.07,y0+.06,y1-.06,z+.345,z+.362,'gf_warm','')
        b.face([(x1-.02,y0+.04,.75),(x1-.02,y1-.04,.75),(x1-.02,y1-.04,1.9),(x1-.02,y0+.04,1.9)],'in_glass')
    for z in(.775,1.155,1.535):
        for k in range(5):R.put('loaves',-16.80-k*.40,-13.60,z,0)
    with b.at(-17.55,-8.1,0,90):                              # curved glass front to the east, steel base
        L=1.5;b.box(0,L,-.0,.75,.08,.80,'gf_ss','b');b.box(.03,L-.03,.04,.71,0,.08,'gf_acd','bt');b.box(.02,L-.02,.03,.72,.80,.802,'gf_ssd','bnsew');Q=[(.0,.80),(.0,1.02),(.05,1.17),(.16,1.28),(.34,1.33),(.72,1.33)]
        for (u,z),(v,w) in zip(Q,Q[1:]):b.face([(0,u,z),(L,u,z),(L,v,w),(0,v,w)],'in_glass')
        b.box(0,L,.70,.75,.80,1.34,'gf_ss','b')
        for x in(0,L-.02):b.box(x,x+.02,.0,.70,.80,.83,'gf_ss','b')
    for k in range(4):R.put('pan%d'%(k+1),-17.95,-7.88+k*.36,.803,90)
    # ---- west end of the way: black lattice with bamboo, ice cream, melons, blue low wall
    xl=-41.6
    y0,y1=-5.,1.6;b.box(xl-.03,xl+.03,y0,y1,2.32,2.40,'gf_black','');b.box(xl-.03,xl+.03,y0,y1,.62,.70,'gf_black','')
    k=0;y_=y0
    while y_<=y1+.01:b.box(xl-.025,xl+.025,y_-.02,y_+.02,.0 if k%6==0 else .70,2.32,'gf_black','tb');y_+=.275;k+=1
    for q in range(1,6):z=.70+q*1.62/6;b.box(xl-.018,xl+.018,y0,y1,z-.014,z+.014,'gf_black','ns')
    b.box(xl-.6,xl+.35,y0,y1,0,.10,'gf_soil','bw');b.box(xl+.35,xl+.42,y0,y1,0,.16,'gf_ss','b')
    for k in range(7):R.put('bamboo2',xl+.12,-4.5+k*.95,.08,k*77,1.05)
    for k in range(3):R.put('cobbles',xl+.18,-3.9+k*2.,.1,90)
    for x in(-28.6,-27.1):R.put('freezer',x,1.7,0,0)
    x,y_=COLS[5];sign(b,'blue',(x,y_-.486,1.25),.5,.75,'s')
    with b.at(-37.2,1.2):
        b.box(-1.,1.,-.45,.45,.45,.92,'gf_ss','tb');b.box(-.96,.96,-.41,.41,.50,.52,'gf_ssd','b');b.box(-1.03,1.03,-.48,-.41,.90,.93,'gf_ss','');b.box(-1.03,1.03,.41,.48,.90,.93,'gf_ss','')
        for sx in(-.95,.95):
            for sy in(-.4,.4):b.box(sx-.02,sx+.02,sy-.02,sy+.02,0,.45,'gf_ss','tb')
    for k in range(10):R.put('melon',-37.95+(k%5)*.38,1.0+(k//5)*.40,.54+(k%2)*.08,k*67)
    for k in range(4):R.put('melon',-37.7+k*.36,1.2,.80,k*50+20)
    b.box(-35.7,-34.5,.95,1.75,.10,.90,'gf_ss','b');b.box(-35.7,-34.5,1.70,1.75,.90,1.32,'gf_ss','b');b.box(-35.7,-34.5,1.42,1.75,1.32,1.35,'gf_ss','')
    for k in range(4):R.put('stackg',-35.5+k*.21,1.58,.90)
    for k in range(2):R.put('slices',-35.4+k*.52,1.17,.90)
    R.put('melon',-34.72,1.52,.90,70)
    b.box(-40.8,-39.6,.6,1.3,0,.88,'gf_ss','b');[R.put('stack',-40.5+q*.28,.95,.88) for q in range(3)];R.put('melon',-39.85,.95,.88,30)
    # partitions between the way and the north belt: blue and grey low wall, white piece, lattice
    yn=2.55;b.box(-25.6,-21.2,yn-.35,yn+.05,0,.95,'gf_panel','b');b.box(-25.65,-21.15,yn-.4,yn+.1,.95,1.0,'gf_partt','')
    piece(-28.2,-26.4,yn,1);lattice(-29.5,yn);b.box(-34.6,-30.5,yn-.1,yn+.1,.12,.78,'gf_panel','tb');b.box(-34.6,-30.5,yn-.1,yn+.1,0,.12,'gf_partt','tb');b.box(-34.62,-30.48,yn-.12,yn+.12,.78,1.12,'gf_partt','')
    b.box(-40.3,-39.2,yn-.2,yn+.2,0,ZB,'gf_wall','tb')
    for x0,x1 in((-38.6,-36.9),(-36.5,-35.0)):b.box(x0,x1,yn-.1,yn+.6,.10,.88,'gf_ss','b');b.box(x0+.03,x1-.03,yn-.05,yn+.55,0,.10,'gf_ssd','tb')
    for k in range(3):R.put('slices',-38.2+k*.55,yn+.25,.88);R.put('stackg',-36.3+k*.2,yn+.3,.88)
    b.box(-35.6,-35.15,yn+.1,yn+.45,.88,1.2,'gf_white','b');R.put('wet',-32.2,1.9,0,-20)
    # bins, extinguishers, far column sheet
    for x,y_ in((-8.35,-22.1),(-15.9,-15.4)):b.box(x-.17,x+.17,y_-.17,y_+.17,0,.62,'gf_ssd','b')
    x,y_=COLS[4];sign(b,'blue',(x,y_+.486,1.3),.5,.75,'n');sign(b,'blue',(x-.1,y_-.486,1.3),.42,.62,'s')
    for x,y_ in((-1.95,-29.6),(-29.8,-35.2)):b.cyl(.075,.05,.48,'gf_red',x,y_,8);b.cyl(.03,.48,.56,'gf_black',x,y_,6)
def counter2(b,g,R,counter,x0,L,sd):
    """serving counter north of the block: guests on the north side"""
    counter(x0+L,-3.05+.0,180,L,seed=sd)
def lights(R):
    for k in range(6):
        for y in(6.6,11.2):R.lamp((-4.8-7.0*k,y,3.12),98,(4.6,2.6),5700,'area')
    for x,y in((-4.4,1.6),(-10.5,1.8),(-5.,-4.),(-5.,-11.),(-5.,-18.),(-5.,-25.),(-6,-32.),(-13.5,-32.4),(-20,-32.4),(-27,-32.4),(-21.,3.2),(-33.,3.3)):R.lamp((x,y,3.55 if y>-29 else 3.1),106,(2.4,2.4),5700,'area')
    for x,y in((-14.4,-9.6),(-19.6,-9.),(-14.4,-17.6),(-20.2,-17.5),(-18.6,-3.),(-24.4,-1.6),(-30.,-1.6),(-36.,-1.6),(-41.,-.4),(-24.4,-24.6),(-17.,-24.6)):R.lamp((x,y,3.45),120,(2.6,2.6),5900,'area')
    for x,y,a in((-19.2,-11.3,90),(-25.8,-3.6,0),(-33.4,-3.6,0)):R.lamp((x,y,1.30),5,(.1,5.) if a else (5.,.1),2800,'area')
    for x,y,s in((-21.75,-12,(.2,12)),(-30.5,-4.6,(16,.2))):R.lamp((x,y,2.18),26,s,5900,'area')
    for x,y in((1.0,3.6),(5.0,4.2),(3.6,8.6)):R.lamp((x,y,3.22),44,(2.,2.),5700,'area')
    for y in(-6,-15,-24):R.lamp((2.0 if y<-10 else 3.6,y,3.22),30,(2.,5.),5700,'area')
