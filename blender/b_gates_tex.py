"""python (numpy, pillow) blender/b_gates_tex.py -> tex/gt_{west,pier,beam,stone,pink,turf}_{c.jpg,n.png,r.jpg}: stones of the main, west and south gates, drawn from scratch as seamless noise.
Colours set against sunlit patches of the photographs named in research/b_gates.md; tile sizes in b_gates.py."""
import numpy as np,os
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';N=512;rg=np.random.default_rng(1933)
def noise(sx,sy=None):
    sy=sy or sx;f=np.fft.fft2(rg.standard_normal((N,N)));ky,kx=np.fft.fftfreq(N)[:,None],np.fft.fftfreq(N)[None];a=np.fft.ifft2(f*np.exp(-2*np.pi**2*((kx*sx)**2+(ky*sy)**2))).real;return a/a.std()
def make(name,base,speck,cloud,streak,dark=(0,0),light=0,rough=.82,bump=1.):
    v=noise(.75)*speck+noise(2.2)*speck*.55+noise(26)*cloud+noise(70)*cloud*.8;c=np.array(base,float)*(1+v[...,None]*(1,.98,.94))
    if streak:s=(np.clip((noise(5,75)-.75)*.8,0,1)*streak)[...,None];c=c*(1-s)+np.array(base)*.55*s          # rain streaks
    if dark[0]:m=np.clip((noise(.95)-dark[0])*2.2,0,1)[...,None]*dark[1];c=c*(1-m)+np.array(base)*(.38,.37,.38)*m   # mica
    if light:m=np.clip((noise(1.1)-1.15)*2,0,1)[...,None]*light;c=c*(1-m)+np.minimum(np.array(base)*1.3,240)*m
    h=noise(.8)*.05+noise(2.5)*.05;h*=bump;dx=(np.roll(h,-1,1)-np.roll(h,1,1))*1.5;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*1.5;n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    Image.fromarray(np.clip(c,0,255).astype('u1')).save(T+name+'_c.jpg',quality=88);Image.fromarray(((n*.5+.5)*255).astype('u1')).save(T+name+'_n.png');Image.fromarray((np.clip(rough+noise(9)*.02,0,1)*255).astype('u1')).save(T+name+'_r.jpg',quality=85);print(name,c.mean((0,1)).round())
make('gt_west',(153,144,121),.030,.030,.30,bump=.5)                         # west gate: warm grey-beige ashlar, streaked
make('gt_pier',(162,153,139),.050,.014,.08,(1.5,.45),bump=.35)              # piers of the main gate: grey-brown granite
make('gt_beam',(160,152,140),.024,.035,.24,bump=.45)                        # its low wings, weathered
make('gt_stone',(163,151,134),.085,.012,0,(1.05,.75),.75,.75,1.2)  # the new name stone: coarse speckled granite
make('gt_pink',(186,149,115),.040,.022,.10,bump=.7)                         # south gate: pinkish washed stone
make('gt_plinth',(133,117,105),.060,.012,.06,(1.4,.5),bump=.4)               # reddish-brown granite under the piers
make('gt_westd',(118,112,98),.030,.060,.75,bump=.6)                         # rain-blackened copings of the west gate
make('gt_rough',(122,98,74),.085,.02,.05,(1.2,.6),.6,.95,2.0)                 # dark pebble-dash on the lodges of the south gate
# artificial grass round the name stone (2019-2025): curled fibres about 4 cm long lying in all directions, drawn one by one; tile 2.4 m
from PIL import ImageDraw
M=1024;im=Image.new('RGB',(M,M),(46,62,26));d=ImageDraw.Draw(im);r=np.random.default_rng(2019);C=np.array([(84,104,48),(98,118,56),(112,130,64),(70,92,40),(124,140,76),(104,112,62)],float);nn=30000
for k in range(nn):
    x,y=r.uniform(0,M,2);a=r.uniform(0,2*np.pi);b_=r.normal(0,.055);l=r.uniform(8,19);n=6;P=[]
    for i in range(n):P.append((x,y));x+=l/n*np.cos(a);y+=l/n*np.sin(a);a+=b_*l/n
    f=.72+.58*k/nn+r.normal(0,.10);c=tuple(int(v) for v in np.clip(C[r.integers(len(C))]*f,0,255))
    for ox in(-M,0,M):
        for oy in(-M,0,M):
            if -20<P[0][0]+ox<M+20 and -20<P[0][1]+oy<M+20:d.line([(u+ox,v+oy) for u,v in P],fill=c,width=2 if k%3 else 1)
a=np.asarray(im).astype(float);g=a.mean(2);g=(g-g.mean())/g.std();dx=(np.roll(g,-1,1)-np.roll(g,1,1))*.22;dy=(np.roll(g,-1,0)-np.roll(g,1,0))*.22;n=np.stack([-dx,dy,np.ones_like(g)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
im.save(T+'gt_turf_c.jpg',quality=90);Image.fromarray(((n*.5+.5)*255).astype('u1')).save(T+'gt_turf_n.png');Image.fromarray(np.full((256,256),242,'u1')).save(T+'gt_turf_r.jpg',quality=85);print('gt_turf',a.mean((0,1)).round())
