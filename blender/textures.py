"""Seamless PBR textures (albedo, normal, roughness) made from numpy noise. Colours were read off the reference photos."""
import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFilter
OUT=os.path.join(os.path.dirname(__file__),'..','tex')
def fft_noise(n,beta,seed,lo=1,hi=None,ax=(1,1)):
    r=np.random.default_rng(seed);f=np.fft.fft2(r.standard_normal((n,n)))
    fy=np.fft.fftfreq(n)[:,None]*n*ax[1];fx=np.fft.fftfreq(n)[None]*n*ax[0];k=np.hypot(fx,fy);k[0,0]=1
    a=k**(-beta/2);a[k<lo]=0
    if hi:a[k>hi]=0
    a[0,0]=0;x=np.fft.ifft2(f*a).real;return (x-x.mean())/x.std()
def blur(a,s):
    n,m=a.shape[:2];fy=np.fft.fftfreq(n)[:,None];fx=np.fft.fftfreq(m)[None];g=np.exp(-2*(np.pi*s)**2*(fx**2+fy**2))
    return np.fft.ifft2(np.fft.fft2(a)*g).real
def save(name,alb,h,rough,strength,px_m):
    """h in metres; px_m pixels per metre; strength scales the true slope"""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*px_m/2*strength;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*px_m/2*strength
    n=np.stack([-gx,gy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    q=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8'))
    q(alb).save(f'{OUT}/{name}_c.jpg',quality=93);q(n*.5+.5).save(f'{OUT}/{name}_n.png');q(rough).convert('L').save(f'{OUT}/{name}_r.jpg',quality=92);print(name,alb.shape)
C=lambda *v:np.array(v)/255.
def mixc(a,b,t):return a+(b-a)*t[...,None]
def bricks(name,cols,rows,W,H,joint,cs,wts,mortar,seed,rj,n=2048,bev=2.5,dirt=.25,jd=.006):
    r=np.random.default_rng(seed);px=n/W;py=n/H
    y,x=np.mgrid[0:n,0:n];wob=fft_noise(n,2.5,seed+1,4,90)*.9;wob2=fft_noise(n,2.5,seed+2,4,90)*.9
    v=(y+wob2)/n*rows;row=np.floor(v).astype(int)%rows;fv=v-np.floor(v)
    u=(x+wob)/n*cols+(row%2)*.5;col=np.floor(u).astype(int)%cols;fu=u-np.floor(u)
    dx=np.minimum(fu,1-fu)*n/cols;dy=np.minimum(fv,1-fv)*n/rows;d=np.minimum(dx,dy)-joint/2
    m=np.clip(d/bev+.5,0,1);m=np.clip(m+fft_noise(n,1.2,seed+3,30)*.09*(m<1)*(m>0),0,1)
    ids=r.choice(len(cs),size=(rows,cols),p=wts);base=np.array(cs)[ids][row,col]
    jit=r.normal(0,1,(rows,cols))[row,col][...,None]*.045;tint=r.normal(0,1,(rows,cols))[row,col]
    f1=fft_noise(n,1.6,seed+4,6);f2=fft_noise(n,.6,seed+5,60);big=fft_noise(n,3,seed+6,1,8)
    b=base*(1+jit+.05*f1[...,None]+.045*f2[...,None]);b[...,0]*=1+.012*tint;b[...,2]*=1-.012*tint
    pits=(f2>2.1);b=np.where(pits[...,None],b*.7,b)
    mo=np.array(mortar)*(1+.05*f2[...,None]+.05*f1[...,None]);a=mo+(b-mo)*m[...,None];a*=(1-dirt*.35*np.clip(big,-1.5,1.5)[...,None]*.5)
    h=m*jd+f1*.0006*m+f2*.0004+r.normal(0,1,(rows,cols))[row,col]*.0006*m-pits*.0012
    ro=.86-.06*m+.04*f1*.5;save(name,a,h,ro,1.0,px)
def stone(name,seed,base,var,W=4.0,n=2048,joints=None,stain=.5,rough=.6,speck=0,pit=.0004):
    f=fft_noise(n,2.4,seed,1);g=fft_noise(n,1.2,seed+1,20);s=fft_noise(n,2.2,seed+2,2,ax=(.16,1));k=fft_noise(n,.1,seed+3,200)
    a=np.ones((n,n,3))*base*(1+var*f[...,None]*.5+var*.35*g[...,None]);st=np.clip(s-.6,0,2)*.12*stain;a*=1-st[...,None]*np.array([.75,.95,1.25])
    h=g*pit+f*.0004;ro=np.full((n,n),rough)+.05*g
    if speck:
        k2=blur(k,.8);k2/=k2.std();a*=1+speck*np.clip(k2,-2.2,2.2)[...,None];a=np.where((k2>1.7)[...,None],a*.45,a);h+=k2*.0002
    if joints:
        jw,jh,jp=joints;y,x=np.mgrid[0:n,0:n];rows=round(W/jh);cols=round(W/jw);v=y/n*rows;row=np.floor(v).astype(int);fv=v-row;u=x/n*cols+(row%2)*.5;col=np.floor(u).astype(int)%cols;fu=u-np.floor(u)
        d=np.minimum(np.minimum(fu,1-fu)*n/cols,np.minimum(fv,1-fv)*n/rows);m=np.clip((d-jp/2)/1.5+.5,0,1)
        t=np.random.default_rng(seed+9).normal(0,1,(rows,cols))[row%rows,col];a*=(1+.035*t)[...,None];a*=(.62+.38*m)[...,None];h+=(m-1)*.004
    save(name,a,h,ro,1.0,n/W)
def rooftile(name,seed,cs,pw,ph,cols,rows,kind,n=2048,rough=.75):
    W=pw*cols;r=np.random.default_rng(seed);y,x=np.mgrid[0:n,0:n];v=y/n*rows;row=np.floor(v).astype(int);fv=v-row
    u=x/n*cols+(0 if kind=='roman' else (row%2)*.5);col=np.floor(u).astype(int)%cols;fu=u-np.floor(u)
    f=fft_noise(n,1.5,seed+1,4);g=fft_noise(n,.6,seed+2,60);b=fft_noise(n,3,seed+4,1,9)
    if kind=='roman': pf=np.where(fu<.62,np.sin(np.pi*fu/.62)*.055,-.012*np.sin(np.pi*(fu-.62)/.38));edge=1.
    elif kind=='mars': pf=.012*np.cos(2*np.pi*fu*2)*(np.abs(fu-.5)<.42)+.012*np.exp(-((fu-.5)/.04)**2);edge=1.
    else: pf=np.zeros_like(fu)-(.012)*(np.minimum(fu,1-fu)*n/cols<2.2)
    h=pf+fv*(.022 if kind!='flat' else .014)+g*.0006+r.normal(0,1,(rows,cols))[row,col]*.0015
    lip=np.exp(-((1-fv)*n/rows/3.2)**2)*0;shade=np.clip(fv*n/rows/5,0,1)
    c=np.array(cs)[r.integers(0,len(cs),(rows,cols))][row,col]*(1+.06*r.normal(0,1,(rows,cols))[row,col]+.07*f+.04*g-.09*np.clip(b,-1.5,1.5))[...,None]
    c*=(.5+.5*shade)[...,None]
    if kind=='roman':c*=(1-.45*np.clip((fu-.62)/.1,0,1)*np.clip((1-fu)/.1,0,1))[...,None]
    im=n/(rows*ph);save(name,c,h,np.full((n,n),rough)+.04*g,.8,(n/W+im)/2)
def ground():
    n=2048
    f=fft_noise(n,2.2,11,1);g=fft_noise(n,.8,12,40);k=fft_noise(n,.0,13,250)
    a=mixc(C(74,98,36),C(112,128,58),np.clip(.5+.25*f+.18*g,0,1));a=a*(1+.16*np.clip(k,-2,2))[...,None];save('grass',a,g*.006+k*.002,np.full((n,n),.95),1,n/3.)
    bricks('paving',4,8,3.2,3.2,5,[C(150,144,136),C(134,130,124),C(160,152,142),C(124,121,117)],[.3,.3,.2,.2],C(88,84,78),21,1,dirt=.5,jd=.004)
    bricks('sidewalk',10,20,2.0,2.0,3,[C(132,124,116),C(120,112,106),C(142,128,116)],[.4,.3,.3],C(82,76,70),31,1,dirt=.6,jd=.003)
    s=fft_noise(n,.1,41,150);s=blur(s,1.);s/=s.std();f=fft_noise(n,2.6,42,1);c=fft_noise(n,2.6,43,2,120);crack=np.exp(-(c/.012)**2)*(fft_noise(n,3,44,1,6)>.5)
    a=np.ones((n,n,3))*C(98,97,95)*(1+.13*np.clip(s,-2,2)+.07*f-.35*crack)[...,None];save('asphalt',a,s*.0012-crack*.004,np.full((n,n),.88)+.03*s,1,n/4.)
    f=fft_noise(n,1.9,51,2);g=fft_noise(n,.7,52,40);a=mixc(C(88,70,50),C(122,104,76),np.clip(.5+.3*f,0,1))*(1+.13*g)[...,None];save('soil',a,g*.006+f*.004,np.full((n,n),.95),1,n/3.)
    # bark: ridges stretched along the trunk (v axis)
    f=fft_noise(n,1.7,61,5,ax=(1,3.5));g=fft_noise(n,.9,62,40);r=1-np.abs(f)/1.3;a=mixc(C(56,48,40),C(128,116,100),np.clip(1-r+.2*g,0,1));save('bark',a,-r*.012+g*.001,np.full((n,n),.93),1,n/1.)
    f=fft_noise(n,2.6,71,2);s=fft_noise(n,2.2,72,3,ax=(.12,1));g=fft_noise(n,.8,73,40);a=mixc(C(78,80,68),C(118,130,112),np.clip(.45+.25*f+.22*s,0,1))*(1+.05*g)[...,None];save('copper',a,g*.0004,np.full((n,n),.52)+.08*s,1,n/4.)
if __name__=='__main__':
    import concurrent.futures as cf
    J=[(bricks,('redbrick',8,32,2.0,2.016,9,[C(134,78,62),C(120,68,55),C(146,90,72),C(88,54,48),C(130,86,74),C(70,50,47)],[.33,.27,.15,.11,.09,.05],C(126,112,98),1,1)),
       (bricks,('orangebrick',8,30,2.0,1.95,10,[C(168,112,86),C(154,96,74),C(178,126,98),C(134,82,66),C(112,74,64)],[.32,.27,.2,.13,.08],C(150,134,115),5,1)),
       (bricks,('greybrick',8,32,2.0,2.016,5,[C(88,89,92),C(78,79,83),C(98,98,99),C(69,71,75)],[.35,.3,.2,.15],C(118,118,116),9,1)),
       (stone,('marble',101,C(208,199,180),.07)),(stone,('stucco',111,C(214,209,195),.045)),(stone,('granite',121,C(134,129,120),.08)),(ground,()),
       (rooftile,('tile_orange',131,[C(168,102,72),C(154,90,62),C(180,118,86),C(136,78,58)],.26,.36,10,8,'roman')),
       (rooftile,('tile_red',141,[C(134,74,58),C(122,66,52),C(146,86,66),C(108,62,52)],.25,.33,10,8,'mars')),
       (rooftile,('tile_brown',151,[C(112,107,97),C(106,101,92),C(117,112,101),C(101,96,89)],.25,.30,10,9,'flat')),
       (rooftile,('tile_grey',161,[C(98,100,102),C(86,88,91),C(108,109,110)],.2,.24,12,10,'roman'))]
    kw={3:dict(joints=(1.0,.5,3),stain=1.5),4:dict(stain=1.2),5:dict(speck=.13,rough=.7,joints=(1.3333,.6667,3),W=4.0,stain=.7)}
    with cf.ProcessPoolExecutor(6) as ex: [f.result() for f in [ex.submit(j[0],*j[1],**kw.get(i,{})) for i,j in enumerate(J)]]
