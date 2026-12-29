"""python (numpy, pillow) blender/b_jixie_tongfang_tex.py -> tex/jt_*_{c.jpg,n.png,r.jpg}, drawn from scratch: brick of 同方部 (warm dark grey, pale thin joints), the washed brick of 机械工程馆 as of 2025 (light warm grey),
the rubble foot of 同方部, the stone of the steps, orange pan tiles.  2, 2, 2.4, 3 and 2.5 m per tile, all tileable.  Colours sampled by eye against ref/jixie_tongfang/tf_board_2019, tf_nw_snow, jx_2025_west, jx_2025_east."""
import numpy as np,os
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';N=1024;rg=np.random.default_rng(23)
def noise(sx,sy=None):
    sy=sy or sx;f=np.fft.fft2(rg.standard_normal((N,N)));a=np.fft.ifft2(f*np.exp(-2*np.pi**2*((np.fft.fftfreq(N)[:,None]*sy)**2+(np.fft.fftfreq(N)[None]*sx)**2))).real;return a/a.std()
def save(n,c,h,r,s=2.):
    Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(T+n+'_c.jpg',quality=92)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;v=np.stack([-dx,dy,np.ones_like(h)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);Image.fromarray(((v*.5+.5)*255).astype('u1')).save(T+n+'_n.png')
    Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(T+n+'_r.jpg',quality=90)
Y,X=np.mgrid[0:N,0:N]/N
def brick(name,col,joint,var,dark,ny=32,jw=8.,pd=.88):
    """courses of 62 mm (measured on jx_2025_door and tf_board_2019 against the plaque and the door), bricks about 222 and 108 mm mixed at random within a course"""
    Lx=np.zeros((N,N));Px=np.zeros((N,N));Id=np.zeros((N,N),int);row=(Y*ny).astype(int);n0=0
    for r in range(ny):
        w=[]
        while sum(w)<2000-1:w.append(222. if rg.random()<.68 else 110.)
        w=np.array(w);w*=2000/w.sum();o=rg.random()*2000;e=np.concatenate([[0],np.cumsum(w)]);x=(np.arange(N)/N*2000+o)%2000;i=np.clip(np.searchsorted(e,x,'right')-1,0,len(w)-1);k=np.arange(N)*ny//N==r
        Lx[k]=w[i];Px[k]=x-e[i];Id[k]=n0+i;n0+=len(w)
    fy=Y*ny-row;H=2000/ny;wob=noise(9)*.7+noise(3)*.35;d=np.minimum(np.minimum(Px,Lx-Px),np.minimum(fy,1-fy)*H)+wob;m=np.clip((d-jw/2)*.55+.5,0,1)[...,None]
    R,U,K=rg.standard_normal(n0)[Id],rg.random(n0)[Id],rg.standard_normal(n0)[Id]
    v=1+var*R-dark*(U<.12)+var*1.2*(U>pd)+(noise(1.3)*.035+noise(6)*.035+noise(70)*.04);c=np.array(col)/255*v[...,None]*(1+.022*K[...,None]*np.array([1.,.1,-1.2]));j=np.array(joint)/255*(1+noise(2)*.05+noise(40)*.06)[...,None]
    save(name,c*m+j*(1-m),np.clip((d-1.5)/6,0,1)*1.5+noise(1.6)*.05,np.where(m[...,0]>.5,.84+.03*R,.92))
brick('jt_brick',(113,105,96),(166,158,145),.125,.24)
brick('jt_brickl',(147,144,135),(186,181,169),.055,.15)
# worn yellowish granite of the steps, 3 m, no joints in it (the stones are modelled)
g=noise(1.0);c=np.array((172,156,131))/255*(1+g*.055+noise(3)*.035+noise(28)*.035+noise(95)*.035)[...,None]*(1+.018*noise(60)[...,None]*np.array([1.,0.,-1.]));c=c*(1-.35*np.clip(noise(1.4)-1.9,0,1))[...,None];c=c*(1-.10*np.clip(noise(40)-1.,0,1))[...,None]
save('jt_stone',c,noise(1.5)*.07+noise(7)*.12,.88+.03*noise(20),2.)
# pan tiles of 同方部: the pattern of tile_red in the orange of the photographs
from PIL import Image as _I
t=np.asarray(_I.open(T+'tile_red_c.jpg').convert('RGB').resize((N,N)),float)/255;l=t.mean(-1,keepdims=True);t=t.mean((0,1))+(t-t.mean((0,1)))*.72;t*=np.array((160,87,64))/255/t.mean((0,1));Image.fromarray((np.clip(t,0,1)*255).astype('u1')).save(T+'jt_tile_c.jpg',quality=92)
for k in('n.png','r.jpg'):
    _I.open(T+'tile_red_'+k).resize((N,N)).save(T+'jt_tile_'+k)
# rubble: warped Voronoi stones, browns with a few reddish and dark grey ones, pale joints
P=rg.random((46,2));wx,wy=noise(26)*.010+noise(7)*.0025,noise(26)*.010+noise(7)*.0025;px,py=(X+wx)%1,(Y+wy)%1;D=[]
for a,b in P:
    u=np.abs(px-a);u=np.minimum(u,1-u);w=np.abs(py-b);w=np.minimum(w,1-w);D.append(np.hypot(u,w*1.35))
D=np.array(D);k=D.argmin(0);s=np.sort(D,0)[:2];e=s[1]-s[0];m=np.clip((e-.010)/.008,0,1)[...,None]
C=np.array([(128,104,78),(142,118,90),(118,84,62),(134,78,54),(96,88,80),(152,134,108),(108,92,72),(86,76,68),(146,102,70)])/255;q=rg.integers(0,len(C),46)
c=(C[q][k]*.78+C[q][k].mean(-1,keepdims=True)*.22)*(1+noise(2)*.05+noise(16)*.07)[...,None];j=np.array((150,141,124))/255*(1+noise(2)*.06)[...,None]
save('jt_rubble',c*m+j*(1-m),np.clip(e/.035,0,1)**.6*3.2+noise(9)*.15,.88+.02*noise(20),3.)
