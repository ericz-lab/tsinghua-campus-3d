"""textures and signs of blender/in_tingtao_south.py, drawn from scratch (numpy + PIL)"""
import os,numpy as np,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
T=os.path.dirname(os.path.abspath(__file__))+'/';P='in_tingtao_south_';rng=np.random.default_rng(7)
def noise(n,b,seed=0):
    """periodic smooth noise 0..1, b cells per side"""
    g=np.random.default_rng(seed).random((b,b));t=np.arange(n)*b/n;i=t.astype(int);f=t-i;f=f*f*(3-2*f);j=(i+1)%b
    a=g[i][:,i]*(1-f)[None]+g[i][:,j]*f[None];c=g[j][:,i]*(1-f)[None]+g[j][:,j]*f[None];return a*(1-f)[:,None]+c*f[:,None]
def fbm(n,b,k=5,s=0):return sum(noise(n,b*2**i,s+i)*.5**i for i in range(k))/sum(.5**i for i in range(k))
def save(name,c,h,r,k=2.):
    n=c.shape[0];Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(T+P+name+'_c.jpg',quality=90)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;N=np.dstack([-dx,dy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
    Image.fromarray(((N*.5+.5)*255).astype('u1')).save(T+P+name+'_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).convert('RGB').save(T+P+name+'_r.jpg',quality=88)
H=lambda s:np.array([int(s[i:i+2],16)/255 for i in(1,3,5)])
# floor: 5 x 5 tiles of .6 m = 3 m; one pink row and one pink column, their crossing white [01 03 07]
n=1280;q=n//5;c=np.zeros((n,n,3));sp=fbm(n,40,4,3);cl=fbm(n,5,4,9)
for i in range(5):
    for j in range(5):
        pink=(i==0)!=(j==0);b=H('#B39395') if pink else H('#CCC9C2');b=b*(1+rng.uniform(-.018,.018));c[n-(j+1)*q:n-j*q,i*q:(i+1)*q]=b
c*=(1+(sp-.5)[...,None]*.10+(cl-.5)[...,None]*.07);x=np.arange(n)%q;d=np.minimum(x,q-1-x);g=np.minimum(d[None],d[:,None]);J=np.clip((g-1.0)/1.2,0,1)
c=c*J[...,None]+np.array([.20,.18,.17])*(1-J[...,None]);save('floor',c,J*1.0+sp*.02,.27+.10*cl+.4*(1-J),1.6)
# speckled dark granite, .9 m slabs
n=768;g=fbm(n,96,3,21);g2=fbm(n,60,3,33);c=np.ones((n,n,3))*np.array([.115,.10,.095]);c+=np.clip(g-.60,0,1)[...,None]*np.array([1.2,1.05,1.0]);c-=np.clip(.45-g2,0,1)[...,None]*.35;x=np.arange(n);J=np.ones((n,n));J[:,:2]=.35;c*=J[...,None];save('granite',c,g*.05+J*.2,.22+.12*g,1.)
# dark brown marble of the arch: veined .45 x .6 blocks
n=768;w=fbm(n,3,6,5);v=np.abs(np.sin((w*9+fbm(n,6,5,8)*4)*math.pi));v=np.exp(-v*7);m=fbm(n,8,5,4);c=np.array([.20,.165,.15])*(.55+.9*m[...,None])+v[...,None]*np.array([.30,.26,.23])*.7;save('marble',c,m*.05,.16+.1*m,1.)
# roof: pale painted boards with fine seams and blotches, 2 m
n=1024;m=fbm(n,5,5,12);m2=fbm(n,14,3,18);c=np.array([.80,.80,.81])*(.90+.16*m[...,None])*(.96+.08*m2[...,None]);y=np.arange(n)
J=np.ones((n,n))
for k in range(4):J[np.abs(y-(k+.5)*n/4)<1.2]*=.80
for k in range(2):J[:,np.abs(y-(k+.5)*n/2)<1.2]*=.72
c*=J[...,None];save('deck',c,J*.6+m*.3,.6+.2*m,1.)
# white kitchen tile .3 m, 1.2 m
n=512;q=n//4;x=np.arange(n)%q;d=np.minimum(x,q-1-x);g=np.minimum(d[None],d[:,None]);J=np.clip(g-.6,0,1);m=fbm(n,4,3,2);c=np.array([.84,.86,.86])*(.95+.08*m[...,None]);c=c*J[...,None]+np.array([.52,.53,.53])*(1-J[...,None]);save('tile',c,J,.18+.3*(1-J),1.2)
# brick of the porch, seen through the glass (red stretcher bond, 1 m)
n=768;R=14;c=np.zeros((n,n,3));h=np.zeros((n,n));bh=n/R
yy,xx=np.mgrid[0:n,0:n];row=(yy/bh).astype(int);u=(xx/n*4+(row%2)*.5);col=u.astype(int)%4;fy=(yy%bh);fx=(u%1)*n/4;e=np.minimum(np.minimum(fy,bh-fy),np.minimum(fx,n/4-fx));J=np.clip((e-3)/2,0,1);t=np.random.default_rng(3).random((R+1,4))[row,col];c=np.array([.52,.22,.155])*(.82+.36*t[...,None])*(.9+.2*fbm(n,30,3,6)[...,None]);c=c*J[...,None]+np.array([.55,.50,.46])*(1-J[...,None]);save('brick',c,J*2,.8+0*J,1.)
# ---------------- the painting on the west wall, 11.6 x 2.2 m, repainted in the spirit of the one in the photos: drifting translucent discs over a dark sea [12 16 17]
W,Hh=3072,583;S=1;im=Image.new('RGB',(W,Hh),(40,48,92));A=np.asarray(im).astype(float)/255;yy,xx=np.mgrid[0:Hh,0:W];X=xx/W;Y=yy/Hh;asp=W/Hh
rn=lambda s,b:np.asarray(Image.fromarray((fbm(512,b,5,s)*255).astype('u1')).resize((W,Hh),3))/255.
br=rn(41,6);br2=rn(55,14);bx=(rn(60,4)-.5)*.10;by=(rn(61,4)-.5)*.14
def mix(M,col,a):
    global A;M=np.clip(M,0,1)[...,None]*a;A=A*(1-M)+np.array(col)*M
def disc(cx,cy,rx,ry,col,a,soft=.012,rot=0,edge=0):
    """rx, ry in picture heights"""
    dx=(X-cx)*asp+bx*.3;dy=Y-cy+by*.3;k,s=math.cos(rot),math.sin(rot);p,q=dx*k+dy*s,-dx*s+dy*k;d=np.hypot(p/rx,q/ry);m=np.clip((1-d)/soft/3,0,1);mix(m*(.78+.44*br),col,a)
    if edge:mix(np.exp(-((d-1)/.02)**2),edge if isinstance(edge,tuple) else (.95,.9,.8),.35)
def lens(c1,c2,col,a):
    """where two discs overlap"""
    M=1
    for cx,cy,r_ in(c1,c2):M=M*np.clip((1-np.hypot((X-cx)*asp+bx*.2,Y-cy+by*.2)/r_)/.03,0,1)
    mix(M*(.8+.4*br),col,a)
def under(y0,x0,x1,col,a,soft=.02):
    """everything below a curve given by points (x, y)"""
    mix((Y-(np.interp(X,x0,y0)+by*.25))/soft*np.clip((X-x1[0])*60+.5,0,1)*np.clip((x1[1]-X)*60+.5,0,1),col,a)
A=np.ones((Hh,W,3))*np.array([.10,.17,.38]);mix(np.clip((X-.40)*9,0,1),(.88,.80,.62),1);mix(np.clip((X-.70)*5,0,1)*np.clip(1.1-Y*2.2,0,1),(.88,.58,.24),.85);mix(np.clip((X-.88)*9,0,1)*np.clip(.9-Y*3,0,1),(.84,.36,.16),.7)
disc(.135,.52,.80,.44,(.50,.53,.72),.92,.02,.02,(.70,.72,.86));disc(.150,.56,.62,.33,(.38,.42,.66),.7,.03,.05);disc(.185,.66,.42,.26,(.09,.13,.36),.85,.05,.1)       # lilac-blue shell on the left
disc(.335,.10,.62,.30,(.80,.28,.50),.9,.03,.12);disc(.265,.40,.52,.42,(.86,.56,.72),.9,.02,.25,(.95,.80,.88));disc(.335,.45,.78,.34,(.88,.60,.74),.75,.03,.30);disc(.40,.62,1.0,.22,(.86,.40,.60),.8,.05,.10);disc(.345,.38,.30,.26,(.93,.70,.80),.6,.03,0,(.96,.84,.90));disc(.50,.72,.9,.13,(.90,.66,.66),.65,.08,.05)      # pinks
disc(.455,.22,.36,.17,(.40,.50,.72),.9,.05,.45);disc(.430,.52,.34,.24,(.18,.40,.24),.95,.03,.22);disc(.418,.46,.20,.19,(.52,.72,.26),.9,.10,.1)                                                                      # blue wedge, green almond
disc(.505,.47,.30,.27,(.86,.70,.34),.92,.02,0,(.95,.86,.60));disc(.540,.50,.26,.24,(.92,.76,.38),.7,.02,0,(.96,.88,.62));disc(.575,.12,.62,.16,(.95,.90,.74),.75,.06,0)                                              # yellows
under([.62,.66,.74,.78,.90,.95],[0,.12,.30,.45,.62,1],(-1,.60),(.10,.18,.44),.92,.03);under([.80,.80,.84,.90,.99,1.1],[0,.15,.32,.48,.62,1],(-1,.63),(.66,.72,.74),.75,.05);under([.90,.88,.90,.99,1.1],[0,.15,.28,.50,1],(-1,.5),(.10,.14,.24),.85,.10)   # sea with a pale crest
under([.50,.44,.47,.42,.30],[.68,.76,.84,.92,1.],(.66,2),(.12,.22,.36),.9,.03);disc(.800,.62,.48,.17,(.52,.55,.76),.85,.05,-.03);disc(.905,.58,.24,.20,(.62,.66,.22),.85,.12);disc(.965,.78,.36,.13,(.60,.64,.74),.7,.10,-.1);disc(.84,.86,.70,.10,(.20,.36,.36),.6,.2)   # the right: blue swell, lilac tongue, green-yellow spot
under([.80,.86,.84,.80],[.56,.70,.85,1.],(.56,2),(.07,.11,.26),.92,.05)
disc(.640,.62,.45,.45,(.90,.62,.36),.45,.02,0,(.96,.84,.62));disc(.635,.52,.40,.42,(.86,.22,.15),.92,.015,0,(.95,.55,.35));disc(.690,.62,.32,.30,(.88,.36,.44),.62,.02,0,(.95,.70,.70));disc(.745,.60,.24,.13,(.90,.40,.48),.6,.10,-.35);lens((.635,.52,.41),(.690,.44,.40),(.70,.13,.17),.75);disc(.668,.82,.40,.30,(.20,.14,.30),.5,.10)   # the red disc
disc(.735,.13,.24,.10,(.62,.48,.70),.6,.10,-.1);disc(.79,.36,.62,.05,(.32,.36,.30),.6,.4,-.02)
mix(np.clip((br2-.60)*5,0,1)*(Y>.82)*(X<.55),(.70,.74,.78),.4)
st=np.random.default_rng(9).random((Hh//2+1,W//2+1))>.9975;st=np.kron(st,np.ones((2,2)))[:Hh,:W];mix(st*(X<.20)*(Y<.9)*(A.mean(2)<.3),(.95,.95,1),.7)
g_=A.mean(2,keepdims=True);A=g_+(A-g_)*.80;w_=np.clip((rn(90,30)-.35)*2,0,1)[...,None];A=A*(1-.16*w_)+.16*w_*.9;A*=(.84+.24*br2[...,None])*(.93+.14*rn(77,60)[...,None]);im=Image.fromarray((np.clip(A,0,1)*255).astype('u1'));d=ImageDraw.Draw(im,'RGBA')
def poly(cx,cy,L,col):d.polygon([(int(cx*W+x*Hh),int(cy*Hh+y*Hh)) for x,y in L],fill=col)
tr=np.random.default_rng(3)
for _ in range(260):                                                                       # dark tuft, a ragged slanting brush stroke
    u=tr.normal(0,.075);v=tr.normal(0,.040);x,y=u*.80-v*.55,-u*.75-v*.6;e=tr.uniform(.008,.026);k=int(tr.uniform(26,60));d.line((.215*W+(x-e)*Hh,(.20+y+e)*Hh,.215*W+(x+e)*Hh,(.20+y-e)*Hh),fill=(k,k-4,k+14,225),width=int(e*330))
poly(.418,.42,[(-.10,-.13),(.09,-.09),(.11,.08),(-.09,.06)],(54,62,84,255))                                                                                                                                  # lit window with its bars
for p,q in(((-.10,-.13),(.09,-.09)),((.09,-.09),(.11,.08)),((.11,.08),(-.09,.06)),((-.09,.06),(-.10,-.13)),((-.005,-.11),(.01,.07)),((-.095,-.035),(.10,-.005))):d.line((.418*W+p[0]*Hh,(.42+p[1])*Hh,.418*W+q[0]*Hh,(.42+q[1])*Hh),fill=(222,226,206,255),width=6)
d.ellipse((.284*W-.05*Hh,.55*Hh,.284*W+.05*Hh,.65*Hh),fill=(84,54,70,235));poly(.915,.24,[(-.15,.07),(.13,-.12),(.17,-.04),(-.12,.14)],(46,78,130,240))
im=im.filter(ImageFilter.GaussianBlur(.8))
for k in range(3):im.crop((k*W//3,0,(k+1)*W//3,Hh)).convert('RGBA').save(T+f'ins_tingtao_south_paint{k+1}.png')
# ---------------- lettering
def font(sz):
    for f,i in(('/System/Library/Fonts/PingFang.ttc',8),('/System/Library/Fonts/Hiragino Sans GB.ttc',2),('/System/Library/Fonts/STHeiti Medium.ttc',0)):
        try:return ImageFont.truetype(f,sz,index=i)
        except Exception:pass
def sign(name,txt,w,h,sz,col,bg=(0,0,0,0),edge=None,ew=0,sub=None,sp=0):
    im=Image.new('RGBA',(w,h),bg);d=ImageDraw.Draw(im);f=font(sz);L=sum(d.textlength(c,font=f)+sp for c in txt)-sp;x=(w-L)/2;y=h/2-(sz*.18 if sub else 0)
    for c in txt:
        if edge:d.text((x,y),c,font=f,fill=edge,anchor='lm',stroke_width=ew,stroke_fill=edge)
        x+=d.textlength(c,font=f)+sp
    x=(w-L)/2
    for c in txt:d.text((x,y),c,font=f,fill=col,anchor='lm');x+=d.textlength(c,font=f)+sp
    if sub:d.text((w/2,h*.80),sub,font=font(int(sz*.42)),fill=col,anchor='mm')
    im.save(T+f'ins_tingtao_south_{name}.png')
PU=(96,60,170,255);WH=(240,238,248,255)
for k,t in dict(liangcai='凉菜',guilin='桂林风味',taocan='风味套餐',yinliao='饮料').items():sign(k,t,150*len(t)+40,190,130,PU,(0,0,0,0),WH,11,sp=18)
sign('ercengfx','↑二层方向',900,190,130,WH,(84,44,150,255),sp=14)
sign('shoucan','收残台',1000,190,134,(172,14,22,255),(236,236,234,255),(172,14,22,255),4,sp=80)
sign('xishou','洗手处',330,190,92,(60,90,120,255),(222,232,226,255),sp=6)
sign('video','图像采集点',520,230,84,(205,90,120,255),(242,226,228,255),sub='VIDEO',sp=6)

# ---------------- what stands outside the south windows, 14 x 8.5 m, foot at the paving: house, trees, hedge, bicycles; out of focus as behind the glass of 05 and 13
from random import Random
r=Random(5);K=2;W,Hh=1024*K,622*K;m=W/14.;im=Image.new('RGBA',(W,Hh),(120,130,120,0));d=ImageDraw.Draw(im);Z=lambda z:Hh-(z+.45)*m
d.rectangle((0,Z(4.7),W,Hh),fill=(196,186,176,255));d.rectangle((0,Z(4.95),W,Z(4.65)),fill=(140,132,126,255))
for i in range(6):
    for z in(.9,):x=(.5+i*2.33)*m;d.rectangle((x,Z(z+1.7),x+1.35*m,Z(z)),fill=(142,152,156,255));d.line((x+.67*m,Z(z+1.7),x+.67*m,Z(z)),fill=(190,190,188,255),width=8)
im=im.filter(ImageFilter.GaussianBlur(11));d=ImageDraw.Draw(im);d.rectangle((0,Z(.75),W,Hh),fill=(84,98,66,255))
for x0 in(1.1,4.0,6.6,9.4,12.3):
    x=x0*m;d.line((x,Z(-.3),x+r.uniform(-20,20),Z(4.8)),fill=(92,80,68,255),width=22)
    for _ in range(7):y=r.uniform(2.2,4.2);d.line((x,Z(y),x+r.uniform(-.9,.9)*m,Z(y+r.uniform(.6,1.1))),fill=(96,84,72,255),width=7)
for lay,(col,k) in enumerate((((82,108,78),12),((112,140,92),13),((152,174,114),10))):
    for _ in range(k):
        cx=r.uniform(0,14);cz=r.uniform(2.2,6.4-lay*.3);R=r.uniform(.5,1.15)
        for _ in range(420):
            a=r.uniform(0,6.283);t=r.random()**.55*R;x=(cx+t*math.cos(a)*1.15)%14;z=cz+t*math.sin(a)*.85;e=r.uniform(3,8);u=r.uniform(.72,1.2)*(1+.22*math.sin(a));f=tuple(int(np.clip(v*u,0,255)) for v in col);d.ellipse((x*m-e,Z(z)-e*.7,x*m+e,Z(z)+e*.7),fill=(*f,255))
for _ in range(1500):x=r.uniform(0,W);z=r.uniform(-.1,.8);u=r.uniform(.6,1.3);d.ellipse((x-9,Z(z)-7,x+9,Z(z)+7),fill=(int(66*u),int(86*u),int(50*u),255))
d.rectangle((0,Z(-.22),W,Hh),fill=(150,146,140,255))
x=.2*m
while x<W-1.2*m:                                             # parked bicycles
    c=r.choice(((40,44,50),(52,70,96),(120,46,40),(60,62,64),(150,150,150)));w=.30*m
    for q in(0,.62*m):d.ellipse((x+q,Z(-.33)-2*w*.75,x+q+w*1.5,Z(-.33)),outline=(34,34,36,255),width=7)
    y0=Z(-.33)-w*.75;d.line((x+w*.75,y0,x+.62*m,y0-.42*m,x+.62*m+w*.6,y0-.42*m,x+.62*m+w*.75,y0),fill=(*c,255),width=9);d.line((x+.30*m,y0-.5*m,x+.50*m,y0),fill=(*c,255),width=8);d.line((x+.62*m,y0-.42*m,x+.60*m,y0-.62*m,x+.48*m,y0-.66*m),fill=(50,50,52,255),width=7);x+=r.choice((.42,.5,.55,1.5))*m
im=im.resize((1024,622),3).filter(ImageFilter.GaussianBlur(1.8));a=np.array(im);a[...,3]=np.where(a[...,3]>120,255,0);Image.fromarray(a).save(T+'ins_tingtao_south_trees.png')
