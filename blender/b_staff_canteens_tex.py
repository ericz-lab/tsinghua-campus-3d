"""python (numpy, pillow) blender/b_staff_canteens_tex.py -> tex/sc_*_{c.jpg,n.png,r.jpg}: wall facings of the five staff canteens, drawn from scratch.
Modules counted in the rectified photos (research/b_lanyuan.md, b_nanyuan.md, b_heyuan.md, b_xichunyuan.md): sc_nan 200x50 half-bond tile with pale joint (南园), sc_lan 100x50 stacked tile with pale joint (澜园), sc_hbr 250x100 blue-grey block (荷园 piers),
sc_xbr 250x71 dark grey brick (熙春园), sc_fan sheet cut in 青海波 scales 200x73 (荷园 panels). Metres per tile: SC_SIZE in b_staff_canteens.py"""
import numpy as np,os
from PIL import Image,ImageFilter
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';N=1024;rg=np.random.default_rng(4)
def noise(sig):
    f=np.fft.fft2(rg.standard_normal((N,N)));k=np.hypot(np.fft.fftfreq(N)[:,None],np.fft.fftfreq(N)[None]);a=np.fft.ifft2(f*np.exp(-2*(np.pi*k*sig)**2)).real;return a/a.std()
def save(n,c,h,r,s=2.):
    Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(T+n+'_c.jpg',quality=92)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;v=np.stack([-dx,dy,np.ones_like(h)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);Image.fromarray(((v*.5+.5)*255).astype('u1')).save(T+n+'_n.png')
    Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(T+n+'_r.jpg',quality=90)
def brick(n,nx,ny,bond,joint,col,jcol,var,rough,mm):
    """nx x ny units per tile; joint = half width in units of a tile's metres / mm"""
    Y,X=np.mgrid[0:N,0:N]/N;row=(Y*ny).astype(int);x=X*nx+(row%2)*bond;i=np.floor(x).astype(int)%nx;fx=x-np.floor(x);fy=Y*ny-row
    jx,jy=joint/(mm/nx),joint/(mm/ny);d=np.minimum(np.minimum(fx,1-fx)/jx,np.minimum(fy,1-fy)/jy);m=np.clip((d-1)*2.5+.5,0,1)
    R=rg.standard_normal((ny,nx))[row,i];Rh=rg.standard_normal((ny,nx))[row,i];g=noise(1.2)*.018+noise(14)*.02+noise(60)*.022
    c=np.array(col)/255*(1+var*R+g)[...,None]*(1+.02*Rh[...,None]*np.array([1,0,-1]));j=np.array(jcol)/255*(1+noise(2)*.05+noise(50)*.05)[...,None];C=c*m[...,None]+j*(1-m)[...,None]
    save(n,C,np.clip((d-.6)*.8,0,1)*1.4+noise(1.5)*.03,np.where(m>.5,rough+.03*R,.88))
brick('sc_nan',10,40,.5,4.8,(134,58,45),(184,158,146),.045,.62,2000)
brick('sc_lan',20,40,0,2.8,(148,75,54),(174,150,132),.035,.5,2000)
brick('sc_hbr',8,20,.5,1.6,(80,81,85),(50,50,52),.05,.72,2000)
brick('sc_xbr',8,28,.5,4.0,(97,96,94),(82,81,78),.075,.86,2000)
# scales: the sheet is black, its bent lips catch the light
nx,ny=8,22;Y,X=np.mgrid[0:N,0:N]/N;a=np.zeros((N,N));sh=np.zeros((N,N));w=1/nx;hh=1/ny
for k in range(-1,ny+2):          # row k: arcs that spring at the bottom of the row; half shifted every second row
    x=(X/w+.5*(k%2))%1-.5;top=(k+1)*hh   # y grows downwards: arc crown at the top of its row
    y0=top-hh*1.0*(1-(2*x)**2);d=(Y-y0)/hh
    a=np.maximum(a,np.exp(-(d/.085)**2)*(1-.55*(2*np.abs(x))**2));sh=np.where((d>0)&(d<1.),np.maximum(sh,.35*(1-d)),sh)
C=np.array((21,21,22))/255*(1+noise(20)*.08)[...,None]+(a*.19+sh*.04)[...,None]*np.array((1,1,1.03))
save('sc_fan',C,a*2.2+sh,.5-.08*a,1.5)
