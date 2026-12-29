import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
T=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';rng=np.random.default_rng(5)
def noise(n,o0=2,o1=7,p=.6,ax=1,ay=1):
    """tileable value noise 0..1"""
    a=np.zeros((n,n));w=1
    for o in range(o0,o1+1):
        c=2**o;h=max(1,int(c*ay));k=max(1,int(c*ax));g=rng.random((h,k));g=np.pad(g,((1,2),(1,2)),mode='wrap')
        y=np.arange(n)/n*h;x=np.arange(n)/n*k;i=y.astype(int);j=x.astype(int);fy=(y-i)[:,None];fx=(x-j)[None];fy=fy*fy*(3-2*fy);fx=fx*fx*(3-2*fx);G=lambda q,r:g[np.ix_(i+1+q,j+1+r)]
        a+=w*((G(0,0)*(1-fx)+G(0,1)*fx)*(1-fy)+(G(1,0)*(1-fx)+G(1,1)*fx)*fy);w*=p
    return (a-a.min())/(a.max()-a.min())
def save(name,c,h,r,k=1.5):
    """c sRGB 0-255, h height 0..1, r roughness 0..1"""
    n=h.shape[0];dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k*n/512;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k*n/512;N=np.dstack([-dx,dy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
    Image.fromarray(np.clip(c,0,255).astype('u1')).save(T+f'in_lib_old_reading_{name}_c.jpg',quality=90);Image.fromarray(((N*.5+.5)*255).astype('u1')).save(T+f'in_lib_old_reading_{name}_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(T+f'in_lib_old_reading_{name}_r.jpg',quality=88)
def bricks(n,rows,cols,j,off=.5,var=1.):
    """per pixel: joint mask 0..1 (1 = joint), brick id random"""
    y,x=np.mgrid[0:n,0:n]/n;r=(y*rows).astype(int);u=(x*cols+(r%2)*off)%cols;i=u.astype(int);fu=u-i;fv=y*rows-r;du=np.minimum(fu,1-fu)/cols;dv=np.minimum(fv,1-fv)/rows;d=np.minimum(du,dv);R=rng.random((rows,cols,4));return np.clip(1-d/j,0,1),R[r%rows,i%cols]
C=lambda *c:np.array(c,float)[None,None]
rng=np.random.default_rng(31);S='/System/Library/Fonts/Supplemental/Songti.ttc'
n=1024;yy,xx=np.mgrid[0:n,0:n]
def wood(name,base,amp,rows,r0,red=8):
    """boards along x, 1.2 m"""
    J,B=bricks(n,rows,1,.0006,0);g=noise(n,1,7,.75,.06,1.);g2=noise(n,3,9,.7,.03,1.);sh=(B[...,3]*n).astype(int);g=g[yy,(xx+sh)%n];w=np.sin((yy/n*rows*7+g*5)*2*np.pi)*.5+.5
    v=(B[...,0]-.5)*amp*.7+(g-.5)*amp*1.5+(g2-.5)*amp*.9-(w**4)*amp*.35;c=C(*base)*(1+v[...,None]/150*C(1,1.08,1.2));c=c+((B[...,1]-.5)*red)[...,None]*C(1,0,-.4);c=c*(1-J[...,None]*.25);save(name,c,g2*.12-(w**4)*.05,r0+.1*g,.7)
wood('oak',(134,83,48),12,5,.24,5)
wood('dark',(29,21,16),12,3,.50,3)
# floor: tiles .32 m (measured in ref 20), 4 x 4 in 1.28 m; cream terrazzo with fine speckle
im=Image.new('RGB',(n,n),(205,197,183));d=ImageDraw.Draw(im)
for i in range(30000):
    a,b=rng.random(2)*n;r=rng.choice([.7,1.1,1.5,2.0],p=[.45,.35,.15,.05]);q=[(226,220,208),(180,171,156),(190,179,162),(158,148,134),(214,204,186)][rng.integers(5)]
    for ox in(-n,0,n):
        for oy in(-n,0,n):
            if -5<a+ox<n+5 and -5<b+oy<n+5:d.ellipse([a+ox-r,b+oy-r,a+ox+r,b+oy+r],fill=q)
im=np.asarray(im.filter(ImageFilter.GaussianBlur(.5)),float);m=noise(n,1,5);J,B=bricks(n,4,4,.0016,0)
save('floor',(im+((m-.5)*8+(B[...,0]-.5)*11)[...,None])*(1-J[...,None]*.30),(1-J)*.4,.10+.05*m+.3*J,.6)
# grey terrazzo of kerbs, steps and skirtings
im=Image.new('RGB',(n,n),(124,121,115));d=ImageDraw.Draw(im)
for i in range(26000):
    a,b=rng.random(2)*n;r=rng.choice([1.2,1.8,2.6,3.6],p=[.4,.35,.18,.07]);q=[(150,146,138),(92,89,84),(176,171,160),(70,68,65)][rng.integers(4)];d.ellipse([a-r,b-r,a+r,b+r],fill=q)
im=np.asarray(im.filter(ImageFilter.GaussianBlur(.6)),float);save('kerb',im,0*m,.30+.08*m)
# velvet with a fine horizontal slub
f=noise(n,6,9,.9,.25,1.);g=noise(n,7,9,1.);save('velvet',C(94,10,42)*(1+((f-.5)*.45+(g-.5)*.3)[...,None]),f*.5+g*.3,.72+.12*f,1.)
# dentils: tile .24 m wide = 4 dentils, white, dark gaps
u=(xx/n*4)%1;v=yy/n;gap=(u>.60);e=np.minimum(np.abs(u-.60),np.minimum(u,1-u));sh=np.where(gap,.66+.16*np.clip(1-v,0,1),1.);sh=np.where((~gap)&(e<.05),.93,sh);save('dentil',C(236,233,225)*sh[...,None],np.where(gap,0,.5),.75+0*u,.6)
# rows of old books: 2 m x 6 shelves; every shelf is one sixth of the height
im=Image.new('RGB',(n,n),(16,11,9));d=ImageDraw.Draw(im);H=n/6
COL=[(74,52,36),(92,62,40),(60,40,32),(108,82,54),(38,50,48),(40,60,56),(44,48,62),(46,56,78),(92,42,34),(104,48,38),(60,60,46),(84,82,62),(134,116,88),(150,134,106),(50,44,40),(66,74,68),(82,56,38),(70,48,36)]
for k in range(6):
    y1=(k+1)*H-3;x=2.;q=COL[rng.integers(len(COL))];hh=H*.7;run=0
    while x<n-5:
        if run<=0:
            q=COL[rng.integers(len(COL))];run=rng.integers(1,8);hh=H*rng.uniform(.56,.86);w0=rng.uniform(9,21)
            if rng.random()<.10:x+=rng.uniform(16,60)
        run-=1;w=w0*rng.uniform(.9,1.1);h=hh*rng.uniform(.985,1.015);c=tuple(int(max(0,min(255,t*rng.uniform(.88,1.12)))) for t in q)
        if x+w>n-2:break
        d.rectangle([x,y1-h,x+w-1.2,y1],fill=c);d.line([x+1,y1-h,x+1,y1],fill=tuple(min(255,int(t*1.35)+8) for t in c));d.line([x+w-2,y1-h,x+w-2,y1],fill=tuple(int(t*.6) for t in c))
        gold=(176,146,84) if sum(c)<330 else (60,44,30)
        for a in(.12,.17,.78,.83):d.line([x+2,y1-h*a,x+w-3,y1-h*a],fill=gold)
        if rng.random()<.7:
            b=rng.uniform(.55,.66)
            for t in range(3):d.line([x+3.5,y1-h*(b-.045*t),x+w-4.5,y1-h*(b-.045*t)],fill=gold)
        if rng.random()<.6:d.rectangle([x+2,y1-h*.27,x+w-3,y1-h*.18],fill=(206,196,172))
        x+=w
im=np.asarray(im,float);save('books',im*.80,im.mean(2)/255*.4,.26+0*m,.5);save('bookd',im*.5,im.mean(2)/255*.4,.55+0*m,.5)
# ---- signs
T2=T+'ins_lib_old_reading_'
def F(p,s,i=0):return ImageFont.truetype(p,s,index=i)
PF='/System/Library/AssetsV2/com_apple_MobileAsset_Font8/86ba2c91f017a3749571a82f2c6d890ac7ffb2fb.asset/AssetData/PingFang.ttc'
im=Image.new('RGBA',(512,256),(70,18,58,255));d=ImageDraw.Draw(im);d.ellipse([30,58,170,198],outline=(240,236,236),width=12);d.line([52,80,148,176],fill=(240,236,236),width=12);d.rectangle([62,120,140,136],fill=(240,236,236))
d.rectangle([196,28,488,150],fill=(176,24,40,255));d.text((342,88),'禁止吸烟',font=F(PF,62,11),fill=(245,240,240),anchor='mm');d.text((342,190),'NO SMOKING',font=F(PF,42,11),fill=(240,236,236),anchor='mm');im.save(T2+'smoke.png')
im=Image.new('RGBA',(640,256),(8,104,58,255));d=ImageDraw.Draw(im);w=(235,250,240);d.rectangle([8,8,632,248],outline=w,width=5);d.text((150,96),'安全出口',font=F(PF,58,11),fill=w,anchor='mm');d.text((150,178),'EXIT',font=F(PF,54,11),fill=w,anchor='mm')
d.rectangle([300,40,430,216],fill=w);d.ellipse([352,56,378,82],fill=(8,104,58));d.line([362,88,350,140],fill=(8,104,58),width=20);d.line([350,140,388,162,384,200],fill=(8,104,58),width=14);d.line([350,140,336,176,312,180],fill=(8,104,58),width=14);d.line([360,96,394,120,410,108],fill=(8,104,58),width=11);d.line([360,96,332,116,326,140],fill=(8,104,58),width=11)
d.polygon([(470,112),(540,112),(540,74),(606,128),(540,182),(540,144),(470,144)],fill=w);im.save(T2+'exit.png')
im=Image.new('RGBA',(512,96),(70,36,14,0));d=ImageDraw.Draw(im);d.text((256,48),'1980级毕业30周年捐赠',font=F(S,44),fill=(58,28,10,235),anchor='mm');im.save(T2+'gift.png')
# carved seal of the table ends: rings, star, unreadable lines below
im=Image.new('RGBA',(384,768),(60,28,10,0));d=ImageDraw.Draw(im);k=(48,22,8,235);cx,cy=192,200
for r,w in((160,9),(148,3),(100,6),(92,3)):d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=k,width=w)
import math
P=[(cx+(56 if i%2==0 else 22)*math.sin(i*math.pi/5),cy-(56 if i%2==0 else 22)*math.cos(i*math.pi/5)) for i in range(10)];d.polygon(P,fill=k)
for i in range(4):
    a=math.radians(-54+36*i);g=Image.new('RGBA',(60,60),(0,0,0,0));ImageDraw.Draw(g).text((30,30),'清华大学'[i],font=F(S,44),fill=k,anchor='mm');g=g.rotate(-math.degrees(a),3);im.alpha_composite(g,(int(cx+124*math.sin(a)-30),int(cy-124*math.cos(a)-30)))
for i in range(12):
    a=math.radians(110+140*i/11);x,y=cx+124*math.sin(a),cy-124*math.cos(a);d.ellipse([x-8,y-8,x+8,y+8],fill=k)
g=Image.new('RGBA',im.size,(48,22,8,0));e=ImageDraw.Draw(g)
for r,m2 in((470,8),(535,10)):
    for i in range(m2):
        x=60+264*i/(m2-1)
        for q in range(5):u,v=x+rng.uniform(-9,9),r+rng.uniform(-13,13);h=rng.uniform(4,9);e.line([u-h,v,u+h,v+rng.uniform(-2,2)] if q%2 else [u,v-h,u+rng.uniform(-3,3),v+h],fill=(48,22,8,200),width=3)
im.alpha_composite(g.filter(ImageFilter.GaussianBlur(1.8)))
im.save(T2+'seal.png')
# what one sees through the panes (opaque, on a bent card outside): 1 ginkgo and conifers (ref 10), 2 creeper in autumn (ref 11, 12), 3 green trees (ref 09); 3.6 x 5.2 m
rng=np.random.default_rng(8);W_,H_=708,1024;yy,xx=np.mgrid[0:H_,0:W_]
def nz(o0,o1,p):return noise(n,o0,o1,p)[:H_,:W_]
def sky(hz,c1=(236,241,246),c2=(196,206,204)):
    t=np.clip(yy/H_*1.3,0,1)[...,None];a=C(*c1)*(1-t)+C(*c2)*t
    for c,y0,k in hz:   # layers of hazy trees, the top edge from noise
        g=nz(2,8,.62);m=np.clip((yy/H_-y0+(g-.5)*.55)*9,0,1)[...,None]*k;a=a*(1-m)+C(*c)*(.72+.56*nz(4,9,.75)[...,None])*m
    return Image.fromarray(np.clip(a,0,255).astype('u1')).filter(ImageFilter.GaussianBlur(2.2))
def dab(d,x,y,r,c):
    a=rng.uniform(0,6.28);k=rng.uniform(.8,1.2);c=tuple(int(max(0,min(255,q*k))) for q in c);P=[(x+r*q*math.cos(a+t),y+r*q*math.sin(a+t)) for t,q in((0,1.2),(1.1,.7),(2.2,.95),(3.14,.5),(4.1,.95),(5.2,.7))];d.polygon(P,fill=c)
# 1
G1=nz(3,6,.6)
im=sky([((150,162,150),.30,.75),((112,134,110),.50,.85),((92,112,88),.78,.9)]);d=ImageDraw.Draw(im)
for x0,y0,w in((610,150,150),(40,330,130),(690,300,120)):   # conifers: drooping tiers
    for y in range(y0,1010,9):
        k=min(1,(y-y0)/420)*w
        for i in range(int(5+k/7)):x=x0+rng.normal(0,.45)*k;h=rng.uniform(8,20);d.line([x,y,x+rng.uniform(-9,9),y+h],fill=[(62,84,70),(78,102,82),(50,70,58),(98,120,98)][rng.integers(4)],width=int(rng.integers(2,5)))
for x0,y0,y1,w in((350,215,960,165),(520,480,980,110),(200,560,980,110)):   # ginkgo
    d.line([x0,y0+60,x0+6,1023],fill=(92,78,58),width=7)
    for i in range(int(w*22)):
        t=rng.random()**.75;y=y0+(y1-y0)*t;k=w*min(1,.22+t*1.1)*(1.1-.5*max(0,t-.6)/.4);x=x0+rng.normal(0,.46)*k
        if G1[int(max(0,min(1023,y))),int(max(0,min(707,x)))]<.43:continue
        dab(d,x,y,rng.uniform(4,8),[(236,190,36),(222,168,26),(246,212,84),(204,150,30),(190,170,60)][rng.integers(5)])
im.filter(ImageFilter.GaussianBlur(.9)).convert('RGBA').save(T2+'view1.png')
# 2
im=sky([((172,190,140),.18,.7),((150,172,110),.5,.75)],(238,242,240),(206,216,196)).filter(ImageFilter.GaussianBlur(5));d=ImageDraw.Draw(im)
for b in range(24):
    x,y=rng.uniform(-10,W_+10),rng.uniform(-60,60);h=0.;kind=rng.integers(3);Lm=rng.uniform(500,1100)
    while y<Lm:
        q=(x,y);x+=math.sin(h)*9;y+=9*math.cos(h);h=max(-.7,min(.7,h+rng.normal(0,.2)));h*=.95;d.line([*q,x,y],fill=(104,88,66),width=2)
        for _ in range(2):
            if rng.random()<.62:
                pal=[[(120,164,46),(168,190,62),(204,206,88),(92,138,40)],[(186,74,78),(204,116,92),(168,58,66),(200,152,74)],[(196,196,70),(222,178,64),(150,176,60),(214,122,72)]][kind if rng.random()<.8 else rng.integers(3)]
                r=rng.uniform(9,17);u,v=x+rng.uniform(-22,22),y+rng.uniform(-8,16);c=tuple(int(min(255,z*rng.uniform(.85,1.18))) for z in pal[rng.integers(4)]);sx=rng.uniform(.6,1);d.polygon([(u,v+r*1.3),(u-r*sx,v+.2*r),(u-.7*r*sx,v-.8*r),(u,v-.4*r),(u+.7*r*sx,v-.8*r),(u+r*sx,v+.2*r)],fill=c);d.line([u,v-.4*r,u,v+r],fill=tuple(int(z*.8) for z in c),width=1)
im.filter(ImageFilter.GaussianBlur(.7)).convert('RGBA').save(T2+'view2.png')
# 3
im=sky([((176,192,150),.10,.7),((132,156,96),.42,.8),((98,122,70),.72,.85)]);d=ImageDraw.Draw(im)
for x0,x1,w in((150,190,20),(470,430,26),(620,650,14)):
    d.line([x0,1023,x1,420],fill=(96,88,74),width=w)
    for i in range(9):y=rng.uniform(260,820);x=x0+(x1-x0)*(1023-y)/603;d.line([x,y,x+rng.uniform(-170,170),y-rng.uniform(60,190)],fill=(102,94,78),width=int(rng.integers(3,8)))
cl=[(rng.uniform(0,W_),rng.uniform(80,1000),rng.uniform(40,105)) for _ in range(62)]
for i in range(9000):
    x0,y0,w=cl[rng.integers(len(cl))];dab(d,x0+rng.normal(0,.5)*w,y0+rng.normal(0,.36)*w,rng.uniform(4,8),[(132,168,66),(160,190,88),(108,144,54),(186,202,110),(88,122,50),(206,204,96)][rng.integers(6)])
im.filter(ImageFilter.GaussianBlur(.9)).convert('RGBA').save(T2+'view3.png')
