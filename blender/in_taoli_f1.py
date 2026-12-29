"""桃李园一层 风味小吃: foyer between the two towers, crossing escalators, snack hall of the round front, counters with back-lit campus photographs along the back.
Written in the house frame of b_taoli_zijing.py (origin = centre of the round front, x right seen from the front, y into the house); the room frame is that plus OY.
Measured: cameras of photos 01, 02 and 03 solved together (grid 8.4 m, columns at x = +-4.2, 12.6, 21 and y = -3.6, 4.8; end windows come out at x = -27 with the transom at 2.45 as outside). See research/in_taoli_f1.md.
Pictures (textures, lettering): run this file with a python that has numpy and PIL."""
if __name__=='__main__':
    import os,math,glob,numpy as np;from PIL import Image,ImageDraw,ImageFont,ImageFilter
    from random import Random
    T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex/');rng=np.random.default_rng(7)
    A='/System/Library/AssetsV2/com_apple_MobileAsset_Font8/*/AssetData/';WB=glob.glob(A+'WeibeiSC-Bold.otf')[0];PF=glob.glob(A+'PingFang.ttc')[0]
    wb=lambda s:ImageFont.truetype(WB,s);pf=lambda s:ImageFont.truetype(PF,s,index=9);sn=lambda s:ImageFont.truetype('/System/Library/Fonts/Supplemental/SnellRoundhand.ttc',s,index=2)
    def save3(n,c,h,r,k):
        gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;N=np.dstack([-gx,gy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
        Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(f'{T}in_taoli_f1_{n}_c.jpg',quality=92);Image.fromarray(((N*.5+.5)*255).astype('u1')).save(f'{T}in_taoli_f1_{n}_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(f'{T}in_taoli_f1_{n}_r.jpg',quality=92)
    def noise(s,scales):
        o=np.zeros((s,s))
        for a,(kx,ky) in scales:
            q=rng.standard_normal((s,s));F=np.fft.fft2(q);fx=np.fft.fftfreq(s)*s;fy=np.fft.fftfreq(s)*s;F*=np.exp(-(fx[None]/kx)**2-(fy[:,None]/ky)**2);q=np.fft.ifft2(F).real;o+=a*q/q.std()
        return o
    # floor, 1.6 m: across (v) two rows of beige tiles .6 and one blue-grey band .4, along (u) joints every .8
    s=1024;m=s/1.6;n=noise(s,[(.6,(5,5)),(.4,(26,26))]);y,x=np.mgrid[0:s,0:s];v=(s-1-y)/m;u=x/m;band=(v<.2)|(v>=1.4);c=np.where(band[...,None],np.array([.535,.560,.585]),np.array([.815,.765,.665]))
    tv=rng.normal(0,.010,(4,2));r_=np.where(band,0,np.where(v<.8,1,2));c=c*(1+tv[r_,(u>=.8).astype(int)]+.010*n)[...,None]
    e=.0022;J=np.zeros((s,s))
    for z in(.2,.8,1.4):J=np.maximum(J,abs(v-z)<e)
    J=np.maximum(J,(np.minimum(u%.8,.8-u%.8)<e));c=c*(1-J[...,None]*.38);save3('floor',c,-J*1.,.10+.02*n*.3+J*.4,.3)
    # white kitchen tiles .30 x .40 upright, 1.2 m
    s=960;y,x=np.mgrid[0:s,0:s];a=x%240;b=y%320;J=((a<3)|(b<3)).astype(float);h=1-np.array(Image.fromarray((J*255).astype('u1')).filter(ImageFilter.GaussianBlur(1.5)))/255.
    tv=rng.normal(0,.010,(3,4))[y//320,x//240];c=np.array([.93,.935,.935])*(1+tv)[...,None]*(1-J[...,None]*.42);save3('tile',c,h,.14+.5*J,1.)
    # woven yellow plastic of the food baskets, 12 cm
    s=256;y,x=np.mgrid[0:s,0:s];w=32;a=np.sin(np.pi*(x%w)/w);b=np.sin(np.pi*(y%w)/w);o=((x//w+y//w)%2)==0;h=np.where(o,a**.5*(.55+.45*b),b**.5*(.55+.45*a));save3('weave',np.array([.93,.72,.30])*(.35+.65*h[...,None]),h,.55+0*h,3.)
    r=Random(5)
    def frac(w,h,beta=1.6,lo=1.):            # cloudy noise 0..1
        q=np.fft.fft2(rng.standard_normal((h,w)));f=np.hypot(np.fft.fftfreq(w)[None]*w,np.fft.fftfreq(h)[:,None]*w);f[0,0]=1;q=q*np.where(f<lo,0,f**-beta);q=np.fft.ifft2(q).real;q=(q-q.mean())/q.std();return np.clip(.5+q*.25,0,1)
    def smudge(d,cx,cy,S,fill):              # a character nobody can read, to be blurred
        t=max(1,int(S*.10))
        for b in(-.32,-.08,.16,.36):
            if r.random()<.85:l=r.uniform(.2,.42);o=r.uniform(-.1,.1);d.line((cx+(o-l)*S,cy+b*S,cx+(o+l)*S,cy+(b-.03)*S),fill=fill,width=t)
        for _ in range(2):o=r.uniform(-.34,.34);d.line((cx+o*S,cy-r.uniform(.2,.44)*S,cx+o*S,cy+r.uniform(.1,.44)*S),fill=fill,width=t)
        o=r.choice((-1,1));d.line((cx+o*.05*S,cy-.05*S,cx+o*.38*S,cy+.42*S),fill=fill,width=t)
    # ------------------------------------------------ the back-lit photographs of the campus, painted: 3 x 6 pictures of 1.17 x .64 m
    K=2;w,h=341*K,170*K
    def foliage(d,cols,n,box,q=6):
        x0,y0,x1,y1=box
        for _ in range(n):x=r.uniform(x0,x1);y=r.uniform(y0,y1);e=r.uniform(.4,1.)*q*K;c=cols[r.randrange(len(cols))];d.ellipse((x-e,y-e*.7,x+e,y+e*.7),fill=c)
    def trunk(d,x,y0,y1,t,c):d.line((x,y1,x+r.uniform(-6,6)*K,y0),fill=c,width=int(t*K));[d.line((x,y0+(y1-y0)*f,x+r.uniform(-34,34)*K,y0+(y1-y0)*(f-.35)),fill=c,width=max(1,int(t*K*.45))) for f in(.45,.6,.75)]
    def pic(k):
        im=Image.new('RGB',(w,h),(60,70,90));d=ImageDraw.Draw(im)
        def base(top,bot,hz=.62):
            for y in range(h):t=y/h;c=top if t<hz else bot;f=1-.35*abs(t-hz);d.line((0,y,w,y),fill=tuple(int(v*f) for v in c))
        if k==0:base((236,196,70),(120,84,50));d.rectangle((90*K,70*K,230*K,112*K),fill=(150,72,58));foliage(d,[(250,206,60),(232,170,30),(255,226,110),(206,130,24)],900,(0,0,w,h*.6));[trunk(d,x*K,20*K,130*K,5,(56,38,30)) for x in(40,120,250,310)];foliage(d,[(236,180,50),(200,140,40)],300,(0,h*.72,w,h),4)
        elif k==1:base((92,110,206),(170,180,236),.55);foliage(d,[(196,206,250),(140,150,232),(84,92,190),(226,232,255)],900,(0,0,w,h*.8),5);[trunk(d,x*K,10*K,150*K,4,(38,36,92)) for x in(30,90,170,215,300)]
        elif k==2:base((120,50,110),(52,92,48),.7);foliage(d,[(226,60,150),(250,110,186),(180,30,120),(255,170,210)],1100,(0,0,w,h*.72),5);[trunk(d,x*K,30*K,140*K,3,(50,24,40)) for x in(70,160,260)];foliage(d,[(70,120,50),(110,150,60)],350,(0,h*.7,w,h),4)
        elif k==3:base((34,60,40),(16,28,24),.6);foliage(d,[(40,96,44),(80,130,60),(24,66,36)],800,(0,0,w,h*.5),7);[d.line((r.uniform(0,w*.7),y*K,r.uniform(w*.4,w),y*K+4),fill=(96,120,96),width=2) for y in range(95,165,6)];foliage(d,[(96,30,50)],40,(0,h*.62,w,h),5)
        elif k==4:base((230,150,40),(96,70,60),.7);foliage(d,[(248,180,44),(226,120,24),(255,206,90)],900,(0,0,w,h*.55),6);[trunk(d,x*K,20*K,140*K,6,(44,32,34)) for x in(24,66,130,200,300)];d.polygon([(150*K,170*K),(190*K,100*K),(215*K,100*K),(330*K,170*K)],fill=(140,124,130))
        elif k==5:base((110,120,170),(150,140,160),.72);d.rectangle((60*K,34*K,341*K,122*K),fill=(168,70,58));[d.rectangle((x*K,y*K,(x+12)*K,(y+16)*K),fill=(70,40,60)) for x in range(74,330,26) for y in(44,72,98)];foliage(d,[(236,140,60),(200,90,60),(120,90,150)],420,(0,0,w*.55,h*.8),6);[trunk(d,x*K,10*K,150*K,5,(46,34,60)) for x in(36,120)]
        elif k==6:base((30,60,190),(20,40,150),.5);foliage(d,[(30,80,220),(20,50,170),(60,120,240)],500,(0,0,w,h*.5),8);d.arc((60*K,52*K,300*K,190*K),190,350,fill=(120,170,250),width=16*K);d.arc((120*K,80*K,250*K,200*K),185,355,fill=(14,20,90),width=30*K);foliage(d,[(40,140,120),(120,200,90)],220,(w*.6,0,w,h*.35),5)
        elif k in(7,): # the auditorium: dome, red brick, four white columns, lawn, blue sky (02, 04)
            base((74,132,226),(70,150,52),.74);[d.ellipse((x*K,y*K,(x+90)*K,(y+26)*K),fill=(214,228,250)) for x,y in((10,20),(60,34),(220,14),(260,44))];cx=168*K;d.pieslice((cx-46*K,22*K,cx+46*K,104*K),180,360,fill=(126,150,150));d.rectangle((cx-50*K,60*K,cx+50*K,68*K),fill=(206,196,180));d.rectangle((cx-74*K,68*K,cx+74*K,126*K),fill=(196,58,44));d.rectangle((cx-40*K,62*K,cx+40*K,126*K),fill=(214,70,52))
            d.polygon([(cx-42*K,76*K),(cx,60*K),(cx+42*K,76*K)],fill=(236,226,210));d.rectangle((cx-36*K,78*K,cx+36*K,126*K),fill=(96,40,40));[d.rectangle((cx+(x-4)*K,78*K,cx+(x+4)*K,126*K),fill=(246,240,230)) for x in(-30,-10,10,30)];foliage(d,[(40,110,40),(70,140,50)],260,(0,h*.56,w*.24,h*.78),7);foliage(d,[(40,110,40),(70,140,50)],260,(w*.76,h*.56,w,h*.78),7)
        elif k==8:base((150,140,216),(196,196,240),.62);d.polygon([(20*K,72*K),(70*K,48*K),(290*K,48*K),(330*K,72*K)],fill=(210,212,246));d.rectangle((44*K,72*K,306*K,78*K),fill=(70,60,120));[d.rectangle((x*K,78*K,(x+6)*K,112*K),fill=(60,50,104)) for x in range(50,304,30)];d.rectangle((40*K,112*K,312*K,120*K),fill=(160,160,216));foliage(d,[(236,238,255),(180,180,230)],320,(0,0,w,h*.3),6)
        elif k==9:base((120,96,160),(92,120,70),.62);foliage(d,[(196,120,200),(150,80,180),(226,170,226)],800,(0,0,w,h*.62),5);[trunk(d,x*K,30*K,130*K,5,(40,26,46)) for x in(60,150,230,300)];foliage(d,[(150,90,170),(90,130,70),(180,120,190)],700,(0,h*.62,w,h),4)
        elif k==10:base((30,90,40),(60,140,50),.36);foliage(d,[(30,96,44),(60,140,60),(20,70,34)],700,(0,0,w,h*.4),7);d.line((0,64*K,w,50*K),fill=(236,190,200),width=7*K);foliage(d,[(110,180,70),(50,130,50),(236,170,190)],500,(0,h*.42,w,h),4);foliage(d,[(20,60,34)],60,(w*.55,h*.5,w*.8,h*.75),10)
        elif k==11:base((150,30,20),(90,20,20),.6);foliage(d,[(226,44,20),(180,24,16),(255,90,40),(120,14,20)],1700,(0,0,w,h),5);foliage(d,[(60,60,200),(90,110,240)],70,(w*.2,h*.25,w*.42,h*.5),5)
        elif k==12:base((86,66,206),(70,64,190),.5);[d.line((r.uniform(-60,w*.8),y*K,r.uniform(w*.2,w+60),y*K+r.uniform(-6,6)),fill=[(150,140,250),(50,40,150),(112,96,236)][y%3],width=3*K) for y in range(20,150,5)];foliage(d,[(236,140,40),(255,190,80)],180,(0,h*.0,w,h*.13),5);d.line((0,140*K,w,150*K),fill=(240,170,70),width=8*K)
        elif k==13:base((30,110,110),(30,70,150),.62);[d.line((x*K,0,(x+r.uniform(-8,8))*K,r.uniform(60,112)*K),fill=[(60,160,90),(30,110,90),(110,190,120)][x%3],width=3) for x in range(4,340,4)];d.arc((-60*K,86*K,320*K,240*K),200,330,fill=(250,170,50),width=9*K)
        elif k==14:base((36,34,36),(60,54,30),.6);foliage(d,[(70,96,40),(120,120,40),(50,60,34),(236,120,30)],700,(0,h*.4,w,h),5);[d.arc((x*K,-40*K,(x+110)*K,130*K),20,150,fill=(236,232,220),width=5) for x in(-20,60,110,230)]
        elif k==15: # a grey stone gate with an arch and columns under a night-blue sky (05)
            base((24,60,170),(20,50,120),.78);foliage(d,[(20,60,50),(30,90,60)],500,(0,0,w*.26,h*.8),7);foliage(d,[(20,60,50),(40,100,50)],500,(w*.78,0,w,h*.8),7);d.rectangle((96*K,34*K,254*K,138*K),fill=(120,140,190));d.rectangle((90*K,28*K,260*K,40*K),fill=(150,170,214));d.pieslice((146*K,58*K,204*K,116*K),180,360,fill=(20,34,90));d.rectangle((146*K,86*K,204*K,138*K),fill=(20,34,90));[d.rectangle((x*K,44*K,(x+8)*K,138*K),fill=(176,192,226)) for x in(108,126,216,234)]
        elif k==16:base((20,30,60),(20,26,50),.6);foliage(d,[(30,70,230),(20,44,170),(70,130,255),(14,20,60)],1300,(0,0,w,h),7)
        else:base((40,76,50),(30,60,40),.6);foliage(d,[(50,110,64),(30,80,50),(86,140,80),(24,56,40)],1900,(0,0,w,h),4)
        a=np.asarray(im.filter(ImageFilter.GaussianBlur(.8*K)),'f4');n=.50+.62*frac(w,h,1.35,2.)+.34*(frac(w,h,.75,16.)-.5);sky=(k in(7,8))*np.clip(1-np.mgrid[0:h,0:w][0]/(h*.42),0,1);n=n*(1-sky)+sky*.95;y,x=np.mgrid[0:h,0:w];vg=1-.32*(((x/w-.5)*2)**2+((y/h-.5)*2)**2)/2
        return Image.fromarray(np.clip(a*n[...,None]*vg[...,None]*1.32,0,255).astype('u1')).resize((w//K,h//K),Image.LANCZOS)
    im=Image.new('RGBA',(1024,1024),(20,20,20,255))
    for k in range(18):im.paste(pic(k),((k%3)*341,(k//3)*170))
    im.save(f'{T}ins_taoli_f1_photos.png')
    # ------------------------------------------------ green letters on the glass; unread names stay smudges
    G=(22,132,70,255)
    for nm,t in(('n_zhaji','老北京炸鸡'),('n_jianbing','煎饼手抓饼烤冷面'),('n_shaoniao','烧鸟丼')):
        f=wb(150);W_=int(f.getlength(t))+20;im=Image.new('RGBA',(W_,190),(22,132,70,0));d=ImageDraw.Draw(im);x=10
        for ch in t:d.text((x,95),ch,font=f,fill=G,anchor='lm',stroke_width=2,stroke_fill=G);x+=f.getlength(ch)
        im=im.resize((min(1024,W_),int(190*min(1024,W_)/W_)),Image.LANCZOS);im.save(f'{T}ins_taoli_f1_{nm}.png');print(nm,im.size)
    for q in(0,1,2):
        im=Image.new('RGBA',(640,190),(22,132,70,0));d=ImageDraw.Draw(im);n=3+q
        for i in range(n):
            S=min(150,600/n);smudge(d,320+(i-(n-1)/2)*S,95,S*.92,(22,132,70,255))
        im.filter(ImageFilter.GaussianBlur(6.5)).save(f'{T}ins_taoli_f1_n_{q}.png')
    # ------------------------------------------------ red menu slips .115 x .30 each, ten to a row; four can be read in 05
    def slips(nm,words,N=10,pk=(250,176,182,255)):                # words: text, or a number = that many characters that cannot be read
        p=1024/N;H=int(p*2.42);im=Image.new('RGBA',(1024,H),(0,0,0,0));d=ImageDraw.Draw(im);u=p/100;I2=Image.new('RGBA',(1024,H),(48,22,28,0));D2=ImageDraw.Draw(I2)
        for i in range(N):
            x=i*p+2*u;w=p-6*u;d.rectangle((x,0,x+w,H-1),fill=(226,44,50,255));d.rectangle((x+7*u,34*u,x+w-7*u,H-26*u),fill=pk);d.text((x+w/2,18*u),'Coca-Cola',font=sn(int(18.5*u)),fill=(255,236,232,255),anchor='mm')
            for _ in range(16):a=x+r.uniform(6,88)*u;b=H-r.uniform(4,20)*u;e=r.uniform(3,7)*u;d.ellipse((a-e,b-e*.7,a+e,b+e*.7),fill=[(196,120,50,255),(230,190,140,255),(120,40,20,255)][r.randrange(3)])
            t=words[i] if i<len(words) else r.randint(2,6);n=len(t) if isinstance(t,str) else t;S=min(27,130/n)*u;y0=(116-S/u*n/2*.8)*u;cx=x+w/2
            for j in range(n):
                y=y0+(j+.5)*S
                if isinstance(t,str):d.text((cx,y),t[j],font=pf(int(S*.98)),fill=(44,20,24,255),anchor='mm')
                else:smudge(D2,cx,y,S,(48,22,28,255))
            d.rectangle((cx-16*u,H-44*u,cx+16*u,H-38*u),fill=(120,50,56,255))
        I2=I2.filter(ImageFilter.GaussianBlur(2.4*u));im.alpha_composite(I2);im.filter(ImageFilter.GaussianBlur(.5)).save(f'{T}ins_taoli_f1_{nm}.png')
    slips('slips',[],pk=(247,150,146,255));slips('slips_z1',[7,2,'小酥肉',2,3,'脆皮五花肉',7,7],8);slips('slips_z2',['老北京炸鸡排','里脊','肉串','豆腐串','鱿鱼','薯塔','培根'],7)
    # the three pictures over that stall (05), seen from close by, 768 x 430 each: brick tower with an arch at dusk behind a blue road; blue-lit leaves before a dark hall; ivy
    def z3():
        W,H=768,430;A=lambda im:np.asarray(im.convert('RGB'),'f4');yy,xx=np.mgrid[0:H,0:W];bl=lambda a,k:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(k)),'f4')/255
        def out(a,n):Image.fromarray(np.clip(a,0,255).astype('u1')).filter(ImageFilter.GaussianBlur(.7)).save(f'{T}ins_taoli_f1_photo_z{n}.png')
        im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
        for y in range(H):t=y/H;d.line((0,y,W,y),fill=(int(64+70*t),int(76+60*t),int(196+30*t)))
        br,bd,st=(120,74,84),(82,50,64),(150,120,140)
        d.rectangle((40,150,W-40,300),fill=bd);d.rectangle((310,62,480,300),fill=br)
        for x in(306,470):d.rectangle((x,46,x+18,300),fill=st)
        for x in range(338,464,24):d.rectangle((x,74,x+13,140),fill=(30,26,56));d.pieslice((x,66,x+13,82),180,360,fill=(30,26,56))
        d.rectangle((324,146,470,154),fill=st);d.pieslice((348,176,444,272),180,360,fill=st);d.rectangle((348,224,444,300),fill=st);d.pieslice((362,190,430,258),180,360,fill=(24,22,50));d.rectangle((362,224,430,300),fill=(24,22,50))
        for x in list(range(60,300,34))+list(range(500,730,34)):
            for y in(168,226):d.rectangle((x,y,x+16,y+34),fill=(48,40,78))
        for x in range(60,730,26):d.line((x,276,x+r.uniform(-3,3),304),fill=(214,120,90),width=7)
        d.rectangle((0,300,W,H),fill=(28,36,44));d.polygon([(330,300),(470,300),(690,H),(70,H)],fill=(38,70,176));d.line((330,302,76,H),fill=(190,150,160),width=8);d.line((470,302,684,H),fill=(190,150,160),width=8);d.rectangle((566,330,590,392),fill=(214,150,140))
        a=A(im);n=frac(W,H,1.1,3.);a*=(.72+.5*n)[...,None]
        tree=np.zeros((H,W))
        for cx,cy,rx,ry in((120,190,150,120),(20,120,90,150),(610,170,130,150),(735,110,90,180),(250,250,60,60)):tree=np.maximum(tree,np.clip(1.5-np.hypot((xx-cx)/rx,(yy-cy)/ry)*1.25,0,1))
        m=bl((tree+(frac(W,H,.9,8.)-.5)*1.5>.72).astype('f4'),1.);lf=frac(W,H,.55,20.);g=np.stack([26+72*lf,54+104*lf,42+44*lf],2)*(1.25-.55*(yy/H))[...,None];out(a*(1-m[...,None])+g*m[...,None],0)
        im=Image.new('RGB',(W,H),(30,32,50));d=ImageDraw.Draw(im)
        for x0 in(250,360,476):d.rectangle((x0,-10,x0+66,170),fill=(66,126,140));[d.line((x0+j*22,0,x0+j*22,170),fill=(28,40,60),width=5) for j in(1,2)];[d.line((x0,y,x0+66,y),fill=(28,40,60),width=5) for y in(50,110)]
        a=A(im.filter(ImageFilter.GaussianBlur(3)))*(.55+.8*frac(W,H,1.4,2.))[...,None];im=Image.fromarray(np.clip(a,0,255).astype('u1'));d=ImageDraw.Draw(im)
        def spray(x,y,a0,L,n,sp):
            for _ in range(n):
                a_=a0+r.gauss(0,sp);l=L*r.uniform(.45,1);P=[(x+math.cos(a_)*l*t,y+math.sin(a_)*l*t+l*.45*t*t) for t in(0,.25,.5,.75,1)];v=r.random();d.line(P,fill=(int(8+50*v*v),int(40+120*v),int(150+105*v)),width=r.choice((3,4,6)),joint='curve')
        def branch(x,y,a0,L,k):
            for i in range(k):x1,y1=x+math.cos(a0)*L,y+math.sin(a0)*L;d.line((x,y,x1,y1),fill=(26,70,190),width=5);spray(x1,y1,a0+r.uniform(-.6,.9),L*r.uniform(1.1,1.9),20,.42);x,y=x1,y1;a0+=r.uniform(-.35,.4)
        for q in((-10,60,.55,52,6),(-20,210,.35,56,6),(-10,370,-.1,50,7),(200,440,-.7,50,6),(420,440,-.8,46,5),(W,300,2.8,52,6),(W+10,120,2.7,48,5),(40,-10,1.,46,4)):branch(*q)
        for _ in range(380):x,y=r.uniform(0,W),r.uniform(80,H);e=r.uniform(1,3.4);d.ellipse((x-e,y-e,x+e,y+e),fill=(40,90,230))
        out(A(im)*(.72+.5*frac(W,H,1.,3.))[...,None],1)
        im=Image.new('RGB',(W,H),(20,36,30));d=ImageDraw.Draw(im);C=((26,56,40),(38,78,52),(54,100,66),(78,126,84),(112,152,110))
        for i in range(9000):x,y=r.uniform(-9,W+9),r.uniform(-9,H+9);l=r.uniform(5,12);a_=1.57+r.gauss(0,.6);c=C[min(4,int(r.random()*(1.5+3.8*i/9000)))];dx,dy=math.cos(a_)*l,math.sin(a_)*l;d.polygon([(x,y),(x+dx*.35-dy*.5,y+dy*.35+dx*.5),(x+dx,y+dy),(x+dx*.35+dy*.5,y+dy*.35-dx*.5)],fill=c)
        out(A(im)*(.45+.95*frac(W,H,1.3,2.))[...,None],2)
    z3()
    # ------------------------------------------------ plates and posters
    im=Image.new('RGBA',(260,360),(92,44,130,255));d=ImageDraw.Draw(im);w_=(246,240,250,255);d.rounded_rectangle((34,30,226,216),12,outline=w_,width=9);d.polygon([(66,112),(166,78),(196,120),(98,150)],fill=w_);d.rectangle((62,140,150,160),fill=w_);d.line((60,186,206,186),fill=w_,width=10);d.text((130,262),'图像采集区域',font=pf(39),fill=w_,anchor='mm');d.text((130,318),'Video',font=pf(40),fill=w_,anchor='mm');im.save(f'{T}ins_taoli_f1_video.png')
    im=Image.new('RGBA',(360,240),(92,40,110,255));d=ImageDraw.Draw(im);d.ellipse((40,40,130,130),outline=(240,230,244,255),width=11);d.line((56,56,114,114),fill=(240,230,244,255),width=11);[d.rectangle((160,54+i*38,160+(150,120,140)[i],72+i*38),fill=(230,216,236,255)) for i in range(3)];d.rectangle((40,176,320,190),fill=(200,180,214,255));im.save(f'{T}ins_taoli_f1_smoke.png')
    # evening poster: purple night, a white panel with two square codes (02)
    im=Image.new('RGBA',(480,680),(38,26,72,255));d=ImageDraw.Draw(im)
    for y in range(680):d.line((0,y,480,y),fill=(int(34+30*y/680),int(24+10*y/680),int(80-20*y/680),255))
    [d.ellipse((x,y,x+4,y+4),fill=(220,210,250,255)) for x,y in((r.uniform(0,480),r.uniform(0,300)) for _ in range(60))];d.rounded_rectangle((110,130,370,230),16,fill=(196,120,220,255));d.rounded_rectangle((140,90,340,170),16,fill=(240,150,190,255));d.rectangle((150,150,330,190),fill=(90,60,190,255));d.rectangle((80,250,400,276),fill=(120,190,250,255))
    d.rounded_rectangle((40,310,440,510),14,fill=(232,230,244,255));[d.rectangle((60,330+i*22,60+(180,150,170,120,160)[i],340+i*22),fill=(120,110,160,255)) for i in range(5)]
    for x0 in(270,352):[d.rectangle((x0+i*9,380+j*9,x0+i*9+8,380+j*9+8),fill=(40,30,60,255)) for i in range(8) for j in range(8) if r.random()<.55]
    d.ellipse((50,560,110,640),fill=(206,40,60,255));d.ellipse((330,540,390,620),fill=(240,236,250,255));d.polygon([(0,680),(0,640),(480,600),(480,680)],fill=(70,56,130,255));im.save(f'{T}ins_taoli_f1_poster.png')
    im=Image.new('RGBA',(480,680),(240,238,230,255));d=ImageDraw.Draw(im);d.rectangle((30,40,450,330),fill=(196,214,196,255));foliage(d,[(110,160,110,255),(70,130,90,255),(230,190,120,255)],160,(40,150,440,320),6);[d.rectangle((60,380+i*46,60+(340,280,320,220,300)[i],398+i*46),fill=(150,150,146,255)) for i in range(5)];im.filter(ImageFilter.GaussianBlur(1.5)).save(f'{T}ins_taoli_f1_poster2.png')
    # teal sign over the stair door: one large and one small word at the left, three rows at the right, not to be read in 03
    im=Image.new('RGBA',(1000,450),(24,128,140,255));d=ImageDraw.Draw(im);d.rounded_rectangle((10,10,989,439),24,outline=(150,200,204,255),width=12);wh=(240,248,248,235)
    for x0,y0,n,S in((72,130,4,96),(180,310,2,104)):[smudge(d,x0+48+i*(S+2),y0,S,wh) for i in range(n)]
    for i in range(3):
        d.polygon([(500,92+i*116),(540,112+i*116),(500,132+i*116)],fill=wh)
        for j in range(8):smudge(d,586+j*46,112+i*116,42,wh)
    im.filter(ImageFilter.GaussianBlur(5.5)).save(f'{T}ins_taoli_f1_sign.png')
    # table tops with print: slogans in red on white (01, 03), blue with white (01)
    W_,H_=1024,512;y,x=np.mgrid[0:H_,0:W_];a=np.full((H_,W_,3),(238.,241.,243.));g=np.clip((y-330-26*np.sin(x/210.))/60,0,1);n=frac(W_,H_,.7,14.);a=a*(1-g[...,None])+np.stack([70+96*n,140+80*n,30+40*n],2)*g[...,None];l=np.clip(1.15-np.hypot((x-70)/250.,(y-330)/210.),0,1);a=a*(1-.75*l[...,None])+np.array([150,214,104])*.75*l[...,None]
    im=Image.fromarray(np.clip(a,0,255).astype('u1')).convert('RGBA');d=ImageDraw.Draw(im)
    for P,c in(([(40,400),(110,230),(250,190),(190,320)],(104,186,60)),([(60,420),(20,270),(70,170),(110,300)],(136,204,84)),([(90,420),(210,330),(330,330),(230,410)],(84,166,50))):d.polygon(P,fill=(*c,255))
    d.polygon([(330,372),(450,330),(560,366),(690,326),(800,366),(690,392),(560,404),(440,396)],fill=(250,250,246,255));d.line((560,366,560,402),fill=(190,196,190,255),width=4)
    for _ in range(70):u,v=r.uniform(0,W_),r.uniform(400,505);e=r.uniform(4,9);d.ellipse((u-e,v-e*.7,u+e,v+e*.7),fill=[(255,250,240,255),(250,220,80,255)][r.random()<.4])
    im=im.filter(ImageFilter.GaussianBlur(2.2));d=ImageDraw.Draw(im);[d.text((330+i*112,205),c,font=wb(86),fill=(206,38,44,255),anchor='mm') for i,c in enumerate('欢迎新')];I2=Image.new('RGBA',im.size,(206,38,44,0));D2=ImageDraw.Draw(I2);[smudge(D2,330+i*112,205,74,(206,38,44,255)) for i in(3,4)];im.alpha_composite(I2.filter(ImageFilter.GaussianBlur(5)));im.save(f'{T}ins_taoli_f1_top_a.png')
    im=Image.new('RGBA',(1024,512),(150,205,226,255));d=ImageDraw.Draw(im)
    for y in range(512):d.line((0,y,1024,y),fill=(int(120+90*y/512),int(190+40*y/512),int(222+14*y/512),255))
    d.ellipse((330,180,700,330),fill=(236,246,250,255));[d.rectangle((400+i*64,236,440+i*64,272),fill=(70,130,170,255)) for i in range(4)];im.filter(ImageFilter.GaussianBlur(5)).save(f'{T}ins_taoli_f1_top_b.png')
    # what one sees outside: washed-out trees and red and white blocks (01, 03, 06); 14 x 5.2 m, foot .7 m under the floor
    KK=1;W_,H_=1024,380;mm=H_/5.2;im=Image.new('RGBA',(W_,H_),(214,220,222,0));d=ImageDraw.Draw(im);Y=lambda z:int(H_-(z+.7)*mm)
    for x0,w0,h0,c in((.4,3.2,3.6,(206,200,196)),(4.4,2.4,3.0,(196,150,134)),(7.8,3.2,3.9,(200,206,212)),(11.6,2.,3.2,(196,160,146))):
        d.rectangle((x0*mm,Y(h0),(x0+w0)*mm,H_),fill=(*c,255));[d.rectangle(((x0+x)*mm,Y(z+.4),(x0+x+.3)*mm,Y(z)),fill=(140,150,158,255)) for z in np.arange(-.2,h0-.5,.62) for x in np.arange(.15,w0-.3,.5)]
    im=im.filter(ImageFilter.GaussianBlur(3));d=ImageDraw.Draw(im)
    for cx in(1.4,4.0,6.9,10.4,12.9):
        d.line((cx*mm,H_,cx*mm,Y(1.6)),fill=(120,108,94,255),width=6)
        for _ in range(420):a=r.uniform(0,6.283);t=r.random()**.6;x=(cx+1.15*t*math.cos(a))*mm;y=Y(2.3+1.25*t*math.sin(a));e=r.uniform(3,8);c=[(142,166,112),(120,150,96),(170,188,134),(104,134,88)][r.randrange(4)];[d.ellipse((o+x-e,y-e*.7,o+x+e,y+e*.7),fill=(*c,235)) for o in(-W_,0,W_)]
    for _ in range(2200):x=r.uniform(0,W_);y=r.uniform(Y(.55),H_);e=r.uniform(3,7);d.ellipse((x-e,y-e,x+e,y+e),fill=(*[(96,128,78),(116,146,92),(84,112,70)][r.randrange(3)],255))
    im.filter(ImageFilter.GaussianBlur(1.2)).save(f'{T}ins_taoli_f1_out.png');print('ok');raise SystemExit
import random
from inkit import *
from inkit import B
def hx(h):return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in(0,2,4)])
OY=31.0
FL,TL_='in_taoli_f1_floor','in_taoli_f1_tile';kit.SIZE.update({FL:1.6,TL_:1.2,'in_taoli_f1_weave':.12})
PLAIN.update(tl1_dark=(hx('403F40'),.7,0),tl1_duct=(hx('5A5855'),.6,.1),tl1_ductd=(hx('4C4A48'),.65,.1),tl1_pipe=(hx('6E7073'),.5,.2),tl1_tray=(hx('B7AC95'),.6,0),tl1_white=(hx('E6E4DF'),.6,0),tl1_soff=(hx('E9E7E2'),.65,0),
  tl1_green=(hx('BFD6CB'),.07,0),tl1_glassw=(hx('DDE0DE'),.09,0),tl1_joint=(hx('8C9893'),.5,0),tl1_alu=(hx('C9CCCB'),.35,.4),tl1_steel=((.38,.38,.375),.24,.9),tl1_steeld=((.24,.24,.24),.35,.7),tl1_stc=((.215,.215,.21),.30,.85),tl1_black=((.010,.010,.011),.2,0),tl1_blackw=(hx('17181A'),.45,0),
  tl1_seat=(hx('E3E5E8'),.25,0),tl1_top=(hx('E6E7E8'),.18,0),tl1_stone=((.015,.015,.017),.12,0),tl1_panel=(hx('B4CDC0'),.08,0),tl1_frame=(hx('2B2320'),.4,.1),tl1_grille=(hx('CFCFCB'),.6,0),tl1_cream=(hx('D9D2C2'),.6,0),tl1_box=(hx('CFC8AE'),.5,0),tl1_void=((.02,.02,.021),.9,0),
  tl1_bronze=(hx('6B5746'),.35,.35),tl1_step=((.022,.022,.024),.5,.3),tl1_stepl=(hx('A9ABA8'),.4,.4),tl1_red=(hx('B3231E'),.45,0),tl1_basket=(hx('A98548'),.8,0),tl1_leaf=((.050,.150,.028),.5,0),tl1_leaf2=((.095,.215,.045),.5,0),tl1_lawn=((.09,.13,.045),.9,0),tl1_food1=((.24,.082,.004),.5,0),tl1_food2=((.50,.22,.008),.4,0),tl1_food3=((.075,.018,.003),.4,0),tl1_food4=((.15,.045,.003),.6,0),tl1_paper=(hx('EFEBDD'),.7,0),tl1_casew=(hx('DDBB45'),.45,0),tl1_paperw=(hx('F0D79A'),.7,0),
  tl1_yellow=(hx('D8A52C'),.5,0),tl1_grey=(hx('8F9390'),.5,0),tl1_crim=(hx('8E1420'),.9,0),tl1_lic=(hx('6E4A7E'),.4,0),tl1_strp=(hx('B9C2C6'),.4,0),tl1_pave=(hx('A9A59E'),.85,0),tl1_bowl=(hx('B8232B'),.35,0),tl1_strip=(hx('6A1512'),.6,0))
EMIT.update(tl1_bulb=((1,.72,.30),9.),tl1_bar=((.93,.97,1.),9.),tl1_tube=((.95,.98,1.),7.),tl1_spot=((1,.97,.92),8.),tl1_back=((.9,.95,1.),.85),tl1_warm=((1,.36,.045),.9),tl1_case=((.95,.97,1.),.5),tl1_scr=((.03,.09,.22),.45),tl1_kit=((.95,.98,1.),5.))
U01=[(0,0),(1,0),(1,1),(0,1)]
# ---------------------------------------------------------------- furniture
def rope(b,P,r,m,n=6):
    """round bar along the points P"""
    P=[V(p) for p in P];R=[];u=None
    for i,p in enumerate(P):
        d=((P[i+1]-p) if i==0 else (p-P[i-1]) if i==len(P)-1 else ((P[i+1]-p).normalized()+(p-P[i-1]).normalized())).normalized();u=(u-d*u.dot(d)).normalized() if u else d.orthogonal().normalized();w=d.cross(u);R.append([p+(u*math.cos(2*math.pi*k/n)+w*math.sin(2*math.pi*k/n))*r for k in range(n)])
    for a,c in zip(R,R[1:]):
        for k in range(n):j=(k+1)%n;b.face([a[k],a[j],c[j],c[k]],m,smooth=True)
    b.face(R[0][::-1],m);b.face(R[-1],m)
def seat(b,x,y,e):
    """round seat with the tulip back; the back stands at the side e (+1: +y) away from the table"""
    m='tl1_black';b.box(x-.026,x+.026,y-.026,y+.026,0,.40,m,'tb');b.box(x-.12,x+.12,y-.03,y+.03,.40,.425,m)
    b.lathe([(.12,.412),(.172,.418),(.184,.432),(.184,.452),(.178,.462)],m,18,x,y);b.lathe([(.178,.462),(.172,.464),(0,.464)],'tl1_seat',18,x,y,smooth=False)
    Y=lambda z:y+e*(.176+.06*max(0,z-.45)/.5);w=.196;A=[(-w,.40),(-w,.66)]+[(-w*math.cos(t),.72+.215*math.sin(t)) for t in np.linspace(0,math.pi,11)]+[(w,.66),(w,.40)]
    rope(b,[(x+a,Y(z),z) for a,z in A],.0145,m,6);rope(b,[(x,Y(z)+e*.004,z) for z in(.40,.66,.93)],.0105,m,5)
    for s in(-1,1):
        rope(b,[(x+s*a,Y(z),z) for a,z in((.026,.40),(.030,.56),(.045,.68),(.085,.79),(.146,.862))],.0095,m,5);rope(b,[(x+s*a,Y(z),z) for a,z in((.052,.40),(.056,.50),(.075,.58),(.120,.655),(.192,.70))],.0095,m,5)
def _unit(top):
    def f():
        b=B('unit');m='tl1_black';c=.05;o=[(sx*(.6-c)+c*math.cos(t),sy*(.3-c)+c*math.sin(t)) for sx,sy,t0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for t in[math.radians(t0+k*30) for k in range(4)]];b.prism(o,.722,.752,m,top=False,bottom=True);i=[(x*.985,y*.97) for x,y in o]
        b.fill([(x,y,.752) for x,y in o],m,[[(x,y,.752) for x,y in i]]);b.fill([(x,y,.752) for x,y in i],'tl1_top')
        if top:b.face([(-.57,-.27,.7535),(.57,-.27,.7535),(.57,.27,.7535),(-.57,.27,.7535)],'ins_taoli_f1_'+top,U01)
        for s in(-1,1):
            for x in(-.3,.3):
                seat(b,x,s*.545,s)
                b.push(Matrix.Translation((x*.86+s*.024,s*.525,.265))@Matrix.Rotation(-math.atan2(.45,.76)*s,4,'X'));L=math.hypot(.76,.45);b.box(-.0225,.0225,*sorted((0,-s*L)),-.0225,.0225,m,'ns');b.pop()
            b.box(-.274,.274,s*.545-.022,s*.545+.022,.235,.285,m,'we')
        for s in(-1,1):b.box(s*.258-.03,s*.258+.03,-.27,.27,.700,.722,m)
        return b.build()
    return f
def led():
    b=B('led');r=.045;h=.075;P=[(x+r*math.cos(a),y+r*math.sin(a)) for x,y,a0 in((.6-r,.075-r,0),(-.6+r,.075-r,90),(-.6+r,-.075+r,180),(.6-r,-.075+r,270)) for a in[math.radians(a0+k*30) for k in range(4)]]
    b.prism(P,.0,.055,'tl1_alu',top=True);b.fill([(x*.985,y*.93,-.004) for x,y in P][::-1],'tl1_bar');b.fill([(x,y,0) for x,y in P][::-1],'tl1_alu',[[(x*.985,y*.93,0) for x,y in P][::-1]])
    for x in(-.42,.42):b.box(x-.05,x+.05,-.02,.02,.055,.075,'tl1_steel','b');b.box(x-.003,x+.003,-.003,.003,.075,1.2,'tl1_steeld','bt')
    return b.build()
def basket():
    """wall basket with ivy, hangs on a wall towards -y; origin at the wall, foot of the basket"""
    b=B('basket');b.lathe([(.02,0),(.06,.12),(.11,.26),(.115,.27),(.0,.25)],'tl1_basket',10,0,-.12);r=random.Random(4)
    for i in range(170):
        a=r.uniform(0,6.283);q=r.uniform(0,.2);x=q*math.cos(a)*1.15;y=min(-.02,-.13+q*math.sin(a)*.7);z=.36-q*.7+r.uniform(-.06,.1)-(r.random()**3)*.42*(q>.09);l=r.uniform(.05,.085);w=l*.45;M=Matrix.Translation((x,y,z))@Matrix.Rotation(r.uniform(0,6.283),4,'Z')@Matrix.Rotation(r.uniform(-.2,1.2),4,'Y');m='tl1_leaf2' if r.random()<.4 else 'tl1_leaf'
        P=[M@V(p) for p in((0,0,0),(l*.35,-w,.01),(l,0,-.01),(l*.35,w,.01))];b.face([P[0],P[1],P[2]],m);b.face([P[0],P[2],P[3]],m)
    return b.build()
def plant():
    b=B('plant');b.lathe([(.16,0),(.21,.34),(.19,.34),(.18,.30),(0,.30)],'tl1_glassw',16);r=random.Random(8)
    for i in range(230):
        a=r.uniform(0,6.283);z=.34+r.random()**.8*1.05;q=r.uniform(.03,.36)*(1-abs(z-.85)*.75);l=r.uniform(.12,.2);w=l*.36;M=Matrix.Translation((q*math.cos(a),q*math.sin(a),z))@Matrix.Rotation(a+r.uniform(-.5,.5),4,'Z')@Matrix.Rotation(r.uniform(-.5,.7),4,'Y');m='tl1_leaf2' if r.random()<.35 else 'tl1_leaf'
        P=[M@V(p) for p in((0,0,0),(l*.35,-w,.02),(l,0,-.02),(l*.35,w,.02))];b.face([P[0],P[1],P[2]],m);b.face([P[0],P[2],P[3]],m)
    b.cyl(.02,.3,1.2,'tl1_basket',0,0,6,False);return b.build()
def cone():
    """white cone-shaped smoke detector on its flex, foot of the cone at z=0"""
    b=B('cone');b.lathe([(0,0),(.035,0),(.05,.05),(.085,.075),(.09,.085),(0,.09)],'tl1_white',14);b.box(-.005,.005,-.005,.005,.09,.42,'tl1_alu','bt');b.box(-.011,.011,-.011,.011,.42,1.2,'tl1_ductd','bt');return b.build()
def dome():
    b=B('dome');b.lathe([(.055,0),(.06,.05),(.0,.05)],'tl1_white',14);b.lathe([(0,-.035),(.03,-.028),(.045,0),(.055,0)],'tl1_black',14);b.box(-.01,.01,-.01,.01,.05,.6,'tl1_alu','bt');return b.build()
def grille():
    """air outlet, hangs under a duct at z=0"""
    b=B('grille');o=rect(-.31,.31,-.31,.31);i=rect(-.22,.22,-.22,.22);b.fill([(x,y,-.03) for x,y in o][::-1],'tl1_grille',[[(x,y,-.03) for x,y in i][::-1]]);b.box(-.31,.31,-.31,.31,-.03,0,'tl1_grille','tb');b.fill([(x,y,-.004) for x,y in i][::-1],'tl1_void')
    for k in range(7):y=-.19+k*.063;b.face([(-.22,y+.03,-.006),(.22,y+.03,-.006),(.22,y,-.028),(-.22,y,-.028)][::-1],'tl1_grille')
    return b.build()
def scale():
    b=B('scale');b.box(-.16,.16,-.10,.10,0,.035,'tl1_steel','b');b.push(Matrix.Translation((0,-.05,.035))@Matrix.Rotation(math.radians(-28),4,'X'));b.box(-.16,.16,-.02,.06,0,.15,'tl1_steel','b');b.box(-.14,.02,-.024,-.02,.05,.13,'tl1_grey','n');b.box(.05,.14,-.024,-.02,.03,.13,'tl1_yellow','n');b.box(.062,.128,-.0255,-.024,.04,.12,'tl1_steeld','n');b.pop();return b.build()
def pos():
    b=B('pos');b.box(-.14,.14,-.08,.08,0,.02,'tl1_black','b');b.push(Matrix.Translation((0,0,.02))@Matrix.Rotation(math.radians(-12),4,'X'));b.box(-.15,.15,-.02,.02,0,.22,'tl1_black','b');b.face([(-.12,-.022,.03),(.12,-.022,.03),(.12,-.022,.19),(-.12,-.022,.19)],'tl1_scr');b.pop();return b.build()
def food():
    """the lit case of one stall, 1.56 long: four woven baskets with fried things (05); stands on the counter, front y=0"""
    b=B('food');r=random.Random(3);WV='in_taoli_f1_weave'
    def lump(x,y,z,rx,ry,rz,a,m,sg=8,j=.22):
        c,s_=math.cos(a),math.sin(a);R_=[]
        for f in(-.05,.45,.8):
            t=f*math.pi/2;R_.append([(x+(math.cos(t)*rx*math.cos(q)*k)*c-(math.cos(t)*ry*math.sin(q)*k)*s_,y+(math.cos(t)*rx*math.cos(q)*k)*s_+(math.cos(t)*ry*math.sin(q)*k)*c,z+math.sin(t)*rz*k) for q in[6.283*i/sg for i in range(sg)] for k in(1+r.uniform(-j,j),)])
        top=(x,y,z+rz)
        for A_,C_ in zip(R_,R_[1:]):
            for i in range(sg):h=(i+1)%sg;b.face([A_[i],A_[h],C_[h],C_[i]],m,smooth=True)
        for i in range(sg):b.face([R_[-1][i],R_[-1][(i+1)%sg],top],m,smooth=True)
    for k in range(4):
        x0=-.765+k*.385;x1=x0+.37;y0,y1=.03,.44;o=.03;h=.08;I=rect(x0+o,x1-o,y0+o,y1-o);O_=rect(x0,x1,y0,y1)
        for i in range(4):
            a,c,d,e=I[i],I[(i+1)%4],O_[(i+1)%4],O_[i];L=math.hypot(d[0]-e[0],d[1]-e[1]);f=[(*a,.0),(*c,.0),(*d,h),(*e,h)];u=[(o,0),(L-o,0),(L,h),(0,h)];b.face(f,WV,[(p/.12,v/.12) for p,v in u]);b.face(f[::-1],WV,[(p/.12,v/.12) for p,v in u][::-1])
        rope(b,[(*p,h) for p in O_]+[(*O_[0],h)],.006,'tl1_basket',5);b.face([(*p,.012) for p in I],'tl1_paperw');b.face([(x0+.03,y0+.05,.03),(x1-.06,y0+.03,.026),(x1-.03,y1-.02,.085),(x0+.05,y1-.03,.08)],'tl1_paperw')
        xm,ym=(x0+x1)/2,(y0+y1)/2
        if k==0:[lump(xm+r.uniform(-.12,.12),ym+r.uniform(-.13,.13),.05+r.uniform(0,.03),.05,.021,.02,r.uniform(-.6,.6),'tl1_food3',7) for _ in range(24)]
        elif k==1:[lump(xm+r.uniform(-.12,.12),ym+r.uniform(-.13,.13)*(1.1-.6*j),.045+.045*j,r.uniform(.036,.054),r.uniform(.03,.042),.036,r.uniform(0,3),('tl1_food1','tl1_food3','tl1_food4')[int(r.random()*3)],8,.3) for j in(0,.5,1) for _ in range(9)]
        elif k==2:
            for q in range(3):x,y=xm-.09+q*.085,ym+(-.05,.07,-.03)[q];lump(x,y,.055,.082,.064,.078,.4*q,'tl1_food2',10,.10);lump(x+.075,y-.045,.055,.05,.020,.02,-.6,'tl1_food2',8,.08);lump(x+.118,y-.072,.06,.016,.011,.012,-.6,'tl1_paper',6,.05)
        else:[lump(xm+dx,ym+dy,z,.095,.075,.028,a,m,11,.13) for dx,dy,z,a,m in((-.08,-.08,.045,.3,'tl1_food4'),(.07,.02,.045,-.4,'tl1_food1'),(-.02,.10,.07,1.1,'tl1_food4'),(.03,-.05,.06,.8,'tl1_food1'))]
    return b.build()
def pots():
    """two stock pots, a pile of trays and boxes; stands on the bench at the back wall, 1.3 long"""
    b=B('pots')
    for x,rr,h in((-.42,.19,.34),(-.02,.15,.24)):b.lathe([(rr,0),(rr,h),(rr+.012,h),(rr+.012,h+.012),(rr*.9,h+.03),(.02,h+.045),(.02,h+.07),(0,h+.07)],'tl1_steel',16,x,.0);[b.box(x+e*rr-.02,x+e*rr+.02,-.05,.05,h*.72,h*.76,'tl1_steel') for e in(-1,1)]
    for i in range(4):b.box(.22,.62,-.14,.14,i*.05,i*.05+.04,('tl1_white','tl1_steel','tl1_white','tl1_basket')[i],'b')
    b.box(.26,.42,-.1,.1,.19,.36,'tl1_white','b')
    return b.build()
def sauces():
    """bottles and a steel pan on the ledge"""
    b=B('sauces')
    for x,y,m,h in((-.2,.02,'tl1_red',.17),(-.12,.05,'tl1_yellow',.16),(-.05,.0,'tl1_red',.17)):b.lathe([(.03,0),(.032,h*.7),(.012,h*.86),(.008,h),(0,h)],m,10,x,y)
    b.lathe([(.08,0),(.12,.05),(.128,.05),(.09,.004),(0,.004)],'tl1_steel',14,.13,.0)
    return b.build()
def bowls():
    b=B('bowls')
    for k in range(3):
        for j in range(3):b.lathe([(.05,j*.035),(.095,.06+j*.035),(.098,.062+j*.035),(.05,.012+j*.035)],'tl1_bowl',12,-.24+k*.24,0)
    return b.build()
def bin_():
    b=B('bin');b.lathe([(.19,0),(.21,.62),(.22,.62),(.22,.66),(.05,.74),(0,.74)],'tl1_grey',18);return b.build()
def extinguisher():
    b=B('ext');b.lathe([(.0,.02),(.07,.02),(.075,.05),(.075,.42),(.05,.48),(.02,.50),(.02,.55),(0,.55)],'tl1_red',12);b.box(-.05,.03,-.012,.012,.53,.57,'tl1_black');b.tube((.03,0,.52),(.085,0,.2),.009,'tl1_black',5);return b.build()
ITEMS=dict(pots=pots,sauces=sauces,unit=_unit(''),unit_a=_unit('top_a'),unit_b=_unit('top_b'),led=led,basket=basket,plant=plant,cone=cone,dome=dome,grille=grille,scale=scale,pos=pos,food=food,bowls=bowls,bin=bin_,extinguisher=extinguisher)
# ---------------------------------------------------------------- the room
RW=27.2;SL=4.87;YC=12.0;YB=16.3;YT=-20.4;ZS=4.05;ZB=3.35
def at(t,r=RW):a=math.radians(t);return (r*math.sin(a),-r*math.cos(a))      # angle from the front, east positive
LK,WK,WO=1.2,.42,.25
def build():
    R=Room('taoli_f1','桃李园一层',spawn=(0,2.0,0,0));b=B('shell');b.at(0,OY);rnd=random.Random(12)
    W,DK,ST,BK,SO='tl1_white','tl1_dark','tl1_steel','tl1_blackw','tl1_soff'
    put=lambda n,x,y,z=0,r=0:R.put(n,x,y+OY,z,r)
    lamp=lambda x,y,z,p,s,k=6400,d=(0,0,-1),kind='area',**kw:R.lamp((x,y+OY,z),p*LK,s,k,kind,d,**kw)
    def q(p,m,uv=None):b.face(p,m,uv)
    def wx(x,y0,y1,z0,z1,m,e,uv=None):q([(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)] if e>0 else [(x,y1,z0),(x,y0,z0),(x,y0,z1),(x,y1,z1)],m,uv)        # wall at x, seen from +x (e=1) or -x
    def wy(y,x0,x1,z0,z1,m,e,uv=None):q([(x1,y,z0),(x0,y,z0),(x0,y,z1),(x1,y,z1)] if e>0 else [(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m,uv)         # wall at y, seen from +y (e=1) or -y
    def dn(x0,x1,y0,y1,z,m):q([(x0,y0,z),(x0,y1,z),(x1,y1,z),(x1,y0,z)],m)                                                                         # looks down
    def ins(n,x0,x1,z0,z1,y,uv=None):q([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],'ins_taoli_f1_'+n,uv or U01)                                      # seen from -y
    def insx(n,x,y0,y1,z0,z1,e):q([(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)] if e>0 else [(x,y1,z0),(x,y0,z0),(x,y0,z1),(x,y1,z1)],'ins_taoli_f1_'+n,U01)
    # ---- floor: tiles laid at 45 degrees, blue-grey band after every two rows (01, 02: bands where (x+y)/1.414 = .5 + 1.6 k)
    c45=math.sqrt(.5);uvf=lambda p:((p[0]-p[1])*c45/1.6,((p[0]+p[1])*c45-.5)/1.6)
    def floor(P,z=0.):
        P=[V((*p,z)) for p in P]
        for t in tessellate_polygon([P]):
            f=[P[i] for i in t]
            if (f[1]-f[0]).cross(f[2]-f[0]).z<0:f=f[::-1]
            q(f,FL,[uvf(p) for p in f])
    TE=math.degrees(math.asin(9.8/RW));TW=math.degrees(math.asin(8.1/RW));R1=RW+.1
    arcE=[at(t,R1) for t in(TE,27,33.6,40,46,52.5,59,65,71.4,77,84,90)];arcW=[at(-t,R1) for t in(TW,24,33.6,40,46,52.5,59,65,71.4,77,84,90)];r1=R1
    floor([(9.8,YT-5.6)]+arcE[0:]+[(r1,YC+.4),(-r1,YC+.4)]+arcW[::-1]+[(-8.1,YT),(-3.65,YT),(-3.65,-31.2),(3.65,-31.2),(3.65,YT),(9.8,YT)])
    # ---- slab and beams, everything over the seats sprayed dark grey
    bx0,bx1,by0,by1=-5.,13.4,-11.6,-2.73                          # white box round the escalators, bottom ZB
    hall=[(9.8,YT)]+arcE+[(r1,YB),(-r1,YB)]+arcW[::-1]+[(-8.1,YT)]
    b.fill([(*p,SL) for p in hall if 1][::-1],DK,[[(bx0+.01,by0+.01,SL),(bx1-.01,by0+.01,SL),(bx1-.01,by1-.01,SL),(bx0+.01,by1-.01,SL)]])
    half=lambda x:math.sqrt(max(0,R1*R1-x*x))
    def cut(a0,a1,lo,hi):return [(p,q_) for p,q_ in((a0,min(a1,lo)),(max(a0,hi),a1)) if q_-p>.05]
    GX=(-21.,-12.6,-4.2,4.2,12.6,21.)
    for y,w,z in((4.8,.35,4.22),(-3.6,.35,4.22),(-12.,.3,4.25),(.6,.2,4.42),(9.0,.2,4.42),(-7.8,.2,4.42),(-16.2,.2,4.42)):
        e=min(half(y),R1) if y<0 else R1
        for x0,x1 in(cut(-e,e,bx0,bx1) if by0-.4<y<by1+.3 else cut(-e,e,-8.1,13.1) if y<by0 else [(-e,e)]):b.box(x0,x1,y-w,y+w,z,SL,DK,'twe')
    for x in GX+(0.,8.4,-8.4,16.8,-16.8,25.2,-25.2):
        w,z=(.35,4.22) if x in GX else (.2,4.42);y0=-half(x);inb=bx0<x<bx1;L=[(by1,YC+.3)] if inb else [(max(y0,YT),YC+.3)] if not(-8.1<x<13.1) else [(by0 if x<bx0 else by0,YC+.3)]
        for a,c in L:
            Y=[a]+[v for yy,ww in((-16.2,.2),(-12.,.3),(-7.8,.2),(-3.6,.35),(.6,.2),(4.8,.35),(9.,.2)) for v in(yy-ww,yy+ww) if a<yy-ww and yy+ww<c]+[c]
            for i in range(0,len(Y)-1,2):b.box(x-w,x+w,Y[i],Y[i+1],z,SL,DK,'tns')
    # ---- white box over the escalators with the well (01, 02, 03), and the higher white ceiling between it and the entrance
    wx0,wx1,wy0,wy1=-1.3,10.4,-7.85,-4.6
    b.fill([(bx0,by0,ZB),(bx1,by0,ZB),(bx1,by1,ZB),(bx0,by1,ZB)][::-1],SO,[[(wx0,wy0,ZB),(wx1,wy0,ZB),(wx1,wy1,ZB),(wx0,wy1,ZB)]])
    wx(bx1,by0,by1,ZB,SL,SO,1);wx(bx0,by0,by1,ZB,SL,SO,-1);wy(by1,bx0,bx1,ZB,SL,SO,1);wy(by0,bx0,bx1,ZB,ZS,SO,-1);wy(by0-.001,bx0,bx1,ZS,SL,DK,-1)
    ZT=7.6
    wx(wx0,wy0,wy1,ZB,ZT,W,1);wx(wx1,wy0,wy1,ZB,ZT,W,-1);wy(wy0,wx0,wx1,ZB,ZT,W,1);wy(wy1,wx0,wx1,ZB,ZT,W,-1);dn(wx0,wx1,wy0,wy1,ZT,W)
    for x in(1.,4.5,8.):b.box(x-.6,x+.6,-6.3,-6.15,ZT-.06,ZT-.01,'tl1_bar','t')
    lamp(4.5,-6.2,ZT-.1,120,(7.,1.6))
    P=[(-8.1,YT),(9.8,YT),(13.1,-23.8),(13.1,by0),(-8.1,by0)];b.fill([(*p,ZS) for p in P][::-1],SO);wx(13.1,-23.8,by0,ZS,SL,SO,1);wx(-8.1,YT,by0,ZS,SL,SO,-1)
    q([(9.8,YT,ZS),(13.1,-23.8,ZS),(13.1,-23.8,SL),(9.8,YT,SL)],SO)
    for x in(-6.5,-3,.5,4,7.5,11.):
        for y in(-13.2,-16.2,-19.2):b.lathe([(0,ZS-.004),(.075,ZS-.004)],'tl1_spot',12,x,y);b.lathe([(.075,ZS-.006),(.095,ZS-.004)],W,12,x,y)
    for x,y in((12.,-4.),(12.,-7.5),(12.,-10.5),(8,-3.6),(4.2,-9.6),(0,-9.6),(8.2,-9.6),(0,-3.6),(-3.2,-3.6),(-3.2,-7.),(-3.2,-10.5)):b.lathe([(0,ZB-.004),(.07,ZB-.004)],'tl1_spot',12,x,y);b.lathe([(.07,ZB-.006),(.09,ZB-.004)],W,12,x,y)
    for x in(-4.5,2.5,9.):lamp(x,-16.2,ZS-.05,110,(5.,3.),6200)
    lamp(-3.2,-6.8,ZB-.05,45,(1.4,6.),6200);lamp(12.,-7.,ZB-.05,45,(1.4,6.),6200)
    # ---- glass front: curved windows between white piers, three dark lights to a bay (01: heavy bars 2.73 m apart, transom 2.45, sill .87)
    FR='tl1_frame';ZG=4.02;GR=[]
    def glazing(p0,p1,bays,first=0):
        p0,p1=V(p0),V(p1);L=(p1-p0).length;d=(p1-p0)/L;a=math.degrees(math.atan2(d.y,d.x))
        with b.at(p0.x,p0.y,0,a):         # local: x along the wall, the room lies at y>0 on the east side ...
            M=b.M[-1].copy();G=lambda p:tuple(M@V(p))
            R.window([G(p) for p in((L-.05,.04,.95),(.05,.04,.95),(.05,.04,ZG),(L-.05,.04,ZG))],WK);R.window([G(p) for p in((0,-.45,-.4),(L,-.45,-.4),(L,-.45,5),(0,-.45,5))],WO)
            q([(L,0,0),(0,0,0),(0,0,.87),(L,0,.87)],W);b.box(0,L,0,.015,0,.12,'tl1_joint','sb');b.box(-.0,L,-.14,.10,.87,.90,'tl1_cream','sb');q([(L,0,ZG),(0,0,ZG),(0,0,SL),(L,0,SL)],SO);b.box(0,L,0,.22,ZG-.30,ZG,SO,'s')
            for z,h in((.90,.08),(2.41,.08),(ZG-.36,.08)):b.box(0,L,-.10,.0,z,z+h,FR,'')
            w=L/bays
            for i in range(bays+1):
                x=i*w;b.box(max(0,x-.10),min(L,x+.10),-.12,.03,.90,ZG-.28,FR,'bt')
                if i<bays:
                    for k in(1,2):u=x+w*k/3;b.box(u-.03,u+.03,-.10,0,.98,2.41,FR,'bt');b.box(u-.03,u+.03,-.10,0,2.49,ZG-.36,FR,'bt')
                    u=x+w/3;b.box(u+.03,u+.075,-.03,.02,.98,2.41,FR,'bt');b.box(u+w/3-.075,u+w/3-.03,-.03,.02,.98,2.41,FR,'bt');b.box(u+.075,u+w/3-.075,-.03,.02,2.34,2.41,FR);b.box(u+.075,u+w/3-.075,-.03,.02,.98,1.05,FR);b.box(u+.045,u+.065,.02,.06,1.55,1.72,'tl1_alu')
        GR.append((p0,p1))
    def pier(t,r=RW-.05):
        x,y=at(t,r)
        with b.at(x,y,0,t):b.box(-.27,.27,-.2,.30,0,SL,W,'tbs');b.box(-.28,.28,.3,.31,0,.12,'tl1_joint','sb')
    # the wall is walked from the entrance outwards on the east side (room on the left hand), inwards on the west side
    E_=[TE,33.6,52.5,71.4,90.];g=lambda t:at(t,RW)
    for t0,t1 in zip(E_,E_[1:]):glazing(g(t0),g(t1),2 if t1-t0<14 else 3)
    W_=[90.,71.4,52.5,33.6,TW]
    glazing((-RW,YC-.05),(-RW,0),4)
    for t0,t1 in zip(W_,W_[1:]):glazing(g(-t0),g(-t1),2 if t0-t1<14 else 3)
    glazing((RW,0),(RW,5.4),2)
    for t in(33.6,52.5,71.4):pier(t);pier(-t)
    # what lies outside: washed-out trees and blocks on a ring 1.6 m behind the glass, sky behind
    ro,rs=28.9,29.4;zo,zu=-.7,5.2
    def back(pa,pb,u0,u1):
        n=lambda p,r:(p[0]*r/math.hypot(*p),p[1]*r/math.hypot(*p));a,c=pa,pb;k=rs/ro
        q([(*a,zo),(*c,zo),(*c,4.5),(*a,4.5)],'ins_taoli_f1_out',[(u0,0),(u1,0),(u1,1),(u0,1)]);a2,c2=(a[0]*k,a[1]*k),(c[0]*k,c[1]*k);q([(*a2,zo),(*c2,zo),(*c2,zu),(*a2,zu)],'in_sky');q([(*a,zo),(*c,zo),(c[0]*.93,c[1]*.93,zo),(a[0]*.93,a[1]*.93,zo)],'tl1_lawn');q([(a[0]*.945,a[1]*.945,zu),(c[0]*.945,c[1]*.945,zu),(*c2,zu),(*a2,zu)],'in_sky')
    for s in(1,-1):
        T_=list(range(12,91,6));
        for i,(t0,t1) in enumerate(zip(T_,T_[1:])):
            A_,C_=(at(t0,ro),at(t1,ro)) if s>0 else (at(-t1,ro),at(-t0,ro));u=(i*.2147)%1 if s>0 else (-i*.2147)%1;back(A_,C_,u,u+.2147)
    for x,y0,y1,s in((ro,0,6.2,1),(-ro,0,12.3,-1)):
        A_,C_=((x,y0),(x,y1)) if s>0 else ((x,y1),(x,y0));L=abs(y1-y0)/14
        q([(*A_,zo),(*C_,zo),(*C_,4.5),(*A_,4.5)],'ins_taoli_f1_out',[(.3,0),(.3+L,0),(.3+L,1),(.3,1)]);X=x+s*.5;q([(X,A_[1],zo),(X,C_[1],zo),(X,C_[1],zu),(X,A_[1],zu)],'in_sky');z=zo;f=[(X,A_[1],z),(X,C_[1],z),(s*27.2,C_[1],z),(s*27.2,A_[1],z)];q(f,'tl1_lawn');q([(p[0],p[1],zu) for p in f][::-1],'in_sky')
        wy(y1,*sorted((s*27.2,X)),zo,zu,W,-1)
    # ---- end pieces beside the counters: east side a plain wall with a closed door (inferred), west side windows up to the counter (01)
    wx(RW,5.4,YB,0,SL,W,-1);wx(-RW,YC-.05,YB,0,SL,W,1)
    def door(x0,x1,h=2.1,m='tl1_grey'):
        """closed double door in a wall seen from -y, wall at y=0"""
        c=(x0+x1)/2;b.box(x0-.07,x0,-.04,0,0,h+.07,'tl1_alu','nb');b.box(x1,x1+.07,-.04,0,0,h+.07,'tl1_alu','nb');b.box(x0,x1,-.04,0,h,h+.07,'tl1_alu','n')
        for u0,u1,k in((x0,c-.003,1),(c+.003,x1,-1)):b.box(u0,u1,-.018,0,.01,h,m,'nb');b.box((u0+u1)/2-.1,(u0+u1)/2+.1,-.021,-.018,1.2,1.75,'tl1_steeld','n');h0=u1-.09 if k>0 else u0+.05;b.box(h0,h0+.04,-.075,-.055,.9,1.15,ST);b.box(h0+.01,h0+.03,-.055,-.018,1.,1.03,ST)
    with b.at(RW,8.6,0,-90):door(-.8,.8)
    # ---- tower fronts: black wall with the stair door, teal sign and white board (03) on the east, plain wall on the west
    X0,X1,XD0,XD1=3.65,9.8,5.55,7.1;y=YT
    b.fill([(x,y,z) for x,z in rect(X0,X1,0,ZS)][::-1],BK,[[(x,y,z) for x,z in rect(XD0,XD1,0,2.4)][::-1]])
    wx(X1,-25.6,YT,0,SL,W,1)
    b.box(7.8,9.75,y,y+.05,.66,2.68,'tl1_white','s');b.box(7.78,9.77,y,y+.06,2.68,2.71,'tl1_alu','s');b.box(7.78,9.77,y,y+.06,.63,.66,'tl1_alu','s')
    b.box(5.44,7.46,y,y+.06,2.84,3.78,'tl1_alu','s');q([(7.44,y+.065,2.86),(5.46,y+.065,2.86),(5.46,y+.065,3.76),(7.44,y+.065,3.76)],'ins_taoli_f1_sign',U01)
    for x in(XD0-.04,XD1):b.box(x,x+.04,y-.08,y+.03,0,2.44,'tl1_alu','b')
    b.box(XD0,XD1,y-.08,y+.03,2.4,2.44,'tl1_alu')
    with b.at(XD0+.02,y+.02,0,97):b.box(0,.74,-.02,.02,.02,2.36,'in_glass');b.box(0,.06,-.025,.025,.0,2.38,'tl1_black','b');b.box(.70,.76,-.025,.025,.0,2.38,'tl1_black','b');b.box(.06,.70,-.025,.025,0.02,.16,'tl1_black');b.box(.06,.70,-.025,.025,2.3,2.38,'tl1_black');[b.box(.63,.65,s*.06-.01,s*.06+.01,.8,1.6,ST) for s in(-1,1)]
    with b.at(XD1-.02,y+.02,0,83):b.box(0,.74,-.02,.02,.02,2.36,'in_glass');b.box(0,.06,-.025,.025,.0,2.38,'tl1_black','b');b.box(.70,.76,-.025,.025,.0,2.38,'tl1_black','b');b.box(.06,.70,-.025,.025,0.02,.16,'tl1_black');b.box(.06,.70,-.025,.025,2.3,2.38,'tl1_black');[b.box(.63,.65,s*.06-.01,s*.06+.01,.8,1.6,ST) for s in(-1,1)]
    # the stair behind the door: goes up to the east (left in 03); closed by a wall at the first landing
    SY0,SY1=YT-3.1,YT;q([(3.75,SY0,0),(8.05,SY0,0),(8.05,SY1,0),(3.75,SY1,0)],FL,[uvf(p) for p in((3.75,SY0),(8.05,SY0),(8.05,SY1),(3.75,SY1))])
    n=15;sx=5.3;rn,ri=.27,.158;ym=YT-1.45
    for i in range(n):
        x=sx+i*rn;b.box(x,min(x+rn,9.35),SY0,ym,i*ri if i==0 else i*ri,(i+1)*ri,'tl1_cream','bens' if 1 else '');b.box(x-.004,x+.03,SY0,ym,(i+1)*ri,(i+1)*ri+.003,'tl1_joint','b');q([(x+rn,ym,(i+1)*ri),(x,ym,i*ri),(x,ym,(i+1)*ri)],W)
    q([(sx,ym,0),(9.35,ym,0),(9.35,ym,n*ri)],W);b.face([(sx,ym,0),(9.35,ym,n*ri),(9.35,ym,n*ri+.0),(sx,ym,.0)],W) if 0 else None
    q([(9.35,SY0,n*ri),(9.75,SY0,n*ri),(9.75,ym,n*ri),(9.35,ym,n*ri)],'tl1_cream')
    wy(SY0,3.75,9.75,0,5.2,W,1);wx(3.75,SY0,SY1,0,5.2,W,1);wx(9.75,SY0,SY1,0,5.2,W,-1);wy(YT-.05,3.75,XD0,0,5.2,W,-1);wy(YT-.05,XD1,9.75,0,5.2,W,-1);wy(YT-.05,XD0,XD1,2.44,5.2,W,-1);dn(3.75,9.75,SY0,SY1,5.2,W)
    rope(b,[(sx-.1,ym-.05,.95),(sx+n*rn,ym-.05,.95+n*ri)],.022,'tl1_black',8);[b.box(sx+.1+i*.54,sx+.12+i*.54,ym-.06,ym-.04,.158*(2*i),.95+.158*(2*i)+.04,'tl1_alu','bt') for i in range(8)]
    lamp(5.6,YT-1.7,5.0,70,(1.6,1.6))
    wy(YT,-8.1,-3.65,0,ZS,W,1);wx(-8.1,-25.9,YT,0,SL,W,-1)
    with b.at(-5.9,YT,0,180):door(-.75,.75,2.15)
    # ---- entrance between the towers: outer doors with door curtains, plain white foyer (inferred), glazed screen to the hall (03)
    y0=-31.0;ZF=4.05
    for s in(-1,1):wx(s*3.65,y0,YT,0,ZF,W,-s);b.box(*sorted((s*3.65,s*3.635)),y0,YT,0,.12,'tl1_joint','b')
    dn(-3.65,3.65,y0,YT,ZF,SO);[(b.box(x-.6,x+.6,y-.075,y+.075,ZF-.05,ZF,'tl1_bar','t')) for x in(-1.8,1.8) for y in(-28.6,-25.8,-23.)];lamp(0,-26,ZF-.08,230,(4.6,6.),5800)
    wy(y0,-3.65,3.65,2.68,ZF,FR,1) if 0 else None
    yo=y0-4.;b.face([(-6.5,yo,-.02),(6.5,yo,-.02),(6.5,y0,-.02),(-6.5,y0,-.02)],'tl1_pave');b.box(-1.9,1.9,y0-1.9,y0-.3,-.02,-.008,'tl1_crim','b')
    for s,xx in((1,6.5),(-1,-6.5)):wx(xx,yo,y0,-.02,5,'in_sky',-s);wy(y0-.12,*sorted((s*3.65,s*6.5)),-.02,5,W,-1)
    q([(6.5,yo-.3,-.3),(-6.5,yo-.3,-.3),(-6.5,yo-.3,5),(6.5,yo-.3,5)],'in_sky');q([(6.5,yo,-.02),(-6.5,yo,-.02),(-6.5,yo,4.4),(6.5,yo,4.4)],'ins_taoli_f1_out',[(.03,.13),(.96,.13),(.96,1.),(.03,1.)]);q([(-6.5,yo-.3,5),(-6.5,y0,5),(6.5,y0,5),(6.5,yo-.3,5)],'in_sky')
    R.window([(-3.4,y0+.12+OY,.2),(-3.4,y0+.12+OY,3.9),(3.4,y0+.12+OY,3.9),(3.4,y0+.12+OY,.2)][::-1],.35);R.window([(3.6,y0-.2+OY,0),(-3.6,y0-.2+OY,0),(-3.6,y0-.2+OY,4),(3.6,y0-.2+OY,4)][::-1],.2)
    for z,h in((2.52,.12),(ZF-.12,.12)):b.box(-3.65,3.65,y0-.1,y0+.06,z,z+h,FR,'we')
    for x in(-3.6,-2.4,-1.2,0,1.2,2.4,3.6):b.box(x-.05,x+.05,y0-.1,y0+.05,0,ZF,FR,'bt')
    for i in range(6):                       # clear plastic strips in the doors (07)
        x=-3.55+i*1.2;b.box(x,x+1.1,y0-.03,y0+.05,2.42,2.52,ST,'')
        for k in range(6):u0=x+k*.184;o=.012*(k%2);q([(u0+.19,y0+o,.03),(u0-.01,y0+o,.03),(u0-.01,y0+o,2.42),(u0+.19,y0+o,2.42)],'in_glass');b.box(u0-.004,u0+.004,y0+.013,y0+.017,.03,2.42,'tl1_strp','bt')
    b.box(-1.9,1.9,y0+.25,y0+1.75,.001,.012,'tl1_crim','b')
    ys=YT
    for z0,h in((2.52,.08),(3.18,.08),(ZS-.08,.08)):b.box(-3.65,3.65,ys-.05,ys+.05,z0,z0+h,'tl1_alu','we')
    for i in range(9):x=-3.6+i*.9;z0=2.60 if i in(3,4,5) else 0;b.box(x-.03,x+.03,ys-.05,ys+.05,z0,ZS-.08,'tl1_alu','bt')
    for z0,z1 in((2.60,3.18),(3.26,ZS-.08)):q([(-3.6,ys,z0),(3.6,ys,z0),(3.6,ys,z1),(-3.6,ys,z1)],'in_glass')
    for s in(-1,1):q([(s*.93,ys,.1),(s*3.6,ys,.1),(s*3.6,ys,2.52),(s*.93,ys,2.52)],'in_glass');b.box(*sorted((s*.93,s*3.6)),ys-.05,ys+.05,0,.1,'tl1_alu','b');b.box(s*.93-.04,s*.93+.04,ys-.05,ys+.05,0,2.52,'tl1_alu','bt')
    for s in(-1,1):                          # one pair of leaves standing open
        with b.at(s*.88,ys,0,90-s*4):b.box(0,.86,-.018,.018,.04,2.48,'in_glass');[b.box(u,u+.05,-.025,.025,.02,2.5,'tl1_alu','b') for u in(0,.82)];[b.box(.05,.82,-.025,.025,z,z+.08,'tl1_alu') for z in(.02,2.42)];b.box(.74,.76,.05,.07,.8,1.4,ST);b.box(.74,.76,-.07,-.05,.8,1.4,ST)
    # ---- the two crossing escalators, both rising 5.0 at 35 degrees (01, 03)
    def esc(xf,s,y0,y1):
        """nosing line starts at xf and rises towards s*x"""
        k=.7;H=5.0;X=lambda a:xf+s*a;a1=H/k;ri=.2;rn=ri/k;n=25;yi0,yi1=y0+.24,y1-.24
        def quad(p,m):b.face(p,m)
        for i in range(n):
            a=i*rn;f=[(X(a),yi0,i*ri),(X(a),yi1,i*ri),(X(a),yi1,(i+1)*ri-.018),(X(a),yi0,(i+1)*ri-.018)];quad(f if s<0 else f[::-1],'tl1_step');f=[(X(a),yi0,(i+1)*ri-.018),(X(a),yi1,(i+1)*ri-.018),(X(a),yi1,(i+1)*ri),(X(a),yi0,(i+1)*ri)];quad(f if s<0 else f[::-1],'tl1_stepl')
            f=[(X(a),yi0,(i+1)*ri),(X(a),yi1,(i+1)*ri),(X(a+rn),yi1,(i+1)*ri),(X(a+rn),yi0,(i+1)*ri)];quad(f if s<0 else f[::-1],'tl1_step')
        f=[(X(-1.35),yi0,.012),(X(-1.35),yi1,.012),(X(0),yi1,.012),(X(0),yi0,.012)];quad(f if s<0 else f[::-1],'tl1_stepl');f=[(X(a1),yi0,H),(X(a1),yi1,H),(X(a1+1.45),yi1,H),(X(a1+1.45),yi0,H)];quad(f if s<0 else f[::-1],'tl1_stepl')
        zl=lambda a,o:max(0,min(H,a*k))+o
        AA=[-1.15,-.55,-.15,.25,a1-.25,a1+.15,a1+.5,a1+1.3]
        nos=lambda a:(0 if a<-.35 else H if a>a1+.35 else (a+.35)**2/(4*.35)*k if a<.35 else H-(a1+.35-a)**2/(4*.35)*k if a>a1-.35 else a*k)
        AA=[-1.15,-.35,-.15,.05,.35]+[a1-.35,a1-.05,a1+.15,a1+.35,a1+1.3]
        for yo,yi,e in((y0,yi0,-1),(y1,yi1,1)):
            for a,c in zip(AA,AA[1:]):
                za,zc=nos(a),nos(c)
                def strip(y,o0,o1,m,side):f=[(X(a),y,za+o0),(X(c),y,zc+o0),(X(c),y,zc+o1),(X(a),y,za+o1)];quad(f if (side<0)==(s>0) else f[::-1],m)
                ym_=(yo+yi)/2
                strip(yi,-.02,.20,'tl1_steeld',-e);strip(yo,-.02,.20,ST,e)                                  # skirt inside, deck outside
                f=[(X(a),min(yo,yi),za+.20),(X(c),min(yo,yi),zc+.20),(X(c),max(yo,yi),zc+.20),(X(a),max(yo,yi),za+.20)];quad(f if s>0 else f[::-1],'tl1_black')
                strip(ym_,.20,.93,'in_glass',e)
                if a>=.0 or 1:                                                                            # cladding of the truss and its underside
                    d0,d1=min(1.05,max(0,za)),min(1.05,max(0,zc));f=[(X(a),yo,za-d0),(X(c),yo,zc-d1),(X(c),yo,zc-.02),(X(a),yo,za-.02)];
                    if zc>.03:quad(f if (e<0)==(s>0) else f[::-1],'tl1_grey')
                    if e>0 and za-d0>.02 or (e>0 and zc-d1>.02):f=[(X(a),y0,za-d0),(X(a),y1,za-d0),(X(c),y1,zc-d1),(X(c),y0,zc-d1)];quad(f if s>0 else f[::-1],'tl1_bronze')
            hr=[(X(a),(yo+yi)/2,nos(a)+.95) for a in AA];hr=[*[(X(-1.15-.31*math.sin(t)),(yo+yi)/2,.62-.33*math.cos(t)) for t in np.linspace(.15,math.pi-.15,12)]]+hr;rope(b,hr,.034,'tl1_black',8)
            f=[(X(-1.40),(yo+yi)/2,.45),(X(-1.15),(yo+yi)/2,.2),(X(-1.15),(yo+yi)/2,.93),(X(-1.40),(yo+yi)/2,.79)];quad(f,'in_glass')
            b.box(*sorted((X(-1.38),X(-1.15))),*sorted((yo,yi)),0,.20,ST,'b')
        # long straight cladding pieces need no more points; closed end of the truss at the top
        x=X(a1+1.3);wx(x,y0,y1,H-1.05,H,'tl1_grey',s)
    # inside of the well above the landings is closed, nothing of the upper floor is shown
    xa,xb=-.81+5/.7+1.31,8.15-5/.7-1.31      # landings inside the closed shaft
    for x0,x1,y0_,y1_,ye in((xa,wx1,-6.1,wy1,-6.1),(wx0,xb,wy0,-6.1,-6.1)):
        b.box(x0,x1,y0_,y1_,3.95,5.0,W,'t');q([(x0,y0_,5.),(x1,y0_,5.),(x1,y1_,5.),(x0,y1_,5.)],FL,[uvf(p) for p in((x0,y0_),(x1,y0_),(x1,y1_),(x0,y1_))]);b.box(x0,x1,ye-.03,ye+.03,5.0,6.0,W,'b');b.box(x0,x1,ye-.045,ye+.045,6.0,6.05,ST)
    esc(-.81,1,-6.03,-4.7);esc(8.15,-1,-7.72,-6.2)
    for x,y in((9.9,-8.4),(11.2,-4.15),(-6.0,-9.0)):put('plant',x,y,0,rnd.uniform(0,360))
    # ---- columns clad in glass panels, joints at 1.02 and 2.43 (01, 02)
    H_=.40;ZC=3.6
    def col(x,y,tz=ZC):
        P=rect(x-H_,x+H_,y-H_,y+H_)
        for i,(a,c) in enumerate(zip(P,P[1:]+P[:1])):
            m='tl1_glassw' if i in(0,2) else 'tl1_green';e=.022;d=((c[0]-a[0])/.8,(c[1]-a[1])/.8);n=(d[1],-d[0]);p=lambda u,o,z:(a[0]+d[0]*u+n[0]*o,a[1]+d[1]*u+n[1]*o,z)
            for z0,z1 in((.10,1.015),(1.025,2.425),(2.435,tz)):q([p(e,0,z0),p(.8-e,0,z0),p(.8-e,0,z1),p(e,0,z1)],m)
            q([p(0,-.004,.0),p(.8,-.004,0),p(.8,-.004,tz),p(0,-.004,tz)],'tl1_joint');q([p(0,.004,0),p(.8,.004,0),p(.8,.004,.10),p(0,.004,.10)],'tl1_alu')
            for u0,u1 in((0,e),(.8-e,.8)):q([p(u0,.003,.1),p(u1,.003,.1),p(u1,.003,tz),p(u0,.003,tz)],'tl1_alu')
        if tz<SL-.5 and tz>ZB+.1:q([(x-H_,y-H_,tz),(x+H_,y-H_,tz),(x+H_,y+H_,tz),(x-H_,y+H_,tz)],'tl1_joint');b.box(x-.33,x+.33,y-.33,y+.33,tz,SL,DK,'tb')
    fr=lambda x,y0,y1,z0,z1,e:(b.box(*sorted((x,x+e*.018)),y0-.02,y1+.02,z0-.02,z1+.02,'tl1_alu','w' if e>0 else 'e'))
    for i,x in enumerate(GX):
        for y in(-3.6,4.8):
            inb=y<0 and bx0<x<bx1;col(x,y,ZB if inb else ZC);X=x+H_+.004
            # framed posters on the east faces, baskets with ivy on the north faces, plates on the south faces
            k=(i*2+(y>0))%5
            if not(y>0 and x==12.6):fr(X,y-.29,y+.27,1.54,2.36,1);insx('poster' if (x,y) in((12.6,-3.6),(4.2,4.8)) else 'poster2',X+.02,y-.28,y+.26,1.55,2.35,1)
            if y<0 or i%2:put('basket',x,y+H_+.004,1.9,180)
            if y>0 and i%2==0:put('basket',x,y-H_-.004,1.92,0)
            ys_=y-H_-.004
            if y>0:
                if i%2:ins('video',x-.14,x+.12,2.40,2.76,ys_-.004)
                else:ins('smoke',x-.16,x+.10,1.92,2.10,ys_-.004)
                if x==21.:b.box(x-.12,x+.22,ys_-.01,ys_,1.54,1.68,'tl1_yellow','n')
            else:insx('smoke',x-H_-.008,y-.12,y+.12,1.7,1.86,-1)
    # fire riser with its red plates and the electric box on the column of 01 and 03, the box on its neighbour (01, 02, 03)
    x,y=12.6,4.8;X=x+H_;b.box(X+.004,X+.10,y-.07,y+.05,2.72,4.3,'tl1_duct','wt');b.box(X+.004,X+.09,y-.06,y+.04,.1,2.72,'tl1_cream','wt');b.box(X+.091,X+.10,y-.24,y-.08,2.22,2.40,'tl1_red','w');b.box(X+.091,X+.10,y-.20,y-.02,1.36,1.50,'tl1_red','w');put('extinguisher',X+.14,y+.28);put('extinguisher',X+.14,y+.12)
    b.box(x-.24,x+.21,y-H_-.16,y-H_-.004,1.35,1.64,'tl1_box','n')
    x,y=12.6,-3.6;b.box(x-.10,x+.30,y+H_+.004,y+H_+.20,1.15,2.05,'tl1_box','s');b.box(x+.02,x+.12,y+H_+.004,y+H_+.10,2.05,3.2,'tl1_duct','s')
    SC='tl1_stc'
    # ---- counters along the back: bays of 4.2 m, white column panels at every second pier, steel between (02, 04, 05, 08, 01)
    ZL,Z1,Z2,Z3=1.07,2.17,2.87,3.31;XC=[-25.2+4.2*i for i in range(13)];pn={0:(3,9,3),1:(17,1,13),2:(5,10,16),3:(12,2,7),4:(9,13,6),5:(4,14,0),6:(1,2,3),7:(4,5,6),8:(17,7,8),9:(9,10,11),10:(12,13,14),11:(15,16,17)}
    wide=lambda i:i%2==1
    y=YC
    wy(y+.02,-RW,RW,Z3-.42,Z3,W,-1);q([(-RW,y+.02,Z3),(RW,y+.02,Z3),(RW,y+.45,Z3),(-RW,y+.45,Z3)],W);b.box(-RW,RW,y-.10,y+.02,Z3-.03,Z3+.03,'tl1_steeld','nwe');wy(y+.45,-RW,RW,Z3,SL,DK,-1)       # white cornice and the dark wall over it
    for i in range(27):
        x=-26.+i*2.0;b.box(x-.6,x+.6,y-.09,y-.04,Z3-.085,Z3-.035,'tl1_tube')
        if i%6==3:put('dome',x+.9,y-.35,Z3+.12)
    def photo(k,x0,x1,z0,z1,yy):
        if k<0:k=-1-k;q([(x0,yy+.006,z0),(x1,yy+.006,z0),(x1,yy+.006,z1),(x0,yy+.006,z1)],'tl1_back');ins('photo_z%d'%k,x0,x1,z0,z1,yy,[(0,.04),(1,.04),(1,.96),(0,.96)]);return
        c,r=k%3,k//3;u0,v1=c*341/1024,1-r*170/1024;q([(x0,yy+.006,z0),(x1,yy+.006,z0),(x1,yy+.006,z1),(x0,yy+.006,z1)],'tl1_back');ins('photos',x0,x1,z0,z1,yy,[(u0+.003,v1-168/1024),(u0+340/1024,v1-168/1024),(u0+340/1024,v1-.002),(u0+.003,v1-.002)])
    b.box(-RW,RW,y,y+.10,Z2,Z2+.045,SC,'nwe');b.box(-RW,RW,y,y+.12,Z1-.10,Z1+.02,SC,'we');b.box(-RW,RW,y-.003,y,Z1-.035,Z1-.028,'tl1_void','nwe')
    XS=XC[5];b.box(-RW,XS,y-.02,y+.55,ZL-.035,ZL,'tl1_stone','swe');b.box(XS,RW,y-.02,y+.55,ZL-.035,ZL,SC,'swe');wy(y-.02,-RW,RW,ZL-.035,ZL,SC,-1);b.box(-RW,RW,y-.028,y+.05,ZL,ZL+.004,SC,'bwe')
    hy=y+.03
    for i,x in enumerate(XC):
        w=.27 if wide(i) else .19
        if wide(i):
            b.box(x-w,x+w,y-.02,y+.3,ZL,Z3,'tl1_white','btn')
            for s in(-1,1):b.box(*sorted((x+s*w,x+s*(w+.11))),y-.03,y+.14,ZL,Z3-.05,SC,'bt')
            ins('smoke',x-.10,x+.16,1.98,2.12,y-.026);b.box(x-.14,x+.20,y-.03,y-.02,1.66,1.86,'tl1_alu','n')
            if i%4==1:b.box(x-.17,x+.17,y-.05,y-.02,2.46,2.90,'tl1_black','n');q([(x-.13,y-.052,2.50),(x+.13,y-.052,2.50),(x+.13,y-.052,2.86),(x-.13,y-.052,2.86)],'tl1_top');q([(x-.004,y-.054,2.68),(x+.006,y-.054,2.676),(x-.052,y-.054,2.735),(x-.058,y-.054,2.728)],'tl1_black');q([(x-.002,y-.054,2.685),(x-.002,y-.054,2.675),(x+.09,y-.054,2.648),(x+.09,y-.054,2.654)][::1],'tl1_black')
        else:
            for s in(-1,1):b.box(*sorted((x+s*.07,x+s*w)),y-.03,y+.14,ZL,Z3-.05,SC,'bt')
            wy(y,x-.07,x+.07,ZL,Z3-.05,'tl1_steeld',-1)
    named={(11,0):('n_jianbing',1.40),(11,1):('n_zhaji',1.12),(2,0):('n_shaoniao',.72)}
    for i in range(12):
        x0=XC[i]+(.38 if wide(i) else .19);x1=XC[i+1]-(.38 if wide(i+1) else .19);w=(x1-x0)/3;typeA=i>=5
        for k in range(3):photo(pn[i][k] if i<11 else -1-k,x0+w*k+.02,x0+w*k+w-.02,Z1+.03,Z2,y+.05);b.box(x0+w*k-.02,x0+w*k+.02,y+.02,y+.06,Z1,Z2,SC,'btn')
        b.box(x1-.02,x1+.02,y+.02,y+.06,Z1,Z2,SC,'btn');xm=(x0+x1)/2;b.box(xm-.06,xm+.06,y,y+.10,ZL,Z1-.10,SC,'bt');zm=1.50
        b.box(x0,x1,y,y+.08,zm,zm+.05,SC,'we')
        q([(x0,y+.04,zm+.05),(x1,y+.04,zm+.05),(x1,y+.04,Z1-.10),(x0,y+.04,Z1-.10)],'in_glass')
        for h in(0,1):
            a,c=(x0,xm-.06) if h==0 else (xm+.06,x1);m=(a+c)/2;L=c-a
            nm,wn=named.get((i,h),('n_%d'%((i*2+h)%3),(.66,.86,1.05)[(i*2+h)%3]));k=dict(n_jianbing=190/1024*(1024/1024),n_zhaji=.0,n_shaoniao=.0);hh=dict(n_jianbing=.20,n_zhaji=.27,n_shaoniao=.25).get(nm,.17);m_=m+(.10 if h or i==11 else 0);ins(nm,m_-wn/2,m_+wn/2,1.665-hh/2,1.665+hh/2,y+.034)
            if rnd.random()<.88 or i==11:                                                                # a slip is .122 wide with its gap
                s0=a+.02
                for nn,k0,n_,N_ in ((('slips_z1',0,8,8),('slips_z2',8,6,7)) if (i,h)==(11,1) else (('slips',0,10,10),('slips',10,3,10)) if i==11 else (('slips',0,rnd.choice((8,10,10)),10),)):u=s0+k0*.122;v=u+n_*.122;q([(u,y-.012,1.765),(v,y-.012,1.765),(v,y-.012,2.05),(u,y-.012,2.05)],'ins_taoli_f1_'+nn,[(0,0),(n_/N_,0),(n_/N_,1),(0,1)])
            b.box(a+.05,c-.05,y+.0,y+.045,2.035,2.068,'tl1_tube')
            if h or i==11:b.box(a+.02,a+.24,y+.018,y+.028,1.57,1.74,'tl1_top','n');b.box(a+.02,a+.24,y+.016,y+.018,1.715,1.74,'tl1_lic','n');b.box(a+.04,a+.09,y+.016,y+.018,1.60,1.67,'tl1_lic','n')
            put('pos',m+rnd.uniform(.1,.35),y+.30,ZL,rnd.uniform(-8,8));put('scale',m+rnd.uniform(.55,.62),y+.22,ZL,rnd.uniform(-6,6))
            
            if rnd.random()<.35 and i<11:put('bowls',m-.45,y+.3,ZL)
            elif rnd.random()<.75:put('sauces',m-.42,y+.3,ZL,rnd.uniform(-9,9))
            if typeA:                                                                                    # lit case with the food, steel front with a rail (05)
                f=.25;wm=i==11 or (i,h)==(10,1);cs='tl1_casew' if wm else 'tl1_case';wy(y+.30,a,c,.70,ZL-.035,cs,-1);dn(a,c,y-.02,y+.3,ZL-.036,SC)
                T_=[(y-f,.70),(y+.3,.70),(y+.3,ZL-.035),(y-.03,ZL-.035)];q([(a,*p) for p in T_],cs);q([(c,*p) for p in T_][::-1],cs)                  # ends, slanting with the glass
                q([(a,y-f+.004,.735),(c,y-f+.004,.735),(c,y-.03,ZL-.06),(a,y-.03,ZL-.06)],'in_glass');zz=lambda v:y-f+(v-.70)/(ZL-.035-.70)*(f-.03)-.004
                for v0,v1 in((.70,.735),(ZL-.065,ZL-.035)):q([(a,zz(v0),v0),(c,zz(v0),v0),(c,zz(v1),v1),(a,zz(v1),v1)],SC)
                if h==0:q([(xm-.06,zz(.70)-.002,.70),(xm+.06,zz(.70)-.002,.70),(xm+.06,zz(ZL-.035)-.002,ZL-.035),(xm-.06,zz(ZL-.035)-.002,ZL-.035)],SC)
                if wm:
                    R.lamp((m,y+.05+OY,ZL-.07),4,(1.4,.2),2700,'area',(0,-.2,-1),color=(1.,.62,.08))
                    for u in(a+.16,c-.16):b.lathe([(.0,.905),(.022,.92),(.03,.945),(.022,.972),(.014,.99)],'tl1_bulb',10,u,y+.12);b.box(u-.016,u+.016,y+.104,y+.136,.99,ZL-.036,'tl1_white','bt')
                put('food',m,y-f+.02,.715)
        # the front below the ledge
        a,c=XC[i],XC[i+1]
        if typeA:
            b.box(a,c,y-.27,y+.3,.66,.70,SC,'nwe');q([(a,y-.24,.10),(c,y-.24,.10),(c,y-.24,.66),(a,y-.24,.66)],SC);q([(a,y-.2,0),(c,y-.2,0),(c,y-.2,.10),(a,y-.2,.10)],'tl1_void')
            for k in range(1,4):xx=a+1.05*k;b.box(xx-.006,xx+.006,y-.243,y-.24,.10,.66,'tl1_void','nbt')
            for o in(.33,.39,.45,.51):b.tube((a,y-o,.70),(c,y-o,.70),.016,SC,6) if 0 else b.box(a,c,y-o-.016,y-o+.016,.665,.695,SC,'we')
            for k in range(4):xx=a+.52+1.05*k;b.box(xx-.015,xx+.015,y-.53,y-.24,.63,.665,SC,'n')
            for xx,ww in((a,x0-a),(x1,c-x1)):q([(xx,y-.262,.70),(xx+ww,y-.262,.70),(xx+ww,y-.03,ZL-.035),(xx,y-.03,ZL-.035)],SC)
            for e,xx in((1,a),(-1,c)):                                                                   # closed ends of the row of cases
                if (i,e) in((5,1),(11,-1)):
                    f=[(xx-e*.002,y-.25,.70),(xx-e*.002,y+.3,.70),(xx-e*.002,y+.3,ZL-.035),(xx-e*.002,y-.03,ZL-.035)];q(f[::-1] if e>0 else f,SC);f=[(xx,y-.24,0),(xx,y+.3,0),(xx,y+.3,.66),(xx,y-.24,.66)];q(f[::-1] if e>0 else f,SC);b.box(*sorted((xx,xx-e*.004)),y-.54,y-.25,.66,.70,SC)
        else:                                                                                            # pale green glass panel between steel pipes (01, 08)
            q([(a,y-.12,0),(c,y-.12,0),(c,y-.12,.10),(a,y-.12,.10)],'tl1_void');q([(a,y-.10,.10),(c,y-.10,.10),(c,y-.10,ZL-.035),(a,y-.10,ZL-.035)],'tl1_steeld');q([(a,y-.12,.10),(c,y-.12,.10),(c,y-.10,.10),(a,y-.10,.10)],SC) if 0 else None
            q([(a+.02,y-.13,.24),(c-.02,y-.13,.24),(c-.02,y-.13,.74),(a+.02,y-.13,.74)],'tl1_panel');b.box(a+.02,c-.02,y-.13,y-.10,.735,.74,'tl1_joint','sn')
            for z in(.11,.15,.19,.79,.85,.91,.97):b.box(a,c,y-.15,y-.12,z,z+.026,SC,'we')
            for k in range(3):xx=a+2.1*k;b.box(max(a,xx-.03),min(c,xx+.03),y-.17,y-.14,.08,ZL-.035,SC,'b')
            b.box(a,c,y-.2,y-.02,ZL-.035,ZL,'tl1_stone','nwe')
    for s in(-1,1):b.box(*sorted((s*25.2,s*RW)),y,y+.1,0,Z2,'tl1_white','nbt')
    # red mats of the queue on the floor (08)
    for x in(-19.6,-18.2,10.,18.4):b.box(x-.55,x+.55,y-1.35,y-1.18,.0,.0025,'tl1_strip','b')
    # ---- kitchen behind: tiled wall, hoods, shelves, dark ceiling
    yk=y+2.6;wy(yk,-RW,RW,0,3.0,TL_,-1);dn(-RW,RW,y+.1,yk,3.0,W);wy(y+.45,-RW,RW,Z1,3.0,W,1);wy(y+.55,-RW,RW,0,ZL-.035,ST,1);q([(-RW,y+.55,0),(RW,y+.55,0),(RW,yk,0),(-RW,yk,0)],'tl1_grey')
    for i in range(12):
        a,c=XC[i],XC[i+1];m=(a+c)/2;put('pots',(a+m)/2+.2,yk-.38,.88,0 if i%3 else 180);b.box(a+.5,m-.1,yk-1.0,yk,1.85,2.45,ST,'nt');b.box(a+.5,m-.1,yk-.75,yk,0,.88,ST,'nb');q([(a+.5,yk-.76,.6),(m-.1,yk-.76,.6),(m-.1,yk-.76,.63),(a+.5,yk-.76,.63)],'tl1_steeld')
        if i%2:b.box(m+.5,m+1.35,yk-.03,yk,0,2.05,'tl1_grey','nb');b.box(m+.55,m+1.30,yk-.04,yk-.03,.05,2.0,'tl1_alu','n')
        else:
            for z in(.5,.95,1.4,1.85):b.box(m+.4,m+1.5,yk-.42,yk-.02,z,z+.025,ST)
            for z in(.525,.975,1.425):[b.box(m+.5+k*.34,m+.78+k*.34,yk-.35,yk-.08,z,z+rnd.uniform(.12,.28),rnd.choice(('tl1_steeld','tl1_grey','tl1_white','tl1_steel')),'b') for k in range(3)]
        if i%2==0:b.box(m-.6,m+.6,y+1.3,y+1.36,2.93,2.98,'tl1_kit','t')
    for x in(-21,-12.6,-4.2,4.2,12.6,21):lamp(x,y+1.35,2.9,80,(7.6,.5),6600);lamp(x,y-.25,Z3-.12,55,(8.,.12),6600,(0,-.35,-1))
    # ---- ducts, trays and pipes under the slab (01, 02): one trunk across the hall at each end, long ducts with outlets
    def duct(x0,x1,y0,y1,z0,z1,ax,st=1.2,m='tl1_duct'):
        b.box(x0,x1,y0,y1,z0,z1,m);L=(x1-x0) if ax=='x' else (y1-y0);n=max(1,int(L/st))
        for i in range(n+1):
            t=(x0 if ax=='x' else y0)+L*i/n;e=.022;o=.018
            if ax=='x':b.box(max(x0-.01,t-o),min(x1+.01,t+o),y0-e,y1+e,z0-e,z1+e,'tl1_ductd','t')
            else:b.box(x0-e,x1+e,max(y0-.01,t-o),min(y1+.01,t+o),z0-e,z1+e,'tl1_ductd','t')
    TR=((16.55,17.4),(-12.2,-11.35))
    for x0,x1 in TR:
        y0,y1=(-half(x0)+3.2,10.6) if x0>0 else (-15.,10.6);duct(x0,x1,y0,y1,3.46,4.08,'y',1.25)
    for yy,h in((-1.68,.6),(3.05,.62),(7.55,.55)):
        z0,z1=3.52,3.92
        for x0,x1 in((18.3,25.2),(-11.3,16.5),(-24.6,-12.25)):
            duct(x0,x1,yy,yy+h,z0,z1,'x',1.4)
            for k in range(int((x1-x0)/2.8)):put('grille',x0+.45+k*2.8 if x0<17 else x0+.42+k*2.8,yy+h/2,z0-.02)
    for x0,x1,s in((18.2,22.8,1),(-22.8,-13.,-1)):
        for yy in(-6.9,-11.4):
            e=min(x1,half(yy)-1.) if s>0 else x1;a=max(x0,-half(yy)+1.) if s<0 else x0;duct(a,e,yy,yy+.55,3.55,3.92,'x',1.4);[put('grille',a+.45+k*2.8,yy+.27,3.53) for k in range(max(1,int((e-a)/2.8)))]
    for x in(14.3,-9.9,2.3,-18.6):b.box(x-.14,x+.14,by1+.1 if bx0<x<bx1 else -8.,YC+.45,4.02,4.10,'tl1_tray','ns')
    for x,z in((13.9,3.95),(15.0,4.1),(15.35,4.0),(7.6,4.05),(-1.4,4.05),(-7.2,4.0),(-15.4,4.05),(-20.,4.0)):
        y0=by1+.05 if bx0<x<bx1 else -9.;rope(b,[(x,y0,z),(x,YC+.45,z)],.03,'tl1_pipe',6)
    for yy,z in((-.6,3.98),(5.9,3.98),(9.6,3.9),(1.9,4.12)):rope(b,[(-26.6,yy,z),(26.6,yy,z)],.026,'tl1_pipe',6)
    for i in range(12):
        x=-24.+i*4.1
        for yy in(-1.95,3.95):
            if abs(x-17)>1 and abs(x+11.8)>1:b.box(x-.006,x+.006,yy-.006,yy+.006,3.5,SL,'tl1_pipe','bt')
    # ---- rows of light bars 1.2 m long, 2.8 m apart along the hall and about 2.25 m across (02)
    LY=(-5.9,-3.8,-1.05,1.05,3.0,5.5,8.0,10.2);ZL_=2.95
    for k in range(-9,10):
        x=2.8*k
        for yy in LY:
            if abs(x)>25.4 or math.hypot(x,min(0,yy))>25.8:continue
            if yy<by1+.3 and bx0-.7<x<bx1+.7:continue
            if any(abs(x-c)<1.05 and abs(yy-r)<.5 for c in GX for r in(-3.6,4.8)):continue
            put('led',x,yy,ZL_)
        for yy in(-8.1,-10.4,-12.8,-15.2,-17.6):
            if (-8.9<x<13.9) or math.hypot(x,yy)>25.2:continue
            put('led',x,yy,ZL_)
    for x in(-22.4,-16.8,-11.2,-5.6,0,5.6,11.2,16.8,22.4):
        for yy in(-.6,3.6,8.4):lamp(x,yy,ZL_-.06,62,(4.6,2.4))
    for x,yy,p in((18.6,-6.4,85),(17.4,-13.,70),(-9.6,-6.2,70),(-17.4,-6.4,85),(-12.4,-13.4,85),(-18.6,-12.2,50)):lamp(x,yy,ZL_-.06,p,(4.6,3.6))
    for x,yy in((18.2,-5.2),(18.1,-2.6),(18.0,.2),(12.,.9),(5.4,1.3),(-1.,.9),(-8.,1.),(-14.6,.9),(-21,1.),(9.4,6.6),(1.,6.6),(-7.,6.6),(-16.,6.6)):put('cone',x,yy,3.1)
    # ---- fixed units of four, 1.68 m apart along the hall (01: x = 1.68 k; rows at 1.19, 2.85; main aisle 2.64 clear)
    def unit(x,yy):
        n='unit' if rnd.random()<.80 else rnd.choice(('unit_a','unit_a','unit_b'));put(n,x,yy,0,0 if rnd.random()<.5 else 180)
    for k in range(-14,15):
        x=1.68*k;gap=k%5==0
        for yy in(1.19,2.85,4.55,6.25,7.9,-2.08,-3.78,-5.45):
            if gap and k!=0 and abs(k)<14 or k==0:continue
            if abs(x)>(24.6 if yy>-3 else 23.6):continue
            if yy in(4.55,-3.78) and any(abs(x-c)<1.05 for c in GX):continue
            if yy<-3 and -6.<x<14.:continue
            if yy==-5.45 and x>0:continue
            unit(x,yy)
    # south-east part (02) and south-west part, inside the curve
    for k in range(-16,16):
        x=1.68*(k+.5)
        for yy in((-5.84,-7.5) if x>0 else (-7.15,-8.85,-10.55,-12.25,-13.95,-15.65)):
            if x>0 and not(14.2<x<22.):continue
            if x<0 and (x>-6.4 or k%6==2):continue
            if math.hypot(abs(x)+.6,yy-.8)>25.6:continue
            unit(x,yy)
    for x in(15.1,16.8,18.5):
        for yy in(-13.2,-14.9):
            if math.hypot(x+.6,yy-.8)<25.2:unit(x,yy)
    for x in(-6.2,-4.5):
        for yy in(-13.4,-15.1,-16.8):unit(x,yy)
    for x,yy in((3.2,-19.7),(-3.3,-19.7),(26.3,9.7),(-26.4,-1.)):put('bin',x,yy)
    for x,yy in((9.4,-20.05),(-7.7,-20.05),(26.8,6.6)):put('extinguisher',x,yy)
    R.add(b)
    R.exit(-3.5,3.5,.05,.65)
    ey=lambda x,yy,z=1.6:(x,yy+OY,z)
    R.view('大厅西望',ey(26.45,-.6,1.5),ey(-.5,1.33,1.25),50.4)
    R.view('小吃窗口',ey(19.0,-9.7,1.45),ey(15.6,-.2,2.1),46)
    R.view('滚梯口',ey(20.14,9.2,1.6),ey(5.,-4.95,1.45),45)
    R.view('老北京炸鸡',ey(24.7,10.3,1.6),ey(23.4,12.6,1.45),58)
    R.view('入口',ey(0.,-27.4),ey(.6,-16.,1.7),58)
    R.view('窗边',ey(-9.9,-11.6),ey(-21.,-13.5,1.55),56)
    R.view('回望大门',ey(-1.9,-9.4),ey(4.3,-20.2,1.8),56)
    return R
