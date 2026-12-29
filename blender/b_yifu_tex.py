"""python (numpy, pillow) blender/b_yifu_tex.py -> tex/yf_*: materials of 逸夫馆 (1991) and its court, drawn from scratch; colours from photos in overcast light (research/b_yifu.md).
yf_brick   facing brick, 2 m per tile, 65 mm courses, one of stretchers and one of headers in turn (gallery photo), raked joints: even orange tan, single bricks a little paler or redder
yf_brickr  the redder brick of the two free-standing arches
yf_conc    precast concrete with rain streaks, 4 m
yf_cope    weathered granite of copings and steps (from g_granite), 3 m
yf_court   the paving of the court, 5.4 m: 4 x 4 red tiles of 380 x 205 mm in every field of a pale stone grid 1.80 x 1.08 m; its origin is that of the building frame (grid lines at x = 33.7, y = 7.17)"""
import numpy as np,os
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';rg=np.random.default_rng(20779764%99991)
def noise(sx,sy=None,N=1024):
    sy=sy or sx;f=np.fft.fft2(rg.standard_normal((N,N)));k=(np.fft.fftfreq(N)[:,None]*sy)**2+(np.fft.fftfreq(N)[None]*sx)**2;a=np.fft.ifft2(f*np.exp(-2*np.pi**2*k)).real;return a/a.std()
def save(n,out,h,r,s=2.):
    Image.fromarray((np.clip(out,0,1)*255).astype('u1')).save(T+n+'_c.jpg',quality=91);dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;q=np.stack([-dx,dy,np.ones_like(h)],-1);q/=np.linalg.norm(q,axis=-1,keepdims=True)
    Image.fromarray(((q*.5+.5)*255).astype('u1')).save(T+n+'_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(T+n+'_r.jpg',quality=88);print(n,'mean','#%02x%02x%02x'%tuple(int(q*255) for q in out.reshape(-1,3).mean(0)))
def brick(n,cols,p,joint,N=1024,nx=8,ny=30,mm=2000.,bond=True):
    Y,X=np.mgrid[0:N,0:N]/N;row=(Y*ny).astype(int);hd=(row%2==1)&bond;w=np.where(hd,2*nx,nx);x=X*w+np.where(hd,.5,0 if bond else (row%2)*.5);i=np.floor(x).astype(int)%w;fx=x-np.floor(x);fy=Y*ny-row
    d=np.minimum(np.minimum(fx,1-fx)/(4.2/(mm/w)),np.minimum(fy,1-fy)/(4.6/(mm/ny)));m=np.clip((d-1)*2.5+.5,0,1)[...,None]
    C=np.array(cols)/255;k=rg.choice(len(C),size=(ny,2*nx),p=p);v=rg.standard_normal((ny,2*nx))*.03
    c=C[k][row,i]*(1+v[row,i]+noise(1.2)*.022+noise(9)*.018+noise(60)*.018)[...,None];j=np.array(joint)/255*(1+noise(2)*.05+noise(50)*.05)[...,None]
    save(n,c*m+j*(1-m),np.clip((d-.6)*.8,0,1)*1.7+noise(1.5)*.04,np.where(m[...,0]>.5,.86,.94))
P=[.42,.27,.21,.06,.04]
brick('yf_brick',[(180,129,95),(185,135,100),(175,122,88),(188,143,108),(169,113,83)],P,(136,113,92))
brick('yf_brickr',[(163,97,78),(170,106,86),(152,86,70),(176,116,95),(141,78,64)],P,(112,84,72),bond=False)
c=np.array([172,169,158])/255*(1+noise(3)*.012+noise(40)*.022+noise(5,170)*.018+noise(16,260)*.02)[...,None];save('yf_conc',c,noise(2)*.10,.88+noise(20)*.02,1.)
I=lambda n,q=1024:np.asarray(Image.open(T+n).convert('RGB').resize((q,q),Image.LANCZOS)).astype(float)/255
def tint(src,n,rgb,k=1.):
    a=I(src+'_c.jpg');m=a.reshape(-1,3).mean(0);a=(1+(a/m-1)*k)*np.array(rgb)/255*(1+noise(70)*.03)[...,None];Image.fromarray((np.clip(a,0,1)*255).astype('u1')).save(T+n+'_c.jpg',quality=91)
    for e in('_n.png','_r.jpg'):Image.open(T+src+e).resize((1024,1024),Image.LANCZOS).save(T+n+e)
    return a
tint('g_granite','yf_cope',(168,158,140))
N=2048;Y,X=np.mgrid[0:N,0:N]/N*5.4;Y=5.4-Y;gx=(X-1.3)%1.8;gy=(Y-.69)%1.08;g=(gx<.28)|(gy<.26)
big=lambda s:np.asarray(Image.fromarray(noise(s).astype('f4')).resize((N,N),Image.BICUBIC))
tx,ty=(gx-.28)/.38,(gy-.26)/.205;ci=(np.floor((X-1.3)/1.8).astype(int)%3)*4+np.floor(tx).astype(int)%4;cj=(np.floor((Y-.69)/1.08).astype(int)%5)*4+np.floor(ty).astype(int)%4;v=rg.standard_normal((20,12))*.04;h=rg.random((20,12))
ed=lambda f,w:np.minimum(f-np.floor(f),np.ceil(f+1e-9)-f)*w;jt=np.minimum(ed(tx,.38),ed(ty,.205))<.0042
red=np.where((h[cj,ci]>.8)[...,None],np.array((166,120,105)),np.array((156,108,95)))/255*(1+v[cj,ci]+big(1.5)*.03+big(30)*.04)[...,None];red=np.where(jt[...,None],np.array((112,84,74))/255,red)
gk=np.where(gx<.28,np.floor(Y/.54),np.floor(X/.6)).astype(int)%10;sg=np.where(gx<.28,np.abs((Y/.54)%1-.5)>.493,np.abs((X/.6)%1-.5)>.494);gv=rg.standard_normal(10)*.018
st=np.array((176,165,144))/255*(1+gv[gk]+big(1.2)*.035+big(24)*.03)[...,None];st=np.where(sg[...,None],st*.72,st);out=np.where(g[...,None],st,red)
ln=(jt&~g)|(sg&g)|(np.abs(gx-.28)<.003)&(gy>.26)|(np.abs(gy-.26)<.003)&(gx>.28);save('yf_court',out,np.where(ln,-1.,0.)+big(1.5)*.05,np.where(g,.84,.80)+big(20)*.02)
