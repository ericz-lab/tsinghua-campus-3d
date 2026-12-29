import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
T=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';rng=np.random.default_rng(5)
def noise(n,o0=2,o1=7,p=.6,ax=1,ay=1):
    """tileable value noise 0..1"""
    a=np.zeros((n,n));w=1
    for o in range(o0,o1+1):
        c=2**o;h=max(1,int(c*ay));k=max(1,int(c*ax));g=rng.random((h,k));g=np.pad(g,((1,2),(1,2)),mode='wrap')
        y=np.arange(n)/n*h;x=np.arange(n)/n*k;i=y.astype(int);j=x.astype(int);fy=(y-i)[:,None];fx=(x-j)[None];fy=fy*fy*(3-2*fy);fx=fx*fx*(3-2*fx);G=lambda q,r:g[np.ix_(i+1+q,j+1+r)]
        a+=w*((G(0,0)*(1-fx)+G(0,1)*fx)*(1-fy)+(G(1,0)*(1-fx)+G(1,1)*fx)*fy);w*=p
    return (a-a.min())/(a.max()-a.min())
def save(name,c,h,r,k=1.5):
    """c sRGB 0-255, h height 0..1, r roughness 0..1"""
    n=h.shape[0];dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k*n/512;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k*n/512;N=np.dstack([-dx,dy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
    Image.fromarray(np.clip(c,0,255).astype('u1')).save(T+f'in_auditorium_{name}_c.jpg',quality=90);Image.fromarray(((N*.5+.5)*255).astype('u1')).save(T+f'in_auditorium_{name}_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(T+f'in_auditorium_{name}_r.jpg',quality=88)
def bricks(n,rows,cols,j,off=.5,var=1.):
    """per pixel: joint mask 0..1 (1 = joint), brick id random"""
    y,x=np.mgrid[0:n,0:n]/n;r=(y*rows).astype(int);u=(x*cols+(r%2)*off)%cols;i=u.astype(int);fu=u-i;fv=y*rows-r;du=np.minimum(fu,1-fu)/cols;dv=np.minimum(fv,1-fv)/rows;d=np.minimum(du,dv);R=rng.random((rows,cols,4));return np.clip(1-d/j,0,1),R[r%rows,i%cols]
C=lambda *c:np.array(c,float)[None,None]
n=1024
# hall brick: 2.4 m, bricks 30 x 7.5 cm
def hall(name,base,amp,rows,cols,mott):
    J,B=bricks(n,rows,cols,.0019);m=noise(n,1,6,.62);f=noise(n,6,9,.8)
    v=(B[...,0]-.5)*12+(m-.5)*mott+(f-.5)*30;c=C(*base)+v[...,None]*C(1,.98,.93)+((B[...,1]-.5)*4)[...,None]*C(1,0,-1);c=c*(1-J[...,None]*.17);save(name,c,(1-J)*.6+f*.35+B[...,2]*.1,.82+.1*f,1.3)
hall('brick',(133,123,109),7,32,8,16)
hall('archb',(138,128,115),9,34,9,18)
# diagonal slabs (the panels between the piers)
y,x=np.mgrid[0:n,0:n]/n;k=8;a=((x+y)*k);b=((x-y)*k)%k;ia=np.floor(a).astype(int);ib=np.floor(b).astype(int)
# herringbone from 2:1 blocks on the diagonal lattice
hx=(x+y)*6;hy=(x-y)*6;X=np.floor(hx).astype(int);Y=np.floor(hy).astype(int);s=(X-Y)%4;fx=hx-X;fy=hy-Y
e=np.ones_like(x);L=(s==0);e=np.where(L,np.minimum(np.minimum(fx,fy),1-fy),e);L=(s==1);e=np.where(L,np.minimum(np.minimum(1-fx,fy),1-fy),e);L=(s==2);e=np.where(L,np.minimum(np.minimum(fx,1-fx),fy),e);L=(s==3);e=np.where(L,np.minimum(np.minimum(fx,1-fx),1-fy),e)
bx=np.where(s==1,X-1,X);by=np.where(s==3,Y-1,Y);H=rng.random((12,12));idv=H[(bx+by)%12,(bx-by)%12];J=np.clip(1-e/.045,0,1);m=noise(n,1,6,.62);f=noise(n,6,9,.8)
c=C(131,121,107)+((idv-.5)*9+(m-.5)*12+(f-.5)*18)[...,None];c=c*(1-J[...,None]*.13);save('herring',c,(1-J)*.6+f*.35,.82+.1*f,1.3)
# white long brick: 1.6 m, 40 x 10 cm
J,B=bricks(n,16,4,.0032);f=noise(n,5,9,.75);m=noise(n,1,5);c=C(205,198,184)+((B[...,0]-.5)*22+(m-.5)*18+(f-.5)*18)[...,None];c=c*(1-J[...,None]*.42);save('white',c,(1-J)*.7+f*.4,.6+.2*f,1.6)
# planks: boards along x
def planks(name,base,rows,cols,amp,grain,j,r0,red=0):
    J,B=bricks(n,rows,cols,j,.37);g=noise(n,2,8,.75,.12,1.);g2=noise(n,3,9,.7,.05,1.);sh=(B[...,3]*n).astype(int);yy,xx=np.mgrid[0:n,0:n];g=g[yy,(xx+sh)%n];kn=noise(n,2,5)
    v=(B[...,0]-.5)*amp+(g-.5)*grain+(g2-.5)*grain*.6+(kn-.5)*8;c=C(*base)+v[...,None]*C(1,.9,.75)+((B[...,1]-.5)*red)[...,None]*C(1,-.2,-.5);c=c*(1-J[...,None]*.45);save(name,c,(1-J)*.5+g*.1,r0+.12*g,.9)
planks('oak',(192,160,130),16,2,20,34,.0011,.36)
planks('stage',(122,70,46),24,2,26,36,.0010,.20,14)
planks('maho',(74,34,24),2,1,8,26,.00001,.24)
planks('ply',(172,110,66),1,1,1,24,.00001,.34)
planks('veneer',(112,60,32),1,1,1,22,.00001,.22)
# fabrics
f=noise(n,8,9,1.);y,x=np.mgrid[0:n,0:n]/n;w=(np.sin(x*np.pi*2*128)*np.sin(y*np.pi*2*128))*.5+.5
m=noise(n,2,6);save('purple',C(138,82,106)+((f-.5)*26+(w-.5)*16+(m-.5)*12)[...,None],w*.5+f*.4,.9+0*f,1.1)
save('carpet',C(150,167,171)+((f-.5)*30+(m-.5)*16)[...,None],f,.95+0*f,1.4)
# terrazzo
from numpy import full
im=Image.new('RGB',(n,n),(120,112,101));d=ImageDraw.Draw(im)
for i in range(26000):
    a,b=rng.random(2)*n;r=rng.choice([1.2,1.8,2.6,3.6],p=[.4,.35,.18,.07]);t=rng.random();q=[(144,135,120),(92,84,75),(172,163,148),(68,62,57),(124,106,88)][rng.integers(5)]
    for ox in(-n,0,n):
        for oy in(-n,0,n):
            if -5<a+ox<n+5 and -5<b+oy<n+5:d.ellipse([a+ox-r,b+oy-r*(.6+.4*t),a+ox+r,b+oy+r*(.6+.4*t)],fill=q)
im=np.asarray(im.filter(ImageFilter.GaussianBlur(.6)),float);m=noise(n,1,5);save('terrazzo',im+((m-.5)*14)[...,None],0*m,.26+.08*m)
# plasters
for nm,base in(('cream',(204,182,144)),('green',(168,176,152)),('wall',(214,205,186)),('fcream',(234,220,172))):
    m=noise(n,1,6,.6);f=noise(n,5,9,.8);save(nm,C(*base)+((m-.5)*6+(f-.5)*5)[...,None],f*.4,.78+.08*f,.5)
# relief: acanthus scroll with bead borders, 1 tile = 1.4 wide x .7 high; carve: the same in dark wood
def scroll(n,beads=True):
    im=Image.new('F',(n,n),0);h=np.zeros((n,n));y,x=np.mgrid[0:n,0:n]/n
    def blob(cx,cy,rx,ry,a,H):
        nonlocal h
        for ox in(-1,0,1):
            dx=x-cx-ox;dy=y-cy;u=(dx*np.cos(a)+dy*np.sin(a))/rx;v=(-dx*np.sin(a)+dy*np.cos(a))/ry;q=np.clip(1-u*u-v*v,0,1);h=np.maximum(h,H*np.sqrt(q))
    for i,(cx,s) in enumerate([(.25,1),(.75,-1)]):
        for t in np.linspace(0,1,34):   # stem of the scroll
            a=t*4.4*np.pi/1.7;r=.21*(1-t*.86);blob(cx+r*np.cos(a),.5+s*r*np.sin(a),.022,.022,0,.6)
        for a in np.linspace(0,2*np.pi,9)[:-1]:blob(cx+.05*np.cos(a),.5+s*.05*np.sin(a),.045,.022,a*1,.9)
        blob(cx,.5,.03,.03,0,1)
        for t in np.linspace(0,1,13):   # leaves outside the stem
            a=t*3.6+.3;r=.25;blob(cx+r*np.cos(a),.5+s*r*np.sin(a),.055,.022,s*(a+.8),.75)
        if beads:   # small leaves that fill the ground between the scrolls
            q=np.random.default_rng(40+i)
            for _ in range(70):blob(q.random(),.2+.6*q.random(),.035,.013,q.random()*6.3,.42)
    if beads:
        for yy in(.07,.93):
            for q in np.arange(0,1,1/24):blob(q+.02,yy,.017,.026,0,.8)
        for yy in(.125,.875):h=np.maximum(h,.35*(np.abs(y-yy)<.008))
    return h
h=scroll(n);sh=np.clip(h*.3-(np.roll(h,6,0)-h)*.22,-1,1);m=noise(n,2,6);save('relief',C(236,222,175)+(sh*62+(m-.5)*8-6)[...,None],h,.7+0*h,9)
def acanthus(n):
    '''dense carved foliage, mirrored about the middle, growing along the image height'''
    h=np.zeros((n,n));y,x=np.mgrid[0:n,0:n]/n
    def blob(cx,cy,rx,ry,a,H):
        nonlocal h
        for X,A in((cx,a),(1-cx,np.pi-a)):
            for oy in(-1,0,1):
                dx=x-X;dy=y-cy-oy;u=(dx*np.cos(A)+dy*np.sin(A))/rx;v=(-dx*np.sin(A)+dy*np.cos(A))/ry;h=np.maximum(h,H*np.sqrt(np.clip(1-u*u-v*v,0,1))*(1-.35*np.exp(-(v/.18)**2)))
    for k in range(3):
        o=k/3
        blob(.5,o+.08,.055,.055,0,1.);blob(.5,o+.24,.03,.10,0,.7)
        for i in range(7):   # curling stem with leaves on both sides
            t=i/6;a=-1.2+t*3.6;px=.27+.13*np.cos(a);py=o+.17+.11*np.sin(a);blob(px,py,.05,.024,a+1.57,.75);blob(px+.07*np.cos(a),py+.07*np.sin(a),.065,.026,a+.5,.95)
        blob(.27,o+.17,.045,.045,0,1.)
        for i in range(4):blob(.09+.02*(i%2),o+.04+i*.085,.075,.028,.8-.35*i,.7)
        blob(.40,o+.31,.09,.03,.9,.85);blob(.40,o+.02,.08,.028,-.7,.7)
    return h
h2=acanthus(n);sh=h2*.55-(np.roll(h2,6,0)-h2)*.3;save('carve',C(58,27,19)+(sh*62)[...,None]*C(1,.62,.5),h2,.34+0*h2,9)
# radiator slats
x_=(x*24)%1;s=np.minimum(x_,1-x_)*2;save('slat',C(26,24,22)*(.35+.9*np.clip(s*1.6,0,1))[...,None],np.clip(s*2,0,1),.5+0*s,2.5)
# ------------- signs
F='/System/Library/Fonts/Supplemental/Songti.ttc'
import glob
def font(sub,size):
    import subprocess
    p=subprocess.run(['fc-list',':','file','fullname'],capture_output=True,text=True).stdout
    for l in p.splitlines():
        if sub in l:
            f=l.split(':')[0]
            for i in range(12):
                try:q=ImageFont.truetype(f,size,index=i)
                except Exception:break
                if sub.split()[0] in q.getname()[0] and sub.split()[-1] in q.getname()[1]:return q
    print('no',sub);return ImageFont.truetype(F,size)
W,Hh=1024,336;im=Image.new('RGBA',(W,Hh),(22,30,120,255));d=ImageDraw.Draw(im);g=(196,160,72);d.rectangle([0,0,W-1,Hh-1],outline=(24,22,40),width=8)
b=34;d.rectangle([b+8,b+8,W-b-9,Hh-b-9],outline=g,width=2);d.rectangle([9,9,W-10,Hh-10],outline=g,width=2)
u=26
def key(x0,y0):   # fret unit: interlocked T and L strokes
    for p in([(3,3),(3,23),(23,23),(23,9),(11,9),(11,16)],[(16,3),(26,3)]):d.line([(x0+a,y0+c) for a,c in p],fill=g,width=3)
for i in range(int((W-24)/u)):
    for yy in(11,Hh-11-u):key(12+i*(W-24)/int((W-24)/u),yy)
for i in range(1,int((Hh-24)/u)):
    for xx in(11,W-11-u):key(xx,12+i*(Hh-24)/int((Hh-24)/u))
ft=font('Weibei SC Bold',150)
for i,ch in enumerate('新日文人'):
    q=d.textbbox((0,0),ch,font=ft);d.text((190+i*215-(q[0]+q[2])/2,Hh/2-(q[1]+q[3])/2),ch,font=ft,fill=(226,186,82))
im.save(T+'ins_auditorium_plaque.png')
# school seal
n=1024;im=Image.new('RGBA',(n,n),(0,0,0,0));d=ImageDraw.Draw(im);c=n/2;pale=(176,160,124,255);dk=(112,100,76,255)
circ=lambda r,**k:d.ellipse([c-r,c-r,c+r,c+r],**k)
circ(508,fill=pale);circ(496,outline=dk,width=7);circ(470,outline=dk,width=4);circ(318,outline=dk,width=8);circ(300,outline=dk,width=3);circ(150,outline=dk,width=6)
def ring(txt,r,a0,a1,ft,out=True):
    for i,ch in enumerate(txt):
        a=a0+(a1-a0)*i/(len(txt)-1);t=Image.new('RGBA',(240,240),(0,0,0,0));e=ImageDraw.Draw(t);q=e.textbbox((0,0),ch,font=ft);e.text((120-(q[0]+q[2])/2,120-(q[1]+q[3])/2),ch,font=ft,fill=dk);rot=-a if out else 180-a
        t=t.rotate(rot,resample=Image.BICUBIC);x=c+r*np.sin(np.radians(a));y=c-r*np.cos(np.radians(a));im.alpha_composite(t,(int(x-120),int(y-120)))
ring('學大華清',394,-48,48,font('Kaiti SC Bold',124));ring('TSINGHUA UNIVERSITY',394,248,112,font('Songti SC Bold',74),False)
ring('自強不息厚德載物',228,-157,158,font('Kaiti SC Bold',92))
p=[(c+(92 if i%2==0 else 38)*np.sin(i*np.pi/5),c-(92 if i%2==0 else 38)*np.cos(i*np.pi/5)) for i in range(10)];d.polygon(p,fill=dk)
im.save(T+'ins_auditorium_seal.png')
im=Image.new('RGBA',(384,144),(6,120,60,255));d=ImageDraw.Draw(im);ft=font('Heiti SC Medium',84);d.polygon([(40,72),(110,24),(110,54),(200,54),(200,90),(110,90),(110,120)],fill=(235,255,240));d.rectangle([240,22,344,122],outline=(235,255,240),width=8);d.ellipse([296,34,314,52],fill=(235,255,240));d.line([(300,56),(284,84),(304,96),(290,118)],fill=(235,255,240),width=10);d.line([(300,58),(322,74)],fill=(235,255,240),width=8);d.line([(284,84),(262,92)],fill=(235,255,240),width=9);im.save(T+'ins_auditorium_exit.png')
