"""北馆 (李文正馆) 大厅: entrance hall with the brick arch, floor 1, main stair, second flight, floor 2 gallery and the south light hall.
Facts and photos: research/in_lib_north_hall.md, ref/in_lib_north_hall. Grid from the architects' plans 22 and 23, sizes above the grid from the cameras of photos 01, 02, 03, 04, 05, 06 (solved, see the sheet).
Room frame: x = west, y = south, origin on the building's door axis at the inner layer of doors (axis K + 2.0 m). Axes: 5 x=28, 6 x=20, 7 x=12, 8 x=4, 9 x=-4, 10 x=-12; K y=-2, J 1.9, H 9.9, G 17.9, E 25.9, C 33.9.
Textures and signs: <python with numpy, pillow> blender/in_lib_north_hall.py"""
import sys,math,random
if __name__=='__main__' and 'bpy' not in sys.modules:   # ---------------- textures, drawn here
    import os,numpy as np
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex','in_lib_north_hall_');G=T.replace('in_lib','ins_lib');rg=np.random.default_rng(7)
    def noise(n,cells,seed,asp=(1,1)):
        """tileable value noise 0..1; cells per tile"""
        r=np.random.default_rng(seed);o=np.zeros((n,n));a=1;s=0
        for k in range(4):
            cy,cx=[max(1,int(c*2**k)) for c in(cells*asp[0],cells*asp[1])]
            if max(cx,cy)>n//2:break
            g=r.random((cy,cx));y=np.arange(n)/n*cy;x=np.arange(n)/n*cx;y0=y.astype(int);x0=x.astype(int);fy=y-y0;fx=x-x0;fy=(fy*fy*(3-2*fy))[:,None];fx=(fx*fx*(3-2*fx))[None]
            q=lambda i,j:g[np.ix_((y0+i)%cy,(x0+j)%cx)]
            o+=a*((q(0,0)*(1-fx)+q(0,1)*fx)*(1-fy)+(q(1,0)*(1-fx)+q(1,1)*fx)*fy);s+=a;a*=.55
        return o/s
    def save(name,c,h,r,k=2.):
        c=np.clip(c,0,255).astype('u1');Image.fromarray(c).save(T+name+'_c.jpg',quality=93)
        dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;l=np.sqrt(dx*dx+dy*dy+1);Image.fromarray((np.dstack([-dx/l,dy/l,1/l])*127.5+127.5).astype('u1')).save(T+name+'_n.png')
        Image.fromarray((np.clip(r,0,1)*255).astype('u1')).convert('L').save(T+name+'_r.jpg',quality=90)
    def brick(name,base,vary,hue,joint,rough,seed,n=1024,cols=8,rows=32,jw=5):
        r=np.random.default_rng(seed);w=n//cols;h=n//rows;c=np.zeros((n,n,3));H=np.zeros((n,n));f=noise(n,24,seed+1)-.5;g=noise(n,160,seed+2)-.5;big=noise(n,3,seed+3)-.5
        c[:]=joint;c+=(g*26)[...,None]
        for j in range(rows):
            off=(w//2 if j%2 else 0)
            for i in range(cols):
                v=r.normal();q=np.array(base)*(1+vary*v)+np.array([12,-2,-8])*hue*r.normal()
                if rough and r.random()<.10:q=q*.8
                y0,y1=j*h+jw//2,(j+1)*h-(jw-jw//2);xs=(np.arange(i*w+jw//2,(i+1)*w-(jw-jw//2))+off)%n;ys=np.arange(y0,y1);ix=np.ix_(ys,xs)
                c[ix]=q+(f[ix]*(34 if rough else 13)+g[ix]*(38 if rough else 14)+big[ix]*14)[...,None];H[ix]=1+f[ix]*(.8 if rough else .2)
        save(name,c,H,.78+f*.2,2.2)
    def bond(name,base,vary,joint,seed,n=1088,per=6,rows=34,jw=5):
        """smooth facing brick: every course alternates a stretcher and a header (photo 05)"""
        r=np.random.default_rng(seed);P=n/per;L=P*.68;h=n//rows;c=np.zeros((n,n,3));H=np.zeros((n,n));f=noise(n,24,seed+1)-.5;g=noise(n,150,seed+2)-.5;big=noise(n,3,seed+3)-.5
        c[:]=joint;c+=(g*20)[...,None]
        for j in range(rows):
            off=(P/2 if j%2 else 0)+P*.03*(j%4-1.5)*0
            for i in range(per):
                for a,e in((i*P,i*P+L),(i*P+L,(i+1)*P)):
                    v=float(np.clip(r.normal(),-2,2));q=np.array(base)*(1+vary*v)+np.array([5,-1,-3])*r.normal()*.5
                    ys=np.arange(j*h+jw//2,(j+1)*h-(jw-jw//2));xs=np.arange(int(round(a+off-L/2))+jw//2,int(round(e+off-L/2))-(jw-jw//2))%n;ix=np.ix_(ys,xs);c[ix]=q+(f[ix]*9+g[ix]*13+big[ix]*8)[...,None];H[ix]=1+f[ix]*.2
        save(name,c,H,.76+f*.2,2.)
    bond('brick',(151,110,97),.026,(188,172,161),3)
    brick('rough',(158,122,111),.085,.7,(158,132,120),1,11)
    brick('arch',(178,139,124),.045,.5,(170,120,104),0,21,jw=4)
    # floor: wood-vein marble, slabs 0.6 x 1.2, veins along x
    n=1536;c=np.zeros((n,n,3));R=np.full((n,n),.12);row=n//6;col=n//3;v1=noise(n,40,31,(5,.06));v2=noise(n,12,32,(4,.12));v3=noise(n,5,33,(3,.4))
    A=np.array((184,175,166.));B_=np.array((132,120,110.));r=np.random.default_rng(5)
    for j in range(6):
        for i in range(3):
            sx,sy=r.integers(0,n,2);o=(col//2 if j%2 else 0);ys=np.arange(j*row,(j+1)*row);xs=(np.arange(i*col,(i+1)*col)+o)%n;S=np.ix_((ys+sy)%n,(xs+sx)%n)
            t=np.clip(.5+(v1[S]-.5)*1.05+(v2[S]-.5)*1.15+(v3[S]-.5)*.7+r.normal()*.07,0,1)[...,None];c[np.ix_(ys,xs)]=A*(1-t)+B_*t+r.normal()*3
        c[j*row:j*row+1]*=.88
        for i in range(3):x=(i*col+(col//2 if j%2 else 0))%n;c[j*row:(j+1)*row,x:x+1]*=.86
    save('floor',c,np.zeros((n,n)),R+noise(n,30,34)*.05)
    # cream slabs of floor 2, white marble of the stair and the seats
    n=1024;q=noise(n,5,41);w=noise(n,9,42);ve=np.exp(-((noise(n,4,43,(3,.25))-.5)/.012)**2)*.6;c=np.array((226,220,211.))*(1+(q-.5)*.07+(w-.5)*.04)[...,None]-(ve*13)[...,None]
    for j in range(4):
        c[j*256:j*256+1]*=.84
        for i in range(2):x=(i*512+(256 if j%2 else 0))%n;c[j*256:(j+1)*256,x:x+1]*=.86
    save('cream',c,np.zeros((n,n)),.16+q*.06)
    c=np.array((226,223,217.))*(1+(q-.5)*.05+(w-.5)*.035)[...,None]-(ve*9)[...,None];save('marble',c,np.zeros((n,n)),.26+q*.1)
    def wood(name,a,d,seed,r0,plank=0):
        g=noise(n,14,seed,(6,.35));f=noise(n,90,seed+1,(4,.12));t=np.clip(.5+(g-.5)*1.5+(f-.5)*.9,0,1)[...,None];c=np.array(a)*(1-t)+np.array(d)*t
        save(name,c,f*.3,r0+f*.15,1.)
    wood('wood',(142,88,62),(94,53,37),51,.34);wood('oak',(180,138,98),(130,92,60),61,.42);wood('darkw',(92,44,30),(50,22,17),71,.22)
    s=noise(n,220,81)-.5;t=noise(n,60,82)-.5;save('felt',np.array((150,146,158.))+(s*90+t*30)[...,None],s,np.full((n,n),.95),1.)
    x=np.arange(n);we=(np.sin(x*2*np.pi*128/n)[None]*np.sin(x*2*np.pi*128/n)[:,None]);save('fabric',np.array((112,106,102.))+(we*7+s*34)[...,None],we*.4,np.full((n,n),.92),1.)
    c=np.zeros((512,512,3));x=0;rr=np.random.default_rng(12);pal=np.array([(214,203,178),(226,218,198),(196,180,150),(232,229,220),(184,164,132),(206,196,172),(120,58,46),(58,74,104),(84,100,84),(150,120,84),(70,66,64),(198,186,160)])
    while x<512:
        w=int(rr.integers(6,17));q=pal[rr.choice(12,p=(.16,.15,.12,.13,.09,.09,.05,.05,.03,.05,.04,.04))]*rr.uniform(.85,1.05);c[:,x:x+w]=q;c[:,x:x+1]*=.35;y=int(rr.integers(0,120))
        for k in range(4):c[(y+k*128)%512:(y+k*128)%512+int(rr.integers(8,40)),x+2:x+w-1]=q*rr.uniform(.55,.8)
        x+=w
    save('spine',c,np.zeros((512,512)),np.full((512,512),.7))
    im=Image.new('RGB',(512,512),(206,212,218));d=ImageDraw.Draw(im);r=random.Random(3);BL,RD=(36,52,120),(168,58,36)      # blue, white and iron-red vase, v runs up the outline (1.45 m)
    band=lambda v0,v1,cc:d.rectangle((0,511-int(v1*512),511,511-int(v0*512)),fill=cc)
    def bl(v0,v1,n,cc,e):
        for _ in range(n):
            x,y,q=r.random()*512,511-512*r.uniform(v0,v1),r.randint(*e)
            for k in range(6):t=k*1.047;[d.ellipse((x+o+q*math.cos(t)-q*.6,y+q*math.sin(t)-q*.6,x+o+q*math.cos(t)+q*.6,y+q*math.sin(t)+q*.6),fill=cc) for o in(-512,0,512)]
    im=Image.new('RGB',(512,512),(120,136,170));d=ImageDraw.Draw(im)
    for _ in range(900):x,y,q=r.random()*512,r.randint(170,480),r.randint(4,22);[d.ellipse((x+o-q*1.7,y-q*.5,x+o+q*1.7,y+q*.5),fill=r.choice([(34,48,104),(48,62,120),(120,134,170),(70,86,140),(24,34,80),(150,160,188)])) for o in(-512,0,512)]
    d.rectangle((0,0,512,170),fill=(206,212,218))
    for k in range(2):d.rectangle((k*256+90,150,k*256+118,440),fill=(120,58,54));[d.rectangle((k*256+100,y,k*256+108,y+7),fill=(158,118,96)) for y in range(200,430,14)]
    band(0,.06,BL);band(.655,.70,(142,70,56));bl(.72,.90,90,BL,(3,7));band(.93,.96,BL);save('vase',np.asarray(im).astype(float),np.zeros((512,512)),np.full((512,512),.16))
    if 0:band(0,.07,BL);bl(.07,.62,150,(96,112,168),(3,6));bl(.12,.6,46,BL,(5,10));bl(.15,.58,34,RD,(5,11));bl(.15,.58,26,(214,190,150),(2,5));band(.60,.63,RD);band(.63,.66,BL);bl(.68,.9,60,BL,(3,7));bl(.68,.9,20,RD,(3,6));band(.90,.95,BL);save('vase',np.asarray(im).astype(float),np.zeros((512,512)),np.full((512,512),.16))
    # row of trees outside the north and west windows, a brick building with round arches showing between them (photo 05)
    W_,H_=1024,341;im=Image.new('RGBA',(W_,H_),(0,0,0,0));d=ImageDraw.Draw(im);r=random.Random(17)
    d.rectangle((300,150,760,341),fill=(158,128,116,255));d.polygon([(288,152),(772,152),(748,132),(312,132)],fill=(120,112,110,255))
    for z in(166,226,286):
        for x in range(314,750,32):d.rectangle((x,z,x+15,z+34),fill=(74,80,88,255));z==286 and d.pieslice((x-1,z-9,x+16,z+9),180,360,fill=(74,80,88,255))
        d.line((300,z+46,760,z+46),fill=(190,176,166,255),width=2)
    def tree(x,h,w,cc,hz):
        base=H_-4;d.line((x,base,x+r.uniform(-4,4),base-h*.55),fill=tuple(int(60+hz*70) for _ in 'abc')+(255,),width=max(2,int(w*.05)))
        B_=[(x+r.gauss(0,w*.26),base-h*r.uniform(.34,.86)) for _ in range(26)];B_.sort(key=lambda p:-p[1])
        for bx,by in B_:
            t=(base-by)/h;bx=x+(bx-x)*(1.25-max(0,t-.45)*2.2);R=w*r.uniform(.13,.22);tone=r.uniform(1.05,1.4)
            for k in range(150):
                a,q=r.random()*6.283,R*r.random()**.5;px,py=bx+q*math.cos(a)*1.15,by+q*math.sin(a)*.8;l=.62+.5*(-(py-by)/R*.55+(px-bx)/R*.2+.4)+r.uniform(-.13,.13);e=r.uniform(1.1,2.9)
                d.ellipse((px-e,py-e*.7,px+e,py+e*.7),fill=tuple(int(max(0,min(255,(c*l*tone)*(1-hz)+186*hz))) for c in cc)+(255,))
    G_=[(84,112,58),(104,128,62),(70,100,58),(150,146,60),(94,118,70)]
    for hz,n,h0,h1 in((.42,17,150,235),(.2,14,170,290),(.0,10,110,250)):
        for k in range(n):tree((k+r.uniform(.1,.9))*W_/n,r.uniform(h0,h1),r.uniform(56,96),r.choice(G_),hz)
    for k in range(1700):x,y,e=r.random()*W_,H_-r.random()**1.6*46,r.uniform(1.5,4);g=r.uniform(.7,1.15);d.ellipse((x-e,y-e*.7,x+e,y+e*.7),fill=tuple(int(c*g) for c in(86,112,58))+(255,))
    im.save(G+'trees.png')
    # roller blind seen from inside: cloth with the shadows of the steel behind it (photo 06)
    n=512;c=np.zeros((n,n,3));c[:]=(236,227,207);y=np.linspace(0,1,n)[:,None];x=np.linspace(0,1,n)[None];sh=np.zeros((n,n))
    for c0,w,a in((.24,.035,.5),(.55,.03,.45),(.83,.04,.55)):sh+=a*np.exp(-((y-c0-.05*np.sin(x*3.1))/w)**2)
    for c0,w,a in((.36,.05,.55),(.93,.07,.5)):sh+=a*np.exp(-((x-c0-.06*(y-.5))/w)**2)
    sh=np.clip(sh+(noise(n,3,91)-.5)*.5,0,1)[...,None];c=c*(1-sh)+np.array((196,198,200))*sh;c*=(1+.05*np.sin(x*np.pi*9+y*2)*y)[...,None];save('blind',c,np.zeros((n,n)),np.full((n,n),.95))
    # ---- signs
    F=lambda p,s,i=0:ImageFont.truetype(p,s,index=i)
    SONG='/System/Library/Fonts/Supplemental/Songti.ttc';HEI='/System/Library/Fonts/STHeiti Medium.ttc';ARI='/System/Library/Fonts/Supplemental/Arial.ttf'
    im=Image.new('RGBA',(1024,90),(255,255,255,0));d=ImageDraw.Draw(im);k=(38,52,78,255)   # light box of the service desk (photo 17), mark simplified
    d.rectangle((60,62,122,68),fill=k);d.rectangle((68,40,80,60),fill=k);d.rectangle((102,40,114,60),fill=k);d.arc((76,24,106,60),180,360,fill=k,width=7);d.ellipse((70,24,78,32),fill=k)
    d.text((150,26),'Information & Services',font=F(ARI,40),fill=(120,126,138,255));d.text((585,28),'总服务台',font=F(SONG,37,1),fill=k);im.save(G+'desk.png')
    im=Image.new('RGBA',(512,190),(10,16,12,255));d=ImageDraw.Draw(im);g=(120,255,170,255);d.rectangle((6,6,505,183),outline=g,width=4);d.text((28,62),'EXIT',font=F(ARI,46),fill=g);d.text((330,64),'安全出口',font=F(HEI,40),fill=g)
    d.rectangle((168,24,300,166),outline=g,width=4);d.ellipse((222,34,244,56),fill=g);d.line((232,60,224,104),fill=g,width=18);d.line((226,102,200,146),fill=g,width=11);d.line((226,102,258,122,252,152),fill=g,width=11);d.line((234,68,262,88),fill=g,width=8);d.line((230,68,200,84),fill=g,width=8);im.save(G+'exit.png')
    # frosted silhouettes on the glass round the hall: trees and roofs, own drawing
    im=Image.new('L',(4096,512),0);d=ImageDraw.Draw(im);r=random.Random(4);x=0;d.rectangle((0,430,4096,512),fill=150)
    def tr(x,b,h,w):
        d.line((x,b,x+r.randint(-4,4),b-h*.6),fill=225,width=7)
        for _ in range(9):a=r.uniform(-1,1);d.line((x,b-h*r.uniform(.3,.55),x+a*w*.5,b-h*r.uniform(.6,.95)),fill=225,width=3)
        for _ in range(130):a,q=r.random()*6.28,r.random()**.6;px,py,e=x+math.cos(a)*q*w*.5,b-h*.72+math.sin(a)*q*h*.28,r.uniform(3,9);d.ellipse((px-e,py-e*.7,px+e,py+e*.7),fill=r.choice((225,225,190)))
    while x<3900:
        t=r.random()
        if t<.5:w=r.randint(90,170);tr(x+w/2,434,r.randint(110,220),w);x+=w*.8
        elif t<.92:                                                                 # long roof with pillars or windows
            w,h=r.randint(260,430),r.randint(100,170);y=434-h;d.rectangle((x+16,y,x+w-16,434),fill=205);d.polygon([(x,y),(x+w,y),(x+w-46,y-38),(x+46,y-38)],fill=230)
            for a in range(int(x)+34,int(x+w)-40,30):d.rectangle((a,y+16,a+13,y+44),fill=70);h>120 and d.rectangle((a,y+64,a+13,y+92),fill=70)
            x+=w+20
        else:                                                                       # hall with dome and portico
            w=r.randint(230,290);y=434-120;d.rectangle((x,y,x+w,434),fill=200);d.pieslice((x+w*.2,y-86,x+w*.8,y+76),180,360,fill=230);d.polygon([(x+w*.25,y+26),(x+w*.75,y+26),(x+w/2,y-4)],fill=240)
            for k in range(5):a=x+w*(.29+.095*k);d.rectangle((a,y+32,a+7,434),fill=60)
            x+=w+30
    im=im.resize((1024,128),Image.LANCZOS);o=Image.new('RGBA',im.size,(236,240,240,0));o.putalpha(im.point(lambda v:int(v*.40)));o.save(G+'skyline.png')
    # landscape on the screen of the west wall (photo 07), own drawing
    h,w=236,1024;yy=np.linspace(0,1,h)[:,None];xx=np.linspace(0,1,w)[None];o=np.zeros((h,w,3));o[:]=(np.array((205,226,214.))*(1-yy)+np.array((150,205,176.))*yy)[:,:,None] if 0 else 0
    sky=np.stack([200-60*yy+0*xx,222-34*yy+0*xx,214-60*yy+0*xx],2);o=sky
    for k,(b,a,cc) in enumerate(((.42,.22,(120,160,150)),(.55,.26,(64,104,92)),(.70,.20,(30,58,46)))):
        rr=np.random.default_rng(90+k);l=b-a*(sum(np.sin(xx[0]*2*np.pi*f+rr.random()*7)*rr.random()/f**.8 for f in(1,2,3,5,8,13,21))*.35+abs(xx[0]-.45)*1.3-.25);m=(yy>l[None])[...,None];o=np.where(m,np.array(cc)*(1-.25*yy[...,None]),o)
    m=(yy>.80)[...,None];o=np.where(m,np.array((120,190,150.))*(1.1-.4*yy[...,None])+(noise(1024,30,99,(6,.4))[:h,:w,None]-.5)*70,o);Image.fromarray(np.clip(o,0,255).astype('u1')).convert('RGBA').save(G+'screen.png')
    # boards of the exhibition: colour blocks only
    for q,sd in(('board1',2),('board2',3),('board3',8),('board4',9)):
        r=random.Random(sd);im=Image.new('RGBA',(300,420),(24,24,28,255));d=ImageDraw.Draw(im)
        for y in range(8,420,10):
            for x in range(8,300,10):d.ellipse((x-1,y-1,x+1,y+1),fill=(58,58,66,255) if q in('board3','board4') else (4,4,6,255))
        if q=='board1':
            d.rectangle((26,24,274,396),fill=(232,234,240,255))
            for i in range(4):
                for j in range(4):
                    x,y=40+j*58+r.randint(-4,4),44+i*62+r.randint(-4,4);d.rectangle((x,y,x+46,y+40),fill=tuple(r.choice([(70,96,140),(150,120,80),(60,100,70),(170,150,130),(110,60,50),(40,60,100)]))+(255,));d.rectangle((x,y+26,x+46,y+40),fill=(60,70,66,255))
            for y in(320,334):d.rectangle((90,y,210,y+4),fill=(90,90,100,255))
        elif q=='board2':
            for x0,y0,x1,y1 in((20,20,92,110),(104,20,190,130),(208,20,288,136),(46,150,284,320)):
                d.rectangle((x0,y0,x1,y1),fill=(235,238,244,255))
                for y in range(y0+14,y1-8,8):d.rectangle((x0+8,y,x1-8-r.randint(0,(x1-x0)//2),y+2),fill=(150,156,168,255))
            d.rectangle((214,30,282,84),fill=(196,140,60,255));d.rectangle((214,90,282,126),fill=(50,80,140,255))
        else:
            x0,y0,x1,y1=66,34,212,122;d.rectangle((x0-2,y0-2,x1+2,y1+2),fill=(20,20,22,255))
            if q=='board3':                                      # autumn wood by the water
                d.rectangle((x0,y0,x1,y1),fill=(206,190,172,255))
                for _ in range(700):a,c=r.uniform(x0+2,x1-3),y0+r.random()**1.3*50+1;d.point((a,c),fill=r.choice([(150,70,40),(176,96,50),(120,52,34),(196,130,74)])+(255,));d.point((a+1,c),fill=(140,72,44,255))
                for k in range(14):a=x0+6+k*10+r.randint(-2,2);d.line((a,y0+14,a+r.randint(-2,2),y0+60),fill=(60,44,38,255),width=1)
                d.rectangle((x0,y0+60,x1,y1),fill=(150,138,132,255));[d.line((x0+r.randint(0,80),c,x0+r.randint(60,144),c),fill=(110,92,86,255)) for c in range(y0+62,y1,3)]
            else:                                                # tower and dome over a lawn with water
                for c in range(y0,y0+50):d.line((x0,c,x1,c),fill=(120+(c-y0),160+(c-y0),206,255))
                d.pieslice((x0+58,y0+26,x0+92,y0+60),180,360,fill=(150,140,132,255));d.rectangle((x0+54,y0+42,x0+98,y0+56),fill=(168,142,124,255));d.rectangle((x0+36,y0+18,x0+42,y0+64),fill=(214,214,210,255))
                for _ in range(260):a=r.uniform(x0,x1-4);d.ellipse((a,y0+44+r.random()*12,a+5,y0+58),fill=r.choice([(48,78,44),(64,96,50),(36,62,40)])+(255,))
                d.rectangle((x0,y0+56,x1,y0+68),fill=(112,146,66,255));d.rectangle((x0,y0+68,x1,y1),fill=(70,98,132,255));[d.line((x0+r.randint(0,80),c,x0+r.randint(60,144),c),fill=(120,146,170,255)) for c in range(y0+70,y1,4)]
            d.rectangle((108,140,172,158),fill=(232,232,232,255));[d.line((114,c,164,c),fill=(160,160,166,255)) for c in(146,151)]
        im.save(G+q+'.png')
    im=Image.new('RGBA',(640,210),(14,14,16,255));d=ImageDraw.Draw(im);r=random.Random(6);d.rectangle((24,18,120,28),fill=(230,230,230,255))   # orientation desk: floor plans as blocks
    for k in range(6):x,y=40+(k%2)*110,50+(k//2)*48;d.polygon([(x,y+20),(x+24,y),(x+90,y),(x+70,y+20)],fill=((150,200,170),(120,170,210),(200,200,150))[k//2]+(255,));d.line((x,y+26,x+70,y+26),fill=(220,220,220,255),width=2)
    for k in range(4):
        x=290+k*84
        for y in range(46,186,17):
            if r.random()<.8:d.rectangle((x,y,x+r.randint(18,58),y+5),fill=(214,214,214,255))
    im.save(G+'plan.png')
    im=Image.new('RGB',(200,536),(236,238,244));d=ImageDraw.Draw(im);r=random.Random(12)
    for cy,cc,n,sp in((200,(120,190,200),26,34),(230,(190,215,225),20,40),(376,(214,96,112),24,22)):
        for _ in range(n):x,y,e=100+r.gauss(0,42),cy+r.gauss(0,sp*.6),r.randint(6,22);d.ellipse((x-e*1.6,y-e*.6,x+e*1.6,y+e*.6),fill=tuple(min(255,int(q*r.uniform(.9,1.12))) for q in cc))
    im=im.filter(ImageFilter.GaussianBlur(3));d=ImageDraw.Draw(im);g=(150,166,190);d.text((40,118),'毕 业',font=F(SONG,20),fill=g);d.text((98,116),'·',font=F(SONG,24),fill=g);d.text((112,106),'影',font=F(SONG,36),fill=(128,146,178));d.text((158,120),'展',font=F(SONG,20),fill=g);d.line((104,350,101,372),fill=(60,70,110),width=3);d.line((109,350,111,372),fill=(60,70,110),width=3);im.convert('RGBA').save(G+'banner.png')
    # blue cartoon figure of photo 01 on a cut-out board; only the words that can be read there
    k=4;im=Image.new('RGBA',(300*k,520*k),(0,0,0,0));W1=(250,250,252,255)
    def fig(d,g,C):
        E=lambda x0,y0,x1,y1,c:d.ellipse(((x0-g)*k,(y0-g)*k,(x1+g)*k,(y1+g)*k),fill=c)
        P=lambda p,c,w:d.line([(x*k,y*k) for x,y in p],fill=c,width=int((w+2*g)*k),joint='curve')
        E(22,8,58,40,C(0));E(52,2,78,34,C(1));P([(60,30),(84,48)],C(0),12);E(34,34,232,216,C(0));E(80,190,196,340,C(1));P([(180,220),(226,262),(258,236)],C(0),22);P([(92,220),(60,270),(96,300)],C(0),22);P([(112,320),(108,400)],C(0),30);P([(168,320),(180,400)],C(0),30);E(78,384,132,424,C(1));E(156,384,214,424,C(1))
        d.rounded_rectangle(((14-g)*k,(408-g)*k,(286+g)*k,(508+g)*k),22*k,fill=W1 if g else (244,246,250,255))
    d=ImageDraw.Draw(im);fig(d,8,lambda i:W1);d.rectangle((26*k,250*k,96*k,340*k),fill=W1);fig(d,0,lambda i:((116,186,224,255),(74,152,208,255))[i]);o=Image.new('RGBA',im.size,(206,234,248,0));q=ImageDraw.Draw(o)
    q.ellipse((70*k,52*k,190*k,130*k),fill=(206,234,248,150));o=o.filter(ImageFilter.GaussianBlur(20*k//2));im=Image.alpha_composite(im,o);d=ImageDraw.Draw(im)
    for x in(104,164):d.arc((x*k,120*k,(x+26)*k,146*k),180,360,fill=(40,84,140,255),width=5*k)
    d.arc((116*k,150*k,150*k,182*k),20,160,fill=(40,84,140,255),width=4*k);r=random.Random(5);d.rectangle((26*k,250*k,96*k,340*k),fill=W1)
    for a in range(12):
        for c in range(12):
            if r.random()<.5:d.rectangle(((34+a*4.5)*k,(262+c*4.5)*k,(38.5+a*4.5)*k,(266.5+c*4.5)*k),fill=(40,60,100,255))
    for x,t,z,cc in((26,'快',56,(208,64,60)),(82,'来',40,(228,150,60)),(126,'扫',54,(66,140,196)),(178,'一',30,(120,120,130)),(204,'扫',44,(66,140,196)),(252,'!',40,(208,64,60))):d.text((x*k,(458-z/2)*k),t,font=F(HEI,z*k),fill=cc+(255,),stroke_width=2*k,stroke_fill=W1)
    im.resize((300,520),Image.LANCZOS).save(G+'figure.png')
    print('textures written');sys.exit()
from inkit import *
I='in_lib_north_hall_';BR,RO,AR,FL,CR,MA,WO,OA,DW,FE,FA,SP,VA,BD=[I+n for n in('brick','rough','arch','floor','cream','marble','wood','oak','darkw','felt','fabric','spine','vase','blind')]
kit.SIZE.update({BD:1.,BR:2.19,RO:2.,AR:2.,FL:3.6,CR:2.4,MA:3.,WO:1.1,OA:1.1,DW:1.1,FE:.7,FA:.45,SP:1.,VA:1.45})
S_='ins_lib_north_hall_'
PLAIN.update({'nh_white':((.80,.80,.79),.6,0),'nh_band':((.84,.84,.83),.5,0),'nh_slot':((.018,.018,.02),.6,0),'nh_black':((.014,.014,.016),.45,.2),'nh_steel':((.014,.019,.028),.4,.25),'nh_bronze':((.10,.07,.055),.3,.5),'nh_blind':((.62,.57,.47),.85,0),'nh_lilac':((.50,.46,.50),.8,0),
 'nh_metal':((.42,.43,.45),.35,.6),'nh_gate':((.40,.39,.38),.45,.15),'nh_grey':((.36,.37,.40),.45,.2),'nh_red':((.58,.085,.115),.8,0),'nh_beige':((.52,.47,.40),.85,0),'nh_leaf':((.045,.14,.03),.5,0),'nh_leaf2':((.11,.25,.05),.5,0),'nh_leaf3':((.26,.045,.05),.5,0),'nh_soil':((.03,.02,.014),.9,0),
 'nh_pot':((.055,.045,.04),.3,0),'nh_potr':((.13,.035,.022),.25,0),'nh_potw':((.72,.72,.70),.25,0),'nh_porc':((.62,.66,.72),.15,0),'nh_blue':((.02,.05,.24),.18,0),'nh_iron':((.42,.07,.035),.2,0),'nh_lamp':((.02,.20,.085),.12,0),'nh_brass':((.45,.32,.12),.3,.9),
 'nh_dim':((.10,.10,.105),.7,0),'nh_grill':((.16,.16,.17),.5,.3),'nh_ivy':((.12,.28,.08),.45,0),'nh_wine':((.46,.12,.15),.5,0),'nh_plate':((.75,.75,.74),.4,0),'nh_joint':((.05,.06,.06),.4,0),'nh_groove':((.42,.40,.37),.7,0),'nh_concrete':((.42,.40,.37),.85,0),'nh_paper':((.75,.76,.80),.7,0),'nh_screen':((.012,.013,.016),.12,0),
 'nh_hedge':((.05,.10,.03),.8,0)})
EMIT.update({'nh_green':((.01,.75,.10),1.6),'nh_redl':((.9,.03,.01),1.6),'nh_down':((1,.95,.86),9.),'nh_strip':((1,.97,.92),5.),'nh_lantern':((1,.94,.82),2.),'nh_box':((.96,.98,1),2.6),'nh_warm':((1,.62,.28),5.),'nh_scr':((.75,1.,.85),.7)})
r30=random.Random(30)
# levels
Z1,ZB,Z2,ZC,Z3,ZS,ZL=3.3,4.42,4.0,7.6,8.0,11.6,11.9      # ceiling of floor 1, top of the white band round the hall, floor 2, ceiling of floor 2, floor 3, ceiling over the stair, ceiling of the light hall
YG=-2.25                                                   # north glazing
HP=[(-4,YG),(-4,7.43),(-2.05,9.38),(2.05,9.38),(4,7.43),(4,2.15)]   # edge of floor 2 round the hall (photo 01)
XE,XW,YR,YK=-11.4,16.2,28.8,30.3                           # end walls of the light hall, edge of floor 2, edge of the white ceiling
lean=lambda z:34.6-.28*z                                   # inner edge of the leaning frames
def F(b,pts,m,n,uv=None,smooth=False):
    p=[V(q) for q in pts];c=V((0,0,0))
    for i in range(len(p)):c+=p[i].cross(p[(i+1)%len(p)])
    if c.dot(V(n))<0:pts=pts[::-1];uv=uv[::-1] if uv else None
    b.face(pts,m,uv,smooth)
def FI(b,pts,m,n,holes=()):
    p=[V(q) for q in pts];c=V((0,0,0))
    for i in range(len(p)):c+=p[i].cross(p[(i+1)%len(p)])
    b.fill(pts[::-1] if c.dot(V(n))<0 else pts,m,holes)
def HZ(b,z,m,up,*R):
    """horizontal rectangles (x0,x1,y0,y1) or polygons"""
    for r in R:FI(b,[(*p,z) for p in(r if isinstance(r,list) else [(r[0],r[2]),(r[1],r[2]),(r[1],r[3]),(r[0],r[3])])],m,(0,0,up))
def WL(b,x,y,r,L,z0,z1,m,holes=()):
    """wall from (x,y) of length L; r: 0 runs +x and faces -y, 90 runs +y and faces +x, 180 runs -x and faces +y, -90 runs -y and faces -x; holes (s0,s1,z0,z1) without reveals"""
    with b.at(x,y,0,r):b.fill([(0,0,z0),(L,0,z0),(L,0,z1),(0,0,z1)],m,[[(a,0,c),(e,0,c),(e,0,g),(a,0,g)] for a,e,c,g in holes])
def REV(b,x,y,r,h,d,m,bottom=True):
    """reveal of a hole (s0,s1,z0,z1), depth d behind the wall"""
    a,e,c,g=h
    with b.at(x,y,0,r):
        for n,q in(((1,0,0),[(a,0,c),(a,d,c),(a,d,g),(a,0,g)]),((-1,0,0),[(e,0,c),(e,d,c),(e,d,g),(e,0,g)]),((0,0,-1),[(a,0,g),(e,0,g),(e,d,g),(a,d,g)]),((0,0,1),[(a,0,c),(e,0,c),(e,d,c),(a,d,c)])):
            if n!=(0,0,1) or bottom:F(b,q,m,n)
def door(b,x,y,r,w=.95,h=2.15,m=DW,z=0,n=1):
    """closed door in front of a wall, centre x,y on the wall face"""
    with b.at(x,y,z,r):
        W=w*n/2;b.box(-W-.07,-W,-.035,0,0,h+.07,'nh_bronze','nb');b.box(W,W+.07,-.035,0,0,h+.07,'nh_bronze','nb');b.box(-W,W,-.035,0,h,h+.07,'nh_bronze','n')
        for i in range(n):
            a=-W+i*w;b.face([(a+.006,-.012,.01),(a+w-.006,-.012,.01),(a+w-.006,-.012,h),(a+.006,-.012,h)],m);q=a+(w-.12 if i%2==0 else .08);b.box(q,q+.04,-.06,-.045,.95,1.2,'nh_metal','')
def exitsign(b,x,y,z,r,hang=0,two=True):
    with b.at(x,y,z,r):
        b.box(-.21,.21,-.02,.02,-.08,.08,'nh_black','')
        b.face([(-.2,-.025,-.074),(.2,-.025,-.074),(.2,-.025,.074),(-.2,-.025,.074)],S_+'exit',[(0,0),(1,0),(1,1),(0,1)])
        if two:b.face([(.2,.025,-.074),(-.2,.025,-.074),(-.2,.025,.074),(.2,.025,.074)],S_+'exit',[(0,0),(1,0),(1,1),(0,1)])
        for a in(-.15,.15):
            if hang:b.box(a-.006,a+.006,-.006,.006,.08,hang,'nh_black','tb')
def disc(b,x,y,z,r,m,n=12):b.face([(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),z) for i in range(n)][::-1],m)
def down(b,x,y,z,r=.062):disc(b,x,y,z-.004,r+.028,'nh_plate',14);disc(b,x,y,z-.007,r,'nh_down')
def cassette(b,x,y,z):
    b.box(x-.45,x+.45,y-.45,y+.45,z-.025,z,'nh_white','t');b.face([(x-.26,y-.26,z-.027),(x-.26,y+.26,z-.027),(x+.26,y+.26,z-.027),(x+.26,y-.26,z-.027)],'nh_grill')
    for s in(-1,1):b.face([(x-.3,y+s*.36-.03,z-.028),(x-.3,y+s*.36+.03,z-.028),(x+.3,y+s*.36+.03,z-.028),(x+.3,y+s*.36-.03,z-.028)],'nh_slot');b.face([(x+s*.36-.03,y-.3,z-.028),(x+s*.36-.03,y+.3,z-.028),(x+s*.36+.03,y+.3,z-.028),(x+s*.36+.03,y-.3,z-.028)],'nh_slot')
def vent(b,x,y,z,l=.62,w=.24):
    b.box(x-l/2,x+l/2,y-w/2,y+w/2,z-.012,z,'nh_plate','t')
    for i in range(5):a=y-w/2+.03+i*(w-.06)/5;b.face([(x-l/2+.03,a,z-.014),(x-l/2+.03,a+.022,z-.014),(x+l/2-.03,a+.022,z-.014),(x+l/2-.03,a,z-.014)],'nh_slot')
def bandface(b,p,q,z0,z1,n,slot=True):
    """white edge of a floor with the black slot diffuser near its foot; seen from side n"""
    p,q=V(p),V(q);d=(q-p);L=d.length;d/=L;n=V(n).normalized();P=lambda s,z,o=0:(*(p+d*s+n*o),z);k=max(1,round(L/2.4))
    F(b,[P(0,z0),P(L,z0),P(L,z1),P(0,z1)],'nh_band',(*n,0))
    if slot:
        for i in range(k):
            a,e=L*i/k+.05,L*(i+1)/k-.05
            for j in range(4):F(b,[P(a,z0+.09+j*.056,.006),P(e,z0+.09+j*.056,.006),P(e,z0+.13+j*.056,.006),P(a,z0+.13+j*.056,.006)],'nh_slot',(*n,0))
def column(b,x,y,z0,z1,w=.8,d=.8,m=BR):b.box(x-w/2,x+w/2,y-d/2,y+d/2,z0,z1,m,'tb')
# ------------------------------------------------------------------ furniture
def lantern(leg=1.05,n=7):
    """black stand with the ringed white lamp (photos 02, 03, 06); the one at the stair has short legs and a longer lamp (04)"""
    b=B('lantern');w=.21;h=.085*n-.03;T=leg+.025+h
    for x in(-w,w-.05):
        for y in(-w,w-.05):b.box(x,x+.05,y,y+.05,0,leg,'nh_black','b')
    for z in(.17,leg-.22,leg-.04):
        for s in(-w,w-.05):b.box(-w+.05,w-.05,s+.008,s+.042,z,z+.04,'nh_black','ew');b.box(s+.008,s+.042,-w+.05,w-.05,z,z+.04,'nh_black','ns')
    b.box(-w,w,-w,w,leg,leg+.025,'nh_black','');b.box(-.155,.155,-.155,.155,leg+.025,T,'nh_lantern','tb')
    for i in range(n):z=leg+.035+i*.085;b.box(-.185,.185,-.185,.185,z,z+.012,'nh_black','')
    b.box(-.21,.21,-.21,.21,T,T+.022,'nh_black','t');t=.10;q=T+.022
    for a,c in(((-.21,-.21),(.21,-.21)),((.21,-.21),(.21,.21)),((.21,.21),(-.21,.21)),((-.21,.21),(-.21,-.21))):b.face([(*a,q),(*c,q),(c[0]*t/.21,c[1]*t/.21,q+.09),(a[0]*t/.21,a[1]*t/.21,q+.09)],'nh_black')
    b.face([(-t,-t,q+.09),(t,-t,q+.09),(t,t,q+.09),(-t,t,q+.09)],'nh_black');return b.build()
def cushion(b,x0,x1,y0,y1,z0,z1,m,c=.035):
    """box with softened upper edges"""
    b.box(x0,x1,y0,y1,z0,z1-c,m,'t');P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];Q=[(x0+c,y0+c),(x1-c,y0+c),(x1-c,y1-c),(x0+c,y1-c)]
    for i in range(4):j=(i+1)%4;b.face([(*P[i],z1-c),(*P[j],z1-c),(*Q[j],z1),(*Q[i],z1)],m,None,True)
    b.face([(*p,z1) for p in Q],m)
def bay(k=1,L=3.6):
    """one seat group along the leaning glass: x from its stone box (0) to the next one (L), y=0 is the aisle side. k=0 beside the east wall, 1 middle, 2 the last box without seats"""
    b=B('bay');a_=-.42 if k==0 else -1.18
    c_=.12 if k==2 else 1.18
    b.box(-.42,.42,.70,3.62 if k==2 else 3.35,.05,1.14,MA,'b');b.box(-.39,.39,.74,3.35,0,.05,'nh_black','btn');b.box(-.24,.24,.98,1.46,1.14,1.32,MA,'b')      # stone box, plinth of the lantern
    b.box(a_,c_,-.10,-.03,0,.67,DW,'bt');b.box(a_-.03*(k>0),c_+.03,-.10,.92 if k!=2 else .699,.67,.74,DW,'');b.box(a_,c_,-.03,.88 if k!=2 else .699,.04,.67,MA,'btn');b.box(a_+.04,c_-.04,-.02,.86 if k!=2 else .699,0,.04,'nh_black','btns')  # table with a dark wooden top and front, white panels to both sides
    if k==2:return b.build()
    b.box(.42,L-.42,2.55,3.35,0,.28,MA,'bn');b.box(-.42,L-.42,3.35,3.62,0,1.14,MA,'b')                                   # base of the back seat and the ledge behind it
    for s,x in((1,.42),(-1,L-.42)):
        a,c=sorted((x,x+s*.80));b.box(a,c,.88,2.55,0,.28,MA,'b');cushion(b,a,c,.93,2.55,.28,.45,FA);q=sorted((x,x+s*.2));cushion(b,q[0],q[1],.93,2.55,.45,1.06,FA)
        d=sorted((x,x+s*.80));b.box(d[0],d[1],2.55,3.35,.28,.60,DW,'b')
    cushion(b,1.22,L-1.22,2.55,3.35,.28,.45,FA);cushion(b,1.22,L-1.22,3.15,3.35,.45,1.06,FA)
    b.box(1.181,1.184,.4,.46,.18,.26,'nh_plate','');return b.build()
def bench(m='nh_red'):
    b=B('bench')
    for i in range(3):cushion(b,-2.1+i*1.405,-.705+i*1.405,-.48,.48,.14,.43,m,.02)
    for x in(-1.9,1.84):b.box(x,x+.06,-.4,.4,0,.03,'nh_metal','b');b.box(x,x+.06,-.4,-.36,.03,.14,'nh_metal','tb');b.box(x,x+.06,.36,.4,.03,.14,'nh_metal','tb')
    return b
def bench_r():b=bench('nh_red');cushion(b,.75,1.25,-.45,.45,.43,.78,'nh_beige',.05);return b.build()
def bench_b():b=bench('nh_beige');cushion(b,.75,1.25,-.45,.45,.43,.78,'nh_red',.05);return b.build()
def books(b,x0,x1,y0,y1,z,h,rnd,fill=.85,n=5):
    """groups of books standing on a shelf"""
    x=x0
    while x<x1-.05:
        w=min(x1-x,rnd.uniform(.5,1.4)*(x1-x0)/n)
        if rnd.random()<fill:b.box(x,x+w-.004,y0+rnd.uniform(0,.03),y1-rnd.uniform(0,.03),z,z+h*rnd.uniform(.68,.92),SP,'b')
        x+=w
def lowcase():
    """low bookcase between the columns, 6.4 m, open from side to side, the lowest shelf empty (photos 02, 03)"""
    b=B('lowcase');r=random.Random(5);L=6.4;b.box(-L/2,L/2,-.25,.25,1.24,1.30,WO,'');b.box(-L/2,L/2,-.23,.23,0,.14,WO,'b')
    for s in(-1,1):a=s*L/2;b.box(min(a,a-s*.06),max(a,a-s*.06),-.25,.25,.14,1.24,WO,'tb')
    for z in(.14,.50,.86):b.box(-L/2+.06,L/2-.06,-.22,.22,z,z+.022,'nh_black','');[b.box(-L/2+.06,L/2-.06,y-.006,y+.006,z-.02,z+.045,'nh_black','ew') for y in(-.225,.225)]
    P=(L-.12)/7
    for i in range(8):x=-L/2+.06+P*i;[b.box(x-.015,x+.015,y-.03,y+.03,.16,1.24,'nh_black','tb') for y in(-.18,.18)]
    for i in range(7):
        x=-L/2+.08+P*i
        for z in(.522,.882):
            for sd in(-1,1):
                if r.random()<.78:w=P*r.uniform(.3,.8);a=x+(P-w-.04)*r.random();y=sorted((sd*.03,sd*.19));books(b,a,a+w,y[0],y[1],z,.27,r,1.,3)
                if r.random()<.35:a=x+P*r.uniform(.1,.7);y=sorted((sd*.04,sd*.16));b.box(a,a+.012,y[0],y[1],z,z+.17,'nh_black','b')
    return b.build()
def stack():
    """double-sided library shelf, 1 m of it (photos 16, 29): black steel, wooden ends"""
    b=B('stack');r=random.Random(9)
    for s in(-1,1):b.box(-.24,.24,s*.5-(.03 if s>0 else 0),s*.5+(.03 if s<0 else 0),0,2.12,WO,'b')
    b.box(-.24,.24,-.47,.47,2.08,2.12,'nh_black','ns');b.box(-.23,.23,-.47,.47,0,.09,'nh_black','nsb')
    b.push(Matrix.Rotation(math.radians(90),4,'Z'))
    for i in range(6):
        z=.09+i*.335
        if i:b.box(-.47,.47,-.22,.22,z-.02,z,'nh_black','ew')
        books(b,-.46,.46,-.21,-.02,z,.31,r,.9,4);books(b,-.46,.46,.02,.21,z,.31,r,.9,4)
    b.pop();return b.build()
def table():
    """long oak trestle table with a green reading lamp (photo 06); long axis y"""
    OA=WO;b=B('table');b.box(-.58,.58,-1.15,1.15,.70,.76,OA,'');b.box(-.5,.5,-1.03,1.03,.62,.70,OA,'t')
    for s in(-1,1):
        y=s*.86;b.box(-.30,.30,y-.05,y+.05,.08,.62,OA,'t');b.box(-.44,.44,y-.08,y+.08,0,.08,OA,'b');b.box(-.40,.40,y-.07,y+.07,.54,.62,OA,'t');b.box(-.2,.2,y+s*.052,y+s*.056,.18,.5,WO,'')
    b.box(-.05,.05,-.81,.81,.26,.38,OA,'ns')
    for y in(-.45,.45):
        b.lathe([(.10,.76),(.10,.785),(.03,.80),(.012,.82),(.012,1.06)],'nh_brass',10,0,y)
        n=8
        for i in range(n):
            a,c=[math.pi*k/n for k in(i,i+1)];R=.09;q=lambda t,x:(x,y+R*math.cos(t),1.05+R*.9*math.sin(t));F(b,[q(a,-.15),q(a,.15),q(c,.15),q(c,-.15)],'nh_lamp',(0,math.cos((a+c)/2),math.sin((a+c)/2)),None,True)
        for s in(-1,1):b.face([(s*.15,y+.09*math.cos(math.pi*k/n),1.05+.081*math.sin(math.pi*k/n)) for k in range(n+1)][::s],'nh_lamp')
        b.face([(-.15,y-.088,1.052),(-.15,y+.088,1.052),(.15,y+.088,1.052),(.15,y-.088,1.052)],'nh_warm')
    return b.build()
def chair():
    """oak barrel chair (photo 06), looking along +y"""
    b=B('chair');b.box(-.25,.25,-.22,.25,.42,.465,OA,'')
    for x in(-.2,.2):
        for y in(-.18,.2):b.tube((x*1.12,y*1.1,0),(x,y,.42),.018,OA,6)
    b.tube((-.21,0,.2),(.21,0,.2),.012,OA,5);n=9;P=[]
    for i in range(n+1):t=math.radians(200+(340-200)*i/n) if 0 else math.radians(170+200*i/n);P.append((.29*math.cos(t),.02+.29*math.sin(t)))
    for i in range(n):
        a,c=P[i],P[i+1];d=V((c[0]-a[0],c[1]-a[1]));nn=V((d.y,-d.x)).normalized();q=lambda p,o,z:(p[0]+nn.x*o,p[1]+nn.y*o,z)
        for z0,z1 in((.74,.79),):
            b.face([q(a,.03,z0),q(c,.03,z0),q(c,.03,z1),q(a,.03,z1)],OA);b.face([q(c,-.03,z0),q(a,-.03,z0),q(a,-.03,z1),q(c,-.03,z1)],OA);b.face([q(a,.03,z1),q(c,.03,z1),q(c,-.03,z1),q(a,-.03,z1)],OA);b.face([q(a,-.03,z0),q(c,-.03,z0),q(c,.03,z0),q(a,.03,z0)],OA)
        m=((a[0]+c[0])/2,(a[1]+c[1])/2)
        if 0<=i<n:b.box(m[0]-.018,m[0]+.018,m[1]-.012,m[1]+.012,.465,.745,OA,'tb')
    return b.build()
def leaves(b,n,h,r,m,seed,w=.045,droop=.5,z0=0.):
    rr=random.Random(seed)
    for i in range(n):
        t=rr.random()*6.283;L=h*rr.uniform(.75,1.15);o=r*rr.uniform(.55,1.);pts=[]
        for k in range(4):f=k/3;pts.append(V((math.cos(t)*o*f**1.3,math.sin(t)*o*f**1.3,z0+L*(f*1.25-droop*f*f*rr.uniform(.9,1.3)))))
        s=V((-math.sin(t),math.cos(t),0));ww=(w*.5,w,w*.8,.004);mm=m[rr.randrange(len(m))]
        for k in range(3):
            q=[pts[k]-s*ww[k],pts[k]+s*ww[k],pts[k+1]+s*ww[k+1],pts[k+1]-s*ww[k+1]];b.face(q,mm);b.face(q[::-1],mm)
def pot(b,r,h,m):b.lathe([(r*.7,0),(r*.78,.01),(r,h*.9),(r*1.05,h*.92),(r*1.05,h),(r*.9,h),(r*.88,h*.93)],m,12);disc2(b,0,0,h*.93,r*.88,'nh_soil')
def disc2(b,x,y,z,r,m,n=12):b.face([(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),z) for i in range(n)],m)
def palm():b=B('palm');pot(b,.13,.2,'nh_pot');leaves(b,76,.36,.42,('nh_leaf','nh_leaf2','nh_ivy'),3,.017,.62,.18);return b.build()
def bigpot():b=B('bigpot');pot(b,.24,.42,'nh_potr');leaves(b,34,.75,.40,('nh_leaf',),5,.075,.45,.4);leaves(b,20,.45,.5,('nh_leaf','nh_leaf2'),6,.08,.5,.4);return b.build()
def red():
    """bromelia in a tall white pot at the foot of the stair (photo 04)"""
    b=B('red');b.lathe([(.12,0),(.13,.01),(.20,.40),(.205,.42),(.19,.42),(.185,.39)],'nh_potw',16);disc2(b,0,0,.39,.186,'nh_soil');leaves(b,34,.34,.46,('nh_leaf','nh_leaf2'),13,.036,.55,.36)
    for k,(x,y) in enumerate(((-.10,.02),(.05,.08),(.09,-.07))):
        b.tube((x*.4,y*.4,.38),(x,y,.66),.008,'nh_leaf',5);b.push(Matrix.Translation((x,y,.60)));leaves(b,15,.17,.085,('nh_iron',),14+k,.017,.35);b.pop()
    return b.build()
def foliage(b,rr,x,y,z,s,m,d=None):
    """one broad leaf"""
    t=rr.random()*6.28;d=V(d) if d else V((math.cos(t),math.sin(t),rr.uniform(-.5,.35)));d=d.normalized()*s;e=V((-d.y,d.x,0)).normalized()*s*.42;c=V((x,y,z));q=[c,c+d*.4-e,c+d,c+d*.4+e];b.face(q,m);b.face(q[::-1],m)
def strip():
    """1 m of low planting: green trailing leaves over the front edge, a row of wine-red leaves above (photo 01)"""
    b=B('strip');rr=random.Random(8)
    for i in range(330):foliage(b,rr,rr.uniform(-.5,.5),rr.uniform(-.30,.26),rr.uniform(.02,.26),rr.uniform(.08,.14),'nh_leaf' if rr.random()<.55 else 'nh_ivy')
    for i in range(110):foliage(b,rr,rr.uniform(-.5,.5),rr.uniform(-.42,-.36),rr.uniform(-.16,.12),rr.uniform(.07,.12),'nh_ivy' if rr.random()<.6 else 'nh_leaf')
    for k in range(11):
        x,y=-.45+k*.09,rr.uniform(-.14,.14);z=rr.uniform(.30,.40)
        for i in range(9):foliage(b,rr,x+rr.uniform(-.03,.03),y+rr.uniform(-.03,.03),z+rr.uniform(-.05,.06),rr.uniform(.09,.14),'nh_wine')
    return b.build()
def ivy():
    """pothos in a white pot (photo 02, on the low bookcases)"""
    b=B('ivy');pot(b,.12,.18,'nh_potw');rr=random.Random(23)
    for i in range(170):
        t=rr.random()*6.28;q=rr.random()**.6*.30;foliage(b,rr,q*math.cos(t),q*math.sin(t),.20+.24*(1-(q/.32)**2)*rr.uniform(.4,1.)-(.10 if q>.24 else 0)*rr.random(),rr.uniform(.08,.13),'nh_ivy' if rr.random()<.6 else 'nh_leaf2')
    return b.build()
def broad():
    """big broad-leaved plant in a brown glazed pot (photo 01, beside the gates)"""
    b=B('broad');b.lathe([(.18,0),(.19,.01),(.29,.24),(.27,.42),(.29,.45),(.26,.45),(.25,.40)],'nh_potr',16);disc2(b,0,0,.40,.25,'nh_soil');rr=random.Random(31)
    for i in range(120):
        t=rr.random()*6.28;h=rr.random();q=(.14+.34*math.sin(math.pi*min(1,h*.8+.15)))*rr.uniform(.4,1.);foliage(b,rr,q*math.cos(t),q*math.sin(t),.45+h*.85,rr.uniform(.18,.27),'nh_leaf' if rr.random()<.6 else 'nh_ivy',(math.cos(t),math.sin(t),rr.uniform(-.7,.3)))
    return b.build()
def signpost():
    """steel post with a framed sheet (photos 01 and 02), wording not readable"""
    b=B('signpost');b.lathe([(.16,0),(.16,.012),(.03,.03),(.012,.05),(.012,1.05)],'nh_metal',14);b.box(-.17,.17,-.012,.012,1.02,1.32,'nh_metal','');b.face([(-.15,-.014,1.04),(.15,-.014,1.04),(.15,-.014,1.30),(-.15,-.014,1.30)],'nh_paper')
    for z,w in((1.235,.07),(1.17,.09),(1.13,.08)):b.face([(-w,-.016,z),(w,-.016,z),(w,-.016,z+.014),(-w,-.016,z+.014)],'nh_grey')
    return b.build()
def figure():
    """cut-out board of photo 01"""
    b=B('figure');T4=[(0,0),(1,0),(1,1),(0,1)];b.face([(-.39,0,0),(.39,0,0),(.39,0,1.35),(-.39,0,1.35)],S_+'figure',T4);b.box(-.30,.30,.004,.02,.02,.20,'nh_paper','');b.box(-.2,.2,.02,.24,0,.015,'nh_metal','b');return b.build()
def grass():
    """1 m of lily turf in the planter at the west wall (photo 02)"""
    b=B('grass')
    for i in range(6):b.at(-.42+i*.168,(i%2-.5)*.12,0);leaves(b,13,.52,.26,('nh_leaf','nh_leaf2'),40+i,.02,.55);b.pop()
    return b.build()
def cart():
    """small black book cart (photo 02): two sloping shelves between two bent tubes"""
    b=B('cart')
    for x in(-.33,.33):
        P=[(-.17,.11),(-.17,.98),(-.13,1.05),(-.05,1.08),(.05,1.08),(.13,1.05),(.17,.98),(.17,.11)]
        for (a,za),(c,zc) in zip(P,P[1:]):b.tube((x,a,za),(x,c,zc),.017,'nh_black',7)
        for y in(-.17,.17):b.box(x-.018,x+.018,y-.045,y+.045,0,.09,'nh_black','b')
    for z in(.24,.62):
        for s in(-1,1):b.face([(-.32,s*.17,z+.07),(.32,s*.17,z+.07),(.32,0,z),(-.32,0,z)][::-s],'nh_black');b.face([(-.32,s*.17,z+.06),(.32,s*.17,z+.06),(.32,0,z-.01),(-.32,0,z-.01)][::s],'nh_black')
        for x in(-.32,.32):b.box(x-.006,x+.006,-.17,.17,z-.02,z+.13,'nh_black','')
    return b.build()
def secpost():
    """grey book-security gate, 1.75 m (photos 01, 07), long side along x"""
    b=B('secpost');O=[(-.32,.03),(.32,.03),(.32,1.50),(.27,1.60),(.10,1.68),(-.10,1.73),(-.32,1.75)];H=[(-.24,.14),(.12,.14),(.12,.56),(-.24,.66)];H2=[(-.09,1.18),(.25,1.05),(.25,1.47),(.20,1.55),(-.09,1.65)]
    b.xz(O,-.045,.045,'nh_gate',[H,H2]);b.box(-.36,.36,-.08,.08,0,.03,'nh_black','b')
    for x,h in((-.345,.72),(.255,.62)):b.box(x,x+.09,-.062,.062,.03,h,'nh_grey','b')
    for s in(-1,1):
        F(b,[(-.27,s*.047,1.60),(-.14,s*.047,1.60),(-.14,s*.047,1.65),(-.27,s*.047,1.65)],'nh_plate',(0,s,0));F(b,[(.10,s*.047,.92),(.17,s*.047,.92),(.17,s*.047,1.0),(.10,s*.047,1.0)],'nh_plate',(0,s,0))
    return b.build()
def turnstile():
    """steel box with black wedge-shaped wings and lit signs at its ends (photo 07)"""
    b=B('turnstile');c=.05;P=[(-.55,-.13+c),(-.55+c,-.13),(.55-c,-.13),(.55,-.13+c),(.55,.13-c),(.55-c,.13),(-.55+c,.13),(-.55,.13-c)]
    for p,q in zip(P,P[1:]+P[:1]):b.face([(*p,0),(*q,0),(*q,.97),(*p,.97)],'nh_metal')
    b.face([(*p,.97) for p in P],'nh_black');b.box(-.45,.45,-.11,.11,.97,1.0,'nh_screen','b')
    for s in(-1,1):
        y0,y1=.132*s,.36*s
        for x,n in((-.03,-1),(.03,1)):F(b,[(x,y0,.40),(x,y1,.88),(x,y1,.93),(x,y0,.93)],'nh_black',(n,0,0))
        F(b,[(-.03,y0,.93),(.03,y0,.93),(.03,y1,.93),(-.03,y1,.93)],'nh_black',(0,0,1));F(b,[(-.03,y0,.40),(.03,y0,.40),(.03,y1,.88),(-.03,y1,.88)],'nh_black',(0,s,-1))
        for z,m in((.80,'nh_green' if s<0 else 'nh_redl'),(.90,'nh_dim')):
            x=s*.552;b.face([(x,-s*.045*math.cos(math.pi*k/6)*1,z+.045*math.sin(math.pi*k/6)) for k in range(12)][::-1],'nh_screen');b.face([(x+s*.002,-s*.03*math.cos(math.pi*k/6),z+.03*math.sin(math.pi*k/6)) for k in range(12)][::-1],m)
    return b.build()
def meshboard(n,W=.62):
    def f():
        b=B('board');b.box(-W,W,-.02,.02,.28,2.05,'nh_black','')
        b.face([(-W+.02,-.025,.30),(W-.02,-.025,.30),(W-.02,-.025,2.03),(-W+.02,-.025,2.03)],S_+n,[(0,0),(1,0),(1,1),(0,1)])
        for x in(-W+.04,W-.04):b.box(x-.02,x+.02,-.3,.3,.07,.11,'nh_black','');b.box(x-.02,x+.02,-.02,.02,.11,.28,'nh_black','tb');[b.lathe([(0,0),(.035,.015),(.035,.055),(0,.07)],'nh_black',8,x,y) for y in(-.27,.27)]
        return b.build()
    return f
def vase():
    b=B('vase');b.lathe([(.125,0),(.135,.04),(.165,.25),(.195,.52),(.212,.74),(.205,.84),(.16,.91),(.112,.95),(.102,1.0),(.105,1.09),(.135,1.16),(.18,1.21),(.172,1.22),(.09,1.1)],VA,20)
    return b.build()
def screen():
    b=B('screen');b.box(-.27,.27,-.02,.02,.12,.46,'nh_screen','');b.box(-.03,.03,-.02,.03,.02,.12,'nh_black','');b.box(-.1,.1,-.08,.08,0,.02,'nh_black','b');b.face([(.25,.024,.14),(-.25,.024,.14),(-.25,.024,.44),(.25,.024,.44)],'nh_scr');return b.build()
ITEMS=dict(lantern=lambda:lantern(),bay=bay,bay0=lambda:bay(0),bay2=lambda:bay(2),bench_r=bench_r,bench_b=bench_b,lowcase=lowcase,stack=stack,table=table,chair=chair,palm=palm,bigpot=bigpot,red=red,strip=strip,grass=grass,cart=cart,secpost=secpost,turnstile=turnstile,ivy=ivy,broad=broad,signpost=signpost,figure=figure,lantern_s=lambda:lantern(.80,8),board1=meshboard('board1',.54),board2=meshboard('board2',.54),board3=meshboard('board3'),board4=meshboard('board4'),vase=vase,screen=screen)
for _n,_f in list(ITEMS.items()):
    if _f.__code__.co_argcount:ITEMS[_n]=(lambda g:lambda:g())(_f)
# ------------------------------------------------------------------ parts
def mull(b,x0,x1,z0,z1,xs,zs,m='nh_steel',w=.07,d=.2,rw=.07,y=0):
    """steel window in a local wall plane (faces -y): frame, posts at xs, rails at zs, clear glass; z0 may be a function of x"""
    zb=z0 if callable(z0) else (lambda x:z0)
    for x in [x0+w/2,*xs,x1-w/2]:b.box(x-w/2,x+w/2,y-d*.6,y+d*.4,zb(x),z1,m,'tb')
    for z in zs:
        L=[x0]+[q for q in xs if zb(q)<z]+[x1]
        a=next((q for q in [x0,*xs,x1] if zb(q)<z),None);c=next((q for q in [x1,*xs[::-1],x0] if zb(q)<z),None)
        if a is not None and c is not None and c-a>.1:b.box(a,c,y-d*.3,y+d*.3,z-rw/2,z+rw/2,m,'ew')
    b.face([(x0,y+.03,zb(x0)),(x1,y+.03,zb(x1)),(x1,y+.03,z1),(x0,y+.03,z1)],'in_glass')
RI,TR=4/26,.34
def flight(b,x,y,r,W=3.15,ext=(),side=BR,z=0,top=0,cap=.05):
    """one storey of the main stair: 13 risers, landing 2 m, 13 risers. Local u = up, wall on the left at v=W, glass balustrade at v=0. Returns the nosing height as a function of u"""
    U1=12*TR;U2=U1+2.;U3=U2+12*TR
    no=lambda u:(RI+u/TR*RI if u<U1 else 13*RI if u<U2 else 14*RI+(u-U2)/TR*RI if u<U3 else 26*RI) if u>0 else RI
    with b.at(x,y,z,r):
        for i in range(26):
            u=i*TR if i<13 else U2+(i-13)*TR;e=ext[i] if i<len(ext) else 0;t=(i+1)*RI;u1=U2 if i==12 else u+TR if i<25 else u+.0
            b.face([(u,W+e,i*RI),(u,0,i*RI),(u,0,t),(u,W+e,t)],MA)
            if i<25:
                g0=u-.03;b.face([(g0,W+e,t),(g0,0,t),(u1,0,t),(u1,W+e,t)],MA);b.face([(g0,W+e,t-.035),(g0,0,t-.035),(g0,0,t),(g0,W+e,t)],MA);b.face([(u,W+e,t-.035),(u,0,t-.035),(g0,0,t-.035),(g0,W+e,t-.035)],MA)
                for g in(.035,.06):b.face([(u+g,W+e,t+.002),(u+g,0,t+.002),(u+g+.01,0,t+.002),(u+g+.01,W+e,t+.002)],'nh_groove')
            if e:F(b,[(u,W+e,i*RI if i==0 else 0),(u1,W+e,0),(u1,W+e,t),(u,W+e,t)],MA,(0,1,0))
        # balustrade
        q=.10;P=[(-.18,0.),(-.18,no(0)-.0+q-.09),(U1,no(U1-1e-6)+q),(U2,13*RI+q),(U3,26*RI+q),(U3+top,26*RI+q)]
        for (a,za),(c,zc) in zip(P[1:],P[2:]):
            if c-a<.01 or(a>U3-.01 and not top):break
            F(b,[(a,0,min(za,zc)-.9 if a>=U1 else 0),(c,0,min(za,zc)-.9 if a>=U1 else 0),(c,0,zc),(a,0,za)],side,(0,1,0));F(b,[(a,0,za),(c,0,zc),(c,-.16,zc),(a,-.16,za)],side,(0,0,1))
        F(b,[(-.18,0,0),(-.18,-.16,0),(-.18,-.16,P[1][1]),(-.18,0,P[1][1])],side,(-1,0,0));H=.92
        for (a,za),(c,zc) in zip(P[1:],P[2:]):
            if c-a<.01 or(a>U3-.01 and not top):break
            k=max(1,round((c-a)/1.4))
            for j in range(k):
                f=lambda t:(a+(c-a)*t,za+(zc-za)*t);p0,p1=f((j+.012)/k),f((j+1-.012)/k)
                for yy,nn in((-.08,1),):F(b,[(p0[0],yy,p0[1]),(p1[0],yy,p1[1]),(p1[0],yy,p1[1]+H),(p0[0],yy,p0[1]+H)],'in_glass',(0,nn,0))
            e=.03*cap/.05;y0,y1=-.08+e,-.08-e
            F(b,[(a,y0,za+H+cap),(c,y0,zc+H+cap),(c,y1,zc+H+cap),(a,y1,za+H+cap)],'nh_black',(0,0,1))
            for yy,nn in((y0,1),(y1,-1)):F(b,[(a,yy,za+H),(c,yy,zc+H),(c,yy,zc+H+cap),(a,yy,za+H+cap)],'nh_black',(0,nn,0))
            F(b,[(a,y0,za+H),(c,y0,zc+H),(c,y1,zc+H),(a,y1,za+H)],'nh_black',(0,0,-1))
        b.box(-.20,-.18,-.092,-.068,P[1][1]-.05,P[1][1]+H+cap,'nh_black','b')
        # wall rail: flat black bar on square brackets, level at both ends of a run
        for a,c in((2.3,U1+.15),(U2-.1,U3+.1)):
            za,zc=no(a)+1.0,no(min(c,U3-.001))+1.0;L=[(a-.35,za),(a,za),(c,zc),(c+.35,zc)]
            for p0,p1 in zip(L,L[1:]):b.tube((p0[0],W-.085,p0[1]),(p1[0],W-.085,p1[1]),.022,'nh_black',8)
            k=max(2,round((c-a)/1.5))
            for j in range(k+1):t=j/k;xx,zz=a+(c-a)*t,za+(zc-za)*t;b.box(xx-.012,xx+.012,W-.1,W,zz-.05,zz-.02,'nh_black','n');b.box(xx-.045,xx+.045,W-.012,W,zz-.11,zz-.0,'nh_black','n')
    return no
def arch_(b,y0=8.37,y1=9.47,r0=1.21,r1=1.65,zs=5.16):
    """the free-standing brick arch"""
    P=[(0.,0)];n=28;pts=[(-1,0,0.)]+[(-1,zs,0)]
    L=[((-r0,0),(-r1,0),0)]+[((-r0*math.cos(t),zs+r0*math.sin(t)),(-r1*math.cos(t),zs+r1*math.sin(t)),t) for t in[math.pi*i/n for i in range(n+1)]]+[((r0,0),(r1,0),0)]
    k=2.;s=0
    for (i0,o0,_),(i1,o1,_) in zip(L,L[1:]):
        si=math.dist(i0,i1);so=math.dist(o0,o1);d=(si+so)/2 if si!=so else si;w=(r1-r0)
        uv=[(0,s/k),(w/k,s/k),(w/k,(s+d)/k),(0,(s+d)/k)]
        F(b,[(i0[0],y0,i0[1]),(o0[0],y0,o0[1]),(o1[0],y0,o1[1]),(i1[0],y0,i1[1])],AR,(0,-1,0),uv);F(b,[(i0[0],y1,i0[1]),(o0[0],y1,o0[1]),(o1[0],y1,o1[1]),(i1[0],y1,i1[1])],AR,(0,1,0),uv)
        c=((i0[0]+i1[0])/2,(i0[1]+i1[1])/2);h=max(0,c[1]-zs);dd=V((c[0],0,h)).normalized();y=(y1-y0);uv=[(0,s/k),(y/k,s/k),(y/k,(s+d)/k),(0,(s+d)/k)];sm=c[1]>zs
        F(b,[(i0[0],y0,i0[1]),(i0[0],y1,i0[1]),(i1[0],y1,i1[1]),(i1[0],y0,i1[1])],AR,-dd,uv,sm);F(b,[(o0[0],y0,o0[1]),(o0[0],y1,o0[1]),(o1[0],y1,o1[1]),(o1[0],y0,o1[1])],AR,dd,uv,sm);s+=d
def endwall(b,x,r,P,openN,m=RO,door2=None):
    """end wall of the light hall, brick with sunk upright panels; P: rows (z0,z1,[(y0,y1)..])"""
    sg=1 if r==90 else -1;D=.13
    hol=[(y0,y1,z0,z1) for z0,z1,L in P for y0,y1 in L]
    yg=lambda z:lean(z)+.5;out=[(openN,0),(yg(0),0),(yg(ZL),ZL),(YK+.0,ZL),(openN,ZL)]
    FI(b,[(x,y,z) for y,z in out],m,(sg,0,0),[[(x,a,c),(x,e,c),(x,e,g),(x,a,g)] for a,e,c,g in hol])
    F(b,[(x,YK,ZL),(x,yg(ZL),ZL),(x,yg(12.4),12.4),(x,YK,12.4)],'nh_steel',(sg,0,0))
    for a,e,c,g in hol:
        q=x-sg*D;F(b,[(q,a,c),(q,e,c),(q,e,g),(q,a,g)],m,(sg,0,0));F(b,[(x,a,c),(q,a,c),(q,a,g),(x,a,g)],m,(0,1,0));F(b,[(x,e,c),(q,e,c),(q,e,g),(x,e,g)],m,(0,-1,0));F(b,[(x,a,g),(x,e,g),(q,e,g),(q,a,g)],m,(0,0,-1));F(b,[(x,a,c),(x,e,c),(q,e,c),(q,a,c)],m,(0,0,1))
        F(b,[(x-sg*.02,a+.05,c+.01),(x-sg*.02,e-.05,c+.01),(q+sg*.02,e-.05,c+.01),(q+sg*.02,a+.05,c+.01)],'nh_warm',(0,0,1))
def build():
    R=Room('lib_north_hall','北馆大厅',spawn=(0,2.4,0,0));b=B('floors')
    # ---- floors
    HZ(b,0,FL,1,(-16.6,9.4,YG-.2,2.2),(9.4,11.3,1.65,2.2),(-24,28,2.2,9.9),(20,28,9.9,22.9),(-3.77,12,9.9,17.9),(-20.6,20,18.1,22.9),(-3.77,20,17.9,18.1),(-20.6,16.2,22.9,25.6),(XE,XW,25.6,35.2),(20.2,28,22.9,34.4),(-11.9,-6.9,12.9,18.1),(-16.4,-12.,25.6,34.))
    HZ(b,Z2,CR,1,(11.95,27.4,2.15,9.38),[(4,7.43),(4,2.15),(11.95,2.15),(11.95,9.38),(2.05,9.38)],(-4,20,9.38,22.9),(20,27.4,9.38,22.9),(XE,16.2,22.9,YR),(-12,-4,18.1,22.9),(20.2,27.4,22.9,30.),(19.56,32.2,YG,2.15),(-12,-4,YG,7.43),[(-12,7.43),(-4,7.43),(-2.05,9.38),(-12,9.38)])
    HZ(b,Z3,CR,1,(28.35,32.2,12.0,16.4));R.add(b)
    # ---- ceilings
    b=B('ceilings');W='nh_white'
    HZ(b,Z1,W,-1,[(4,7.43),(2.05,9.38),(-2.05,9.38),(-3.77,7.66),(-3.77,18.1),(4,18.1)],(4,28,2.15,18.1),(-3.77,28,18.1,22.9),(-3.77,16.2,22.9,YR),(20.2,28,22.9,34.4),(-20.6,-3.77,18.1,22.9),(XE,-3.77,22.9,YR),(-20.6,XE,22.9,25.6),(-16.4,-12.,25.6,34.),(-16.6,-4,YG,9.9),(-24,-16.6,2.2,9.9),(-11.9,-6.9,12.9,18.1),(20,28,2.15,2.2))
    HZ(b,ZC,W,-1,(-12,12,YG,2.15),(-12,27.4,2.15,18.1),(-12,27.4,18.1,22.9),(XE,16.2,22.9,25.3),(20.2,27.4,22.9,30.))
    HZ(b,ZS,W,-1,(12,32.2,YG,2.15),(28.35,32.2,2.15,16.4));HZ(b,ZL,W,-1,(XE,XW,25.5,YK));HZ(b,11.4,W,-1,(XE,XW,20.,25.5))
    # the white ceiling of the light hall ends in a fascia; behind it the strip of roof lights
    F(b,[(XE,YK,ZL),(XW,YK,ZL),(XW,YK,12.4),(XE,YK,12.4)],W,(0,1,0));y1=lean(12.4)+.45
    F(b,[(XE,YK,12.41),(XW,YK,12.41),(XW,y1,12.41),(XE,y1,12.41)],'in_sky',(0,0,-1))
    n=30
    for i in range(n+1):x=XE+(XW-XE)*i/n;b.box(x-.04,x+.04,YK,y1,12.24,12.40,'nh_steel','tns')
    # seams of the ceiling panels
    for y in(27.1,28.7):F(b,[(XE,y,ZL-.003),(XW,y,ZL-.003),(XW,y+.012,ZL-.003),(XE,y+.012,ZL-.003)],'nh_groove',(0,0,-1))
    R.add(b)
    # ---- lamps in the ceilings
    b=B('lamps');inv=lambda x,y:False
    for x in(-2.61,-.87,.87,2.61):
        for y in(.85,2.5,4.12,5.76,7.38):down(b,x,y,ZC,.07)
    skip=[(15.9,20.5,22.6,35),(-17,-3.6,9.6,18.3)]
    for i in range(24):
        x=26.7-i*2.02
        for j in range(13):
            y=28.-j*2.1
            if y<2.6 or any(a<x<c and d<y<e for a,c,d,e in skip) or (abs(x)<4.4 and y<9.7) or (y>25.4 and (x<XE+.4 or x>16)) or(x<-20 and y>9.7):continue
            if abs(x+.0-20)<.55 and abs((y-9.9)%8)<.55:continue
            down(b,x,y,Z1)
    for x in(-6,-8,-10,-12,-14):
        for y in(-1.2,.9):down(b,x,y,Z1)
    for y in(24.5,26.5,28.5,30.5,32.5):
        for x in(22,24,26):
            if y>29:down(b,x,y,Z1)
    for y in(27,29,31,33):down(b,-14.2,y,Z1)
    for x in(-10.4,-8.4):down(b,x,16.5,Z1);down(b,x,14.6,Z1)
    for i in range(13):                       # light hall: three rows (photos 02, 03)
        x=XE+1.2+i*2.1
        for y in(26.9,29.2):down(b,x,y,ZL,.065)
    for i in range(10):                       # stair: pairs
        x=12.8+i*2.0
        for y in(-1.,.9):down(b,x,y,ZS,.08)
    for x in(5.7,8.2,10.7):
        for y in(-1.,.9):down(b,x,y,ZC,.085)
    for i in range(6):
        for x in(29.4,31.2):down(b,x,3.4+i*2.,ZS,.08)
    def strp(x,y,z,l=1.2,w=.16,al='x'):
        l,w=(l,w) if al=='x' else(w,l);b.face([(x-l/2,y-w/2,z-.006),(x-l/2,y+w/2,z-.006),(x+l/2,y+w/2,z-.006),(x+l/2,y-w/2,z-.006)],'nh_strip')
    for i in range(15):                       # floor 2: linear lamps (photos 01, 06, 16)
        for j in range(9):
            x,y=26-i*2.4,3.6+j*2.6
            if (abs(x)<4.9 and y<10.5) or (-12.5<x<-3.6 and 9.4<y<18.4) or x<-11 or(15.9<x<20.5 and y>22.6):continue
            strp(x,y,ZC,al='y')
    for x in(-9.6,-6.):strp(x,0.,ZC,al='y')
    for i in range(10):strp(-10+i*2.7,23.6,11.4,al='y')
    for x,y in((6.5,6.6),(16.,6.6),(24.,14.),(8.,14.),(8.,21.6),(0,21.6),(0,14.),(-8.,22.),(14.,20.4),(-7.4,3.),(24,26.)):cassette(b,x,y,Z1)
    for x,y in((13.,27.),(5.,27.),(-3.,27.),(-9.,27.),(9.,27.9),(1.,27.9)):vent(b,x,y,Z1)
    for x,y in((8.,6.),(16.,6.),(0,14.),(12.6,14.),(20.,14.2),(-7.5,6.)):cassette(b,x,y,ZC)
    for x,y in((2,12.5),(6,12.5),(10,20),(-1,20),(18,20.5),(22,8),(14,8),(9,4.4)):disc(b,x,y,Z1-.03,.055,'nh_plate',10);b.lathe([(.055,Z1-.03),(.06,Z1)],'nh_plate',10,x,y)   # smoke detectors
    R.add(b)
    # ---- bands and glass round the hall
    b=B('hallring');gw=0
    for (p,q),nn in zip(zip(HP,HP[1:]),((1,0),(.7071,-.7071),(0,-1),(-.7071,-.7071),(-1,0))):
        bandface(b,p,q,Z1,ZB,nn);p,q=V(p),V(q);d=q-p;L=d.length;d/=L;N=V(nn);k=max(1,round(L/1.15));P=lambda s,z,o=0.:(*(p+d*s+N*o),z)
        F(b,[P(0,ZB),P(L,ZB),P(L,ZB,-.22),P(0,ZB,-.22)],'nh_band',(0,0,1));F(b,[P(0,ZB,-.22),P(L,ZB,-.22),P(L,Z2,-.22),P(0,Z2,-.22)],'nh_band',(-N.x,-N.y,0))
        for o,sgn in((-.10,1),):F(b,[P(0,ZB,o),P(L,ZB,o),P(L,ZC,o),P(0,ZC,o)],'in_glass',(N.x*sgn,N.y*sgn,0))
        for i in range(k+1):
            s=L*i/k;s0,s1=max(0,s-.009),min(L,s+.009);F(b,[P(s0,ZB,-.085),P(s1,ZB,-.085),P(s1,ZC,-.085),P(s0,ZC,-.085)],'nh_joint',(*N,0));F(b,[P(s0,ZB,-.115),P(s1,ZB,-.115),P(s1,ZC,-.115),P(s0,ZC,-.115)],'nh_joint',(-N.x,-N.y,0))
        F(b,[P(0,ZC-.018,-.082),P(L,ZC-.018,-.082),P(L,ZC,-.082),P(0,ZC,-.082)],'nh_joint',(*N,0));F(b,[P(0,ZB,-.082),P(L,ZB,-.082),P(L,ZB+.014,-.082),P(0,ZB+.014,-.082)],'nh_joint',(*N,0))
        W8=8.;a=0.
        while a<L-1e-6:                       # frosted skyline, 8 m a tile
            t=min(L-a,W8-(gw%W8));u=(gw%W8)/W8;uv=[(u,0),(u+t/W8,0),(u+t/W8,1),(u,1)];F(b,[P(a,5.15,-.082),P(a+t,5.15,-.082),P(a+t,6.15,-.082),P(a,6.15,-.082)],S_+'skyline',(*N,0),uv);a+=t;gw+=t
    arch_(b);R.add(b)
    # ---- brick: hall piers, columns, walls of floor 1
    b=B('brick1')
    b.box(3.77,4.60,7.7,10.3,0,Z1,BR,'tb');b.box(-4.56,-3.77,7.7,9.9,0,Z1,BR,'tbn');WL(b,-3.77,9.9,90,8.2,0,Z1,BR)                # piers left and right of the arch; the left one runs on to axis G
    for s in(1,-1):                           # stone benches beside the piers (photo 01), planters between piers and arch
        x0,x1=sorted((s*(4.60 if s>0 else 4.56),s*6.3));b.box(x0,x1,7.75,8.25,0,.60,BR,'tb'+('w' if s>0 else 'e'));b.box(x0,x1+(.03 if s>0 else 0),7.70,8.29,.60,.67,MA,'w' if s>0 else 'e')
        x0,x1=sorted((s*1.65,s*3.77));b.box(x0,x1,8.55,9.25,0,.36,BR,'tbew');b.box(x0,x1,8.52,9.28,.36,.42,MA,'ewb');b.box(x0+.02,x1-.02,8.62,9.18,.36,.43,'nh_soil','bnsew')
    for x,y in((20,9.9),(12,9.9),(20,17.9),(12,17.9),(4,17.9)):column(b,x,y,0,Z1)
    for x in(12,4,-4):
        column(b,x,25.9,0,Z1,.85,.85)
        b.box(x-.36,x+.36,26.325,26.345,.55,2.45,WO,'s');F(b,[(x-.33,26.348,.58),(x+.33,26.348,.58),(x+.33,26.348,2.42),(x-.33,26.348,2.42)],FE,(0,1,0))   # grey felt boards
    column(b,4,-2.0,0,ZC,.9,.6);column(b,4,1.9,0,ZC,.8,.5);column(b,-4,-2.0,0,ZC,.9,.6);column(b,-4,1.9,0,ZC,.8,.5)
    for x in(12,20,28):column(b,x,-1.98,0,ZS,.9,.56)
    # wall on axis J over the foot of the stair, open below up to x=11.3
    WL(b,30.2 if 0 else 28.35,1.65,180,24.35,ZS-.0,ZS,BR) if 0 else None
    F(b,[(4,1.65,Z1),(12,1.65,Z1),(12,1.65,ZC),(4,1.65,ZC)],BR,(0,-1,0));F(b,[(12,1.65,0),(19.56,1.65,0),(19.56,1.65,ZS),(12,1.65,ZS)],BR,(0,-1,0));F(b,[(11.3,1.65,0),(12,1.65,0),(12,1.65,Z1),(11.3,1.65,Z1)],BR,(0,-1,0))
    F(b,[(4,1.65,Z1),(11.3,1.65,Z1),(11.3,2.15,Z1),(4,2.15,Z1)],BR,(0,0,-1));F(b,[(4,2.15,Z2),(19.56,2.15,Z2),(19.56,2.15,ZC),(4,2.15,ZC)],'nh_white',(0,1,0));F(b,[(4,1.65,Z1),(4,2.15,Z1),(4,2.15,ZC),(4,1.65,ZC)],BR,(-1,0,0))
    F(b,[(19.56,1.65,Z2),(19.56,2.15,Z2),(19.56,2.15,ZS),(19.56,1.65,ZS)],BR,(1,0,0));F(b,[(11.3,1.65,0),(11.3,2.15,0),(11.3,2.15,Z1),(11.3,1.65,Z1)],BR,(-1,0,0))
    F(b,[(11.3,2.15,0),(28,2.15,0),(28,2.15,Z1),(11.3,2.15,Z1)],BR,(0,1,0))
    F(b,[(12,YG,ZC),(12,1.65,ZC),(12,1.65,ZS),(12,YG,ZS)],'nh_white',(1,0,0))
    # posts at the foot of the stair with the lantern and the red plant (photo 04), low wall and planter towards the hall (photo 11)
    b.box(9.74+.6,9.74+1.2,1.60,2.62,0,1.0,BR,'tbe');b.box(9.70+.6,9.74+1.22,1.57,2.66,1.0,1.06,MA,'b');b.box(10.94,11.3,1.62,2.45,0,1.60,BR,'tbe');b.box(10.90,11.3,1.58,2.49,1.60,1.66,MA,'be')
    b.box(4.4,6.3,1.72,2.12,0,.90,BR,'tbw');b.box(4.4,6.34,1.68,2.16,.90,.96,MA,'w')
    b.box(3.75,4.25,-1.68,1.65,0,.62,BR,'tbns');b.box(3.72,4.28,-1.68,1.65,.62,.67,MA,'nsb');b.box(3.80,4.20,-1.66,1.63,.6,.675,'nh_soil','bnsew')
    b.box(10.46,10.82,1.94,2.30,1.06,1.20,MA,'b')
    # west side: thick wall of the screen, service desk wall, passage to the west section
    F(b,[(27.2,3.3,0),(27.2,10.1,0),(27.2,10.1,Z1),(27.2,3.3,Z1)],BR,(-1,0,0));F(b,[(27.2,10.1,0),(28,10.1,0),(28,10.1,Z1),(27.2,10.1,Z1)],BR,(0,1,0));F(b,[(27.2,3.3,0),(28,3.3,0),(28,3.3,Z1),(27.2,3.3,Z1)],BR,(0,-1,0))
    F(b,[(28,2.15,0),(28,3.3,0),(28,3.3,Z1),(28,2.15,Z1)],BR,(-1,0,0));F(b,[(28,10.1,0),(28,34.4,0),(28,34.4,Z1),(28,10.1,Z1)],BR,(-1,0,0))
    for y in(11.4,21.9):door(b,28,y,-90,.95,2.15,DW)
    door(b,28,27.4,-90,.9,2.15,DW,0,2);door(b,28,2.75,-90,.85,2.15,'nh_dim')
    F(b,[(20.2,34.4,2.5),(28,34.4,2.5),(28,34.4,Z1),(20.2,34.4,Z1)],BR,(0,-1,0));F(b,[(20.2,34.4,0),(21.3,34.4,0),(21.3,34.4,2.5),(20.2,34.4,2.5)],BR,(0,-1,0));F(b,[(26.7,34.4,0),(28,34.4,0),(28,34.4,2.5),(26.7,34.4,2.5)],BR,(0,-1,0))
    # west core: lift and stair (its south-east face is the end wall of the light hall)
    F(b,[(20.2,22.9,0),(20.2,34.4,0),(20.2,34.4,Z1),(20.2,22.9,Z1)],BR,(1,0,0));F(b,[(16.2,22.9,0),(20.2,22.9,0),(20.2,22.9,Z1),(16.2,22.9,Z1)],BR,(0,-1,0));F(b,[(16.2,22.9,0),(16.2,25.5,0),(16.2,25.5,Z1),(16.2,22.9,Z1)],RO,(-1,0,0))
    door(b,20.2,27.,90,.9,2.15,DW,0,2)
    with b.at(20.2,24.3,0,90):b.box(-.62,.62,-.03,0,0,2.22,'nh_metal','nb');[b.face([(a,-.034,0),(a+.54,-.034,0),(a+.54,-.034,2.12),(a,-.034,2.12)],'nh_grey') for a in(-.55,.01)];b.box(.8,.9,-.015,0,1.05,1.3,'nh_metal','n')
    # east core: lilac-grey wall behind the exhibition (photo 01), lift lobby [plan], corridor, south faces
    F(b,[(-24,9.9,0),(-4.56,9.9,0),(-4.56,9.9,Z1),(-24,9.9,Z1)],'nh_lilac',(0,-1,0));b.box(-16.8,-4.6,9.875,9.9,2.92,2.95,'nh_white','ns')
    WL(b,-3.77,18.1,180,3.13,0,Z1,BR);WL(b,-11.9,18.1,180,8.7,0,Z1,BR);FI(b,[(-3.77,17.9,0),(-3.77,18.1,0),(-3.77,18.1,Z1),(-3.77,17.9,Z1)],BR,(1,0,0))
    F(b,[(-6.9,18.1,0),(-6.9,12.9,0),(-6.9,12.9,Z1),(-6.9,18.1,Z1)],BR,(-1,0,0));F(b,[(-11.9,18.1,0),(-11.9,12.9,0),(-11.9,12.9,Z1),(-11.9,18.1,Z1)],BR,(1,0,0));F(b,[(-11.9,12.9,0),(-6.9,12.9,0),(-6.9,12.9,Z1),(-11.9,12.9,Z1)],BR,(0,1,0))
    for x in(-10.7,-8.1):
        with b.at(x,12.9,0,180):b.box(-.72,.72,-.04,0,0,2.3,'nh_metal','nb');[b.face([(a,-.044,0),(a+.6,-.044,0),(a+.6,-.044,2.15),(a,-.044,2.15)],'nh_grey') for a in(-.605,.005)];b.box(-.18,.18,-.03,0,2.42,2.54,'nh_black','n')
    b.box(-9.46,-9.34,12.9,12.93,1.05,1.32,'nh_metal','n');door(b,-11.9,16.6,90,.8,2.15,DW,0,2);door(b,-5.3,18.1,180,.9,2.15,DW);door(b,-17.8,18.1,180,.8,2.15,'nh_bronze',0,2)
    F(b,[(-20.6,18.1,0),(-20.6,25.6,0),(-20.6,25.6,Z1),(-20.6,18.1,Z1)],BR,(1,0,0));door(b,-20.6,20.,90,.85,2.15,DW,0,2)
    F(b,[(-20.6,25.6,0),(-16.4,25.6,0),(-16.4,25.6,Z1),(-20.6,25.6,Z1)],BR,(0,-1,0));F(b,[(-16.4,25.6,0),(-16.4,34,0),(-16.4,34,Z1),(-16.4,25.6,Z1)],BR,(1,0,0));F(b,[(-12.,25.6,0),(-12.,34,0),(-12.,34,Z1),(-12.,25.6,Z1)],BR,(-1,0,0));F(b,[(-16.4,34,0),(-12.,34,0),(-12.,34,Z1),(-16.4,34,Z1)],BR,(0,-1,0));F(b,[(-12.,25.6,0),(XE,25.6,0),(XE,25.6,Z1),(-12.,25.6,Z1)],BR,(0,-1,0))
    for y in(27.4,30.2,32.6):door(b,-16.4,y,90,.9,2.15,DW)
    door(b,-14.2,34,0,.9,2.15,DW,0,2)
    # north-east: wall on axis J, chamfered corner, east windows
    b.box(-16.6,-12.,1.75,2.2,0,Z1,BR,'tb');F(b,[(-19.2,2.2,0),(-16.6,2.2,0),(-16.6,2.2,Z1),(-19.2,2.2,Z1)],BR,(0,1,0));F(b,[(-20.4,3.4,0),(-19.2,2.2,0),(-19.2,2.2,Z1),(-20.4,3.4,Z1)],BR,(1,1,0));F(b,[(-20.4,3.4,0),(-20.4,7.8,0),(-20.4,7.8,Z1),(-20.4,3.4,Z1)],BR,(1,0,0));F(b,[(-24,7.8,0),(-20.4,7.8,0),(-20.4,7.8,Z1),(-24,7.8,Z1)],BR,(0,1,0))
    F(b,[(-24,7.8,0),(-24,9.9,0),(-24,9.9,Z1),(-24,7.8,Z1)],'nh_white',(1,0,0));column(b,-12,-2.,0,Z1,.8,.6)
    R.add(b)
    # ---- service desk (photo 17) and the screen on the west wall (photo 07)
    b=B('desk');yc=16.65;X=28.
    for i in range(14):y=yc-4.48+8.96*i/13;b.box(X-.34,X,y-.02,y+.02,.0,2.86,WO,'be')
    for i in range(6):z=.62+i*.45;b.box(X-.34,X,yc-4.5,yc+4.5,z-.02,z+.02,WO if i==5 else 'nh_white' if i>1 else WO,'e')
    F(b,[(X-.02,yc-4.5,0),(X-.02,yc+4.5,0),(X-.02,yc+4.5,2.86),(X-.02,yc-4.5,2.86)],'nh_white',(-1,0,0));b.box(X-.36,X-.02,yc-4.5,yc+4.5,0,.6,WO,'be')
    bb=(yc-4.0,yc+1.95);b.box(X-.52,X-.34,bb[0],bb[1],2.38,2.90,'nh_box','e');rr=random.Random(3)
    F(b,[(X-.526,bb[1],2.38),(X-.526,bb[0],2.38),(X-.526,bb[0],2.9),(X-.526,bb[1],2.9)],S_+'desk',(-1,0,0),None) if 0 else b.face([(X-.526,bb[1],2.38),(X-.526,bb[0],2.38),(X-.526,bb[0],2.9),(X-.526,bb[1],2.9)][::1],S_+'desk',[(0,0),(1,0),(1,1),(0,1)])
    b.push(Matrix.Translation((X-.03,yc,0))@Matrix.Rotation(math.radians(-90),4,'Z'))
    for i in range(13):
        for k in range(4):
            if rr.random()<.45:a=-4.44+8.96*i/13;books(b,a,a+.3+rr.random()*.3,-.28,-.06,1.09+k*.45-.45+.02,.3,rr,.9,3)
    b.pop()
    cx=X-2.75;y0,y1=yc-5.1,yc+4.7                                  # counter of three stepped layers with light in the joints
    for i in range(3):o=.10*(2-i);b.box(cx-.30-o,cx+.35,y0-.1*(2-i)*.5,y1+.05*(2-i),.10+i*.32,.10+i*.32+.25,WO,'be');b.box(cx-.24,cx+.3,y0+.03,y1-.03,.35+i*.32,.42+i*.32,'nh_warm','tbe') if i<2 else None
    b.box(cx-.26,cx+.3,y0,y1,0,.10,'nh_black','tb');b.box(cx-.22,cx+.35,y0+.02,y1-.02,.99,1.03,'nh_black','b');b.box(cx-.40,cx+.40,y1-2.6,y1+.06,1.03,1.24,WO,'b');b.box(cx-.58,cx+.36,yc-.45,yc+.5,.02,1.16,WO,'b')
    F(b,[(cx+.35,y0,0),(cx+.35,y1,0),(cx+.35,y1,1.03),(cx+.35,y0,1.03)],WO,(1,0,0))
    X=27.2;b.box(X-.10,X,3.75,9.65,1.62,3.06,'nh_black','e');b.face([(X-.104,9.6,1.67),(X-.104,3.8,1.67),(X-.104,3.8,3.01),(X-.104,9.6,3.01)],S_+'screen',[(0,0),(1,0),(1,1),(0,1)])
    for a,c in((3.6,6.2),(7.,9.8)):                                 # white radiators below it
        b.box(X-.14,X-.02,a,c,.12,1.02,'nh_plate','e');n=int((c-a)/.1)
        for i in range(n):y=a+(c-a)*(i+.5)/n;b.box(X-.165,X-.14,y-.022,y+.022,.14,1.0,'nh_plate','etb')
    R.add(b)
    R.put('ivy',cx-.02,18.6,1.03,30)
    for y,s in((13.2,.0),(14.9,.0),(17.9,.0),(19.4,0)):R.put('screen',cx+.05,y,1.03,-90 if 0 else 90)
    # ---- opening to the basement reading room (axes 6-7, G-H) with a glass rail
    b=B('void');x0,x1,y0,y1=12.4,19.6,10.3,17.5;zb=-4.15
    for a,c,d,e,n in((12.,20.,9.9,y0,0),(12.,20.,y1,17.9,0),(12.,x0,y0,y1,0),(x1,20.,y0,y1,0)):HZ(b,0,FL,1,(a,c,d,e))
    for p,q,n in(((x0,y0),(x1,y0),(0,1)),((x1,y0),(x1,y1),(-1,0)),((x1,y1),(x0,y1),(0,-1)),((x0,y1),(x0,y0),(1,0))):
        bandface(b,p,q,-.85,0,n,False);p,q=V(p),V(q);d=(q-p).normalized();L=(q-p).length;N=V(n)
        P=lambda s,z,o=0.:(*(p+d*s-N*o),z)
        if n==(1,0):continue
        for i in range(6):
            a,c=L*i/6+.01,L*(i+1)/6-.01
            for o,g in((.057,1),):F(b,[P(a,.03,o),P(c,.03,o),P(c,1.08,o),P(a,1.08,o)],'in_glass',(N.x*g,N.y*g,0))
        c=(p+q)/2;w=(abs(q.x-p.x)/2,abs(q.y-p.y)/2);o=c-N*.057;b.box(o.x-max(w[0],.03),o.x+max(w[0],.03),o.y-max(w[1],.03),o.y+max(w[1],.03),1.08,1.12,'nh_black','');b.box(o.x-max(w[0],.025),o.x+max(w[0],.025),o.y-max(w[1],.025),o.y+max(w[1],.025),0,.04,'nh_metal','b')
    NI=[(16.05,16.6),(16.9,17.4),(14.95,15.75),(13.26,14.0),(12.46,13.0),(11.5,12.2)];OP=[(14.3,14.8),(10.72,11.15)]
    for x,sg,L in((11.7,-1,NI+OP),(12.3,1,OP)):
        FI(b,[(x,10.3,0),(x,17.5,0),(x,17.5,Z1),(x,10.3,Z1)],BR,(sg,0,0),[[(x,a,1.37),(x,c,1.37),(x,c,3.12),(x,a,3.12)] for a,c in L])
    for a,c in NI:F(b,[(11.84,a,1.37),(11.84,c,1.37),(11.84,c,3.12),(11.84,a,3.12)],BR,(-1,0,0))
    for L,x1 in((NI,11.84),(OP,12.3)):
        for a,c in L:
            for q,n in(([(a,1.37),(a,3.12)],(0,1,0)),([(c,1.37),(c,3.12)],(0,-1,0)),([(a,1.37),(c,1.37)],(0,0,1)),([(a,3.12),(c,3.12)],(0,0,-1))):F(b,[(11.7,*q[0]),(11.7,*q[1]),(x1,*q[1]),(x1,*q[0])],BR,n)
    X0,X1,Y0,Y1=8.6,23.4,6.6,21.2;HZ(b,zb,CR,1,(X0,X1,Y0,Y1));z=-.85
    HZ(b,z,'nh_white',-1,(X0,X1,Y0,y0),(X0,X1,y1,Y1),(X0,x0,y0,y1),(x1,X1,y0,y1))
    for p in(((X0,Y0),(X1,Y0),(0,1)),((X1,Y0),(X1,Y1),(-1,0)),((X1,Y1),(X0,Y1),(0,-1)),((X0,Y1),(X0,Y0),(1,0))):F(b,[(*p[0],zb),(*p[1],zb),(*p[1],z),(*p[0],z)],BR,(*p[2],0))
    for x in(12,20):
        for y in(9.9,17.9):column(b,x,y,zb,z)
    for x in(10.3,16.,21.7):
        for y in(8.4,19.4):b.face([(x-.6,y-.08,z-.006),(x-.6,y+.08,z-.006),(x+.6,y+.08,z-.006),(x+.6,y-.08,z-.006)],'nh_strip')
    R.add(b)
    for x in(13.9,16.,18.1):
        for y in(12.2,15.4):
            R.put('table',x,y,zb)
            for s in(-1,1):
                for d in(-.72,0,.72):R.put('chair',x+s*.78,y+d,zb,90*s)
    # ---- north front: doors, windows, piers outside, sky
    b=B('north');S='nh_steel';FD='nh_black'
    b.box(-3.55,3.55,YG-.35,.08,2.92,3.32,FD,'t');HZ(b,3.325,'nh_white',1,(-3.55,3.55,YG-.1,.08));HZ(b,2.915,'nh_metal',-1,(-3.5,3.5,YG-.3,.06))
    for s in(-1,1):
        b.box(min(s*3.55,s*3.43),max(s*3.55,s*3.43),-.06,.08,0,2.92,FD,'tb');b.box(min(s*1.36,s*1.46),max(s*1.36,s*1.46),-.06,.08,0,2.92,FD,'tb');b.box(min(s*3.55,s*3.43),max(s*3.55,s*3.43),YG-.1,YG+.02,0,2.92,FD,'tb');b.box(min(s*1.36,s*1.46),max(s*1.36,s*1.46),YG-.1,YG+.02,0,2.92,FD,'tb')
        F(b,[(s*3.5,YG,0),(s*3.5,0,0),(s*3.5,0,2.92),(s*3.5,YG,2.92)],'in_glass',(-s,0,0));exitsign(b,s*2.4,.12,3.12,180,0,False)
        for y in(0.,YG-.05):                                         # pairs of glass doors at both sides
            a,c=sorted((s*1.46,s*3.43));m=(a+c)/2;b.box(a,c,y-.04,y+.04,2.35,2.45,FD,'ew')
            for p,q in((a,m),(m,c)):
                b.box(p+.01,p+.07,y-.025,y+.025,.02,2.35,FD,'tb');b.box(q-.07,q-.01,y-.025,y+.025,.02,2.35,FD,'tb');b.box(p+.07,q-.07,y-.025,y+.025,.02,.14,FD,'ew');b.box(p+.07,q-.07,y-.025,y+.025,2.24,2.35,FD,'ew')
            for d,g in((0,1),):F(b,[(a,y+d,.05),(c,y+d,.05),(c,y+d,2.9),(a,y+d,2.9)],'in_glass',(0,g,0))
            for q in(-.10,.10):b.box(m+q-.015,m+q+.015,y+.03,y+.06,.75,1.55,'nh_metal','')
    cy=-1.13;rr=1.33                                                # revolving door
    for t0,t1 in((-52,52),(128,232)):
        for j in range(8):
            a,c=[math.radians(t0+(t1-t0)*q/8) for q in(j,j+1)];p,q=[(rr*math.cos(t),cy+rr*math.sin(t)) for t in(a,c)];F(b,[(*p,.05),(*q,.05),(*q,2.4),(*p,2.4)],'in_glass',(p[0],p[1]-cy,0))
        for t in(t0,(t0+t1)/2,t1):t=math.radians(t);x,y=rr*math.cos(t),cy+rr*math.sin(t);b.box(x-.03,x+.03,y-.03,y+.03,0,2.4,FD,'tb')
    n=32
    for i in range(n):
        a,c=[2*math.pi*q/n for q in(i,i+1)];p,q=[((rr+.05)*math.cos(t),cy+(rr+.05)*math.sin(t)) for t in(a,c)];F(b,[(*p,2.4),(*q,2.4),(*q,2.92),(*p,2.92)],'nh_bronze',(p[0],p[1]-cy,0),None,True)
    disc(b,0,cy,2.4,rr+.05,'nh_dim',24)
    for i in range(3):
        t=math.radians(25+i*120);d=V((math.cos(t),math.sin(t),0));e=V((-d.y,d.x,0));c=V((0,cy,0))
        for g in(1,):F(b,[c+d*.05+e*0*g+V((0,0,.08)),c+d*1.24+e*0*g+V((0,0,.08)),c+d*1.24+e*0*g+V((0,0,2.36)),c+d*.05+e*0*g+V((0,0,2.36))],'in_glass',e*g)
        for r_ in(.04,1.24):b.tube(c+d*r_+V((0,0,.03)),c+d*r_+V((0,0,2.38)),.028,FD,6)
        for z in(.08,1.05,2.32):b.tube(c+d*.04+V((0,0,z)),c+d*1.24+V((0,0,z)),.022,FD,6)
    with b.at(0,YG,0,180):                                          # seven lights over the doors (photo 13)
        mull(b,-3.55,3.55,3.33,ZC,[-3.55+7.1*i/7 for i in range(1,7)],(3.38,4.35,5.35,6.55,7.55),S,.06,.16)
    def nwin(x0,x1,z0,z1,k,zs):
        with b.at(0,YG,0,180):mull(b,-x1,-x0,(lambda x:z0(-x)) if callable(z0) else z0,z1,[-x1+(x1-x0)*i/k for i in range(1,k)],zs,S,.09,.44,.08)
    RZ=(.95,2.6,4.15,5.8,7.55,9.3,11.0)
    nwin(4.45,9.2,0,ZC,4,RZ[:5])
    fx=9.4;sil=lambda x:max(0,min(Z2+.10,(x-fx)/TR*RI+.254 if x<fx+4.08 else 2.1 if x<fx+6.08 else 2.254+(x-fx-6.08)/TR*RI)) if x>fx else 0
    nwin(9.2,11.55,sil,ZC,2,RZ[:5]);nwin(12.45,19.55,sil,ZS,5,RZ);nwin(20.45,27.55,lambda x:Z2,ZS,6,(4.15,5.8,7.55,9.3,11.0));nwin(28.45,32.2,lambda x:Z2,ZS,3,(4.15,5.8,7.55,9.3,11.0))
    # sloping stone sill between balustrade and window, and the wall under it
    Q_=[(9.4,.16),(9.4+4.08,2.1),(9.4+6.08,2.1),(9.4+10.16,4.1)]
    for (a,za),(c,zc) in zip(Q_,Q_[1:]):F(b,[(a,-1.66,za),(c,-1.66,zc),(c,YG,zc),(a,YG,za)],MA,(0,0,1))
    F(b,[(9.22,-1.66,0),(9.22,YG,0),(9.22,YG,.16),(9.22,-1.66,.16)],MA,(-1,0,0));F(b,[(9.22,-1.66,.16),(9.4,-1.66,.16),(9.4,YG,.16),(9.22,YG,.16)],MA,(0,0,1))
    for x in(13.7,16.,18.):a,c=x-.75,x+.75;f=lambda q:sil(q);F(b,[(a,-1.70,f(a)+.02),(c,-1.70,f(c)+.02),(c,-1.95,f(c)+.30),(a,-1.95,f(a)+.30)],'nh_plate',(0,1,.8));F(b,[(a,-1.95,f(a)+.30),(c,-1.95,f(c)+.30),(c,YG+.1,f(c)+.30),(a,YG+.1,f(a)+.30)],'nh_plate',(0,0,1))   # convector covers (photo 04)
    # east part of the front: exhibition
    nwin(-11.6,-4.45,0,Z1,6,(.95,2.5));nwin(-16.6,-12.4,0,Z1,4,(.95,2.5));nwin(-12,-4.45,Z2,ZC,6,(4.95,6.4))
    with b.at(-16.6,0,0,90):mull(b,YG,1.75,0,Z1,[-1.,.4],(.95,2.5),S,.09,.3)
    with b.at(4.,0,0,-90):pass
    # brick piers of the outer screen and the sky behind them
    for x,w in((31.1,.3),(29.7,.3),(28,.75),(26.1,.75),(23,.3),(21.7,.3),(20,.75),(18.1,.75),(16.4,.3),(15.,.3),(12,.75),(10.1,.75),(7.06,.3),(5.7,.3),(4,.75),(-4,.75),(-5.6,.3),(-7.,.3),(-8.5,.3),(-10.1,.75),(-12,.75)):b.box(x-w/2,x+w/2,-3.75,-3.4,0,ZS+.4,BR,'tb')
    for z in(3.65,7.65):
        for a,c in((4,33.5),(-12.4,-4)):b.box(a,c,-3.75,-3.4,z,z+.38,BR,'ew')
    HZ(b,-.05,'g_brick_red',1,(-20,36,-9,YG-.2));HZ(b,14,'in_sky',-1,(-20,36,-9,YG));F(b,[(-20,-9,-.05),(36,-9,-.05),(36,-9,14),(-20,-9,14)],'in_sky',(0,1,0));F(b,[(-20,-9,-.05),(-20,YG,-.05),(-20,YG,14),(-20,-9,14)],'in_sky',(1,0,0));F(b,[(36,-9,-.05),(36,18,-.05),(36,18,14),(36,-9,14)],'in_sky',(-1,0,0))
    for a,c,h in((-20,-9,1.7),(-9,-3.2,2.4),(3.4,12,2.2),(12,24,1.8),(24,36,2.6)):b.box(a,c,-7.6,-7.0,-.05,min(h,1.1),'nh_hedge','bn')
    T4=[(0,0),(1,0),(1,1),(0,1)]
    b.face([(16,-8.6,-.1),(-20,-8.6,-.1),(-20,-8.6,11.9),(16,-8.6,11.9)],S_+'trees',T4);b.face([(36,-8.6,-.1),(16,-8.6,-.1),(16,-8.6,11.9),(36,-8.6,11.9)],S_+'trees',[(.556,0),(0,0),(0,1),(.556,1)])
    b.face([(35.6,-8.5,2.6),(35.6,18,2.6),(35.6,18,13.8),(35.6,-8.5,13.8)][::-1],S_+'trees',[(0,1),(.8,1),(.8,0),(0,0)])
    R.add(b)
    # ---- main stair, second flight, landing of floor 2
    b=B('stairs');flight(b,9.4,-1.5,0,3.15,(1.40,1.02,.52),BR,0,0,.028);W2=3.15
    with b.at(0,0,Z2):flight(b,31.5,2.05,90,3.15,(),MA,0,4.1)
    F(b,[(28.35,2.15,Z2),(28.35,16.4,Z2),(28.35,16.4,ZS),(28.35,2.15,ZS)],BR,(1,0,0));F(b,[(28.35,16.4,Z3),(32.2,16.4,Z3),(32.2,16.4,ZS),(28.35,16.4,ZS)],BR,(0,-1,0));door(b,30.2,16.4,0,.9,2.15,DW,Z3,2)
    for (a,za),(c,zc) in zip([(2.05,4.16),(6.13,6.1),(8.13,6.1),(12.21,8.1)],[(6.13,6.1),(8.13,6.1),(12.21,8.1)]):F(b,[(31.66,a,za),(31.66,c,zc),(32.2,c,zc),(32.2,a,za)],MA,(0,0,1))
    F(b,[(31.66,2.05,Z2),(32.2,2.05,Z2),(32.2,2.05,4.16),(31.66,2.05,4.16)],MA,(0,-1,0));F(b,[(31.66,12.21,8.1),(31.66,16.35,8.1),(32.2,16.35,8.1),(32.2,12.21,8.1)],MA,(0,0,1))
    s2=lambda y:Z2 if y<2.05 else 4.16+(y-2.05)*.4755 if y<6.13 else 6.1 if y<8.13 else 6.1+(y-8.13)*.49 if y<12.21 else 8.1
    def wwin(y0,y1,k):
        with b.at(32.2,0,0,-90):mull(b,-y1,-y0,lambda x:s2(-x),ZS,[-y1+(y1-y0)*i/k for i in range(1,k)],(4.95,6.4,7.3,8.3,9.6,10.9),'nh_steel',.09,.30,.08)
    wwin(YG,1.3,3);wwin(2.5,9.,5);wwin(10.2,16.4,4)
    for y in(1.9,9.6):b.box(31.70,32.2,y-.6,y+.6,Z2,ZS,BR,'tb')
    for y,w in((-1.1,.3),(.2,.3),(1.9,.75),(3.7,.75),(5.2,.3),(6.8,.3),(8.2,.3),(9.9,.75),(12.,.75),(14.,.3)):b.box(33.4,33.75,y-w/2,y+w/2,Z2-.5,ZS+.4,BR,'tb')
    F(b,[(32.3,YG,Z2-.6),(36,YG,Z2-.6),(36,18,Z2-.6),(32.3,18,Z2-.6)],'nh_concrete',(0,0,1));HZ(b,14,'in_sky',-1,(32.2,36,YG,18));F(b,[(32.2,18,3),(36,18,3),(36,18,14),(32.2,18,14)],'in_sky',(0,-1,0))
    exitsign(b,14.6,1.62,3.2,0,0,False);exitsign(b,28.375,12.26,8.66,90,0,False);b.box(28.35,28.40,12.47,12.58,9.60,9.80,'nh_metal','w');b.box(28.40,28.41,12.49,12.56,9.68,9.78,'nh_black','w')
    b.box(15.4,15.52,1.62,1.65,4.2,4.42,'nh_metal','n')
    # glass partition between landing and floor 2, with a 3 m opening
    F(b,[(19.56,2.15,3.9),(28.35,2.15,3.9),(28.35,2.15,3.99),(19.56,2.15,3.99)],'nh_band',(0,1,0)) if 0 else None
    WX=(26.1,27.3,Z2+.85,Z2+2.95)
    for y,n in((2.10,-1),(2.20,1)):FI(b,[(24.6,y,Z2),(28.35 if n<0 else 27.4,y,Z2),(28.35 if n<0 else 27.4,y,ZC),(24.6,y,ZC)],BR,(0,n,0),[[(WX[0],y,WX[2]),(WX[1],y,WX[2]),(WX[1],y,WX[3]),(WX[0],y,WX[3])]])
    F(b,[(28.35,2.10,Z2),(28.35,2.15,Z2),(28.35,2.15,ZC),(28.35,2.10,ZC)],BR,(1,0,0));F(b,[(24.6,2.10,Z2),(24.6,2.20,Z2),(24.6,2.20,6.5),(24.6,2.10,6.5)],BR,(-1,0,0))
    with b.at(0,2.15,0,0):mull(b,WX[0],WX[1],WX[2],WX[3],[],(WX[2]+.04,WX[2]+1.4,WX[3]-.04),'nh_black',.07,.13,.07)
    for a,c in((19.8,21.6),):
        with b.at(0,2.15,0,0):mull(b,a,c,Z2,ZC,[(a+c)/2],(4.08,6.5,7.55),'nh_black',.05,.08,.05)
    b.box(21.6,24.6,2.1,2.2,6.5,ZC,'nh_white','ewt');F(b,[(19.56,2.15,ZC),(28.35,2.15,ZC),(28.35,2.15,ZS),(19.56,2.15,ZS)],BR,(0,-1,0));F(b,[(24.6,2.10,ZC),(28.35,2.10,ZC),(28.35,2.15,ZC),(24.6,2.15,ZC)],BR,(0,0,1))
    R.add(b)
    # ---- floor 2: walls, columns, edge, floor 3 above it
    b=B('floor2')
    F(b,[(27.4,2.15,Z2),(27.4,30,Z2),(27.4,30,ZC),(27.4,2.15,ZC)],'nh_white',(-1,0,0));F(b,[(20.2,30,Z2),(27.4,30,Z2),(27.4,30,ZC),(20.2,30,ZC)],BR,(0,-1,0));door(b,23.8,30,0,.95,2.15,DW,Z2,3)
    for y in(13.2,19.):door(b,27.4,y,-90,.9,2.15,DW,Z2)
    F(b,[(20.2,22.9,Z2),(20.2,30,Z2),(20.2,30,ZC),(20.2,22.9,ZC)],BR,(1,0,0));F(b,[(16.2,22.9,Z2),(20.2,22.9,Z2),(20.2,22.9,ZC),(16.2,22.9,ZC)],BR,(0,-1,0));door(b,20.2,27.,90,.9,2.15,DW,Z2,2);F(b,[(16.2,22.9,Z2),(16.2,25.5,Z2),(16.2,25.5,ZL),(16.2,22.9,ZL)],RO,(-1,0,0))
    F(b,[(-12,18.1,Z2),(-3.8,18.1,Z2),(-3.8,18.1,ZC),(-12,18.1,ZC)],BR,(0,1,0));F(b,[(-3.8,9.5,Z2),(-3.8,18.1,Z2),(-3.8,18.1,ZC),(-3.8,9.5,ZC)],'nh_white',(1,0,0));F(b,[(-12,9.38,Z2),(-3.8,9.38,Z2),(-3.8,9.38,ZC),(-12,9.38,ZC)],'nh_white',(0,-1,0));F(b,[(-12,YG,Z2),(-12,9.38,Z2),(-12,9.38,ZC),(-12,YG,ZC)],'nh_white',(1,0,0))
    F(b,[(-12,18.1,Z2),(-12,25.5,Z2),(-12,25.5,ZC),(-12,18.1,ZC)],BR,(1,0,0));F(b,[(-12,25.5,Z2),(XE,25.5,Z2),(XE,25.5,ZC),(-12,25.5,ZC)],BR,(0,-1,0))
    for x,y in((20,9.9),(12,9.9),(4,9.9),(20,17.9),(12,17.9),(4,17.9)):column(b,x,y,Z2,ZC,.75,.75,'nh_white')
    column(b,-3.9 if 0 else -4.45,5.4,Z2,ZC,.3,.3,'nh_white');column(b,4.45,5.4,Z2,ZC,.3,.3,'nh_white')
    for x in(12,4,-4):
        b.box(x-.42,x+.42,25.5,26.3,Z2,ZL,BR,'tb');b.box(x-.42,x+.42,24.75,25.2,Z2,ZC,BR,'tb')
        for s in(-1,1):b.box(x-.36,x+.36,25.2,25.5,Z2,ZC,'nh_bronze','tbns') if s>0 else None
        for y in(25.24,25.45):b.box(x-.40,x+.40,y-.02,y+.02,Z2,ZC,'nh_metal','tbns')
    for a,c in((XE,-4.42),(-3.58,3.58),(4.42,11.58),(12.42,XW)):      # edge of floor 3: steel track, white band, glass; dark track above
        F(b,[(a,25.7,7.3),(c,25.7,7.3),(c,25.7,8.85),(a,25.7,8.85)],'nh_band',(0,1,0));F(b,[(a,25.0,7.3),(c,25.0,7.3),(c,25.7,7.3),(a,25.7,7.3)],'nh_bronze',(0,0,-1));F(b,[(a,25.0,7.3),(c,25.0,7.3),(c,25.0,ZC),(a,25.0,ZC)],'nh_white',(0,-1,0));F(b,[(a,25.7,8.85),(c,25.7,8.85),(c,25.2,8.85),(a,25.2,8.85)],'nh_band',(0,0,1))
        k=max(2,round((c-a)/1.2))
        for i in range(k):p,q=a+(c-a)*i/k+.01,a+(c-a)*(i+1)/k-.01;[F(b,[(p,y,8.85),(q,y,8.85),(q,y,9.65),(p,y,9.65)],'in_glass',(0,n,0)) for y,n in((25.6,1),)]
        b.box(a,c,25.57,25.62,9.65,9.69,'nh_black','ew');F(b,[(a,25.0,11.35),(c,25.0,11.35),(c,25.7,11.35),(a,25.7,11.35)],'nh_bronze',(0,0,-1));F(b,[(a,25.7,11.35),(c,25.7,11.35),(c,25.7,ZL),(a,25.7,ZL)],'nh_bronze',(0,1,0))
    HZ(b,Z3,CR,1,(XE,XW,20.,25.5));F(b,[(XE,20.,Z3),(XW,20.,Z3),(XW,20.,11.4),(XE,20.,11.4)],BR,(0,1,0));F(b,[(XE,20.,Z3),(XE,25.7,Z3),(XE,25.7,11.4),(XE,20.,11.4)],RO,(1,0,0));F(b,[(XW,20.,ZC),(XW,25.7,ZC),(XW,25.7,11.4),(XW,20.,11.4)],RO,(-1,0,0))
    # edge of floor 2 towards the light hall
    bandface(b,(XE,YR),(XW,YR),Z1,4.3,(0,1));HZ(b,4.3,'nh_band',1,(XE,XW,YR-.3,YR));F(b,[(XE,YR-.3,Z2),(XW,YR-.3,Z2),(XW,YR-.3,4.3),(XE,YR-.3,4.3)],'nh_band',(0,-1,0));k=20
    for i in range(k):
        p,q=XE+(XW-XE)*i/k+.008,XE+(XW-XE)*(i+1)/k-.008
        for y,n in((YR-.09,1),):F(b,[(p,y,4.3),(q,y,4.3),(q,y,5.22),(p,y,5.22)],'in_glass',(0,n,0))
    b.box(XE,XW,YR-.12,YR-.06,5.22,5.25,'nh_black','ew')
    for i in range(9):                                              # white stone boxes along the rail, dark outlet in their ends (photos 06, 08, 16)
        x=XE+1.5+i*3.05;b.box(x-1.05,x+1.05,27.85,28.45,Z2,4.76,MA,'b');[F(b,[(x+s*1.053,27.98,4.18),(x+s*1.053,28.32,4.18),(x+s*1.053,28.32,4.58),(x+s*1.053,27.98,4.58)],'nh_black',(s,0,0)) for s in(-1,1)]
        R.put('palm',x+1.05+.42,28.15,4.0,i*50,2.0)
    exitsign(b,8.,20.4,7.25,0,.3);exitsign(b,23.5,6.,7.25,0,.3)
    R.add(b)
    # ---- light hall: end walls, leaning frames, roof lights, ledge
    b=B('light')
    endwall(b,XE,90,[(2.40,4.02,[(29.84,30.4),(30.64,31.26)]),(4.6,6.4,[(27.2,27.75),(29.72,30.29),(30.6,31.4),(31.7,32.3)]),(6.85,8.42,[(28.1,28.65),(28.94,30.07),(30.3,30.9)]),(9.02,10.8,[(27.3,27.8),(28.15,28.95),(29.25,30.4)])],25.5)
    endwall(b,XW,-90,[(2.40,4.02,[(29.25,29.9),(30.2,30.9)]),(4.6,6.4,[(27.1,27.8),(29.3,30.3),(30.6,31.3),(31.6,32.0)]),(6.85,8.42,[(27.5,28.07),(28.4,29.6),(29.95,30.6)]),(9.02,10.8,[(27.0,27.8),(28.1,28.4),(28.75,29.7)])],25.5)
    door(b,XE,27.0,90,.95,2.15,DW,Z2);b.box(XE,XE+.02,27.9,28.1,1.35,1.62,'nh_plate','w')
    b.box(XW-.75,XW,26.5,31.0,0,.36,RO,'tbe');b.box(XW-.78,XW,26.47,31.03,.36,.42,MA,'be');b.box(XW-.70,XW-.02,26.55,30.95,.38,.425,'nh_soil','bnsew')
    P_=[XW-3.6*i for i in range(8)]
    for x in P_+[XE+.13]:                                           # steel box frames
        w=.13;f=lambda z,o:(lean(z)+o,z);a=0
        A0,A1,B0,B1=f(0,0),f(12.35,0),f(0,.55),f(12.35,.55)
        for s in(-1,1):F(b,[(x+s*w,*A0),(x+s*w,*B0),(x+s*w,*B1),(x+s*w,*A1)],'nh_steel',(s,0,0))
        F(b,[(x-w,*A0),(x+w,*A0),(x+w,*A1),(x-w,*A1)],'nh_steel',(0,-1,-.28))
        b.box(x-w,x+w,YK,lean(12.1)+.3,11.98,12.38,'nh_steel','ns')
    tr=(1.,2.35,4.1,6.1,8.1,10.1,12.2)
    for i in range(8):
        x1=P_[i]-.13;x0=(P_[i+1]+.13) if i<7 else XE+.26
        if x1-x0<.5:continue
        k=4 if x1-x0>2.5 else 2
        for j in range(1,k):
            x=x0+(x1-x0)*j/k;w=.035
            for s in(-1,1):F(b,[(x+s*w,lean(0)+.30,0),(x+s*w,lean(0)+.5,0),(x+s*w,lean(12.35)+.5,12.35),(x+s*w,lean(12.35)+.30,12.35)],'nh_steel',(s,0,0))
            F(b,[(x-w,lean(0)+.30,0),(x+w,lean(0)+.30,0),(x+w,lean(12.35)+.30,12.35),(x-w,lean(12.35)+.30,12.35)],'nh_steel',(0,-1,-.28))
        for z in tr:h=.06 if z!=6.1 else .10;y=lean(z)+(.32 if z!=6.1 else .2);b.box(x0,x1,y,lean(z)+.5,z-h/2,z+h/2,'nh_steel','ewn' if 0 else 'ew')
        for z in(6.32,11.9):b.tube((x0+.05,lean(z)+.14,z),(x1-.05,lean(z)+.14,z),.055 if z>7 else .075,'nh_blind',10) if i in(0,1,7) or z>7 else None        # rolled blinds (photo 03); the upper row is drawn (photos 02, 06), the lower one rolled up (03, 08)
        for zt,zb_ in[(11.9,6.42)]+([] if i in(0,1,7) else [(6.15,(2.5,2.9,2.4,3.3,2.6)[i-2])]):
            J=2 if k>2 else 1;w=(x1-x0-.06)/J
            for j in range(J):
                q0=x0+.03+w*j+.02;q1=q0+w-.04;n=10;D=.30 if zt>7 else .24;Y=lambda t:lean(zt+(zb_-zt)*t)+.28-D*math.sin(math.pi*min(1,.06+t*.92))*(.35+.65*t);Zz=lambda t:zt+(zb_-zt)*t
                for a in range(n):t,u=a/n,(a+1)/n;F(b,[(q0,Y(t),Zz(t)),(q1,Y(t),Zz(t)),(q1,Y(u),Zz(u)),(q0,Y(u),Zz(u))],BD,(0,-1,-.28),[(0,1-t),(1,1-t),(1,1-u),(0,1-u)],True)
                b.tube((q0,Y(1),zb_),(q1,Y(1),zb_),.02,'nh_blind',6)
        F(b,[(x0,lean(0)+.42,0),(x1,lean(0)+.42,0),(x1,lean(12.35)+.42,12.35),(x0,lean(12.35)+.42,12.35)],'in_glass',(0,-1,-.28))
        b.box(x0,x1,34.25,34.95,0,.62,RO,'tb');b.box(x0,x1,34.2,34.95,.62,.68,MA,'b')
    for x in(8.,-2.):b.box(x-.12,x+.12,29.0,29.25,11.3,11.62,'nh_metal','');b.box(x-.02,x+.02,29.1,29.14,11.62,ZL,'nh_metal','tb')   # projectors
    R.add(b)
    # court outside: brick front opposite, side walls, paving, sky
    b=B('court');z=-.2;YC=47.;HC=10.8;HZ(b,z,'g_brick_red',1,(-12.4,17.2,34.9,YC));H=[]
    for i in range(9):
        x=-10.4+i*3.2
        for z0,h in((.9,2.0),(4.9,2.1),(8.2,1.7)):H.append((x-.75,x+.75,z0,z0+h))
    b.fill([(-12.4,YC,z),(17.2,YC,z),(17.2,YC,HC),(-12.4,YC,HC)],'redbrick',[[(a,YC,c),(e,YC,c),(e,YC,g),(a,YC,g)] for a,e,c,g in H])
    for a,e,c,g in H:F(b,[(a,YC+.2,c),(e,YC+.2,c),(e,YC+.2,g),(a,YC+.2,g)],'glass',(0,-1,0));b.box(a-.1,e+.1,YC-.06,YC+.0,g,g+.28,'nh_concrete','n');b.box((a+e)/2-.03,(a+e)/2+.03,YC+.1,YC+.19,c,g,'frame_dark','tb');b.box(a,e,YC+.1,YC+.19,(c+g)/2-.03,(c+g)/2+.03,'frame_dark','ew')
    for x,s in((-12.4,1),(17.2,-1)):F(b,[(x,35.2,z),(x,YC,z),(x,YC,HC+.5),(x,35.2,HC+.5)],'redbrick',(s,0,0));F(b,[(x,33.,0),(x,35.2,0),(x,35.2,HC),(x,31.5,HC)],'redbrick',(s,0,0))
    for a in range(3):x=-12.38;F(b,[(x,37+a*3,1.),(x,38.8+a*3,1.),(x,38.8+a*3,3.2),(x,37+a*3,3.2)],'glass',(1,0,0));F(b,[(x,37+a*3,5.),(x,38.8+a*3,5.),(x,38.8+a*3,7.2),(x,37+a*3,7.2)],'glass',(1,0,0))
    F(b,[(-13,YC+.4,HC-1),(18,YC+.4,HC-1),(18,YC+.4,19),(-13,YC+.4,19)],'in_sky',(0,-1,0));F(b,[(-13,31.3,17),(18,31.3,17),(18,YC+.5,19),(-13,YC+.5,19)],'in_sky',(0,0,-1))
    for x,s in((-13,1),(18,-1)):F(b,[(x,31.3,HC),(x,YC+.5,HC),(x,YC+.5,19),(x,31.3,17)],'in_sky',(s,0,0))
    F(b,[(-13,31.35,12.42),(18,31.35,12.42),(18,31.35,17),(-13,31.35,17)],'in_sky',(0,1,0)) if 0 else None
    for i in range(8):b.box(-11.5+i*3.6,-9.9+i*3.6,37.2,38.6,z,.7+.3*(i%3),'nh_hedge','b')
    R.add(b)
    # ---- passage to the west section: three pairs of glass doors and a lit wall behind
    b=B('west')
    with b.at(24.,34.4,0,0):
        for i in range(3):
            a=-2.7+i*1.8;b.box(a,a+.06,-.05,.05,0,2.5,'nh_black','tb');b.box(a+1.74,a+1.8,-.05,.05,0,2.5,'nh_black','tb');b.box(a+.06,a+1.74,-.05,.05,2.3,2.5,'nh_black','ew');b.box(a+.87,a+.93,-.03,.03,0,2.3,'nh_black','tb');b.face([(a+.06,0,.03),(a+1.74,0,.03),(a+1.74,0,2.3),(a+.06,0,2.3)],'in_glass')
            for q in(.80,.98):b.box(a+q-.012,a+q+.012,-.07,-.045,.8,1.5,'nh_metal','')
        b.face([(-2.8,1.6,0),(2.8,1.6,0),(2.8,1.6,2.6),(-2.8,1.6,2.6)],'nh_white');b.face([(-2.8,1.6,0),(-2.8,0,0),(2.8,0,0),(2.8,1.6,0)][::-1],FL);b.face([(-2.8,0,2.55),(-2.8,1.6,2.55),(2.8,1.6,2.55),(2.8,0,2.55)],'nh_white')
        for x in(-2.75,2.75):F(b,[(x,0,0),(x,1.6,0),(x,1.6,2.55),(x,0,2.55)],'nh_white',(-x,0,0))
    exitsign(b,24.,30.2,2.95,0,.27);exitsign(b,8.,5.2,2.95,90,.27);exitsign(b,-8.6,20.6,2.95,90,.27);exitsign(b,24,11.,2.95,0,.27)
    with b.at(5.6,8.4,2.72,0):b.box(-.5,.5,-.03,.03,0,.22,'nh_black','');[b.box(x-.01,x+.01,-.01,.01,.22,.58,'nh_black','tb') for x in(-.35,.35)];[b.box(-.34+i*.17,-.23+i*.17,-.034,-.03,.09,.15,'nh_plate','n') for i in range(5)]     # hanging sign, words unreadable in photo 01
    for x,y in((-3.0,9.75),(-3.2,15.6)):b.box(x-.24,x+.24,y-.24,y+.24,0,.72,DW,'b')
    # orientation desk under the arch, wording as blocks
    b.box(-.72,.72,7.35,7.95,0,.06,'nh_black','b');b.box(-.42,.42,7.55,7.80,.06,.72,'nh_black','tb');P=[(-.98,7.42,.70),(.98,7.42,.70),(.98,7.95,1.08),(-.98,7.95,1.08)]
    b.face(P,S_+'plan',[(0,0),(1,0),(1,1),(0,1)]);b.face([(x,y+.02,z-.05) for x,y,z in P][::-1],'nh_black')
    for (p,q) in zip(P,P[1:]+P[:1]):p2,q2=[(x,y+.02,z-.05) for x,y,z in(p,q)];b.face([p2,q2,q,p],'nh_black')
    # pull-up banner beside the left pier (photo 01), colours only
    b.box(-4.15,-3.35,7.35,7.45,0,.08,'nh_metal','b');b.box(-4.13,-3.37,7.395,7.405,.08,2.05,'nh_paper','b')
    b.face([(-4.11,7.392,.1),(-3.39,7.392,.1),(-3.39,7.392,2.03),(-4.11,7.392,2.03)],S_+'banner',[(0,0),(1,0),(1,1),(0,1)])
    F(b,[(3.764,9.3,2.52),(3.764,9.42,2.52),(3.764,9.42,2.68),(3.764,9.3,2.68)],'nh_metal',(-1,0,0));rr=random.Random(4)
    for y0,n,w in((9.5,4,.085),(8.66,7,.075)):
        for i in range(n):F(b,[(3.764,y0+i*w,2.55),(3.764,y0+i*w+w*.72,2.55),(3.764,y0+i*w+w*.72,2.64),(3.764,y0+i*w,2.64)],'nh_plate',(-1,0,0))
    for k,(a,w) in enumerate(((8.75,.62),(8.95,.45),(8.7,.6),(9.1,.5),(8.8,.72),(9.0,.42),(8.72,.66))):
        z=2.32-k*.11;F(b,[(3.764,a,z),(3.764,a+w,z),(3.764,a+w,z+.05),(3.764,a,z+.05)],'nh_plate' if k%3 else 'nh_metal',(-1,0,0))
    # small things: sockets, bins, call point, extinguisher boxes
    for x,y,n in((3.765,8.6,(-1,0)),(-3.765,10.6,(1,0)),(11.57,26.,(-1,0)),(3.57,26.,(-1,0))):
        a=.04;F(b,[(x,y-a,.28),(x,y+a,.28),(x,y+a,.36),(x,y-a,.36)],'nh_plate',(*n,0)) if y<20 else None
    for x,y in((21.1,23.6),(-5.2,18.7),(27.,30.)):b.lathe([(.15,0),(.15,.62),(.13,.66),(.09,.66),(.09,.6)],'nh_metal',14,x,y)
    for x,y in((26.9,10.9),(-3.4,18.6),(20.6,33.4)):b.box(x-.18,x+.18,y-.14,y+.14,0,.72,'nh_red','b');b.box(x-.12,x+.12,y-.142,y-.14,.42,.56,'nh_plate','n')
    # skirtings
    for x0,x1,y in((12.,27.8,2.165),):b.box(x0,x1,y-.015,y+.005,0,.10,'nh_bronze','nb')
    R.add(b)
    # ---- furniture
    for i in range(7):x=XE+.44+3.6*i;R.put('bay0' if i==0 else 'bay2' if i==6 else 'bay',x,31.0,0,0);R.put('lantern',x,32.22,1.32,0);R.put('palm',x+.05,33.3,1.14,i*77,1.35)
    R.put('lantern_s',10.64,2.12,1.20,0,.66);R.put('red',11.10,2.03,1.66,0,1.05)
    for i in range(12):R.put('bigpot' if i%5==4 else 'palm',XW-1.6-i*2.2,34.45,.68,i*63)
    R.put('bench_b',-14.2,18.75,0,180);R.put('bigpot',-11.3,18.6,0,0,1.1);R.put('bigpot',-19.9,24.9,0,50,1.1)
    for x,k in((8.4,'bench_b'),(1.0,'bench_r'),(-7.2,'bench_b')):R.put(k,x,28.35,0,180)
    for x in(8,.42,-7.7):R.put('lowcase',x,25.9,0,0)
    for x,y in((13.9,25.9),):R.put('cart',x,y,0,0)
    R.put('cart',12.2,19.9,0,80)
    R.put('cart',-4.1,26.75,0,0)
    R.put('lowcase',16.,8.7,0,0);R.put('lowcase',16.,19.1,0,0);R.put('lowcase',21.3,13.9,0,90);R.put('lowcase',25.,6.4,0,90)
    for x in(-9.5,-6.4,-1.2,.9,2.6,6.,9.7):R.put('ivy',x,25.9,1.30,x*40)
    for x in(13.5,18.2):R.put('ivy',x,8.7,1.30,x*50);R.put('ivy',x,19.1,1.30,x*20)
    for y in(5.3,6.35,7.4):R.put('secpost',4.82,y,0,0)
    for y in(2.5,3.42,4.34):R.put('turnstile',5.03,y,0,0)
    for i in range(8):R.put('grass',XW-.36+(.08 if i%2 else -.08),26.85+i*.54,.40,90,1.25)
    for s in(-1,1):
        for i in range(2):R.put('strip',s*(2.2+i*1.02),8.9,.42,0,1.04)
    for i in range(3):R.put('strip',4.,-1.15+i*1.02,.66,90)
    R.put('vase',-3.0,9.75,.72,0,1.12);R.put('vase',-3.2,15.6,.72,0,1.12);R.put('vase',22.9,9.2,0,0)
    R.put('bigpot',-4.9,8.0,.67,0,.8);R.put('broad',5.55,5.3,0,40);R.put('signpost',4.35,4.85,0,0);R.put('signpost',14.9,31.6,0,90);R.put('figure',1.05,7.2,0,0);R.put('bigpot',4.95,8.75,0,10);R.put('bigpot',1.02,9.95,0,0);R.put('bigpot',-1.02,9.95,0,99);R.put('bigpot',20.9,9.6,0,30);R.put('bigpot',23.2,22.3,0,60);R.put('bigpot',11.1,18.9,0,60);R.put('bigpot',30.7,-1.4,Z2,0,1.2)
    R.put('board2',2.26,7.25,0,0);R.put('board1',3.38,7.25,0,0)
    for i,x in enumerate((-5.6,-6.9,-8.2,-9.5,-10.8)):R.put('board4' if i%2 else 'board3',x,8.9 if i else 8.95,0,0)
    # floor 2: shelves, tables, chairs [plan 23]
    for i in range(9):
        for j in range(6):R.put('stack',20-1.6*i,10.05+j,Z2,0) if not(abs(20-1.6*i-12)<.6 and j==0) and not(i==0 and j==0) else None
    for x in(-3.,-1.5,0,1.5,3.):
        for j in range(3):R.put('stack',x,10.4+j,Z2,0)       # nearer to the hall than on the plan: photo 01
    for x in(5.5,7.1):
        for j in range(3):R.put('stack',x,6.7+j-.4,Z2,0) if x<6 or j else None
    for i in range(5):
        for j in range(3):R.put('stack',20-1.6*i,18.1+j,Z2,0) if not(i in(0,) and j==0) else None
    for i in range(11):
        for j in range(5):
            x=12-1.6*i;R.put('stack',x,18.1+j,Z2,0) if not(abs((x-4)%8)<.7 and j==0) else None
    tb=[(x,4.6) for x in(18.6,16.,13.4,10.8)]+[(2.6,15.3),(0,15.3)]+[(x,25.75) for x in(14.6,9.3,6.7,1.3,-1.3,-6.7,-9.2)]
    for x,y in tb:
        R.put('table',x,y,Z2)
        for s in(-1,1):
            for d in(-.74,0,.74):R.put('chair',x+s*(.80+r30.uniform(-.04,.12)),y+d+r30.uniform(-.04,.04),Z2,90*s+r30.uniform(-9,9))
    for x in(-6.5,-8.6,-10.6):R.put('table',x,4.6,Z2);[R.put('chair',x+s*.8,4.6+d,Z2,90*s) for s in(-1,1) for d in(-.74,0,.74)]
    # ---- light
    A=lambda x,y,z,p,s,k=5300:R.lamp((x,y,z-.06),p,s,k,'area');U=lambda x,y,z,p,s,k=5600:R.lamp((x,y,z),p,s,k,'area',(0,0,1))      # U: light thrown back by floor and furniture on to the pale ceilings
    for y in(2.4,6.2):A(0,y,ZC,190,(5.5,2.2))
    for x,y in((8,5.5),(16,5.),(24,5.),(23.8,13.),(8,13.5),(0,14.),(24.,20.),(16,20.8),(24,28.)):A(x,y,Z1,125 if x>23 and y>10 else 95,(4.5,3.))
    A(4,21,Z1,190,(11,3));A(-12,21.5,Z1,230,(10,3))
    for x in(8.,-5.7):A(x,27.2,Z1,85,(10.,1.6))
    for x in(-8.,-14.):A(x,3.4,Z1,70,(4.,4.))
    A(-10,-.6,Z1,25,(6.,1.5));A(-14.2,30,Z1,25,(1.5,5.));A(-9.4,15.4,Z1,25,(2.,2.5));A(24,31.5,Z1,22,(4,2))
    for x in(11,2.4,-6.2):A(x,27.9,ZL,190,(6.,2.5),4600)
    A(7.4,0,ZC,55,(4,2));A(16,0,ZS,95,(6,2));A(24,0,ZS,75,(6,2));A(30.2,8.,ZS,95,(2.,9.))
    for x,y in((23,6),(14.5,13.),(8,14.),(0,13.5),(14,20.),(-9,21.5)):A(x,y,ZC,105,(4.,3.))
    A(11,6,ZC,200,(10,3));A(2,20,ZC,200,(11,3));A(23,17.5,ZC,200,(3,10))
    for x in(10,-2):A(x,24.6,ZC,45,(5.,1.));A(x+2,23,11.4,60,(6.,2.))
    U(12,16.5,.05,560,(31,14.5));U(2.4,30.2,.05,330,(26,8));U(16,6,.05,220,(22,7));U(-12,22.3,.05,125,(15,6));U(-10,5,.05,95,(11,8))
    U(8,15,Z2+.05,420,(24,20));U(0,3.6,.05,400,(7,7));U(20,0,Z2+.05,40,(14,3))
    A(-8,3.,ZC,80,(5.,5.));A(16,14,-.95,90,(7,7))
    for i in range(7):R.lamp((XE+.44+3.6*i,31.8,3.05),9,.12,3600)
    A(26.6,16.6,Z1-.1,85,(1.2,8.),4800);A(24,35.3,2.5,14,(4,1))
    # daylight
    for i in range(3):a,c=XE+.4+i*9.1,XE+9.3+i*9.1;R.window([(a,lean(.8)-.05,.8),(c,lean(.8)-.05,.8),(c,lean(11.8)-.05,11.8),(a,lean(11.8)-.05,11.8)][::-1],.24)
    R.window([(XE+.3,30.45,12.2),(XW-.3,30.45,12.2),(XW-.3,31.2,12.2),(XE+.3,31.2,12.2)][::-1],.9)
    R.window([(-3.4,YG+.2,3.5),(3.4,YG+.2,3.5),(3.4,YG+.2,7.4),(-3.4,YG+.2,7.4)][::-1],.55)
    R.window([(-3.2,.2,.2),(3.2,.2,.2),(3.2,.2,2.3),(-3.2,.2,2.3)][::-1],.30)
    R.window([(4.6,YG+.3,.6),(11.4,YG+.3,.6),(11.4,YG+.3,7.4),(4.6,YG+.3,7.4)][::-1],.09);R.window([(12.6,YG+.3,3.4),(19.4,YG+.3,4.2),(19.4,YG+.3,11.4),(12.6,YG+.3,11.4)][::-1],.09);R.window([(20.6,YG+.3,4.3),(31.8,YG+.3,4.3),(31.8,YG+.3,11.4),(20.6,YG+.3,11.4)][::-1],.09)
    R.window([(32.,YG+.4,4.3),(32.,1.4,4.3),(32.,1.4,11.4),(32.,YG+.4,11.4)][::-1],.09);R.window([(31.7,2.6,7.),(31.7,16.,8.6),(31.7,16.,11.4),(31.7,2.6,11.4)][::-1],.09)
    R.window([(-16.4,YG+.3,.4),(-4.6,YG+.3,.4),(-4.6,YG+.3,3.1),(-16.4,YG+.3,3.1)][::-1],.2);R.window([(-11.6,YG+.3,4.4),(-4.6,YG+.3,4.4),(-4.6,YG+.3,7.4),(-11.6,YG+.3,7.4)][::-1],.2)
    R.window([(-12,33.,16.8),(17,33.,16.8),(17,46.5,18.7),(-12,46.5,18.7)],.22)          # the court itself
    # ---- exits and views
    R.exit(-3.3,3.3,0,.6)
    R.view('砖拱门厅',(0,1.0,1.6),(0,9,2.75),82);R.view('采光厅',(-5.55,31.35,1.6),(2.4,25.25,3.5),72);R.view('采光厅东望',(14.2,30.1,1.6),(0,30.6,2.8),76);R.view('大楼梯',(7.2,.35,1.6),(16,.0,3.4),86);R.view('二层廊边',(15.2,27.3,5.6),(2,29.4,5.0),74);R.view('总服务台',(22.4,17.6,1.6),(28,16.5,1.75),74);R.view('二层楼梯',(30.0,14.4,9.6),(30.2,2,7.0),76)
    if '--view' in sys.argv:print('NAV lamps',len(R.lamps),'windows',len(R.windows),'watts',round(sum(l['power'] for l in R.lamps)))
    return R
