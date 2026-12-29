import numpy as np,glob,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
T=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';ID='in_mmwl_lobby_';rng=np.random.default_rng(7)
def noise(h,w,a=1.,sx=1.,sy=1.,lo=1,hi=1e9,seed=None):
    """tileable 1/f noise, stretched: sx>1 = long in x"""
    r=np.random.default_rng(seed) if seed is not None else rng;fy=np.fft.fftfreq(h)[:,None]*h*sy;fx=np.fft.fftfreq(w)[None]*w*sx;f=np.sqrt(fx*fx+fy*fy);A=np.where((f>=lo)&(f<=hi),1/np.maximum(f,1e-6)**a,0);n=np.fft.ifft2(np.fft.fft2(r.standard_normal((h,w)))*A).real;return (n-n.mean())/n.std()
def lerp(a,b,t):return np.array(a,float)*(1-t[...,None])+np.array(b,float)*t[...,None]
S=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def save(n,c,h,r,k=1.):
    Image.fromarray(np.clip(c,0,255).astype('u1')).save(T+ID+n+'_c.jpg',quality=90)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;N=np.dstack([-dx,dy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
    q=max(1,h.shape[0]//1024);Image.fromarray(((N*.5+.5)*255).astype('u1')).resize((h.shape[1]//q,h.shape[0]//q)).save(T+ID+n+'_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).resize((h.shape[1]//q,h.shape[0]//q)).save(T+ID+n+'_r.jpg',quality=90)
def warp(A,n,k):
    """moves the picture about by smooth noise (k pixels), keeps it tileable"""
    h,w=A.shape;yy,xx=np.mgrid[0:h,0:w];p=noise(h,w,2.2,1,1,2,seed=n)*k;q=noise(h,w,2.2,1,1,2,seed=n+1)*k;return A[(yy+p.astype(int))%h,(xx+q.astype(int))%w]
def marble(h,w,seed,dark,mid,light,vein,rust=0,wh=.55):
    """broken grey-brown marble as in photos 01 and 02: streaks lying along x, pale flakes, dark cracks, short white veins"""
    g=lambda i,a,sy,lo,hi=1e9:noise(h,w,a,1.,sy,lo,hi,seed=seed+i)
    t=.5+.11*g(0,1.9,2.6,2)+.12*warp(g(1,1.15,3.2,6),seed+30,9)+.10*warp(g(2,.75,2.4,24),seed+33,5);t=np.clip(t,0,1);q=S(t,.45,1.)[...,None];C=lerp(dark,mid,S(t,.05,.6))*(1-q)+np.array(light)*q
    fl=S(warp(g(3,1.25,2.0,9),seed+36,14),1.0,1.9)*S(g(4,1.7,1.5,2),-.6,.9)*wh;C=C*(1-fl[...,None])+np.array(vein)*fl[...,None]     # pale flakes
    dk=S(warp(g(5,1.25,2.6,9),seed+39,14),1.1,2.)*.6;C=C*(1-dk[...,None])+np.array(dark)*.72*dk[...,None]                            # dark flakes
    for i,(wd,am,col) in enumerate(((.045,.75,vein),(.030,.8,vein),(.035,.6,np.array(dark)*.6),(.025,.65,np.array(dark)*.6))):        # cracks and veins
        v=warp(g(6+i,1.8,1.8,3),seed+42+i*3,10)+.05*g(14+i,1.,1.5,24);m=np.exp(-(v/wd)**2)*S(g(20+i,1.4,1.5,3),.1,1.3)*am;C=C*(1-m[...,None])+np.array(col)*m[...,None]
    if rust:m=S(g(26,1.4,1.2,4),1.5,2.5)*rust;C=C*(1-m[...,None])+np.array((146,104,72))*m[...,None]
    return C+g(27,.35,1.,60)[...,None]*2.6
# floor: slabs .8 m, 4x4 = 3.2 m, all grain in one direction, nearly invisible joints
n=2048;k=n//4
A=[marble(1024,1024,60+i*70,(72,70,68),(110,107,102),(142,138,132),(188,184,176)) for i in range(3)];C=np.zeros((n,n,3));r=np.full((n,n),.13);h=np.zeros((n,n))
for i in range(4):
    for j in range(4):
        q=A[rng.integers(3)];q=q[:,::-1] if rng.random()<.5 else q;q=q[::-1] if rng.random()<.5 else q;y,x=rng.integers(0,1024-k,2);C[i*k:i*k+k,j*k:j*k+k]=q[y:y+k,x:x+k]*rng.uniform(.93,1.06)
        for g in((slice(i*k,i*k+2),slice(j*k,j*k+k)),(slice(i*k,i*k+k),slice(j*k,j*k+2))):C[g]=C[g]*.90;r[g]=.2
save('floor',C,h,r+noise(n,n,1.2,seed=5)*.012)
# stair stone: the same marble, darker and browner, honed, slabs .9 x .45 (2 x 4 = 1.8 m)
A=[marble(1024,1024,311+i*70,(66,59,56),(101,92,87),(134,125,117),(184,175,163),.4,.7) for i in range(2)];C=np.zeros((1024,1024,3));r=np.full((1024,1024),.30)
for i in range(4):
    for j in range(2):q=A[(i+j)%2];q=q[:,::-1] if rng.random()<.5 else q;y,x=rng.integers(0,512,2);C[i*256:i*256+256,j*512:j*512+512]=q[y:y+256,x:x+512]*rng.uniform(.86,1.13);C[i*256:i*256+2,j*512:j*512+512]*=.75;C[i*256:i*256+256,j*512:j*512+2]*=.75
save('stair',C,np.zeros((1024,1024)),r)
# pale wall stone: upright grey streaks (photo 03)
h_=1024;a=noise(h_,h_,1.2,.55,6.,2,seed=22);b=noise(h_,h_,.9,1.,9.,8,seed=23);c=noise(h_,h_,1.6,1.,2.,1,seed=24);t=S(a.T*0+a*.5+b*.45+c*.6,-2.2,1.5)
C=lerp((199,197,192),(223,221,216),t)
for sd,am in((25,.27),(28,.22)):d=S(warp(noise(h_,h_,1.0,1.,7.,5,seed=sd),sd+60,10),1.0,2.5)*S(noise(h_,h_,1.5,1,1,2,seed=sd+1),-.6,1.)*am;C=C*(1-d[...,None])+np.array((150,146,140))*d[...,None]
save('stone',C,np.zeros((h_,h_)),np.full((h_,h_),.2))
def wood(n,cs,g,fx,seed,rough,board=0,dirx=False,w=1024):
    a=noise(w,w,1.1,1.,fx,3,seed=seed);b=noise(w,w,.7,1.,fx*1.6,30,seed=seed+1);c=noise(w,w,1.6,1,3,1,seed=seed+2);t=S(a*.6+b*.35+c*.35,-1.9,1.9);C=lerp(cs[0],cs[1],t);r=np.full((w,w),rough)
    if board:
        k=w//board;R=np.random.default_rng(seed)
        for i in range(board):
            C[:,i*k:i*k+k]=np.roll(C[:,i*k:i*k+k],R.integers(w),0)*R.uniform(.92,1.07);C[:,i*k:i*k+2]*=.6
            for y in R.integers(0,w,1):C[y:y+2,i*k:i*k+k]*=.65
    if dirx:C=np.swapaxes(C,0,1).copy()
    save(n,C,np.zeros((w,w)),r)
wood('red',((98,46,24),(146,80,44)),1,9,41,.28)       # red-brown veneer
wood('oak',((186,152,86),(212,180,112)),1,10,51,.38)  # folding partitions
wood('beech',((206,176,134),(228,202,162)),1,10,61,.4) # doors
wood('dark',((40,22,17),(66,38,30)),1,9,71,.35)       # dark walls of the foyer
wood('sport',((200,172,118),(224,198,146)),1,10,81,.25,8)  # dance floor
# ceiling tiles .6 m, and strip ceiling
C=np.full((512,512,3),226.)+noise(512,512,.4,lo=30,seed=3)[...,None]*3;h=np.zeros((512,512));g=9
for s in((slice(0,g),slice(None)),(slice(None),slice(0,g))):C[s]=(120,118,116);h[s]=-1
save('tile',C,h,np.full((512,512),.8),.5)
# porcelain pot: blue clouds on white; tile .5 m
a=noise(512,512,1.3,1,1,3,seed=91);b=noise(512,512,1.2,1,1,8,seed=92);m=S(a,.5,.75)*(.65+.35*S(b,-1,1));y=np.arange(512)[:,None]/512*.5;band=((y%.5<.012)|((y%.5>.03)&(y%.5<.04)));m=np.maximum(m*1.,band*1.);C=lerp((226,229,230),(38,64,132),m);save('pot',C,np.zeros((512,512)),np.full((512,512),.15))
# signs
SZ=lambda p,s:ImageFont.truetype(p,s);HEI='/System/Library/Fonts/STHeiti Medium.ttc';SONG='/System/Library/Fonts/Supplemental/Songti.ttc'
def man(d,x,y,s,c):
    d.ellipse([x+s*.10,y-s*.98,x+s*.30,y-s*.78],fill=c);d.line([(x+.12*s,y-.72*s),(x-.04*s,y-.38*s)],fill=c,width=int(s*.17));d.line([(x-.04*s,y-.38*s),(x+.18*s,y-.22*s),(x+.12*s,y)],fill=c,width=int(s*.1));d.line([(x-.05*s,y-.38*s),(x-.18*s,y-.18*s),(x-.42*s,y-.14*s)],fill=c,width=int(s*.1));d.line([(x+.12*s,y-.68*s),(x+.36*s,y-.56*s),(x+.44*s,y-.66*s)],fill=c,width=int(s*.08));d.line([(x+.08*s,y-.70*s),(x-.18*s,y-.66*s),(x-.24*s,y-.48*s)],fill=c,width=int(s*.08))
def exit_(name,bg,fg,arrow=0):
    im=Image.new('RGBA',(512,220),(*bg,255));d=ImageDraw.Draw(im);man(d,256 if not arrow else 330,186,150,(*fg,255));d.rectangle([(196 if not arrow else 390),30,(206 if not arrow else 400),190],fill=(*fg,255)) if 0 else None
    if arrow:d.line([(210,110),(90,110)],fill=(*fg,255),width=22);d.polygon([(50,110),(110,62),(110,158)],fill=(*fg,255))
    im.save(T+'ins_mmwl_lobby_'+name+'.png')
exit_('exit',(6,22,10),(40,235,70));exit_('low',(16,120,70),(225,245,230),1)
im=Image.new('RGBA',(300,420),(52,14,54,255));d=ImageDraw.Draw(im);d.ellipse([75,24,225,174],outline=(235,225,235,255),width=13);d.rectangle([108,94,184,108],fill=(235,225,235,255));d.line([(102,50),(198,148)],fill=(235,225,235,255),width=11);d.text((150,222),'禁止吸烟',font=SZ(HEI,54),fill=(240,232,240,255),anchor='mm')
for i in range(3):d.rectangle([50,282+i*32,250,294+i*32],fill=(170,140,178,255))
im.save(T+'ins_mmwl_lobby_smoke.png')
def ban(name,s,w,xs,f=150):
    im=Image.new('RGBA',(w,256),(24,26,62,255));ImageDraw.Draw(im).text((xs,128),s,font=SZ(SONG,f),fill=(226,206,160,255),anchor='lm',stroke_width=3,stroke_fill=(226,206,160,255));im.save(T+'ins_mmwl_lobby_'+name+'.png')
ban('ban1','2016 CBDF明星',1024,30,114);ban('ban2','—走进清华',748,60,114)
def page(name,w,h,head,seed,red):
    im=Image.new('RGBA',(w,h),(232,226,222,255));d=ImageDraw.Draw(im);R=np.random.default_rng(seed)
    if head:d.rectangle([0,0,w,int(h*head)],fill=(122,24,34,255))
    y=int(h*(head+.05))
    while y<h*.95:
        c=(176,112,108,255) if R.random()<red else (160,157,156,255);d.rectangle([int(w*.08),y,int(w*R.uniform(.45,.92)),y+max(2,h//210)],fill=c);y+=int(h*.013 if R.random()<.8 else h*.03)
    im.save(T+'ins_mmwl_lobby_'+name+'.png')
page('note',360,560,.09,3,.2);page('board1',400,860,.0,4,.28);page('board2',400,860,.0,9,.28)
print(sum(os.path.getsize(f) for f in glob.glob(T+ID+'*')+glob.glob(T+'ins_mmwl_lobby*'))/1e6,'MB')
