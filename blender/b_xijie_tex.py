"""Brick of 西阶梯教室: the even orange-red facing brick of the arch and the walls (ref/xijie). Same bond as orangebrick (30 courses of 8 on 2 m), recoloured: smaller spread between bricks, pale joints.
Run once with a Python that has numpy and pillow: python blender/b_xijie_tex.py -> tex/xj_brick_{c,r}.jpg, xj_brick_n.png"""
import os,numpy as np
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex','')
def lin(a):a=a/255.;return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(l):l=np.clip(l,0,1);return np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055)*255
c=lin(np.asarray(Image.open(T+'orangebrick_c.jpg').convert('RGB').resize((1024,1024),1),'f8'));g=c.mean(2);sat=(c[...,0]-c[...,2])/(c[...,0]+.02);mort=np.clip((.46-sat)/.12,0,1)[...,None]  # joints are grey
v=(g/np.median(g[mort[...,0]<.3]))**.38;brick=np.array([.43,.170,.095])*v[...,None];hue=np.clip(v-1,-.3,.3)[...,None];brick=brick*(1+hue*np.array([.0,.25,.35]))
o=brick*(1-mort)+np.array([.36,.27,.20])*mort;print(o.reshape(-1,3).mean(0),mort.mean())
Image.fromarray(srgb(o).round().astype('u1')).save(T+'xj_brick_c.jpg',quality=90)
for a,b in(('n','png'),('r','jpg')):Image.open(f'{T}orangebrick_{a}.{b}').convert('RGB').resize((1024,1024),1).save(f'{T}xj_brick_{a}.{b}')
# --- second set: creeper with hanging yellow-green runners (xijie_vr2024.jpg), washed render, speckled granite and pebble concrete of 第一教学楼 (yijiao_step, yijiao_det)
from PIL import ImageDraw,ImageFilter
def save(n,c,h,r,k):
    """c linear colour, h height in pixels, r roughness"""
    Image.fromarray(srgb(c).round().astype('u1')).save(f'{T}{n}_c.jpg',quality=88);gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;l=np.sqrt(gx*gx+gy*gy+1)
    Image.fromarray(((np.stack([-gx/l,gy/l,1/l],2)*.5+.5)*255).round().astype('u1')).save(f'{T}{n}_n.png');Image.fromarray((np.clip(r,0,1)*255).round().astype('u1')).save(f'{T}{n}_r.jpg',quality=88);print(n,c.reshape(-1,3).mean(0).round(3))
def noise(n,fx,fy,rng,oct=4):
    """tiling noise about 0, spread about 1"""
    f=np.fft.fftfreq(n)*n;X,Y=np.meshgrid(f,f);o=np.zeros((n,n))
    for i in range(oct):w=np.exp(-(X/(fx*2**i))**2-(Y/(fy*2**i))**2);q=np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*w).real;o+=q/q.std()*.6**i
    return (o-o.mean())/o.std()
def ivy(n=1024,m=3.2,ss=2):
    rng=np.random.default_rng(5);N=n*ss;px=N/m;C=Image.new('RGB',(N,N),(9,22,14));H=Image.new('L',(N,N),0);dc,dh=ImageDraw.Draw(C),ImageDraw.Draw(H);tone=noise(256,2,2,rng);col=lambda v:tuple(int(q) for q in srgb(np.array(v)))
    A=np.array([(0,.10),(.16,.0),(.34,.02),(.50,.18),(.46,.42),(.36,.50),(.24,.60),(.12,.84),(0,1.),(-.12,.84),(-.24,.60),(-.36,.50),(-.46,.42),(-.50,.18),(-.34,.02),(-.16,0)])
    def leaf(x,y,s,a,c,z):
        q=A*[s*1.02,s];ca,sa=np.cos(a),np.sin(a);p=np.stack([x+q[:,0]*ca-q[:,1]*sa,y+q[:,0]*sa+q[:,1]*ca],1)
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                P=p+[ox,oy]
                if P.max()<0 or P[:,0].min()>N or P[:,1].min()>N or P[:,0].max()<0 or P[:,1].max()<0:continue
                L=lambda Q:[tuple(v) for v in Q];sh=.16*s;dc.polygon(L(P+[sh*.2,sh]),fill=col(np.array(c)*.30));dc.polygon(L(P),fill=col(c));dc.polygon(L(P[8:]),fill=col(np.array(c)*1.22));dc.line(L([P[0],P[8]]),fill=col(np.array(c)*1.5),width=max(1,int(s*.035)));dh.polygon(L(P),fill=int(z))
    k=int(m*m*330)
    for i in range(k):                                                 # shingled dark leaves, from the foot of the picture up
        y=N*(1-i/k)+rng.uniform(-.05,.05)*px;x=rng.uniform(0,N);t=tone[int(y/N*256)%256,int(x/N*256)%256];b=np.array([.018,.074,.018])*np.exp(rng.normal(0,.28)+.20*t);b*=[1+.4*max(t,0),1,1.];leaf(x,y,rng.uniform(.075,.125)*px,rng.normal(0,.32),b,70+rng.uniform(0,70))
    for i in range(17):                                                # hanging runners, bright, some with red tips
        x=(i+rng.uniform(.1,.9))/17*N;y0=rng.uniform(0,N);l=rng.uniform(.5,1.7)*px;w=rng.uniform(.05,.11)*px;red=rng.random()<.3;J=int(l/px*85);ph=rng.uniform(0,6)
        for j in range(J,-1,-1):
            t=j/J;c=np.array([.115,.205,.014])*np.exp(rng.normal(0,.25))*(.55+.6*t)
            if rng.random()<.35:c=np.array([.030,.095,.018])*np.exp(rng.normal(0,.2))
            if red and t>.86 and rng.random()<.6:c=np.array([.17,.080,.018])*rng.uniform(.6,1.1)
            leaf(x+.05*px*np.sin(ph+t*5)+rng.normal(0,w)*(1-.55*t),(y0+l*t+rng.normal(0,.03)*px)%N,rng.uniform(.055,.10)*px,rng.normal(0,.4),c,150+rng.uniform(0,90))
    c=lin(np.asarray(C.resize((n,n),Image.LANCZOS),'f8'));h=np.asarray(H.filter(ImageFilter.GaussianBlur(ss*1.2)).resize((n,n),Image.LANCZOS),'f8')/255;save('xj_ivy',c,h*7,.86-.08*h,.5)
def grain(n,cells,cols,ws,seed,blur=.6):
    """crushed stone: nearest-cell colours"""
    rng=np.random.default_rng(seed);k=cells;P=(np.stack(np.meshgrid(np.arange(k),np.arange(k)),2)+rng.uniform(0,1,(k,k,2)))/k*n;I=rng.choice(len(ws),(k,k),p=np.array(ws)/sum(ws));V=np.exp(rng.normal(0,.10,(k,k)));Y,X=np.mgrid[0:n,0:n]+.5;gi,gj=(X/n*k).astype(int),(Y/n*k).astype(int);best=np.full((n,n),1e9);o=np.zeros((n,n,3));cols=np.array(cols);R=rng.uniform(.6,1.5,(k,k))
    for di in(-1,0,1):
        for dj in(-1,0,1):
            a,b=(gi+di),(gj+dj);am,bm=a%k,b%k;x=P[bm,am,0]+(a-am)/k*n;y=P[bm,am,1]+(b-bm)/k*n;d=np.hypot(X-x,Y-y)*R[bm,am];u=d<best;best=np.where(u,d,best);o[u]=(cols[I[bm,am]]*V[bm,am][...,None])[u]
    return o,best/(n/k)
if 1:
    ivy()
    rng=np.random.default_rng(9)
    o,d=grain(512,110,[(.40,.42,.455),(.33,.35,.385),(.47,.49,.52),(.05,.055,.065)],(5,3,2.2,.55),3);o*=(1+.05*noise(512,2,2,rng))[...,None];save('y1_gran',o,d*0,.72+0*d,.0)
    o,d=grain(512,64,[(.30,.275,.225),(.20,.18,.15),(.40,.37,.31),(.075,.068,.062)],(5,4,2.4,2.2),4);e=np.clip((d-.42)/.25,0,1)[...,None];o=o*1.12*(1-e)+np.array([.135,.120,.098])*e;o*=(1+.12*noise(512,2,1,rng))[...,None];save('y1_perron',o,-d*3,.86+0*d,.55)
    n=1024;f=noise(n,190,190,rng,2);s=noise(n,26,1.6,rng,3);b=noise(n,2,2,rng,3);v=1+.04*f+.014*s+.035*b;c=np.array([.500,.392,.285])*v[...,None];c*=1+np.array([.0,-.012,-.03])*b[...,None];save('y1_wall',c,f*.9,.84+0*f,.35)
