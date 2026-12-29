"""textures and signs of blender/in_mmwl_mfh.py, all drawn here (numpy, PIL)"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
T=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';ID='in_mmwl_mfh_';rng=np.random.default_rng(11)
def noise(h,w,a=1.,sx=1.,sy=1.,lo=1,hi=1e9,seed=0):
    r=np.random.default_rng(seed);fy=np.fft.fftfreq(h)[:,None]*h*sy;fx=np.fft.fftfreq(w)[None]*w*sx;f=np.sqrt(fx*fx+fy*fy);A=np.where((f>=lo)&(f<=hi),1/np.maximum(f,1e-6)**a,0);n=np.fft.ifft2(np.fft.fft2(r.standard_normal((h,w)))*A).real;return (n-n.mean())/n.std()
S=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
lerp=lambda a,b,t:np.array(a,float)*(1-t[...,None])+np.array(b,float)*t[...,None]
def save(n,c,h,r,k=1.):
    Image.fromarray(np.clip(c,0,255).astype('u1')).save(T+ID+n+'_c.jpg',quality=90)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;N=np.dstack([-dx,dy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
    q=max(1,h.shape[0]//1024);z=(h.shape[1]//q,h.shape[0]//q);Image.fromarray(((N*.5+.5)*255).astype('u1')).resize(z).save(T+ID+n+'_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).resize(z).save(T+ID+n+'_r.jpg',quality=90)
def boards(n,w,rows,joints,dark,light,seed,rough,scr=0,gap=.35,spread=.16):
    """boards lying along x"""
    R=np.random.default_rng(seed);C=np.zeros((w,w,3));r=np.full((w,w),rough);h=np.zeros((w,w));k=w//rows
    a=noise(w,w,1.05,14,1,3,seed=seed);b=noise(w,w,.6,26,1,40,seed=seed+1)
    for i in range(rows):
        o=R.integers(w);cut=sorted((np.arange(joints)*w//joints+R.integers(w)+R.integers(-w//9,w//9+1,joints))%w)
        for j in range(joints):
            x0,x1=cut[j],cut[(j+1)%joints];X=np.arange(x0,x1 if x1>x0 else x1+w)%w;s=slice(i*k,i*k+k);sh=R.integers(w);t=S(np.roll(a,sh,0)[s][:,X]*.6+np.roll(b,sh,0)[s][:,X]*.4,-2,2);C[s.start:s.stop,X]=lerp(dark,light,t)*R.uniform(1-spread,1+spread);r[s.start:s.stop,X]+=R.uniform(-.03,.03);C[s.start:s.stop,x0:x0+2]*=gap;h[s.start:s.stop,x0:x0+2]-=.5
        C[i*k:i*k+2]*=gap;h[i*k:i*k+2]-=.5
    if scr:                                                   # scuffs and flakes of a stage floor
        im=Image.new('L',(w,w));d=ImageDraw.Draw(im)
        for _ in range(scr):
            x,y=R.integers(0,w,2);an=R.normal(0,.5) if R.random()<.7 else R.uniform(0,3.14);L=R.exponential(34);d.line([(x,y),(x+L*np.cos(an),y+L*np.sin(an))],fill=int(R.uniform(40,170)),width=1)
        for _ in range(scr//2):x,y=R.integers(0,w,2);q=R.integers(1,4);d.ellipse([x,y,x+q*2,y+q],fill=int(R.uniform(80,220)))
        m=np.array(im)/255.;C=C*(1-m[...,None])+np.array((150,142,136.))*m[...,None];r=r+m*.35
        r+=.06*S(noise(w,w,1.5,1,1,1,seed=seed+5),0,2)
    save(n,C,h,r,1.2)
boards('stage',2048,20,2,(20,16,15),(56,45,42),21,.17,2600,.22,.22)          # 2.4 m: boards .12 x 1.2 m
boards('vinyl',2048,12,2,(46,43,40),(116,109,100),33,.42,120,.55,.13)      # 2.16 m: planks .18 wide
# acoustic boards of the rear wall: 2.4 m = 2 x 4 boards of 1.2 x .6, mottled charcoal, pale chalky joints
w=2048;a=noise(w,w,1.25,1,1,3,seed=51);b=noise(w,w,.55,1,1,30,seed=52);c=noise(w,w,1.8,1,1,1,seed=53);t=S(a*.5+b*.5+c*.35,-2.2,2.4);C=lerp((29,32,34),(70,75,77),t);h=b*.35;r=np.full((w,w),.85)
for i in range(4):
    for j in range(2):C[i*512:i*512+512,j*1024:j*1024+1024]*=rng.uniform(.9,1.1)
g=noise(w,w,1.,1,1,2,seed=54)
for i in range(4):
    s=slice(i*512,i*512+7);C[s]=C[s]*.3;h[s]-=2;m=S(g[i*512+5],-.4,1.4)[None,:,None]*.55;C[i*512+7:i*512+15]=C[i*512+7:i*512+15]*(1-m)+118*m
for j in range(2):
    s=slice(j*1024,j*1024+7);C[:,s]*=.3;h[:,s]-=2;m=S(g[:,j*1024+5],-.4,1.4)[:,None,None]*.55;C[:,j*1024+7:j*1024+15]=C[:,j*1024+7:j*1024+15]*(1-m)+118*m
save('board',C,h,r,.5)
# side panels: taupe, fine upright grain
w=1024;a=noise(w,w,1.,1,12,3,seed=61);b=noise(w,w,.6,1,22,30,seed=62);c=noise(w,w,1.7,1,2,1,seed=63);t=S(a*.5+b*.35+c*.5,-2.2,2.2);save('panel',lerp((84,75,74),(114,104,102),t),b*.3,np.full((w,w),.5),.5)
# beech: rails, nosings, doors (grain along x)
def wood(n,c0,c1,seed,ro):w=512;t=S(noise(w,w,1.1,9,1,2,seed=seed)*.6+noise(w,w,.7,16,1,24,seed=seed+1)*.35,-1.9,1.9);save(n,lerp(c0,c1,t),np.zeros((w,w)),np.full((w,w),ro))
wood('beech',(196,166,120),(224,199,156),71,.38)
C=lerp((214,178,92),(236,206,126),S(noise(512,512,1.1,9,1,2,seed=75),-2,2));h=np.zeros((512,512))
for i in range(0,512,64):C[i:i+9]*=.72;h[i:i+9]=-1.5
save('nose',C,h,np.full((512,512),.4))                                   # grooved nosing, .08 m high tile
# velvet: short upright pile
C=lerp((92,3,42),(138,9,66),S(noise(512,512,.7,1,5,4,seed=81),-2,2));save('velvet',C,noise(512,512,.5,1,1,30,seed=82)*.3,np.full((512,512),.9),.4)
# clock face
im=Image.new('RGBA',(256,256),(214,206,186,255));d=ImageDraw.Draw(im);d.rectangle([10,10,245,245],outline=(120,104,84),width=7);f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',30)
for i in range(1,13):
    q=np.radians(i*30-90);d.text((128+88*np.cos(q),128+88*np.sin(q)),str(i),font=f,fill=(30,28,26),anchor='mm')
d.line([(128,128),(128+50*np.cos(-2.4),128+50*np.sin(-2.4))],fill=(20,20,20),width=8);d.line([(128,128),(128+74*np.cos(-.3),128+74*np.sin(-.3))],fill=(20,20,20),width=5);im.save(T+'ins_mmwl_mfh_clock.png')
