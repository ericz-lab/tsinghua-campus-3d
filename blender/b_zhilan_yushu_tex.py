"""python (numpy, pillow) blender/b_zhilan_yushu_tex.py -> tex/zyt_*: weathered paint of the concrete frame (cream of 芝兰园, white of 玉树园), pavers of the terraces, block faces of the steps; drawn from scratch, colours read from the photos of 2026 (research/b_zhilan_yushu.md).
Metres per tile: SIZE in b_zhilan_yushu.py"""
import numpy as np,os
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';N=1024;rg=np.random.default_rng(29)
def noise(sx,sy=None):
    sy=sy or sx;f=np.fft.fft2(rg.standard_normal((N,N)));k=np.exp(-2*np.pi**2*((np.fft.fftfreq(N)[:,None]*sy)**2+(np.fft.fftfreq(N)[None]*sx)**2));a=np.fft.ifft2(f*k).real;return a/a.std()
def save(n,c,h,r,s=1.6):
    Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(T+n+'_c.jpg',quality=88)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;v=np.stack([-dx,dy,np.ones_like(h)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True)
    Image.fromarray(((v*.5+.5)*255).astype('u1')).resize((512,512)).save(T+n+'_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).resize((512,512)).save(T+n+'_r.jpg',quality=85)
H=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def plaster(n,base,dirt,amt):
    """painted concrete: soft blotches, thin rain streaks, few hair cracks"""
    c=H(base)[None,None]*(1+.012*noise(70)+.010*noise(18)+.012*noise(1.5))[...,None]
    s=np.clip(noise(5,120)*.55+noise(40,60)*.35-.55,0,1.6)*amt;c=c*(1-s[...,None])+H(dirt)*s[...,None]
    q=np.clip(noise(9)-1.9,0,1)[...,None]*.30;c=c*(1-q)+H(dirt)*q
    save(n,c,noise(3)*.10+noise(1.2)*.06,.74+.03*noise(20))
def blocks(n,base,bx,by,joint,var,tints,jw,hs):
    """rows of blocks in half bond; bx, by blocks per tile"""
    y,x=np.mgrid[0:N,0:N]/N;row=np.floor(y*by).astype(int);u=(x*bx+.5*(row%2))%bx;col=np.floor(u).astype(int);fx=u-col;fy=y*by-row
    d=np.minimum(np.minimum(fx,1-fx)/bx,np.minimum(fy,1-fy)/by)*N;j=np.clip(1-d/jw,0,1)
    t=rg.integers(0,len(tints),(by,bx));v=1+var*rg.standard_normal((by,bx));P=np.array([H(q) for q in tints]);c=P[t[row,col]]*(v[row,col]*(1+.05*noise(2)+.05*noise(12)+.05*noise(60)))[...,None]
    c=c*(1-j[...,None])+H(joint)*j[...,None];save(n,c,-j*1.2+.25*noise(2)+.1*noise(8),.88+0*j,hs)
def stone(n,base,warm,dark):
    """bedded field stone"""
    y=np.mgrid[0:N,0:N][0]/N+noise(110,26)*.012+noise(36,10)*.004;beds=np.sin(2*np.pi*y*7)+.7*np.sin(2*np.pi*y*19+1.3+.6*noise(160,60))+.4*np.sin(2*np.pi*y*43+.4)
    j=np.clip((beds-1.0)*1.6,0,1)*np.clip(noise(50,9)*.6+.55,0,1);pit=np.clip(noise(6,4)-1.6,0,1);mid=noise(24,10);fine=noise(2.4,1.6)
    c=H(base)[None,None]*(1+.13*noise(90,40)+.09*mid+.07*fine+.05*beds)[...,None];t=np.clip(noise(70,30)*.5+.25,0,1)[...,None]*.6;c=c*(1-t)+H(warm)*t*(1+.08*fine)[...,None]
    d=np.clip(j*.85+pit*.8,0,1)[...,None]*.8;c=c*(1-d)+H(dark)*d;save(n,c,beds*.18+mid*.4+fine*.16-j*1.6-pit,.9-.04*mid,1.8)
def perf(n,base,hole_,k,w):
    """perforated sheet: k square holes per tile, w = hole width as part of the pitch"""
    y,x=np.mgrid[0:N,0:N]/N*k%1;m=((abs(x-.5)<w/2)&(abs(y-.5)<w/2)).astype(float);c=H(base)[None,None]*(1+.02*noise(60))[...,None];c=c*(1-m[...,None])+H(hole_)*m[...,None];save(n,c,-m*1.,.55+.2*m,1.)
if __name__=='__main__':
    stone('zyt_rock','6E6B63','75644A','2A2824');stone('zyt_rockt','8F7A54','9A7238','40321D');perf('zyt_perf','CDD2D4','82898D',13,.52)
    plaster('zyt_cream','DDD5B9','8F8770',.20);plaster('zyt_white','E2E0D7','96938A',.13)
    blocks('zyt_floor',None,10,20,'4E4B45',.07,['67655E','706D65','6C685D','615F59'],2.2,1.2)
    blocks('zyt_step',None,4,12,'2C2B28',.10,['4A4843','524F48','42403C','4D4A44','57524A','615A4D','484640'],3.,1.4)
