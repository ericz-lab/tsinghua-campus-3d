"""python (numpy, pillow) blender/b_likelou_tex.py -> tex/lk_*_{c.jpg,n.png,r.jpg}: facings and paving of 理科楼 and 天文台, drawn from scratch (no photo is used). Metres per tile: LK_SIZE in b_likelou.py.
lk_brick 240x65 orange-brown brick; lk_pave red pavers in 1.6 m squares between pale granite bands, every fourth row halved; lk_paved the same turned 45 deg with the stepped joints seen before the porches;
lk_stage basket weave of the stage; lk_ivy leaf cover; lk_tower stained ashlar; lk_base weathered dark stone; lk_conc streaked concrete band; lk_crazy green-grey slate, crazy paving."""
import numpy as np,os
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';N=1024;rg=np.random.default_rng(17)
def noise(sx,sy=None,n=None):
    n=n or N;sy=sy or sx;f=np.fft.fft2(rg.standard_normal((n,n)));a=np.fft.ifft2(f*np.exp(-2*np.pi**2*((np.fft.fftfreq(n)[:,None]*sy)**2+(np.fft.fftfreq(n)[None]*sx)**2))).real;return a/a.std()
def save(n,c,h,r,s=2.):
    Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(T+n+'_c.jpg',quality=92)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;v=np.stack([-dx,dy,np.ones_like(h)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);Image.fromarray(((v*.5+.5)*255).astype('u1')).save(T+n+'_n.png')
    Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(T+n+'_r.jpg',quality=90)
rgb=lambda *q:np.array(q)/255
def grid(n):y,x=np.mgrid[0:n,0:n]/n;return x,y
def bond(X,Y,nx,ny,L,H,j,half=True):
    """running bond: mask of the brick, brick number (i,k), edge distance in metres"""
    k=np.floor(Y*ny).astype(int)%ny;x=X*nx+((k%2)*.5 if half else 0);i=np.floor(x).astype(int)%nx;fx=x-np.floor(x);fy=Y*ny-np.floor(Y*ny);d=np.minimum(np.minimum(fx,1-fx)*L,np.minimum(fy,1-fy)*H);return np.clip((d-j)/.002+.5,0,1),i,k,d
X,Y=grid(N)
# brick, 2 m
m,i,k,d=bond(X,Y,8,28,.25,.0714,.0048);R=rg.standard_normal((28,8))[k,i][...,None];H=rg.standard_normal((28,8))[k,i][...,None];m=m[...,None]
c=rgb(160,96,50)*(1+.065*R+(noise(1.2)*.02+noise(14)*.02+noise(60)*.015)[...,None])*(1+.03*H*np.array([1,-.2,-1]));j=rgb(150,126,100)*(1+noise(2)*.05+noise(50)*.05)[...,None]
save('lk_brick',c*m+j*(1-m),np.clip((d-.003)*160,0,1)*1.1+noise(1.5)*.03,np.where(m[...,0]>.5,.78+.03*R[...,0],.9))
# weathered concrete band, 4 m
g=noise(90)*.022+noise(24)*.02+noise(1.5)*.012+noise(9,120)*.022;st=np.clip(noise(6,170)-1.1,0,2)*-.085
save('lk_conc',rgb(172,168,159)*(1+g+st)[...,None],noise(2)*.05+noise(30)*.3,.86+.02*noise(30),1.)
# paving, 7.8 m a tile, 4 x 4 squares; pavers .2 x .1
n=2048;X2,Y2=grid(n);L=7.8;p=1.95;w=.17
def pavers(name,L,band,rowsx,seed):
    x,y=X2*L,Y2*L;r=np.random.default_rng(seed);bw,bh=L/round(L/.244),L/round(L/.122);nx,ny=round(L/bw),round(L/bh);m,i,k,d=bond(X2,Y2,nx,ny,bw,bh,.0032);cx=((i+.5-(k%2)*.5)%nx)*bw;cy=(k+.5)*bh
    B=band(cx,cy) if name=='lk_paved' else band(x,y);r1=r.standard_normal((ny,nx))[k,i];r2=r.standard_normal((ny,nx))[k,i];big=noise(70,n=n);f=noise(1.3,n=n)
    red=rgb(120,56,50)*(1+.06*r1+.035*big+.03*f)[...,None]*(1+.03*r2[...,None]*np.array([1,-.4,-.7]));gr=rgb(190,181,169)*(1+.05*r1+.03*big+.035*f)[...,None]
    c=np.where(B[...,None],gr,red);jc=rgb(96,78,70)*(1+.08*noise(3,n=n))[...,None];jm=m[...,None]*.92+.08
    if name=='lk_pave':
        # the granite bands are laid in setts of .33 x .3
        e=np.minimum.reduce([np.abs(((x-0)%.39)-.195)*0+9,np.full_like(x,9)])
        dd=np.minimum(np.abs(x%.39-0),.39-x%.39);de=np.minimum(np.abs(y%.39-0),.39-y%.39);vb=np.minimum(x%p,p-x%p)<w;q=np.where(vb,de,dd);gm=np.clip((q-.004)/.002+.5,0,1);edge=np.abs(np.where(vb,np.minimum(x%p,p-x%p),np.minimum(y%p,p-y%p))-w);gm=np.minimum(gm,np.clip((edge-.004)/.002+.5,0,1));jm=np.where(B,gm,m)[...,None]*.9+.1
    st=1-.05*np.clip(noise(30,n=n)-.9,0,2)
    save(name,(c*jm+jc*(1-jm))*st[...,None],jm[...,0]*.9+f*.05,.82+.03*r1,1.6)
def b0(x,y):
    u=np.minimum(x%p,p-x%p)<w;v=np.minimum(y%p,p-y%p)<w;t=(y%(4*p));return u|v|(np.abs(t-3.5*p)<w*.9)
pavers('lk_pave',L,b0,None,3)
D=p*2**.5
def b1(x,y):u=((x+y)/2**.5)%p;v=((x-y)/2**.5)%p;return (np.minimum(u,p-u)<w*1.02)|(np.minimum(v,p-v)<w*1.02)
pavers('lk_paved',D*2,b1,None,4)
# stage: basket weave, 2.4 m, pairs of .3 x .15
a=.3;n_=8;I=np.floor(X*n_).astype(int);K=np.floor(Y*n_).astype(int);fx=(X*n_)%1;fy=(Y*n_)%1;t=(I+K)%2;u=np.where(t==0,fy,fx);v=np.where(t==0,fx,fy);h2=(u*2).astype(int);fu=(u*2)%1;d=np.minimum(np.minimum(fu,1-fu)*.15,np.minimum(v,1-v)*.3);m=np.clip((d-.004)/.0025+.5,0,1)[...,None];r1=rg.standard_normal((n_,n_,2))[K,I,h2][...,None];r2=rg.standard_normal((n_,n_,2))[K,I,h2][...,None]
c=rgb(180,155,128)*(1+.05*r1+(noise(1.3)*.03+noise(60)*.03)[...,None])*(1+.02*r2*np.array([1,-.1,-.8]));save('lk_stage',c*m+rgb(138,116,98)*(1-m),m[...,0]*.8+noise(1.4)*.05,.85+.02*r1[...,0])
# ivy: leaves painted from the back to the front, 1.6 m
C=np.zeros((N,N,3))+rgb(20,30,12);Hh=np.zeros((N,N));px=N/1.6;yy,xx=np.mgrid[-70:71,-70:71]
for q in range(5200):
    s=rg.uniform(.055,.095)*px;a=rg.normal(0,.5);ca,sa=np.cos(a),np.sin(a);u=(xx*ca+yy*sa)/s;v=(-xx*sa+yy*ca)/s;r=np.hypot(u,v)+1e-6;th=np.arctan2(u,v)
    lob=.46*(1+.24*np.cos(3*th)+.05*np.cos(9*th))+.10*np.cos(th);M=r<lob;z=q/5200;b=.42+.58*z+rg.normal(0,.05);col=(rgb(58,88,32)*(1-.35*rg.random())+rgb(20,26,4)*rg.random())*b*(1+.25*(v[...,None]*-.5))*(1-.18*(np.abs(u)<.035)[...,None]);cx,cy=rg.integers(0,N,2);iy=(cy+yy)%N;ix=(cx+xx)%N
    C[iy[M],ix[M]]=col[M];Hh[iy[M],ix[M]]=(z*3+(.5-r)*1.4-v*.6)[M]
save('lk_ivy',C*np.array([1.16,1.17,1.05]),Hh,.62+.05*noise(9),1.4)
# tower: pale grey-beige ashlar with rain streaks, 3 m, courses .75
m,i,k,d=bond(X,Y,2,4,1.5,.75,.004);R=rg.standard_normal((4,2))[k,i];g=noise(70)*.03+noise(18)*.018+noise(1.4)*.012+noise(7,150)*.022;st=np.clip(noise(5,190)-1.,0,2.2)*-.075+np.clip(noise(26,70)-1.3,0,2)*-.06
m2=(m*.30+.70);save('lk_tower',rgb(178,169,150)*((1+.018*R+g+st)*m2)[...,None]*(1+np.stack([-.0*st,.06*st,.22*st],-1)),m*.5+noise(1.5)*.03,.84+.02*noise(30),1.2)
# base: dark weathered cement stone, 3 m, no joints (they are modelled)
g=noise(80)*.05+noise(20)*.035+noise(1.3)*.02+noise(8,140)*.05;st=np.clip(noise(6,200)-.8,0,2.4)*-.13;save('lk_base',rgb(112,114,113)*(1+g+st)[...,None],noise(1.6)*.07+noise(8)*.25,.86+.02*noise(30),1.2)
# crazy paving, 4 m
pt=rg.random((90,2));best=np.full((N,N),9.);sec=best.copy();idx=np.zeros((N,N),int)
for q,(a,b) in enumerate(pt):
    dx=np.abs(X-a);dx=np.minimum(dx,1-dx);dy=np.abs(Y-b);dy=np.minimum(dy,1-dy);e=np.hypot(dx,dy);l=e<best;sec=np.where(l,best,np.minimum(sec,e));idx=np.where(l,q,idx);best=np.where(l,e,best)
d=(sec-best)*4;m=np.clip((d-.035)/.015+.5,0,1)[...,None];r1=rg.standard_normal(90)[idx][...,None];r2=rg.standard_normal(90)[idx][...,None]
c=rgb(128,134,120)*(1+.10*r1+(noise(1.4)*.03+noise(12)*.04+noise(50)*.03)[...,None])*(1+.018*r2*np.array([1,0,-.8]));save('lk_crazy',c*m+rgb(168,163,150)*(1-m),m[...,0]*.7+noise(3)*.08,.85+.02*r1[...,0])
# forest floor of the mound, 8 m: the needle litter and the short grass of a_groundtex.py, darker as under old trees, in soft patches
if os.path.exists(T+'g_litter_c.jpg') and os.path.exists(T+'g_lawn_dark_c.jpg'):
    n=2048;q=lambda f:np.tile(np.asarray(Image.open(T+f).convert('RGB').resize((n//2,n//2),Image.LANCZOS)).astype('f4')/255,(2,2,1));a,b_=q('g_litter_c.jpg'),q('g_lawn_dark_c.jpg')
    k=np.clip((noise(150,n=n)*.5+noise(45,n=n)*.4+noise(9,n=n)*.35+.1)*.9+.45,0,1)[...,None];lo=(1+.09*noise(200,n=n)+.06*noise(30,n=n))[...,None]
    save('lk_hill',(a*np.array([.60,.57,.50])*(1-k)+b_*np.array([.72,.66,.62])*k)*lo,(a.mean(-1)*(1-k[...,0])+b_.mean(-1)*k[...,0])*1.2,np.full((n,n),.95),1.5)
# standing-seam roof: sheet and seams of tex/sw_seam in the deeper copper green of 理科楼, 3.6 m
if os.path.exists(T+'sw_seam_c.jpg'):
    import shutil
    a=np.asarray(Image.open(T+'sw_seam_c.jpg').convert('RGB')).astype('f4')/255;Image.fromarray((np.clip(((a/a.mean((0,1))-1)*1.25+1)*rgb(66,158,120),0,1)*255).astype('u1')).save(T+'lk_seam_c.jpg',quality=92)
    for e in('_n.png','_r.jpg'):
        if os.path.exists(T+'sw_seam'+e):shutil.copy(T+'sw_seam'+e,T+'lk_seam'+e)
