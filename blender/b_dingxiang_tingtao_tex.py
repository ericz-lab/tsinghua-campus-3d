"""python (numpy, pillow) blender/b_dingxiang_tingtao_tex.py -> tex/tt_brick_{c.jpg,n.png,r.jpg}: the glazed-smooth red facing brick of 听涛园, drawn from scratch (no photo pixels). 2 m per tile, 30 courses of 67 mm,
long and short bricks in turn (Flemish bond), pale grey joints, no dark headers; bond and colour read off mianba_baike.jpg and tt_tcj.jpg (research/b_dingxiang_tingtao.md).
tex/nz_panel_*: washed pebble-dash concrete of 宁斋, 2 m per tile, grain 5-15 mm, grey-beige as on the 2026 photo."""
import numpy as np,os
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';N=1024;rg=np.random.default_rng(1981)
def noise(sig):
    f=np.fft.fft2(rg.standard_normal((N,N)));k=np.hypot(np.fft.fftfreq(N)[:,None],np.fft.fftfreq(N)[None]);a=np.fft.ifft2(f*np.exp(-2*(np.pi*k*sig)**2)).real;return a/a.std()
np_,ny=6,30;Y,X=np.mgrid[0:N,0:N]/N;row=(Y*ny).astype(int);x=X*np_+(row%2)*.5;p=np.floor(x);f=x-p;s=2/3;short=f>s;i=(2*p+short).astype(int)%(2*np_)
u=np.where(short,np.minimum(f-s,1-f),np.minimum(f,s-f))*2000/np_;fy=Y*ny-row;d=np.minimum(u,np.minimum(fy,1-fy)*2000/ny)+noise(3)*.5;m=np.clip((d-4.2)/2.,0,1)
P=np.array([(140,57,44),(132,53,42),(148,62,48),(125,50,41),(138,60,50)]);k=rg.choice(5,(ny,2*np_),p=(.4,.25,.17,.09,.09))[row,i];v=rg.normal(0,3.2,(ny,2*np_))[row,i]
C=(P[k]+v[...,None]*(1,.8,.7))*(1+noise(1.2)*.02+noise(9)*.02+noise(90)*.02)[...,None];J=np.array((142,116,101))*(1+noise(1.5)*.04+noise(40)*.05)[...,None];c=C*m[...,None]+J*(1-m)[...,None];h=m*1.0+noise(1.4)*.03
Image.fromarray(np.clip(c,0,255).astype('u1')).save(T+'tt_brick_c.jpg',quality=90);dx=(np.roll(h,-1,1)-np.roll(h,1,1))*2;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*2
n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);Image.fromarray(((n*.5+.5)*255).astype('u1')).save(T+'tt_brick_n.png')
Image.fromarray((np.clip(.62+.25*(1-m)+noise(6)*.02,0,1)*255).astype('u1')).save(T+'tt_brick_r.jpg',quality=85);print('tt_brick',c.mean((0,1)).round())

g=noise(2.4)*.6+noise(1.1)*.5;b=np.clip(1+g*.055+noise(14)*.025+noise(110)*.03,.6,1.4)[...,None];dark=(np.clip((noise(1.8)-1.5)*1.6,0,1)*.28)[...,None];c=np.array((163,156,146))*b*(1-dark);h=noise(2.0)*.2
Image.fromarray(np.clip(c,0,255).astype('u1')).save(T+'nz_panel_c.jpg',quality=90);dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.9;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.9
n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);Image.fromarray(((n*.5+.5)*255).astype('u1')).save(T+'nz_panel_n.png')
Image.fromarray((np.clip(.88+noise(4)*.03,0,1)*255).astype('u1')).save(T+'nz_panel_r.jpg',quality=85);print('nz_panel',c.mean((0,1)).round())
