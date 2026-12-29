import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
T=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';P='in_mmwyyt_hall_';rng=np.random.default_rng(7)
def noise(h,w,sy,sx,p=1.):
    """tileable noise, feature sizes in px"""
    f=np.fft.rfft2(rng.standard_normal((h,w)));y=np.fft.fftfreq(h)[:,None]*sy;x=np.fft.rfftfreq(w)[None]*sx
    n=np.fft.irfft2(f/(1+(x*x+y*y)*6.)**p,(h,w));return (n-n.mean())/n.std()
def lin(c):return np.array([int(c[i:i+2],16) for i in(1,3,5)],float)
def nrm(H,k):
    gx=(np.roll(H,-1,1)-np.roll(H,1,1))*k;gy=(np.roll(H,-1,0)-np.roll(H,1,0))*k;n=np.dstack([-gx,gy,np.ones_like(H)]);n/=np.linalg.norm(n,axis=2,keepdims=True);return ((n*.5+.5)*255).clip(0,255).astype('u1')
def save(name,c,H,r,k=1.):
    Image.fromarray(c.clip(0,255).astype('u1')).save(T+P+name+'_c.jpg',quality=90);Image.fromarray(nrm(H,k)).save(T+P+name+'_n.png');Image.fromarray((r*255).clip(0,255).astype('u1')).save(T+P+name+'_r.jpg',quality=90)
def grain(h,w,a):
    """horizontal wood figure, -1..1"""
    g=noise(h,w,5*a,260*a,1.1)*.55+noise(h,w,1.6,70*a,1.)*.3+noise(h,w,60*a,500*a,1.4)*.25;return g/g.std()
# wall veneer, fine horizontal figure
g=grain(1024,1024,1.);b=lin('#97693f');c=b*(1+g[...,None]*np.array([.05,.065,.085]));save('wood',c,g*.12,.46+.03*g,.5)
g=grain(1024,1024,1.);b=lin('#774c2d');c=b*(1+g[...,None]*np.array([.075,.10,.13]));save('wood2',c,g*.12,.42+.03*g,.5)
# ribs, upright figure, a little lighter
g=grain(512,512,.8).T;b=lin('#c0905c');c=b*(1+g[...,None]*np.array([.07,.09,.12]));save('rib',c,g*.1,.45+.03*g,.5)
# floors: boards along u
def boards(name,col,n,L,gap,var,r0,gr=.09,size=1024):
    H=np.zeros((size,size));C=np.zeros((size,size,3));g=grain(size,size,1.);bh=size//n;R=np.full((size,size),r0)
    for i in range(n):
        o=int(rng.integers(0,size));cuts=sorted((o+int(size*j/L+rng.integers(-40,40)))%size for j in range(L));t=np.zeros(size);k=np.zeros(size,int)
        ids=np.searchsorted(cuts,np.arange(size))%L;tone=rng.normal(0,var,L);hue=rng.normal(0,var*.5,L);sh=rng.integers(0,size,L)
        for j in range(L):
            m=ids==j;row=slice(i*bh,(i+1)*bh);gg=np.roll(g[row],sh[j],1)[:,m];C[row][:,m]=col*(1+tone[j]+gg[...,None]*np.array([gr,gr*1.15,gr*1.35]))*np.array([1,1+hue[j],1+2*hue[j]])
        H[i*bh:i*bh+2]=-1;C[i*bh:i*bh+2]*=gap
        for q in cuts:H[i*bh:(i+1)*bh,q:q+2]=-1;C[i*bh:(i+1)*bh,q:q+2]*=gap
    save(name,C,H*.8+g*.05,R+.03*g,1.)
boards('floor',lin('#a27d4b'),10,2,.68,.04,.32,.05);boards('stage',lin('#40312a'),10,2,.55,.12,.36,.14)
# foyer marble: cream slabs .9 m, two by two
g=noise(1024,1024,220,260,1.3)*.5+noise(1024,1024,40,60,1.2)*.35+np.abs(noise(1024,1024,150,60,1.4))*-.5;c=lin('#d3c6ae')*(1+g[...,None]*np.array([.035,.045,.065]));H=np.zeros((1024,1024))
for q in(0,512):c[q:q+3]*=.72;c[:,q:q+3]*=.72;H[q:q+3]=-1;H[:,q:q+3]=-1
save('marble',c,H*.4,.14+.02*g,1.)
# ---- carving: height fields drawn with PIL, mapped once or tiled
def relief(name,im,base,dark,k,gr=.05,blur=1.5):
    h=np.asarray(im.filter(ImageFilter.GaussianBlur(blur)),float)/255;hh,w=h.shape;ao=h-np.asarray(im.filter(ImageFilter.GaussianBlur(9)),float)/255;g=grain(hh,w,1.) if hh==w else noise(hh,w,4,120)
    c=lin(base)*(1-dark*(1-h)[...,None])*(1+ao[...,None]*.45)*(1+g[...,None]*gr);save(name,c,h*6,.48+0*h,k)
def spiral(d,x,y,r,a0,s,w,turn=1.75):
    p=[]
    for i in range(46):t=i/45;rr=r*(1-t*.86);a=a0+s*t*turn*2*np.pi;p.append((x+rr*np.cos(a),y+rr*np.sin(a)))
    d.line(p,fill=255,width=w,joint='curve');[d.ellipse((q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2),fill=255) for q in(p[0],p[-1])];d.ellipse((p[-1][0]-w*.9,p[-1][1]-w*.9,p[-1][0]+w*.9,p[-1][1]+w*.9),fill=255)
def key(d,x,y,s,w,fx,fy):
    """one angular spiral (hui wen) in a cell of size s"""
    q=[(0,0),(1,0),(1,1),(.22,1),(.22,.42),(.62,.42),(.62,.66)];d.line([(x+(a if fx>0 else 1-a)*s,y+(b if fy>0 else 1-b)*s) for a,b in q],fill=255,width=w)
# door leaf: angular scroll dragon panel, mirrored on the other leaf (uv)
im=Image.new('L',(512,1024),0);d=ImageDraw.Draw(im);d.rectangle((6,6,505,1017),outline=255,width=16);d.rectangle((34,34,477,989),outline=170,width=6);w=15
for r in range(9):
    for c_ in range(4):
        x,y=54+c_*104,56+r*104;fx=1 if (r+c_)%2 else -1;fy=1 if r%2 else -1
        if (r*3+c_)%5<3:key(d,x,y,80,w,fx,fy)
        else:spiral(d,x+42,y+42,40,(.5 if fy>0 else 1.5)*np.pi,fx,w)
for r in range(8):
    y=56+r*104+80
    for c_ in range(4):
        if (r+c_)%2:d.line((54+c_*104+40,y,54+c_*104+40,y+26),fill=255,width=w)
        if (r*2+c_)%3==0 and c_<3:d.line((54+c_*104+78,y-30,54+c_*104+108,y-30),fill=255,width=w)
relief('door',im,'#a97644',.40,.55)
# scroll work, tileable: spirals of three sizes packed at random (cornice ends, brackets); cloud: flowing contour lines (header over the stage)
r3=np.random.default_rng(5);im2=Image.new('L',(1024,1024),0);d=ImageDraw.Draw(im2);C=[]
for R,n in((78,900),(52,2500),(30,6000)):
    for _ in range(n):
        x,y=r3.uniform(0,1024,2);dd=lambda u,v:np.hypot((x-u+512)%1024-512,(y-v+512)%1024-512)
        if all(dd(u,v)>(R+q)*.90 for u,v,q in C):C.append((x,y,R))
for i,(x,y,R) in enumerate(C):
    for ox in(-1024,0,1024):
        for oy in(-1024,0,1024):spiral(d,x+ox,y+oy,R*.92,i*2.4,1 if i%2 else -1,max(9,int(R*.21)),1.6)
relief('orn',im2,'#ba854d',.5,.5)
q=noise(1024,1024,260,420,1.6);relief('cloud',Image.fromarray((np.clip(.5+1.3*np.cos(2*np.pi*1.9*q),0,1)*255).astype('u1')),'#8a5531',.22,.4)
# fret of raised bars in the foyer: a labyrinth of bars, tileable, 12 x 12 bars of .11 m
r2=np.random.default_rng(12);n=12;E=set();seen={(0,0)};st=[(0,0,(1,0))]
while st:
    x,y,l=st[-1];o=[d for d in((1,0),(-1,0),(0,1),(0,-1)) if ((x+d[0])%n,(y+d[1])%n) not in seen]
    if not o:st.pop();continue
    d=l if l in o and r2.random()<.62 else o[int(r2.integers(len(o)))];q=((x+d[0])%n,(y+d[1])%n);E.add((x,y,d));seen.add(q);st.append((*q,d))
im=Image.new('L',(1056,1056),0);d_=ImageDraw.Draw(im);c=88;hw=25
for x,y,d in E:
    x0,y0=x*c+44,y*c+44;x1,y1=x0+d[0]*c,y0+d[1]*c
    for ox in(-1056,0,1056):
        for oy in(-1056,0,1056):d_.rectangle((min(x0,x1)-hw+ox,min(y0,y1)-hw+oy,max(x0,x1)+hw+ox,max(y0,y1)+hw+oy),fill=255)
im=im.resize((1024,1024),Image.LANCZOS)
relief('fret',im,'#a37c4c',.14,.5)
# ---- signs
D='/System/Library/Fonts/';import os
kai=next((p for p in('/System/Library/AssetsV2/com_apple_MobileAsset_Font7/','') if 0),None)
def font(names,s):
    for n,i in names:
        try:return ImageFont.truetype(n,s,index=i)
        except Exception:pass
    raise SystemExit('no font')
SONG=[(D+'Supplemental/Songti.ttc',1),(D+'Supplemental/Songti.ttc',0)];HEI=[(D+'Hiragino Sans GB.ttc',1),(D+'PingFang.ttc',0),(D+'STHeiti Medium.ttc',0)]
def mask(name,w,h,lines,bg):
    """dark plate with the letters cut out: a glowing face behind shows through"""
    a=Image.new('L',(w,h),255);d=ImageDraw.Draw(a)
    for t,f,x,y,sp in lines:
        W=sum(f.getlength(q)+sp for q in t)-sp;X=x-W/2
        for q in t:d.text((X,y),q,font=f,fill=0,anchor='lm');X+=f.getlength(q)+sp
    o=Image.new('RGBA',(w,h),bg+(255,));o.putalpha(a);o.save(T+f'ins_mmwyyt_hall_{name}.png')
fit=lambda t,f,w:(w-sum(f.getlength(q) for q in t))/(len(t)-1);a,b=('交响乐队·键盘队 皮亚佐拉专场音乐会',font(SONG,43)),('PIAZZOLLA SPECIAL CONCERT',font([(D+'Supplemental/Courier New Bold.ttf',0)],41));mask('led',1024,92,[(*a,512,25,fit(*a,945)),(*b,512,68,fit(*b,890))],(26,21,20))
a=Image.new('L',(96,640),255);d=ImageDraw.Draw(a);f=font(HEI,60)
for i,q in enumerate('一步之遥'):d.text((48,215+i*78),q,font=f,fill=0,anchor='mm')
o=Image.new('RGBA',(96,640),(24,24,26,255));o.putalpha(a);o.save(T+'ins_mmwyyt_hall_post.png')
def ink(name,w,h,lines,col):
    o=Image.new('RGBA',(w,h),col+(0,));d=ImageDraw.Draw(o)
    for t,f,x,y,sp in lines:
        W=sum(f.getlength(q)+sp for q in t)-sp;X=x-W/2
        for q in t:d.text((X,y),q,font=f,fill=col+(255,),anchor='lm');X+=f.getlength(q)+sp
    o.save(T+f'ins_mmwyyt_hall_{name}.png')
KAI=[(D+'Supplemental/Kaiti.ttc',1),(D+'Kaiti.ttc',1)]+SONG
ink('motto',1024,110,[('自强不息  厚德载物',font(KAI,88),512,55,14)],(214,168,82))
ink('stalls',512,140,[('池座入口（单号）',font(HEI,50),256,38,2),('Stalls (odd-numbered)',font([(D+'Supplemental/Arial.ttf',0)],36),256,102,2)],(236,232,222))
ink('hydrant',256,110,[('消火栓',font(HEI,50),128,32,6),('Fire Hydrant',font([(D+'Supplemental/Arial.ttf',0)],34),128,84,1)],(236,232,222))
o=Image.new('RGBA',(320,128),(4,60,30,0));d=ImageDraw.Draw(o);d.rectangle((0,0,319,127),outline=(3,50,25,255),width=7);f=font(HEI,86)
d.text((120,64),'出口',font=f,fill=(3,40,20,255),anchor='mm');d.rectangle((228,22,300,106),outline=(3,40,20,255),width=6);d.ellipse((258,30,272,44),fill=(3,40,20,255));d.line([(265,46),(262,72),(250,96)],fill=(3,40,20,255),width=9);d.line([(262,72),(280,96)],fill=(3,40,20,255),width=9);d.line([(248,56),(264,52),(282,62)],fill=(3,40,20,255),width=7)
o.save(T+'ins_mmwyyt_hall_exit.png')
