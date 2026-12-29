"""Textures and signs of blender/in_lib_old_hall.py, all drawn here (photos were only looked at)."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
T=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';P='in_lib_old_hall_';rng=np.random.default_rng(31);N=1024
def noise(h,w,sy,sx,p=1.):
    f=np.fft.rfft2(rng.standard_normal((h,w)));y=np.fft.fftfreq(h)[:,None]*sy;x=np.fft.rfftfreq(w)[None]*sx;n=np.fft.irfft2(f/(1+(x*x+y*y)*6.)**p,(h,w));return (n-n.mean())/n.std()
def lin(c):return np.array([int(c[i:i+2],16) for i in(1,3,5)],float)
def nrm(H,k):
    gx=(np.roll(H,-1,1)-np.roll(H,1,1))*k;gy=(np.roll(H,-1,0)-np.roll(H,1,0))*k;n=np.dstack([-gx,gy,np.ones_like(H)]);n/=np.linalg.norm(n,axis=2,keepdims=True);return ((n*.5+.5)*255).clip(0,255).astype('u1')
def save(name,c,H,r,k=1.):
    Image.fromarray(c.clip(0,255).astype('u1')).save(T+P+name+'_c.jpg',quality=90);Image.fromarray(nrm(H,k)).save(T+P+name+'_n.png');Image.fromarray((r*255+0*H).clip(0,255).astype('u1')).save(T+P+name+'_r.jpg',quality=90)
def mix(a,b,t):return a*(1-t[...,None])+b*t[...,None]
def band(n,w):return np.exp(-(n/w)**2)          # thin line where a noise field crosses zero
# buff fossil stone (06 in plain daylight: taupe beige with a pink touch): grain, small brown pits, pale shells, a few soft clouds
def buff(base,k=1.):
    g=noise(N,N,170,170,1.2);s=noise(N,N,5,5,.8);t=noise(N,N,30,22,1.1);u=noise(N,N,60,75,1.3);c=lin(base)*(1+g[...,None]*np.array([.03,.034,.040])*k+s[...,None]*np.array([.030,.032,.036])+t[...,None]*.026*k)
    pit=np.clip((noise(N,N,6,9,1.)-1.45)*1.3,0,1);fl=np.clip((noise(N,N,13,17,1.1)-1.3)*1.1,0,1);sh=np.clip((noise(N,N,10,14,1.1)-1.5)*1.2,0,1);cl=np.clip(u-1.2,0,1)
    c=mix(c,lin('#a98d74'),fl*.45);c=mix(c,lin('#836a55'),pit*.6);c=mix(c,lin('#ddd0bd'),sh*.55);c=mix(c,lin('#a58a77'),cl*.35);return c,pit
c,p=buff('#bcad91');save('buff',c,-p*.6,.30+.06*p,.8)
# ashlar of the stair pit: courses .34 m (4 to a tile of 1.36 m), blocks of different length, one joint .07 m above the lower edge of the tile
c,p=buff('#d2c5b1',1.);H=-p*.6;ch=N//4;o=int(N*(1-.07/1.36))
for i in range(4):
    y=(o+i*ch)%N;x0=int(rng.integers(0,N));cut=sorted(((x0+q)%N) for q in(0,int(N*rng.uniform(.38,.62))));rows=[(y+j)%N for j in range(ch)]
    m=np.zeros(N,bool);m[cut[0]:cut[1]]=True;tn=rng.normal(0,.035,2);sub=c[rows];sub[:,m]*=1+tn[0];sub[:,~m]*=1+tn[1];c[rows]=sub
    for q in cut:c[np.ix_(rows,[q,(q+1)%N])]*=.72;H[np.ix_(rows,[q,(q+1)%N])]=-2
    for j in(0,1):c[(y+j)%N]*=.72;H[(y+j)%N]=-2
save('ash',c,H,.40+.05*p,.8)
# white marble (01 03 06): warm white, broken warm grey veins of uneven width that branch along a steep slant, faint clouds beside them, ochre stains (2.2 m)
def warp(f,ax,ay):      # shifts a tiling field by two other tiling fields
    y,x=np.mgrid[:N,:N];return f[(y+ay).astype(int)%N,(x+ax).astype(int)%N]
def slant(sy,sx,p):     # noise drawn out along a diagonal that still tiles
    n=noise(N,N,sy,sx,p);y,x=np.mgrid[:N,:N];return n[y,(x+y)%N]
ax,ay=noise(N,N,120,120,1.5)*26+noise(N,N,30,30,1.2)*7,noise(N,N,120,120,1.5)*26+noise(N,N,30,30,1.2)*7
w=np.clip(.55+.5*noise(N,N,90,90,1.2),.12,1.6);V=np.zeros((N,N));C=V.copy()
for sy,sx,lv,wd,am in((330,110,0.,.040,1.),(300,90,.9,.030,1.),(150,50,-.5,.034,.75),(110,60,.7,.036,.55),(70,60,0.,.035,.28)):
    f=warp(slant(sy,sx,1.5),ax,ay)-lv;gt=np.clip(.35+.75*noise(N,N,130,130,1.3),0,1);V=np.maximum(V,band(f,wd*w)*am*gt);C=np.maximum(C,band(f,wd*7)*am*gt)
c=lin('#e6e0d4')*(1+noise(N,N,140,140,1.2)[...,None]*.012+noise(N,N,40,40,1.2)[...,None]*.006);c=mix(c,lin('#bdb5a5'),np.clip(C*.62,0,1));c=mix(c,lin('#74695a'),np.clip(V*.95,0,.72));c=mix(c,lin('#bfa676'),np.clip(noise(N,N,60,40,1.3)-1.5,0,1)*.40);save('vein',c,0*C,.17,1.)
# spandrel marble: cloudy cells in a gold net (1.5 m)
y,x=np.mgrid[:N,:N].astype(float);d1=noise(N,N,60,60,1.2)*13;d2=noise(N,N,60,60,1.2)*13;pt=rng.uniform(0,N,(230,2));X=(x+d1)%N;Y=(y*.62+d2)%(N*.62);a=np.full((N,N),1e9);b=a.copy();pt[:,1]*=.62
for u,v in pt:
    dx=np.abs(X-u);dx=np.minimum(dx,N-dx);dy=np.abs(Y-v);dy=np.minimum(dy,N*.62-dy);d=np.hypot(dx,dy);b=np.minimum(np.maximum(a,d),b);a=np.minimum(a,d)
net=np.exp(-((b-a)/5.5)**2)*np.clip(.55+.5*noise(N,N,140,140,1.2),0,1);c=lin('#e8e1d3')*(1+noise(N,N,50,40,1.2)[...,None]*np.array([.022,.028,.04]));c=mix(c,lin('#ae9a82'),net*.75);c=mix(c,lin('#cdbda6'),np.clip(noise(N,N,90,60,1.2)-.4,0,1)*.6);save('brec',c,0*net,.2,1.)
# hall floor: polished cream slabs .75 m, 4 x 4 (3 m)
g=noise(N,N,120,60,1.2);v=band(slant(160,60,1.3),.05);c=lin('#dbd2c2')*(1+g[...,None]*np.array([.018,.022,.032]));c=mix(c,lin('#b9aa8f'),v*.16);H=np.zeros((N,N));q=N//4
for i in range(4):
    for j in range(4):c[i*q:(i+1)*q,j*q:(j+1)*q]*=1+rng.normal(0,.022)
for k in range(4):
    for a_ in(0,):c[k*q]*=.74;c[:,k*q]*=.74;H[k*q]=-1;H[:,k*q]=-1
save('floor',c,H*.25,.11+.02*g,.5)
# stair marble, white-grey, one piece per step (1.5 m)
g=slant(150,40,1.2);v=band(slant(200,70,1.3)+.3*noise(N,N,40,40),.035);c=lin('#dbd8d1')*(1+g[...,None]*.02);c=mix(c,lin('#9b9992'),v*.45);save('step',c,0*g,.26,1.)
# plain terrazzo of the reading rooms behind the arches (.8 m, one slab)
c=lin('#cfcac0')*(1+noise(N,N,140,140,1.2)[...,None]*.015);s=noise(N,N,5,5,1.);c=mix(c,lin('#8f8a80'),np.clip(s-1.7,0,1)*.7);c=mix(c,lin('#f0ede6'),np.clip(-s-1.7,0,1)*.7);H=np.zeros((N,N));c[:3]*=.8;c[:,:3]*=.8;save('terr',c,H,.18,1.)
# dark reddish wood of the desk and near-black wood of cases and doors (.8 m)
def wood(name,col,a,r):
    g=noise(N,N,5,320,1.1)*.55+noise(N,N,1.6,90,1.)*.35+noise(N,N,60,500,1.4)*.3;save(name,lin(col)*(1+g[...,None]*np.array([a,a*1.2,a*1.4])),g*.1,r+.03*g,.5)
wood('desk','#4a2719',.13,.28);wood('dark','#2c211c',.13,.34)
# pierced radiator grille: gilt squares with diagonals on black (.16 m, 4 x 4)
im=Image.new('L',(512,512),0);d=ImageDraw.Draw(im)
for i in range(-1,5):
    for j in range(-1,5):
        a_=i*128;b_=j*128;d.line((a_,b_,a_+128,b_+128),fill=255,width=17);d.line((a_+128,b_,a_,b_+128),fill=255,width=17);d.line((a_,b_,a_+128,b_),fill=255,width=17);d.line((a_,b_,a_,b_+128),fill=255,width=17);d.ellipse((a_-20,b_-20,a_+20,b_+20),fill=255)
m=np.asarray(im.filter(ImageFilter.GaussianBlur(1.5)),float)/255;c=mix(np.zeros((512,512,3))+lin('#17120c'),lin('#7d6434'),m);save('grille',c,m*4,.6-.2*m,.6)
# louvred cover, dark olive green (.10 m, 4 slats)
y=(np.arange(512)%128)/128.;c=lin('#4a5140')[None,None]*np.where(y<.72,1.05-.35*y,.25)[:,None,None]*np.ones((512,512,1));save('louvre',c,(y[:,None]*np.ones((512,512)))*2,.55,.5)
# books on the shelves behind the grille (2 m wide, 1 shelf .4 m high): spines only, no lettering
im=Image.new('RGB',(1024,512),(20,18,16));d=ImageDraw.Draw(im);pal=['#6b2a22','#2d3b4a','#7a6a4c','#c7bda5','#3c4a36','#54483a','#8d3b2c','#a89670','#26282c','#d8d2c2','#5c5f66']
for r in(0,1):
    x=0
    while x<1024:
        w=int(rng.integers(10,34));h=int(rng.integers(168,226));k=rng.uniform(.75,1.05);cc=tuple(int(v*k) for v in lin(pal[int(rng.integers(len(pal)))]));d.rectangle((x,r*256+246-h,x+w-2,r*256+246),fill=cc);d.rectangle((x,r*256+246-h+22,x+w-2,r*256+246-h+27),fill=tuple(int(v*.6+80) for v in cc));x+=w+(int(rng.integers(8,60)) if rng.random()<.04 else 0)
    d.rectangle((0,r*256+246,1024,r*256+256),fill=(92,96,92))
save('books',np.asarray(im,float),np.zeros((512,1024)),.6,1.)
# ---- signs (RGBA)
def sign(name,im):im.save(T+'ins_lib_old_hall_'+name+'.png')
def font(z,cn=True):
    return ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc' if cn else '/System/Library/Fonts/Helvetica.ttc',z)
im=Image.new('RGBA',(512,210),(6,60,36,255));d=ImageDraw.Draw(im);d.rectangle((8,8,503,201),outline=(120,230,160,255),width=5);d.text((256,82),'安 全 出 口',font=font(88),fill=(150,255,190,255),anchor='mm');d.text((256,164),'E X I T',font=font(46,False),fill=(150,255,190,255),anchor='mm');sign('exit',im)
# outside the windows: (a) creeper close to the glass, cut-out; (b) garden trees on a board behind, opaque, 3 pictures of one panorama (15 x 5.4 m)
def creeper(name,seed,cols,trails,dens):
    r=np.random.default_rng(seed);W,H_=720,1020;im=Image.new('RGBA',(W,H_),tuple(int(v) for v in lin(cols[0]))+(0,));d=ImageDraw.Draw(im);pt=[]
    for x,y,a,n,b in trails:          # start (0..1), heading in degrees, steps, drift of the heading
        x*=W;y*=H_;a=np.radians(a);P=[]
        for _ in range(n):P.append((x,y));a+=r.normal(0,.14)+b;x+=15*np.cos(a);y-=15*np.sin(a)
        d.line(P,fill=(74,60,44,255),width=3);pt+=P
    for x,y in pt:
        for _ in range(int(r.poisson(2.3*dens))):
            u,v=x+r.normal(0,21),y+abs(r.normal(0,24))-8;s=r.uniform(6,13);a=np.pi/2+r.normal(0,.5);col=cols[int(r.integers(len(cols)))];k=r.uniform(.55,1.15);q=[]
            for t,rr in((0,1.1),(.42,.66),(.95,.95),(1.5,.60),(2.25,.72),(3.14,.40),(4.03,.72),(4.78,.60),(5.33,.95),(5.86,.66)):q.append((u+s*rr*np.cos(a+t),v+s*rr*np.sin(a+t)))
            f=tuple(int(min(255,c_*k)) for c_ in lin(col));d.polygon(q,fill=f+(255,));d.line((u,v,u+s*np.cos(a),v+s*np.sin(a)),fill=tuple(int(c_*.86) for c_ in f)+(255,),width=1)
    sign(name,im)
Gr=['#8fa82a','#7d9a24','#a9b83a','#65861f','#b0a638'];Rd=['#8f4a34','#a0683c','#7f3c30','#a88a48','#b59a78','#8fa82a','#7d9a24','#a55232','#90973a']
creeper('ivya',1,Gr,[(.0,1.,80,60,.0),(.12,1.,95,62,-.004),(.30,1.,85,40,.01),(-.02,.55,10,45,-.01),(1.,.30,170,34,.01),(.75,1.,95,30,0.),(.1,.12,-10,40,0.),(.5,1.,75,60,.0)],1.7)
creeper('ivyb',2,Rd,[(.45,1.02,95,66,0.),(.62,1.02,85,66,0.),(.80,1.02,95,66,.002),(.95,1.02,92,64,.0),(.30,.10,-15,40,-.02),(.02,.75,35,44,-.01),(.70,.5,60,34,.01),(1.0,.62,165,40,-.01),(.55,.02,-70,40,0.),(.05,1.02,85,50,0.)],2.1)
creeper('ivyc',3,Gr[:3]+Rd,[(.05,1.02,85,64,0.),(.25,1.02,92,60,0.),(.55,1.02,80,50,0.),(.0,.35,-5,46,.0),(.9,1.02,97,60,.0),(.98,.62,170,40,.01),(.35,.02,-75,36,.01)],1.8)
PW_,PH=3000,1080;r=np.random.default_rng(8);bl=lambda sg:lambda i:i.filter(ImageFilter.GaussianBlur(sg))
y=np.linspace(1,0,PH)[:,None]*np.ones((1,PW_));g1=noise(PH,PW_,320,260,1.3);g2=noise(PH,PW_,90,80,1.2);g3=noise(PH,PW_,26,22,1.1);g4=noise(PH,PW_,7,6,.9)
sky=lin('#e3ecef')*np.ones((PH,PW_,1));far=mix(lin('#5d766e')+0*sky,lin('#9db3a4'),np.clip(.5+.3*g2+.2*g3,0,1));c=mix(sky,far,np.clip((.9-1.5*y+.45*g1+.30*g2+.25*g3+.10*g4)*2.2+.4,0,1))
im=Image.fromarray(c.clip(0,255).astype('u1'));d=ImageDraw.Draw(im)
def limb(x,y,a,L,w,k):
    if k==0 or w<2:return
    n=6
    for i in range(n):x2,y2=x+L/n*np.cos(a),y-L/n*np.sin(a);d.line((x,y,x2,y2),fill=(86,84,72),width=int(w*(1-.35*i/n)));x,y=x2,y2;a+=r.normal(0,.09)
    for _ in range(3):limb(x,y,a+r.normal(0,.55),L*.72,w*.58,k-1)
for x0 in(260,760,1330,1880,2380,2800):limb(x0+r.uniform(-60,60),PH,np.pi/2+r.normal(0,.08),r.uniform(260,360),r.uniform(26,46),5)
c=np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)),float);h=lambda *q:noise(PH,PW_,*q)
for col,hi,th,sd in(('#2c4430','#6f8c52',.15,0),('#3d5a28','#93a542',.45,1),('#7a6a24','#bfa544',1.15,2)):      # crowns, near and yellowing ones last
    b1=noise(PH,PW_,200,170,1.2);b2=h(40,34,1.1);b3=h(9,8,.9);m=np.clip((b1*.55+b2*.45+b3*.62-th+.35*(1-y))*3.,0,1);t=np.clip(.40+.30*b2+.55*b3,0,1);c=mix(c,mix(lin(col)+0*c,lin(hi),t),m*.92)
c=c*.94+lin('#d5dde0')*.06      # dusty glass
im=Image.fromarray(c.clip(0,255).astype('u1')).filter(ImageFilter.GaussianBlur(1.1))
for i in range(3):sign('park'+'abc'[i],im.crop((i*1000,0,i*1000+1000,PH)).resize((900,972),Image.LANCZOS).quantize(96,dither=Image.Dither.NONE).convert('RGBA'))
# paper notes on the desk: tinted sheets with grey bars, the words cannot be read in the photo
im=Image.new('RGBA',(256,180),(244,200,214,255));d=ImageDraw.Draw(im)
for i,w in enumerate((150,190,170,120)):d.rectangle((128-w//2,28+i*34,128+w//2,42+i*34),fill=(150,60,96,255))
sign('note',im)
im=Image.new('RGBA',(512,150),(0,0,0,0));d=ImageDraw.Draw(im)      # red dot matrix, two lines
for r_ in(0,1):
    for k in range(9):
        x=8+k*56;y=10+r_*74;d.rectangle((x,y,x+42,y+42),fill=(255,60,70,255))
sign('led',im)
# covers of the showcases' books and sheets
im=Image.new('RGBA',(512,256),(214,186,92,255));d=ImageDraw.Draw(im)
for x,y,w,h,c_ in((30,60,96,130,'#efe9da'),(150,50,70,110,'#5b6b58'),(240,70,110,130,'#f2efe6'),(375,55,80,120,'#7b3a30'),(462,90,40,90,'#e8e0cc')):d.rectangle((x,y,x+w,y+h),fill=tuple(int(v) for v in lin(c_))+(255,),outline=(90,80,60,255));[d.line((x+12,y+18+i*13,x+w-12,y+18+i*13),fill=(120,112,98,255),width=3) for i in range(int((h-30)/13))]
sign('case',im)
