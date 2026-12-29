"""python (numpy, pillow) blender/b_guanchou_tex.py -> tex/gc_brick_{c.jpg,n.png,r.jpg}: the orange-red face brick of 观畴园, drawn from scratch. 2 m per tile, 8 x 30 units, running bond, thin joints a little lighter than
the brick; colour set against the sunlit pylons of ref/bld_student/清華大學萬人食堂_观畴园.jpg and ref/guanchou/web_zhihu_south_east.jpg (research/b_guanchou.md)."""
import numpy as np,os
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';N=1024;rg=np.random.default_rng(3343)
def noise(sig):
    f=np.fft.fft2(rg.standard_normal((N,N)));k=np.hypot(np.fft.fftfreq(N)[:,None],np.fft.fftfreq(N)[None]);a=np.fft.ifft2(f*np.exp(-2*(np.pi*k*sig)**2)).real;return a/a.std()
nx,ny=8,30;Y,X=np.mgrid[0:N,0:N]/N;row=(Y*ny).astype(int);x=X*nx+(row%2)*.5;i=np.floor(x).astype(int)%nx;fx=x-np.floor(x);fy=Y*ny-row
d=np.minimum(np.minimum(fx,1-fx)*250,np.minimum(fy,1-fy)*66.7)+noise(3)*.7;m=np.clip((d-4.6)/2.2,0,1)          # distance to the joint in mm
PAL=np.array([(193,99,68),(188,95,65),(197,105,73),(180,89,62),(201,111,80)]);k=rg.choice(5,(ny,nx),p=(.36,.27,.2,.09,.08))[row,i];v=rg.normal(0,3.,(ny,nx))[row,i]
C=(PAL[k]+v[...,None]*(1,.8,.7))*(1+noise(1.2)*.028+noise(9)*.022+noise(80)*.016)[...,None];s=(np.clip((noise(22)-1.25)*.8,0,1)*.14)[...,None];C=C*(1-s)+np.array((205,160,138))*s
J=np.array((176,124,102))*(1+noise(1.5)*.04+noise(40)*.05)[...,None];c=C*m[...,None]+J*(1-m)[...,None];h=m*1.1+noise(1.4)*.04
Image.fromarray(np.clip(c,0,255).astype('u1')).save(T+'gc_brick_c.jpg',quality=90);dx=(np.roll(h,-1,1)-np.roll(h,1,1))*2.2;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*2.2
n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);Image.fromarray(((n*.5+.5)*255).astype('u1')).save(T+'gc_brick_n.png')
Image.fromarray((np.clip(.80+.08*(1-m)+noise(6)*.02,0,1)*255).astype('u1')).save(T+'gc_brick_r.jpg',quality=85);print('gc_brick',c.mean((0,1)).round())
