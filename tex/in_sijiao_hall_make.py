"""textures and signs of the red stair hall of 四教 (blender/in_sijiao_hall.py)"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
T=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';rng=np.random.default_rng(4);n=1024;yy,xx=np.mgrid[0:n,0:n]/n
def noise(o0=2,o1=7,p=.6,ax=1,ay=1):
    a=np.zeros((n,n));w=1
    for o in range(o0,o1+1):
        c=2**o;h=max(1,int(c*ay));k=max(1,int(c*ax));g=np.pad(rng.random((h,k)),((1,2),(1,2)),mode='wrap');y=np.arange(n)/n*h;x=np.arange(n)/n*k;i=y.astype(int);j=x.astype(int);fy=(y-i)[:,None];fx=(x-j)[None];fy=fy*fy*(3-2*fy);fx=fx*fx*(3-2*fx);G=lambda q,r:g[np.ix_(i+1+q,j+1+r)]
        a+=w*((G(0,0)*(1-fx)+G(0,1)*fx)*(1-fy)+(G(1,0)*(1-fx)+G(1,1)*fx)*fy);w*=p
    return (a-a.min())/(a.max()-a.min())
def save(name,c,h,r,k=1.5):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k*2;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k*2;N=np.dstack([-dx,dy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True);p=T+f'in_sijiao_hall_{name}'
    Image.fromarray(np.clip(c,0,255).astype('u1')).save(p+'_c.jpg',quality=90);Image.fromarray(((N*.5+.5)*255).astype('u1')).save(p+'_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(p+'_r.jpg',quality=88)
C=lambda *c:np.array(c,float)[None,None]
def bricks(cols,rows,j):
    """stretcher bond: joint mask 0..1 and a random number per brick"""
    r=(yy*rows).astype(int);u=(xx*cols+.5*(r%2))%cols;i=u.astype(int);a=u-i;b=(yy*rows)%1;asp=rows/cols;d=np.minimum(np.minimum(a,1-a)*asp,np.minimum(b,1-b));return np.clip(1.4-d/j,0,1),rng.random((rows,cols,3))[r,i]
# orange-brown facing tile   .24 x .075 m with joint, one repeat = 1.2 m; joints darker
J,I=bricks(5,16,.075);g=noise(3,8,.7);c=C(203,143,102)+((I[...,0]-.5)*26+(g-.5)*20)[...,None]+((I[...,1]-.5)*10)[...,None]*C(.2,1,.6);save('brick',c*(1-J[...,None])+C(146,100,76)*J[...,None],(1-J)*.7+g*.06,.62+.2*J,1.6)
# the same tile painted white (north side of the corridors)
save('wbrick',C(214,212,208)*(1-J[...,None]*.16)+((g-.5)*6)[...,None],(1-J)*.7+g*.05,.5+.1*J,1.6)
# grey resin floor, soft clouds and trowel marks, 4 m
a,b,s=noise(1,4,.55),noise(3,9,.72),noise(5,9,.7,1,.35);c=C(138,140,148)+((a-.5)*16+(b-.5)*12+(s-.5)*7)[...,None];save('floor',c,b*.03,.24+.14*a+.05*b,.3)
# concrete-coloured stair treads, 2 m
b=noise(3,9,.75);s=noise(6,9,.8);save('tread',C(124,128,133)+((b-.5)*22+(s-.5)*16)[...,None],b*.12,.55+.15*b,.6)
# oak floor: planks .15 wide, 1.8 m repeat = 12 planks, joints along x
def planks(k,L,tone,amp,var,jd):
    r=(yy*k).astype(int);off=rng.random(k)[r];u=(xx*L+off)%L;i=u.astype(int);e=np.minimum(u-i,1-(u-i))/L;f=np.minimum((yy*k)%1,1-(yy*k)%1)/k;J=np.clip(1.3-np.minimum(e,f)*n/1.3,0,1);R=rng.random((k,L,3))[r,i];w=noise(2,8,.72,.12,1.);w2=noise(4,9,.75,.05,1.)
    v=(R[...,0]-.5)*var+(w-.5)*amp+(w2-.5)*amp*.7;return C(*tone)+v[...,None]*C(1,.86,.62)-J[...,None]*jd,J,w
c,J,w=planks(12,2,(172,134,88),34,30,60);save('oakf',c,(1-J)*.4+w*.06,.34+.12*w,.8)
# oak veneer boards for walls and ceilings, .3 x 1.2, 1.2 m repeat
c,J,w=planks(6,1,(186,143,89),34,20,46);save('oak',c,(1-J)*.3+w*.04,.46+.1*w,.6)
# plain oak grain without joints, upright
w=noise(2,8,.72,1.,.10);w2=noise(4,9,.75,1.,.05);v=(w-.5)*34+(w2-.5)*22;save('grain',C(198,157,103)+v[...,None]*C(1,.86,.62),w*.05,.44+.1*w,.5)
# fine upright slats, 20 to the metre
u=(xx*20)%1;i=(xx*20).astype(int);R=rng.random((20,1))[i,0];gap=np.clip(1.3-np.minimum(u,1-u)/.13,0,1);save('slat',(C(204,166,114)+((R-.5)*22+v*.5)[...,None])*(1-gap[...,None]*.75),1-gap,.5+.2*gap,2.)
# black perforated steel of the seat booths, .32 m = 12 holes
k=12;u,v=(xx*k)%1-.5,(yy*k)%1-.5;h=np.clip((.24-np.hypot(u,v))*14,0,1);save('perf',C(38,39,44)*(1-h[...,None]*.8),1-h,.42+.3*h,1.4)
# taupe plastic of the chairs with their rows of holes, .3 m = 12 holes
k=15;u,v=(xx*k)%1-.5,(yy*k)%1-.5;h=np.clip((.21-np.hypot(u,v))*12,0,1);save('cperf',C(140,122,109)*(1-h[...,None]*.5),1-h,.5+.3*h,.6)
# ---------------------------------------------------------------- signs
HB=lambda s,i=2:ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',s,index=i if i<4 else 0);HV=lambda s,i=0:ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',s,index=i);S_=T+'ins_sijiao_hall_'
K=(20,20,22,255)
# atlas of figures: 0-9 and 研, 6 x 2 cells of 160 x 200
im=Image.new('RGBA',(960,400),(20,20,22,0));d=ImageDraw.Draw(im)
for i,q in enumerate('0123456789研'):d.text((i%6*160+80,i//6*200+100),q,fill=K,font=HV(214) if q!='研' else HB(150),anchor='mm')
im.save(S_+'dig.png');a=np.array(im);a[...,:3]=244;Image.fromarray(a).save(S_+'digw.png')
# door numbers of the classrooms: a thin 4, the other figures bold, dark brown
im=Image.new('RGBA',(960,400),(52,22,18,0));d=ImageDraw.Draw(im)
for i,q in enumerate('0123456789'):d.text((i%6*160+80,i//6*200+100),q,fill=(52,22,18,255),font=HV(232,7 if q=='4' else 10),anchor='mm')
im.save(S_+'digb.png')
def num(q):
    im=Image.new('RGBA',(480,680),(20,20,22,0));ImageDraw.Draw(im).text((240,340),q,fill=K,font=HV(860),anchor='mm');im.save(S_+'n'+q+'.png')
for q in '1234':num(q)
def arrow(name,lines):
    im=Image.new('RGBA',(1024,300),(20,20,22,0));d=ImageDraw.Draw(im);d.line([(150,20),(40,150),(150,280)],fill=K,width=30,joint='curve')
    for y,(zh,en) in zip((40,110,180,250),lines):
        x=230;d.text((x,y),zh,fill=K,font=HB(60),anchor='lm');x+=d.textlength(zh,font=HB(60))+18
        if en:d.text((x,y+3),en,fill=K,font=HV(46),anchor='lm')
    im.save(S_+name+'.png')
for f in '1234':arrow('a'+f,[('教室','Classroom'),(f'4{f}01 — 4{f}06','')])
arrow('a2s',[('教室','Classroom'),('4201 — 4206',''),('教研休息室',''),("Teachers' Lounge",'')])
# directory column, text as in photo 15
W=(236,236,238,255);im=Image.new('RGBA',(510,1542),(22,22,26,255));d=ImageDraw.Draw(im)
def block(y,h,f,parts):
    d.line([(12,y),(498,y)],fill=(200,200,204,255),width=2);d.text((18,y+h/2),f,fill=W,font=HV(92),anchor='lm');d.text((74,y+h/2+8),'F',fill=W,font=HV(44),anchor='lm');d.line([(112,y+22),(112,y+h-22)],fill=W,width=2);q=y+34
    for zh,en,rows in parts:
        d.text((126,q),zh,fill=W,font=HB(29),anchor='lm');d.text((126+d.textlength(zh,font=HB(29))+20,q+2),en,fill=W,font=HV(25),anchor='lm');q+=38
        for r in rows:
            for i,t in enumerate(r):d.text((126+i*(92 if len(r)==4 else 116),q),t,fill=W,font=HB(23) if t[0]=='研' else HV(24),anchor='lm')
            q+=32
        q+=10
cl=lambda f:('教  室','Classroom',[[f'4{f}0{i}' for i in(1,2,3)],[f'4{f}0{i}' for i in(4,5,6)]]);ds=lambda f:('研讨间','Discussion Area',[[f'研{f}0{i}' for i in(1,2,3,4)]])
y=200
for f,h,p in(('5',150,[ds(5)]),('4',232,[cl(4),ds(4)]),('3',232,[cl(3),ds(3)]),('2',210,[cl(2),('教研休息室',"Teachers' Lounge",[])]),('1',160,[cl(1)])):block(y,h,f,p);y+=h
im.save(S_+'dir.png')
im=Image.new('RGBA',(420,150),(8,112,52,255));d=ImageDraw.Draw(im);d.rectangle([14,14,405,135],outline=(225,245,230,255),width=6)
d.text((150,76),'出口',fill=(235,250,238,255),font=HB(66),anchor='mm');d.polygon([(270,62),(330,62),(330,40),(382,76),(330,112),(330,90),(270,90)],fill=(235,250,238,255));im.save(S_+'exit.png')
im=Image.new('RGBA',(300,300),(0,0,0,0));d=ImageDraw.Draw(im);d.ellipse([4,4,295,295],fill=(238,238,236,255),outline=(150,150,152,255),width=12)
for i in range(12):t=i*np.pi/6;d.line([(150+112*np.sin(t),150-112*np.cos(t)),(150+128*np.sin(t),150-128*np.cos(t))],fill=K,width=6)
d.line([(150,150),(96,128)],fill=K,width=9);d.line([(150,150),(196,62)],fill=K,width=6);im.save(S_+'clock.png')
# ---------------------------------------------------------------- what one sees through the windows: pale sky, a far house, trees (drawn, not a photo); 24 x 12 m, repeats sideways
def out():
    r=np.random.default_rng(9);W_,H_=1024,512;k=2;w,h=W_*k,H_*k;im=Image.new('RGB',(w,h),(226,234,242));d=ImageDraw.Draw(im)
    for x0,x1,y0,c in((120,760,330,(188,176,170)),(980,1500,250,(196,198,202)),(1560,1960,380,(186,160,146))):
        d.rectangle([x0,y0,x1,h],fill=c)
        for y in range(y0+34,h,92):
            for x in range(x0+30,x1-50,84):d.rectangle([x,y,x+46,y+50],fill=tuple(int(q*.72) for q in c))
    im=im.filter(ImageFilter.GaussianBlur(7))
    for layer,(num_,lo,hi,sz) in enumerate(((9,300,560,300),(8,420,700,330),(26,800,900,230))):
        for t in range(num_):
            cx=(t+.5+r.uniform(-.3,.3))*w/num_;top=r.uniform(lo,hi);R=r.uniform(.6,1.)*sz*.55;g0=np.array([[104,128,84],[74,104,52],[66,92,50]][layer])*r.uniform(.88,1.12);g0=g0+np.array([r.uniform(0,40),r.uniform(0,16),0])
            dd=ImageDraw.Draw(im);layer<2 and dd.line([(cx,h),(cx+r.uniform(-20,20),top+R*.5)],fill=(84,74,62),width=int(R*.09))
            for c_ in range(70):
                a=r.uniform(0,6.283);q=r.random()**.5;x=cx+math.cos(a)*q*R;y=top+R+math.sin(a)*q*R*(1.05 if math.sin(a)<0 else 1.5);b=r.uniform(20,46)
                for l in range(40):
                    e=r.normal(0,b*.62);f=r.normal(0,b*.5);z=r.uniform(2.5,7);v=np.clip(g0*(1.12-.55*(y+f-top)/(3*R)+.28*(-f/b)+r.uniform(-.14,.14)),0,255)
                    for wrap in(-w,0,w):
                        if -40<x+e+wrap<w+40:dd.ellipse([x+e+wrap-z,y+f-z*.7,x+e+wrap+z,y+f+z*.7],fill=tuple(int(u) for u in v))
        if not layer:im=im.filter(ImageFilter.GaussianBlur(3))
    im=im.resize((W_,H_),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8));a=np.asarray(im).astype(float);a=(a-128)*1.12+128;a=np.clip(a,12,246)*.95+232*.05   # a little haze
    Image.fromarray(a.astype('u1')).convert('RGBA').save(S_+'view.png')
import math;out()
