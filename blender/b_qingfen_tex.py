"""python (numpy, pillow) blender/b_qingfen_tex.py -> tex/qf_brick_{c.jpg,n.png,r.jpg}: the face brick of 清芬园, drawn from scratch. 2 m per tile, 8 x 32 units (250 x 62.5 mm), running bond, even terracotta
with pale flush joints and a few lighter smears; colour set against the sunlit walls of go_03, go_06 and go_17 (research/b_qingfen.md)."""
import numpy as np,os
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';N=1024;rg=np.random.default_rng(1911)
def noise(sig):
    f=np.fft.fft2(rg.standard_normal((N,N)));k=np.hypot(np.fft.fftfreq(N)[:,None],np.fft.fftfreq(N)[None]);a=np.fft.ifft2(f*np.exp(-2*(np.pi*k*sig)**2)).real;return a/a.std()
nx,ny=8,32;Y,X=np.mgrid[0:N,0:N]/N;row=(Y*ny).astype(int);x=X*nx+(row%2)*.5;i=np.floor(x).astype(int)%nx;fx=x-np.floor(x);fy=Y*ny-row
d=np.minimum(np.minimum(fx,1-fx)*250,np.minimum(fy,1-fy)*62.5)+noise(3)*.7;m=np.clip((d-5.2)/2.2,0,1)          # distance to the joint in mm
PAL=np.array([(152,82,55),(142,75,51),(163,93,65),(130,68,48),(174,107,78)]);k=rg.choice(5,(ny,nx),p=(.34,.27,.2,.11,.08))[row,i];v=rg.normal(0,5.5,(ny,nx))[row,i]
C=(PAL[k]+v[...,None]*(1,.8,.7))*(1+noise(1.2)*.028+noise(9)*.022+noise(80)*.016)[...,None];s=(np.clip((noise(22)-1.25)*.8,0,1)*.26)[...,None];C=C*(1-s)+np.array((212,186,168))*s
J=np.array((184,158,136))*(1+noise(1.5)*.04+noise(40)*.05)[...,None];c=C*m[...,None]+J*(1-m)[...,None];h=m*1.1+noise(1.4)*.04
Image.fromarray(np.clip(c,0,255).astype('u1')).save(T+'qf_brick_c.jpg',quality=90);dx=(np.roll(h,-1,1)-np.roll(h,1,1))*2.2;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*2.2
n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);Image.fromarray(((n*.5+.5)*255).astype('u1')).save(T+'qf_brick_n.png')
Image.fromarray((np.clip(.80+.08*(1-m)+noise(6)*.02,0,1)*255).astype('u1')).save(T+'qf_brick_r.jpg',quality=85);print('qf_brick',c.mean((0,1)).round())
# qf_latt: the same wall with the holes painted in, for the middle level of detail only (400 x 250 mm quincunx)
u=X*5;w_=Y*8;q=lambda a,b:(np.abs((u+a)%1-.5)<.21)&(np.abs((w_+b)%1-.5)<.235);H_=(q(0,0)|q(.5,.5))[...,None];cl=np.where(H_,np.array((38,24,18)),c);Image.fromarray(np.clip(cl,0,255).astype('u1')).save(T+'qf_latt_c.jpg',quality=90)
for e in('n.png','r.jpg'):Image.open(T+'qf_brick_'+e).save(T+'qf_latt_'+e,**({'quality':85} if e=='r.jpg' else {}))
# qf_block: tan split-face retaining wall blocks, 400 x 200 mm, 1.6 m per tile (go_10, go_12, photo 2020); qf_sett: light grey pavers 200 x 100 mm, 1 m per tile (go_06, go_12, go_18)
def lay(nx,ny,W,H,size,pal,var,joint,jw,bump,name,smear):
    row=(Y*ny).astype(int);x=X*nx+(row%2)*.5;i=np.floor(x).astype(int)%nx;fx=x-np.floor(x);fy=Y*ny-row;d=np.minimum(np.minimum(fx,1-fx)*W,np.minimum(fy,1-fy)*H)+noise(4)*jw*.18;m=np.clip((d-jw)/(jw*.7),0,1)
    pal=np.array(pal,float);k=rg.integers(0,len(pal),(ny,nx))[row,i];v=rg.normal(0,var,(ny,nx))[row,i];r=noise(5)*.6+noise(14)*.8;c=(pal[k]+v[...,None])*(1+r*smear+noise(1.3)*smear*.5)[...,None]
    if bump>1:c*=(1-.30*np.clip((.22-fy)/.22,0,1)*0-.34*np.clip((fy-.74)/.26,0,1)+.10*np.clip((.3-fy)/.3,0,1))[...,None]      # rough faces: lit upper edge, dark foot
    c=c*m[...,None]+np.array(joint)*(1-m)[...,None];h=m*bump+r*bump*.10+(np.clip(np.minimum(fx,1-fx)*4,0,1)*np.clip(np.minimum(fy,1-fy)*3,0,1)*bump*.8 if bump>1 else 0)
    Image.fromarray(np.clip(c,0,255).astype('u1')).save(T+name+'_c.jpg',quality=90);dx=(np.roll(h,-1,1)-np.roll(h,1,1))*2.2;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*2.2;n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype('u1')).save(T+name+'_n.png');Image.fromarray((np.clip(.86+noise(6)*.02,0,1)*255).astype('u1')).save(T+name+'_r.jpg',quality=85);print(name,c.mean((0,1)).round())
lay(4,8,400,200,1.6,[(176,150,118),(164,138,108),(186,162,130),(152,128,102),(172,142,108)],6,(74,60,46),6.,3.,'qf_block',.05)
lay(5,10,200,100,1.,[(158,158,160),(150,150,153),(166,165,165),(143,143,147),(160,157,154)],4,(112,110,108),2.6,.6,'g_qf_sett',.025)
