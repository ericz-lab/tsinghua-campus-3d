"""python (numpy, pillow) blender/b_shuimu_tex.py -> tex/sh_rock_*, sh_rocky_*: the layered 房山 stone round the pond of 水木清华 (grey and warm), drawn from scratch: horizontal beds, open joints, pits, lichen.
Looked at: ref/gongzi/水木清华堂.JPG, ref/shuimu/水木清華池塘.jpg, en_rocks.jpg. 2.4 m per tile (SIZE in b_shuimu.py)"""
import numpy as np,os
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';N=512;rg=np.random.default_rng(11)
def noise(sx,sy=None):
    sy=sy or sx;f=np.fft.fft2(rg.standard_normal((N,N)));k=np.exp(-2*np.pi**2*((np.fft.fftfreq(N)[:,None]*sy)**2+(np.fft.fftfreq(N)[None]*sx)**2));a=np.fft.ifft2(f*k).real;return a/a.std()
def save(n,c,h,r,s=1.6):
    Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(T+n+'_c.jpg',quality=90)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;v=np.stack([-dx,dy,np.ones_like(h)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);Image.fromarray(((v*.5+.5)*255).astype('u1')).save(T+n+'_n.png')
    Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(T+n+'_r.jpg',quality=88)
Y=np.mgrid[0:N,0:N][0]/N
def rock(n,base,warm,dark,lich):
    w=noise(60,14)*.012+noise(20,6)*.004;y=(Y+w);beds=np.sin(2*np.pi*y*9)+.7*np.sin(2*np.pi*y*23+1.3+noise(90,30))+.4*np.sin(2*np.pi*y*41+.4)
    j=np.clip((beds-1.05)*1.6,0,1)*np.clip(noise(26,5)*.6+.55,0,1)          # open bedding joints, broken along their length
    big=noise(48,22);mid=noise(12,6);fine=noise(1.6,1.);pit=np.clip(noise(3.4,2.4)-2.1,0,1)*.6
    vein=lambda a,b_,w:np.clip(1-np.abs(noise(a,b_)+.12*noise(5))/w,0,1);cr=np.clip(vein(40,26,.045)*(noise(30)>-.2)+.8*vein(22,17,.05)*(noise(26)>.35),0,1)       # weathered cracks running over the beds (水木清華池塘.jpg)
    c=np.array(base)[None,None]*(1+.13*big+.09*mid+.075*fine+.035*beds)[...,None]
    t=np.clip(noise(40,16)*.5+.25,0,1)[...,None];c=c*(1-t*.55)+np.array(warm)*t*.55*(1+.08*fine)[...,None]
    l=np.clip((noise(14)-1.1)*1.4,0,1)[...,None]*.5;c=c*(1-l)+np.array(lich)*l
    s=np.clip(j*.75+pit*.7+cr*.9,0,1)[...,None]*.8;c=c*(1-s)+np.array(dark)*s
    h=.5*beds*.35+mid*.4+fine*.16-j*1.5-pit*1.1-cr*.9;save(n,c,h,.9-.04*mid)
rock('sh_rock',(.545,.54,.52),(.56,.505,.42),(.205,.20,.19),(.715,.715,.685))
rock('sh_rocky',(.60,.572,.515),(.61,.545,.435),(.27,.225,.17),(.79,.765,.70))
rock('sh_rockd',(.30,.295,.28),(.33,.30,.245),(.10,.10,.095),(.44,.45,.42))                # wet stone of the rock fall (聞亭與清華校河.jpg)
