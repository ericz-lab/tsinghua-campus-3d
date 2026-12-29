"""python (numpy, pillow) blender/b_mengmw_tex.py -> tex/mm_*_{c.jpg,n.png,r.jpg}: facings of 蒙民伟楼, drawn from scratch.
mm_brick 240x65 running bond, dark brick red with pale flush joints (joint pitch counted on ref/mengmw/arts2.jpg: 71 mm); mm_conc cast concrete with rain streaks and form lines. 2 m and 4 m per tile."""
import numpy as np,os
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';N=1024;rg=np.random.default_rng(11)
def noise(sx,sy=None):
    sy=sy or sx;f=np.fft.fft2(rg.standard_normal((N,N)));a=np.fft.ifft2(f*np.exp(-2*np.pi**2*((np.fft.fftfreq(N)[:,None]*sy)**2+(np.fft.fftfreq(N)[None]*sx)**2))).real;return a/a.std()
def save(n,c,h,r,s=2.):
    Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(T+n+'_c.jpg',quality=92)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;v=np.stack([-dx,dy,np.ones_like(h)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);Image.fromarray(((v*.5+.5)*255).astype('u1')).save(T+n+'_n.png')
    Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(T+n+'_r.jpg',quality=90)
Y,X=np.mgrid[0:N,0:N]/N
nx,ny=8,28;row=(Y*ny).astype(int);x=X*nx+(row%2)*.5;i=np.floor(x).astype(int)%nx;fx=x-np.floor(x);fy=Y*ny-row
d=np.minimum(np.minimum(fx,1-fx)/(4.6/250),np.minimum(fy,1-fy)/(5.2/71.4));m=np.clip((d-1)*2.5+.5,0,1)[...,None]
R=rg.standard_normal((ny,nx))[row,i][...,None];H=rg.standard_normal((ny,nx))[row,i][...,None]
c=np.array((135,72,57))/255*(1+.06*R+(noise(1.2)*.02+noise(14)*.02+noise(60)*.02)[...,None])*(1+.03*H*np.array([1,-.2,-1]));j=np.array((166,138,124))/255*(1+noise(2)*.05+noise(50)*.05)[...,None]
save('mm_brick',c*m+j*(1-m),np.clip((d-.6)*.8,0,1)*1.1+noise(1.5)*.03,np.where(m[...,0]>.5,.78+.03*R[...,0],.9))
g=noise(90)*.022+noise(24)*.014+noise(1.5)*.010+noise(14,120)*.010;st=np.clip(noise(7,160)-1.5,0,2)*-.03
save('mm_conc',np.array((183,177,164))/255*(1+g+st)[...,None],noise(2)*.05+noise(30)*.3,.84+.02*noise(30),1.)
# 蒙民伟人文楼: upright granite panels of three widths with open joints (6 m per tile, widths and lengths counted on ref/mengmw/renwen_west.jpg and renwen_cw7.jpg); wood-print aluminium panels .95 x 1.9 m (3.8 m per tile)
rg=np.random.default_rng(5);w=np.array([.6,.34,.74,.5,.34,.62,.76,.44,.6,.34,.72]);e=np.concatenate([[0],np.cumsum(w)/w.sum()]);x=X.copy();col=np.clip(np.searchsorted(e,x,'right')-1,0,len(w)-1);fx=np.minimum(x-e[col],e[col+1]-x)*6
off=(np.arange(len(w))*.382+rg.random(len(w))*.18)%1;y=Y*5+off[col];r_=np.floor(y).astype(int)%5;fy=np.minimum(y%1,1-y%1)*1.2;d=np.minimum(fx,fy);m=np.clip((d-.0055)/.004,0,1)[...,None]
T_=rg.standard_normal((5,len(w)))[r_,col][...,None];H_=rg.standard_normal((5,len(w)))[r_,col][...,None]
c=np.array((171,144,127))/255*(1+.026*T_+(noise(.8)*.022+noise(3)*.016+noise(40)*.015)[...,None])*(1+.012*H_*np.array([1,-.2,-1]));save('mm_stone',c*m+np.array((74,63,56))/255*(1-m),np.clip((d-.003)*90,0,1)*1.5+noise(1.)*.05,np.where(m[...,0]>.5,.78,.95))
nx,ny=4,2;x=X*nx;i=np.floor(x).astype(int);yy=Y*ny+(i%2)*.5;k=np.floor(yy).astype(int)%2;fx=np.minimum(x%1,1-x%1)*.95;fy=np.minimum(yy%1,1-yy%1)*1.9;d=np.minimum(fx,fy);m=np.clip((d-.0045)/.004,0,1)[...,None]
ph=rg.random((ny,nx))[k,i];g=np.sin((X*95+noise(30,160)*1.1+ph*9)*2*np.pi)*.5+noise(1.2,60)*.5
c=np.array((134,65,20))/255*(1+(.045*g+.05*(ph-.5))[...,None]*np.array([.7,1.,1.1]));save('mm_timb',c*m+np.array((52,26,14))/255*(1-m),np.clip((d-.002)*110,0,1),np.where(m[...,0]>.5,.42+.03*g,.8))
