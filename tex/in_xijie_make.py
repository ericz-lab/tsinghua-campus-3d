"""Textures and signs of the interior 西阶梯教室 (blender/in_xijie.py), all drawn here. <python with numpy+pillow> tex/in_xijie_make.py"""
import numpy as np,os,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=os.path.dirname(os.path.abspath(__file__))+'/';R=np.random.default_rng(5);N=1024
def noise(w,h,fx,fy,oct=4,seed=0):
    r=np.random.default_rng(seed);o=np.zeros((h,w));a=1;t=0
    for k in range(oct):
        nx,ny=max(1,int(fx*2**k)),max(1,int(fy*2**k));g=r.random((ny,nx));g=np.pad(g,((0,1),(0,1)),'wrap');y=np.linspace(0,ny,h,endpoint=False);x=np.linspace(0,nx,w,endpoint=False);i,j=y.astype(int),x.astype(int);u,v=(y-i)[:,None],(x-j)[None];u=u*u*(3-2*u);v=v*v*(3-2*v)
        o+=a*((g[i][:,j]*(1-v)+g[i][:,j+1]*v)*(1-u)+(g[i+1][:,j]*(1-v)+g[i+1][:,j+1]*v)*u);t+=a;a*=.55
    return o/t
def save(n,c,h,r,s=1.):
    Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(D+f'in_xijie_{n}_c.jpg',quality=93)
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;l=np.sqrt(gx**2+gy**2+1);Image.fromarray(((np.dstack([-gx/l,gy/l,1/l])*.5+.5)*255).astype('u1')).resize((512,512),1).save(D+f'in_xijie_{n}_n.png')
    Image.fromarray((np.clip(r if np.ndim(r) else np.full(h.shape,r),0,1)*255).astype('u1')).resize((512,512),1).save(D+f'in_xijie_{n}_r.jpg',quality=90)
def grain(base,var,seed,boards=1,rough=.42,name='',vertical=False,holes=False):
    """sliced veneer: long streaks along x, boards side by side in y"""
    f=noise(N,N,3,170,3,seed)*.55+noise(N,N,2,34,4,seed+1)*.45;p=noise(N,N,40,420,1,seed+2);k=f*.8+p*.2;k=(k-k.mean())/k.std()
    if boards>1:
        for b in range(boards):s=slice(b*N//boards,(b+1)*N//boards);k[s]=np.roll(k[s],R.integers(N),1)+R.normal()*.45
    m=1+var*k;c=np.array(base)[None,None]*m[...,None]*np.stack([np.ones_like(k),1-.012*k,1-.03*k],-1)
    if vertical:c=c.transpose(1,0,2);k=k.T
    if holes:                                             # acoustic boards: a hole of 5 mm every 15.6 mm
        y,x=np.mgrid[0:N,0:N];q=N/128;h=np.clip((np.hypot(x%q-q/2,y%q-q/2)-q*.17)/1.6,0,1);c=c*(.58+.42*h)[...,None]
    save(name,c,k*.12,rough+.02*k,.5)
grain((.635,.500,.338),.020,11,4,.36,'oak')            # ceiling boards and rafters: honey oak veneer
grain((.645,.508,.344),.020,17,4,.40,'oakp',holes=True)
grain((.375,.265,.165),.07,31,1,.38,'walnut',True)   # wall panels, brown, upright grain
grain((.45,.315,.20),.07,51,1,.35,'desk')            # console
# pvc floor: warm cream with fine specks
b=np.array((.785,.745,.672));sp=R.random((N,N));bl=np.asarray(Image.fromarray((R.random((N,N))*255).astype('u1')).filter(ImageFilter.GaussianBlur(1.1)),float)/255;bl=(bl-bl.mean())/bl.std()
cl=noise(N,N,5,5,4,9)-.5;c=b[None,None]*(1+.020*bl+.07*cl)[...,None];c[sp>.9955]*=.86;c[sp<.004]*=1.07;save('pvc',c,bl*.10,.30+.05*cl,.4)
# perforated steel panel: 8 x 8 holes on .172 m
y,x=np.mgrid[0:N,0:N];q=N/8;d=np.hypot((x%q)-q/2,(y%q)-q/2);h=np.clip((d-q*.185)/3,0,1);c=np.array((.525,.535,.545))[None,None]*(h*.93+.07)[...,None];save('perf',c,h*4,.45,.5)
# white perforated grille of the front wall: 6 x 6 holes on .24 m
q=N/6;d=np.hypot((x%q)-q/2,(y%q)-q/2);h=np.clip((d-q*.17)/3,0,1);c=np.array((.86,.84,.79))[None,None]*(h*.85+.15)[...,None];save('dots',c,h*4,.6,.5)
# air grille: slats lying, 8 on .20 m
q=N/8;t=(y%q)/q;h=np.clip(1-abs(t-.35)/.30,0,1)**.5;c=np.array((.36,.27,.20))[None,None]*(h*.92+.05)[...,None];save('slat',c,h*2,.5,.5)
c=np.array((.70,.71,.71))[None,None]*(h*.75+.22)[...,None];save('gslat',c,h*2,.45,.5)
# ---------------------------------------------------------------- signs
def font(n,s,i=0):return ImageFont.truetype(n,s,index=i)
SONG='/System/Library/Fonts/Supplemental/Songti.ttc';HEI='/System/Library/Fonts/STHeiti Medium.ttc';HL='/System/Library/Fonts/Helvetica.ttc'
KAI=next((p for p in('/System/Library/Fonts/Supplemental/Kaiti.ttc','/System/Library/AssetsV2/com_apple_MobileAsset_Font7/Kaiti.ttc') if os.path.exists(p)),SONG)
def t(d,x,y,s,f,c,a='mm'):d.text((x,y),s,font=f,fill=c,anchor=a)
def arch(d,cx,cy,w,c,lw):
    """the arched window of 西阶讲堂's mark"""
    r=w/2;h=w*.62
    for k in(1,.62):
        R_=r*k;d.arc([cx-R_,cy-R_,cx+R_,cy+R_],180,360,fill=c,width=lw);d.line([(cx-R_,cy),(cx-R_,cy+h)],fill=c,width=lw);d.line([(cx+R_,cy),(cx+R_,cy+h)],fill=c,width=lw)
    for a in(30,60,90,120,150):d.line([(cx+r*.62*math.cos(math.radians(a)),cy-r*.62*math.sin(math.radians(a))),(cx+r*math.cos(math.radians(a)),cy-r*math.sin(math.radians(a)))],fill=c,width=lw)
    d.line([(cx-r,cy+h),(cx+r,cy+h)],fill=c,width=lw);d.line([(cx,cy-r*.62),(cx,cy+h)],fill=c,width=lw);d.line([(cx-r*.62,cy),(cx+r*.62,cy)],fill=c,width=lw)
W,H=1024,576;Z=2                                         # slide of photo 06 (July 2025): words and shapes as they stand on the wall screen
im=Image.new('RGBA',(W*Z,H*Z),(236,252,253,0));d=ImageDraw.Draw(im);VI,OR,GR,CY,BL,PC,PU=(132,60,226,255),(255,140,96,235),(110,236,150,205),(80,212,226,205),(120,200,238,190),(170,240,230,150),(78,46,190,255)
def ring(cx,cy,r0,r1,a0,a1,c):
    P=[(cx+r1*math.cos(math.radians(a)),cy+r1*math.sin(math.radians(a))) for a in np.linspace(a0,a1,40)]+([(cx+r0*math.cos(math.radians(a)),cy+r0*math.sin(math.radians(a))) for a in np.linspace(a1,a0,40)] if r0 else [(cx,cy)]);d.polygon([(x*Z,y*Z) for x,y in P],fill=c)
for a0,a1,c in((180,270,PC),(270,360,VI),(0,90,BL),(135,180,GR),(90,135,CY)):ring(945,300,115,215,a0,a1,c)       # big wheel cut by the right edge
ring(945,300,0,115,180,270,BL);ring(945,300,0,115,270,360,(206,250,250,120));ring(945,300,0,115,0,90,(206,250,250,120));ring(945,300,0,115,90,180,(222,253,251,120))
ring(728,300,0,226,90,180,VI);ring(728,300,0,120,90,180,OR)       # quarter wheel with the auditorium
bg=im.copy();L=(226,196,252,255);d.pieslice([(505)*Z,336*Z,(505+92)*Z,(336+92)*Z],180,360,fill=L);d.polygon([(q[0]*Z,q[1]*Z) for q in((518,424),(566,392),(636,424))],outline=L,width=4*Z);d.rectangle([538*Z,430*Z,630*Z,440*Z],fill=L)
for x in(548,570,592,614,650):d.rectangle([x*Z,446*Z,(x+6)*Z,500*Z],fill=L)
mk=Image.new('L',im.size,0);ImageDraw.Draw(mk).pieslice([502*Z,74*Z,954*Z,526*Z],90,180,fill=255);im=Image.composite(im,bg,mk);d=ImageDraw.Draw(im)      # only inside the quarter wheel
d.pieslice([218*Z,304*Z,332*Z,418*Z],0,360,fill=CY);d.rectangle([218*Z,304*Z,275*Z,361*Z],fill=CY)          # drop and leaf
ring(490,304,0,140,90,180,(200,246,214,190));d.polygon([(q[0]*Z,q[1]*Z) for q in((350,444),(490,304),(490,340),(470,400),(430,440))],fill=GR)
f=lambda n,s,i=0:font(n,s*Z,i);T=lambda x,y,s_,ff,c,a='mm',w=0:d.text((x*Z,y*Z),s_,font=ff,fill=c,anchor=a,stroke_width=w,stroke_fill=c)
d.pieslice([60*Z,52*Z,122*Z,114*Z],90,200,fill=VI);d.pieslice([60*Z,52*Z,122*Z,114*Z],200,350,fill=CY);d.rectangle([92*Z,82*Z,112*Z,112*Z],fill=VI);d.rectangle([80*Z,78*Z,90*Z,114*Z],fill=(236,252,253,0))
AV='/System/Library/Fonts/Avenir Next.ttc';HB='/System/Library/Fonts/Helvetica.ttc'
T(146,72,'TSINGHUA INTERNATIONAL',f(HB,23),(120,104,190,255),'lm',1);T(146,98,'SUMMER SCHOOL',f(HB,23),(120,104,190,255),'lm',1)
T(402,196,'2025万象共融',f(HEI,45),PU,'rm',2);d.ellipse([413*Z,190*Z,424*Z,201*Z],fill=PU);T(435,196,'国际暑校全校交流日',f(HEI,45),PU,'lm',2);T(478,270,'Unity in Diversity: University Summer',f(HB,43,1),PU,'mm',2);T(490,342,'D',f(HB,43,1),PU,'rm')
im.resize((W,H),3).save(D+'ins_xijie_slide.png')
def sign(n,w,h,bg,draw,rad=0):
    im=Image.new('RGBA',(w,h),(0,0,0,0) if bg is None or rad else bg);d=ImageDraw.Draw(im)
    if rad:d.rounded_rectangle([0,0,w-1,h-1],rad,fill=bg)
    draw(d);im.save(D+f'ins_xijie_{n}.png')
def man(d,x,y,s,c):
    d.ellipse([x+.1*s,y-1.0*s,x+.42*s,y-.68*s],fill=c)
    for a,b in(((.15,-.6),(-.1,-.05)),((-.1,-.05),(.3,.35)),((.3,.35),(.2,.85)),((-.1,-.05),(-.35,.4)),((-.35,.4),(-.85,.45)),((.15,-.55),(.6,-.2)),((.15,-.55),(-.35,-.45)),((-.35,-.45),(-.55,-.1))):d.line([(x+a[0]*s,y+a[1]*s),(x+b[0]*s,y+b[1]*s)],fill=c,width=max(3,int(.2*s)))
def ex(d):
    G=(170,255,205,255);t(d,64,48,'安全',font(HEI,42),G);t(d,64,82,'SAFETY',font(HL,18),G);t(d,298,48,'出口',font(HEI,42),G);t(d,298,82,'EXIT',font(HL,18),G);d.rectangle([128,10,232,90],fill=G);man(d,180,52,32,(4,60,34,255))
sign('exit',360,100,(4,60,34,255),ex)
sign('room',400,170,(26,27,28,255),lambda d:(t(d,200,68,'配电室',font(HEI,64),(240,240,240,255)),t(d,200,128,'Distribution Room',font(HL,30),(210,210,210,255))),14)
def fl(d):
    d.ellipse([2,2,253,253],fill=(60,62,64,255));d.ellipse([18,18,237,237],fill=(12,20,16,255));G=(40,235,120,255)
    d.polygon([(128,42),(176,96),(146,96),(146,136),(110,136),(110,96),(80,96)],fill=G);man(d,128,180,30,G)
sign('floor',256,256,None,fl)
def ck(d):
    d.rounded_rectangle([2,2,253,253],52,fill=(150,152,152,255));d.rounded_rectangle([16,16,239,239],44,fill=(236,238,236,255));f=font(HL,30)
    for i in range(1,13):a=math.radians(30*i);t(d,128+86*math.sin(a),128-86*math.cos(a),str(i),f,(25,25,28,255))
    for a,l,w in((131,48,8),(270-48,72,6)):d.line([(128,128),(128+l*math.sin(math.radians(a)),128-l*math.cos(math.radians(a)))],fill=(20,20,22,255),width=w)
    d.ellipse([121,121,135,135],fill=(20,20,22,255))
sign('clock',256,256,None,ck)
def seal(d):
    P=(92,30,110,255);d.ellipse([2,2,253,253],fill=(236,232,238,255));d.ellipse([8,8,247,247],outline=P,width=6);d.ellipse([62,62,193,193],outline=P,width=5)
    q=[(128+(58 if i%2==0 else 24)*math.sin(math.pi*i/5),128-(58 if i%2==0 else 24)*math.cos(math.pi*i/5)) for i in range(10)];d.polygon(q,fill=P)
    for i,k in enumerate('清华大学'):a=math.radians(-54+36*i);t(d,128+92*math.sin(a),128-92*math.cos(a),k,font(SONG,36,1),P)
    for i in range(9):a=math.radians(112+17*i);d.ellipse([128+92*math.sin(a)-6,128-92*math.cos(a)-6,128+92*math.sin(a)+6,128-92*math.cos(a)+6],fill=P)
sign('seal',256,256,None,seal)
# creeper round the panes and trees behind: soft bright greens that let the pane shine through, sharp darker leaves hanging in from the edges
# (dark colours: the lamps of the room must not light the leaves at night)
W,H=1024,512;u=noise(W,H,7,4,4,71);v=noise(W,H,30,17,3,72);yy=np.linspace(0,1,H)[:,None];xx=abs(np.linspace(-1,1,W))[None]
g=np.clip(.75+1.3*(u-.5)+.9*(v-.5),.3,1.3);dens=np.clip(.88+1.9*(u-.5)+1.7*(v-.5)+.12*xx**3+.10*(1-yy),.50,1.)
A=np.dstack([92*g+2,134*g+2,46*g,255*dens]);im=Image.fromarray(np.clip(A,0,255).astype('u1'),'RGBA').filter(ImageFilter.GaussianBlur(3))
big=im.resize((W*2,H*2),3);W2,H2=W*2,H*2
LEAF=[(90,1),(72,.74),(50,.72),(32,.95),(12,.66),(-30,.62),(-68,.52),(-90,.30),(-112,.52),(-150,.62),(168,.66),(148,.95),(130,.72),(108,.74)]
for layer in range(3):
    lay=Image.new('RGBA',(W2,H2),((62,90,36,0),(42,60,25,0),(25,36,16,0))[layer]);d=ImageDraw.Draw(lay)
    for i in range((5200,4400,2000)[layer]):
        x,y=R.random()*W2,R.random()*H2;ex=min(x,W2-x)/W2;w=(1.25-(y/H2)*.5)*(.10+.95*math.exp(-ex*9))+.55*math.exp(-y/H2*7);c=u[int(y/2)%H,int(x/2)%W]
        if R.random()>w*(.12+3.4*max(0,c-.42)):continue
        s_=R.uniform(13,30)*(.8+.2*layer);a0=math.radians(180+R.normal()*38);sq=R.uniform(.6,1.);k=(.86,.54,.30)[layer]*R.uniform(.75,1.25);col=(int(min(255,104*k*R.uniform(.8,1.2))),int(min(255,150*k)),int(62*k),255)
        d.polygon([(x+s_*r*math.cos(math.radians(a)+a0)*sq,y-s_*r*math.sin(math.radians(a)+a0)) for a,r in LEAF],fill=col)
    big.alpha_composite(lay.filter(ImageFilter.GaussianBlur((3.5,1.6,.6)[layer])))
big.resize((W,H),3).save(D+'ins_xijie_leaves.png')
