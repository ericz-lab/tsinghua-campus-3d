"""Draws the textures and signs of blender/in_tam_lobby.py (all procedural, no photographs).  <python with numpy + pillow> tex/in_tam_lobby_maketex.py"""
import numpy as np,random,math,os,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
T=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';rng=np.random.default_rng(5);random.seed(4);N=1024
def noise(w,h,sx,sy,oct=4):
    """tileable value noise: sx,sy cells over the tile"""
    o=np.zeros((h,w));a=1;s=0
    for k in range(oct):
        cx,cy=max(1,int(sx*2**k)),max(1,int(sy*2**k));g=rng.random((cy,cx));y=np.arange(h)*cy/h;x=np.arange(w)*cx/w;y0=y.astype(int);x0=x.astype(int);fy=(y-y0)[:,None];fx=(x-x0)[None];fy=fy*fy*(3-2*fy);fx=fx*fx*(3-2*fx);y1=(y0+1)%cy;x1=(x0+1)%cx
        o+=a*((g[y0][:,x0]*(1-fx)+g[y0][:,x1]*fx)*(1-fy)+(g[y1][:,x0]*(1-fx)+g[y1][:,x1]*fx)*fy);s+=a;a*=.5
    return o/s
def nrm(h,k):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);return Image.fromarray(((n*.5+.5)*255).round().astype('u1'))
def save(n,c,h,k,r):
    Image.fromarray(np.clip(c,0,255).astype('u1')).save(f'{T}in_tam_lobby_{n}_c.jpg',quality=93);nrm(h,k).save(f'{T}in_tam_lobby_{n}_n.png',optimize=True);Image.fromarray(np.clip(r*255,0,255).astype('u1')).save(f'{T}in_tam_lobby_{n}_r.jpg',quality=88)
# slats: u .6 m = 8 slats, v 2.4 m
def slat(name,front,gap,wid=.60):
    g=noise(N,N,128,5,3);g2=noise(N,N,48,2,3);u=(np.arange(N)%128)/128;on=((u>.5-wid/2)&(u<.5+wid/2)).astype(float);e=np.minimum(np.abs(u-(.5-wid/2)),np.abs(u-(.5+wid/2)))*128
    tone=np.repeat(rng.uniform(.92,1.07,8),128)[None];c=np.array(front)[None,None]*((.90+.12*g+.1*g2)*tone)[:,:,None];sh=np.where(on>0,np.clip(.80+e/14,0,1),1)[None,:,None];d=np.array(gap)[None,None]*np.clip(.55+e/40,0,1)[None,:,None]*np.ones((N,1,1))
    o=on[None,:,None];save(name,c*sh*o+d*(1-o),np.repeat(np.clip(on*1.0,0,1)[None],N,0)*3+g*.15,.45,np.repeat((on*.5+(1-on)*.9)[None],N,0))
slat('slat',(207,181,148),(72,57,44));slat('slatc',(203,180,146),(66,53,41),.56);slat('slatd',(176,152,124),(18,16,14),.56)
# smooth oak veneer, u .9 m, v 2.4: grain along v, boards of .3
g=noise(N,N,220,4,3);g2=noise(N,N,30,2,4);t=np.repeat(rng.uniform(.95,1.05,3),[341,341,342])[None];c=np.array((206,172,122))[None,None]*((.88+.12*g+.12*g2)*t)[:,:,None];save('oak',c,g*.3,.5,.42+.1*g)
# floor stone: 3.0 m tile, planks .30 (v) x .75 (u), running bond, thin pale joints
def stone(name,base,joint,rgh,rows=10,cols=4,var=.10,S=1024):
    n1=noise(S,S,60,60,4);n2=noise(S,S,6,6,4);f=np.zeros((S,S));tone=np.ones((S,S));H=np.zeros((S,S));rh=S/rows;cw=S/cols
    y=np.arange(S);r=(y/rh).astype(int);
    for q in range(rows):
        off=[0,.5,.25,.75][q%2+ (2 if rows%2 else 0)*0]*cw;x=(np.arange(S)+off)%S;k=(x/cw).astype(int);tn=rng.uniform(1-var,1+var,cols);m=r==q;tone[m]=tn[k][None];j=np.minimum(x%cw,cw-x%cw)<1.0;f[np.ix_(m,j)]=1
        j=np.where(m)[0];f[j[0]]=1
    c=np.array(base)[None,None]*(tone*(.82+.2*n1+.18*n2))[:,:,None];c=c*(1-f[:,:,None]*.8)+np.array(joint)[None,None]*f[:,:,None]*.8;save(name,c,n1*.10-f*.3,1.0,rgh+.10*(n1-.5)+.12*(n2-.5)+f*.3)
stone('floor',(54,58,64),(80,82,84),.32);stone('floor4',(41,42,45),(60,60,61),.26,10,3);stone('step',(37,41,48),(28,29,31),.42,4,3,.20)
# concrete of the columns, 3 m
n1=noise(N,N,5,5,5);n2=noise(N,N,90,90,3);n3=noise(N,N,14,3,4);c=np.array((82,81,78))[None,None]*(.74+.28*n1+.10*n2+.16*n3)[:,:,None];save('conc',c,n2*.4+n1*.5,.8,.55+.2*n1)
# striped stone of the outside: 2 periods of .7688 m = 1.5376 m
b=np.zeros((N,N,3));P=512
for y0,h,col in((0,192,(158,126,115)),(192,320,(192,172,161)),(512,192,(156,124,113)),(704,320,(194,174,162))):
    w=0
    while w<N:
        q=min(N-w,random.randint(256,420));q=N-w if N-w-q<180 else q;b[y0:y0+h,w:w+q]=np.array(col)*random.uniform(.95,1.05);b[y0:y0+h,w:w+2]=(120,90,80);w+=q
    b[y0:y0+2]=(120,90,80)
save('band',b*(.9+.2*noise(N,N,60,60,3))[:,:,None],noise(N,N,90,90,3)*.4,.6,np.full((N,N),.8))
# ---------------------------------------------------------------- signs
SG='/System/Library/Fonts/Supplemental/Songti.ttc';HT='/System/Library/Fonts/STHeiti Medium.ttc'
def fn(p):
    g=glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/'+p);return g[0] if g else SG
LI=fn('Baoli.ttc');PF=fn('PingFang.ttc') if fn('PingFang.ttc')!=SG else HT;GR='/System/Library/Fonts/Supplemental/Times New Roman.ttf';GB='/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf';AR='/System/Library/Fonts/Supplemental/Arial.ttf';AB='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
F=lambda p,s:ImageFont.truetype(p,int(s))
K=173 # px per metre on the banners
def cloth(w,h,c):
    W,H=int(w*K),int(h*K);n=noise(W,H,3,4,4);f=noise(W,H,6,2,3);a=np.array(c)[None,None]*(.86+.2*n+.10*f)[:,:,None];return Image.fromarray(np.clip(a,0,255).astype('u1'))
def vt(d,x,y,s,f,col,gap=1.06):
    for ch in s:
        b=d.textbbox((0,0),ch,font=f);d.text((x-(b[0]+b[2])/2,y),ch,font=f,fill=col);y+=f.size*gap
    return y
def rot(im,x,y,s,f,col):
    w=int(f.getlength(s))+8;t=Image.new('RGBA',(w,int(f.size*1.4)),(0,0,0,0));ImageDraw.Draw(t).text((2,0),s,font=f,fill=col);t=t.rotate(-90,expand=True);im.paste(t,(int(x),int(y)),t)
def split(im,n):
    H=im.height//2
    for k,b in(('a',(0,0,im.width,H)),('b',(0,H,im.width,im.height))):
        q=im.crop(b);q.thumbnail((1024,1024));q.convert('RGB').save(f'{T}ins_tam_lobby_{n}{k}.png',optimize=True)
HB=11.85;BL=(28,14,96);PU=(30,22,36)
# s1 bamboo slips
im=cloth(1.84,HB,BL);d=ImageDraw.Draw(im);W,H=im.size;z=lambda f:int(f*H)
vt(d,W*.20,z(.385),'竹簡上的經典',F(fn('Kaiti.ttc'),58),(222,96,66),1.18);vt(d,W*.42,z(.39),'清华简文献展',F(PF,34),(190,196,226),1.17);rot(im,W*.66,z(.39),'Classics on Bamboo Slips',F(GB,30),(214,216,236));rot(im,W*.82,z(.39),'Documentary Exhibition of Tsinghua Bamboo Slips',F(GR,23),(180,184,214))
for x,t in((.02,.70),(.25,.66),(.47,.535),(.70,.565),(.92,.64)):
    w=int(W*.12);x0=int(x*W);d.rectangle((x0,z(t),x0+w,H),fill=(150,96,82));d.line((x0,z(t),x0,H),fill=(150,96,84),width=3)
    y=z(t)+14;f=F(fn('Kaiti.ttc'),24)
    while y<H-30:                       # ink marks, not words: strokes only
        for _ in range(4):xx=x0+random.randint(5,w-14);yy=y+random.randint(0,16);d.line((xx,yy,xx+random.randint(-3,12),yy+random.randint(-6,8)),fill=(52,30,34),width=2)
        y+=random.randint(34,58)
split(im,'s1')
# s2 Leonardo: net
im=cloth(3.17,HB,BL);W,H=im.size;ov=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(ov)
pts=[];q=random.Random(21)                       # a web of bright cells along a bent spine (photos 01, 09)
spine=[(.62,.60),(.30,.70),(.12,.735),(.35,.80),(.62,.865),(.95,.90)]
for _ in range(1500):
    k=q.randrange(5);u=q.random();r=q.gauss(0,1)*(.25+.75*q.random());pts.append((W*(spine[k][0]+(spine[k+1][0]-spine[k][0])*u+r*.045),H*(spine[k][1]+(spine[k+1][1]-spine[k][1])*u+q.gauss(0,.013)+(abs(q.gauss(0,.045)) if q.random()<.25 else 0)),abs(r)))
for _ in range(170):pts.append((W*q.uniform(.02,.95),H*q.uniform(.60,.93),2.5))
for p in pts:
    for o in sorted(pts,key=lambda o:(o[0]-p[0])**2+(o[1]-p[1])**2)[1:4]:
        l=math.hypot(o[0]-p[0],o[1]-p[1]);b=max(.25,1-.4*p[2]);d.line((*p[:2],*o[:2]),fill=(int(120+80*b),int(160+66*b),int(222+28*b),int(70+150*b)),width=1 if l>24 else 2)
ov2=ov.filter(ImageFilter.GaussianBlur(5));im.paste(ov2,(0,0),ov2);im.paste(ov,(0,0),ov);d=ImageDraw.Draw(im)
for k in range(9):d.arc((W*.05+k*13,z(.06)+k*9,W*.85-k*8,z(.22)-k*4),190+k*5,330+k*6,fill=(70,72,160),width=2)
c=(214,92,58);f=F(HT,92);d=ImageDraw.Draw(im)      # photos 01 and 09: 对话 side by side, 达·芬奇 below, DAVINCI turned
for ch,x,y in(('对',.60,.120),('话',.40,.120),('达',.60,.198),('芬',.60,.292),('奇',.60,.340)):
    b=d.textbbox((0,0),ch,font=f);d.text((W*x-(b[0]+b[2])/2,z(y)),ch,font=f,fill=c)
d.ellipse((W*.60-9,z(.272)-9,W*.60+9,z(.272)+9),fill=c);rot(im,W*.29,z(.172),'DAVINCI',F(GR,104),c)
f=F(HT,46);vt(d,W*.645,z(.392),'第四届艺术与科学',f,c,1.16);vt(d,W*.545,z(.392),'国际作品展',f,c,1.16)
for x in(.41,.35):                # two small lines of English, unreadable in the photos: strokes only
    y=z(.392)
    while y<z(.60):h=random.randint(14,52);d.rectangle((W*x,y,W*x+9,y+h),fill=(170,78,66));y+=h+9
split(im,'s2')
# s3 architecture china: pagoda
im=cloth(1.76,HB,BL);d=ImageDraw.Draw(im);W,H=im.size
vt(d,W*.27,z(.12),'营造中華',F(HT,92),(176,206,226),1.14);rot(im,W*.66,z(.12),'Architecture, China',F(GB,25),(176,206,226));y=z(.245)
for s in('清华','营建学科','专题展'):d.text((W*.56,y),s,font=F(HT,24),fill=(200,206,232));y+=30
for s in('Specialized','Exhibition of','Tsinghua','Architecture','Discipline'):d.text((W*.56,y),s,font=F(GB,19),fill=(200,206,232));y+=25
PK=(206,150,196);cx=W*.52;d.polygon([(cx-3,z(.80)),(cx+3,z(.80)),(cx+6,z(.83)),(cx-6,z(.83))],fill=PK);y=z(.83);w=W*.10
for k in range(5):
    w1=W*(.26+.030*k);d.polygon([(cx-(w if k==0 else w1*.86),y),(cx+(w if k==0 else w1*.86),y),(cx+w1,y+30),(cx+w1+6,y+24),(cx+w1,y+36),(cx-w1,y+36),(cx-w1-6,y+24),(cx-w1,y+30)],fill=PK);y+=36
    b=w1*.82;d.rectangle((cx-b,y,cx+b,y+24),fill=(120,84,150))
    for j in range(9):x=cx-b+2*b*j/8;d.line((x,y,x,y+24),fill=PK,width=4)
    y+=24;d.rectangle((cx-b*1.08,y,cx+b*1.08,y+7),fill=PK);y+=7
split(im,'s3')
# n1 collection + textile
im=cloth(1.74,HB,PU);d=ImageDraw.Draw(im);W,H=im.size
for k,s in enumerate(('清华大学','艺术博物馆','藏品展')):vt(d,W*(.81-.31*k),z(.12),s,F(SG,66),(186,158,150),1.10)
y0=z(.48);h=H-y0;t=np.array((150,84,62))[None,None]*(.62+.55*rng.random((h,W))+.18*noise(W,h,5,14,3))[:,:,None];L=Image.fromarray(np.clip(t,0,255).astype('u1'));d=ImageDraw.Draw(L)
CR=(208,180,146);RD=(176,74,58);NV=(30,34,58);TE=(84,102,124);X=lambda q:q*W;Y=lambda q:q*h
def wave(y,a,p,w,col,k=1.5):P=[(x,Y(y)+a*math.sin(x/W*6.283*k+p)+a*.4*math.sin(x/W*15+p*2)) for x in range(-10,W+12,6)];d.line(P,fill=col,width=w,joint='curve')
def leaf(x,y,l,wd,an,col,edge=CR):
    P=[];ca,sa=math.cos(an),math.sin(an)
    for q in range(17):t=q/16;P.append((t*l,wd*math.sin(math.pi*t**.8)))
    for q in range(16,-1,-1):t=q/16;P.append((t*l,-wd*math.sin(math.pi*t**.8)))
    P=[(X(x)+a*ca-b*sa,Y(y)+a*sa+b*ca) for a,b in P];d.polygon(P,fill=col);d.line(P+[P[0]],fill=edge,width=4);d.line((X(x),Y(y),X(x)+l*ca*.9,Y(y)+l*sa*.9),fill=edge,width=3)
for y,a,p,w,c in((.012,16,0,34,CR),(.035,16,.3,20,RD),(.062,18,.6,24,CR),(.085,18,.9,18,TE),(.103,18,1.0,20,RD),(.122,16,1.2,12,CR)):wave(y,a,p,w,c)
for k in range(7):wave(.215+.017*k,40-3*k,2.2+.1*k,15,(CR,(170,116,88),(196,160,126),TE,CR,(178,126,96),CR)[k],.8)
for a in range(5):leaf(.62,.165,62,20,a*1.257-.6,(62,80,124))
for k in range(5):leaf(-.05,.17+.03*k,X(.28),16,.35+.12*k,NV)
leaf(.55,.36,X(.52),52,.12,NV);leaf(.98,.40,X(.40),40,2.6,NV);leaf(.30,.555,X(.36),34,-.12,(48,62,66));leaf(.75,.47,X(.36),30,.5,TE);leaf(.10,.60,X(.30),26,.4,TE)
for x,y in((.34,.40),(.45,.43),(.62,.47),(.28,.46),(.12,.47),(.52,.50)):d.ellipse((X(x)-20,Y(y)-15,X(x)+20,Y(y)+15),fill=(206,184,160),outline=NV,width=2);d.line((X(x),Y(y)+14,X(.40),Y(.56)),fill=CR,width=3)
for k in range(5):wave(.335+.006*k,10,1.+k*.3,5,CR if k%2 else TE,1.2)
for k in range(8):leaf(.02,.66+.021*k,X(.40),16,.25+.05*k,(CR,RD,TE,(52,60,100))[k%4])
for k in range(6):                                   # the wing: red feathers with cream edge
    x=.28+.075*k;y=.665+.016*k;P=[(X(x),Y(y)),(X(x+.10),Y(y-.012)),(X(x+.17),Y(y+.055)),(X(x+.11),Y(y+.072)),(X(x+.02),Y(y+.05))];d.polygon(P,fill=(188,70,56));d.line(P+[P[0]],fill=CR,width=6)
for q in range(6):
    for k in range(9):x=X(.40+.075*k+(.037 if q%2 else 0));y=Y(.80+.017*q);d.pieslice((x-26,y-22,x+26,y+22),0,180,fill=(NV if q%3 else (70,88,72)),outline=CR,width=3)
for k in range(5):wave(.915+.014*k,20,.6+.2*k,13,(CR,(56,66,108),CR,RD,CR)[k],1.1)
d.ellipse((X(.03),Y(.905),X(.55),Y(.985)),fill=(58,64,104),outline=CR,width=5);d.ellipse((X(.12),Y(.92),X(.44),Y(.97)),fill=(150,84,62),outline=CR,width=4)
for k in range(3):wave(.985+.009*k,8,k,9,NV if k%2 else CR,1.3)
a=np.asarray(L).astype(float)*(.80+.36*rng.random((h,W,1)));im.paste(Image.fromarray(np.clip(a,0,255).astype('u1')).filter(ImageFilter.GaussianBlur(.8)),(0,y0));split(im,'n1')
# n2 chair
im=cloth(3.19,HB,PU);d=ImageDraw.Draw(im);W,H=im.size;C=(150,98,86);C2=(112,70,64);x0,x1=W*.13,W*.86;f=lambda x,y,X,Y,c=C:d.rectangle((x,y,X,Y),fill=c)
d.rounded_rectangle((W*.38,z(.125),W*.60,z(.315)),18,outline=(176,146,140),width=5)
for k in range(5):
    y=z(.14)+k*z(.034)
    for x in(.41,.51):d.rectangle((W*x,y,W*(x+.07),y+z(.020)),outline=(176,146,140),width=4);d.line((W*(x+.035),y,W*(x+.035),y+z(.020)),fill=(176,146,140),width=4)
f(x0+40,z(.635),x0+56,z(.76));f(x1-56,z(.635),x1-40,z(.76));f(x0+26,z(.63),x1-26,z(.642));f(W*.44,z(.642),W*.55,z(.76),C2);f(x0,z(.685),x0+13,z(.76));f(x1-13,z(.685),x1,z(.76));f(x0,z(.68),x0+56,z(.688));f(x1-56,z(.68),x1,z(.688));f(x0,z(.755),x1,z(.772));f(x0+10,z(.772),x0+34,z(.86));f(x1-34,z(.772),x1-10,z(.86));f(x0+34,z(.772),x1-34,z(.786),C2);f(x0+10,z(.835),x1-10,z(.846));f(x0+70,z(.772),x0+84,z(.83),C2);f(x1-84,z(.772),x1-70,z(.83),C2);split(im,'n2')
# n3 treasures + landscape
im=cloth(1.8,HB,PU);d=ImageDraw.Draw(im);W,H=im.size;y=z(.12);c=(190,164,156)
for s,p,z_ in((('TSINGHUA'),GR,33),('TREASURES',GR,33),('',GR,26),('TSINGHUA',GR,31),('UNIVERSITY',GR,31),('ART MUSEUM',GR,31),('COLLECTION',GR,31),('',GR,22),('Exhibition Period:',GB,17),('11th September, 2016',GR,17),('Exhibition Venue:',GB,17),('Exhibition Hall 9-13, TAM',GR,17)):
    if s:d.text((W*.12,y),s,font=F(p,z_),fill=c)
    else:d.line((W*.12,y+8,W*.55,y+8),fill=(140,116,112),width=2)
    y+=z_*1.12
y0=z(.48);h=H-y0;a=noise(W,h,3,5,5);t=np.array((186,166,142))[None,None]*(.84+.22*a+.06*rng.random((h,W)))[:,:,None];L=Image.fromarray(np.clip(t,0,255).astype('u1'));IK=(46,38,36)
def crag(x0,x1,y0_,y1,seed,n=70):
    # a cliff: grey wash, dark ragged crest, hanging brush strokes
    q=random.Random(seed);dd=ImageDraw.Draw(L,'RGBA');C=[];m=14;ph=q.uniform(0,6)
    for k in range(m+1):u=k/m;C.append((x0+(x1-x0)*u,y0_+(y1-y0_)*.42*abs(2*u-1)**1.4+q.uniform(-16,16)+12*math.sin(u*9+ph)))
    dd.polygon(C+[(x1,y1),(x0,y1)],fill=(70,58,52,40));dd.line(C,fill=(*IK,210),width=6,joint='curve')
    for _ in range(n):
        k=q.randrange(m);u=q.random();x=C[k][0]+(C[k+1][0]-C[k][0])*u;y=C[k][1]+(C[k+1][1]-C[k][1])*u+q.uniform(0,.5)*(y1-C[k][1]);P=[(x,y)]
        for v in range(q.randint(3,7)):x+=q.uniform(-7,7);y+=q.uniform(8,22);P.append((x,y))
        dd.line(P,fill=(*IK,q.randint(70,190)),width=q.choice((1,2,2,3,5)),joint='curve')
    for _ in range(n//2):x=q.uniform(x0,x1);y=q.uniform(y0_+(y1-y0_)*.1,y1*.96);w=q.uniform(8,34);dd.ellipse((x-w,y-w*.4,x+w,y+w*.4),fill=(60,50,46,q.randint(14,44)))
def pine(x,y,rr,q):
    dd=ImageDraw.Draw(L,'RGBA')
    for _ in range(5):
        cx,cy=x+q.uniform(-rr,rr),y+q.uniform(-rr*.6,rr*.6);dd.line((x,y+rr*.7,cx,cy),fill=(*IK,200),width=3)
        for v in range(16):an=q.uniform(-3.3,.2);l=q.uniform(.25,.55)*rr;dd.line((cx,cy,cx+l*math.cos(an),cy+l*math.sin(an)*.8),fill=(*IK,150),width=1 if v%3 else 2)
crag(-20,W*.42,h*.01,h*.32,1,90);crag(W*.60,W*1.03,h*.27,h*.62,2,90);crag(-20,W*.55,h*.36,h*.66,3,80);crag(W*.18,W*.80,h*.42,h*.72,4,80);crag(W*.0,W*.62,h*.74,h*1.02,5,70);crag(W*.5,W*1.05,h*.70,h*1.0,6,70)
q=random.Random(9)
for _ in range(9):pine(q.uniform(.05,.6)*W,q.uniform(.34,.40)*h if _<3 else q.uniform(.56,.62)*h,26,q)
for _ in range(16):pine(q.uniform(.05,.95)*W,q.uniform(.70,.96)*h,42,q)
dd=ImageDraw.Draw(L)
for k in range(7):                                    # the inscription: ink marks, not words
    y=h*.02;x=W*(.95-.045*k)
    while y<h*(.21 if k<4 else .12):
        for _ in range(3):dd.line((x+q.uniform(-4,4),y+q.uniform(0,8),x+q.uniform(-4,4),y+q.uniform(0,8)),fill=(62,50,46),width=2)
        y+=q.choice((12,13,15))
im.paste(L,(0,y0));split(im,'n3')
# lintel sign, info sign, numerals, exit sign
def sign(n,w,h,fnc,bg=(0,0,0,0)):
    im=Image.new('RGBA',(w,h),bg);fnc(ImageDraw.Draw(im),im);im.save(f'{T}ins_tam_lobby_{n}.png',optimize=True)
def wc(d,x,c):
    for k in(0,1):
        X=x+k*26;d.ellipse((X+5,8,X+15,18),fill=c);d.polygon([(X+2,20),(X+18,20),(X+(16 if k==0 else 22),42),(X+(4 if k==0 else -2),42)],fill=c);d.rectangle((X+6,40,X+9,58),fill=c);d.rectangle((X+11,40,X+14,58),fill=c)
def toil(d,im):
    c=(214,214,212);wc(d,6,c);d.text((78,2),'卫生间',font=F(HT,30),fill=c);d.text((78,36),'TOILETS',font=F(AR,20),fill=c);d.line((212,8,212,52),fill=c,width=5);d.line((198,38,212,54,226,38),fill=c,width=5);d.text((252,2),'存包处',font=F(HT,30),fill=c);d.text((252,36),'CLOAKROOM',font=F(AR,20),fill=c);d.rounded_rectangle((394,18,428,52),5,outline=c,width=5);d.arc((402,6,420,28),180,360,fill=c,width=4)
sign('toilet',440,64,toil)
def info(d,im):
    c=(225,225,222);d.ellipse((22,14,36,28),fill=c);d.rectangle((24,34,36,84),fill=c);d.rectangle((18,34,30,41),fill=c);d.rectangle((16,80,44,87),fill=c);d.text((70,8),'信息咨询',font=F(HT,40),fill=c);d.text((70,56),'INFORMATION',font=F(AB,26),fill=c)
sign('info',270,100,info,(58,58,60,255))
def exitg(d,im):
    c=(80,235,120);d.text((14,14),'安全出口',font=F(HT,34),fill=c);d.text((14,54),'EXIT',font=F(AB,34),fill=c);d.rectangle((190,12,238,92),outline=c,width=6);d.ellipse((216,20,230,34),fill=c);d.line((222,36,212,58,224,72,214,90),fill=c,width=8);d.line((212,58,198,74),fill=c,width=7);d.line((206,42,232,50),fill=c,width=6);d.line((262,52,312,52),fill=c,width=8);d.line((294,34,314,52,294,70),fill=c,width=8)
sign('exit',330,104,exitg,(6,34,16,255))
for n in('7','8','9','13','14'):sign('n'+n,160,128,lambda d,im:d.text((80,64),n,font=F(PF,96),fill=(215,220,226),anchor='mm'))
def cafe(d,im):d.text((8,4),'艺术咖啡',font=F(HT,52),fill=(228,228,224))
# numerals 1.2.3: blocky gold figures
def num(d,im):
    c=(214,150,62);s=22
    G={'1':['11','01','01','01','01'],'2':['111','001','111','100','111'],'3':['111','001','111','001','111']};x=6
    for ch in '1.2.3':
        if ch=='.':d.rectangle((x,6+4*s,x+s-4,6+5*s-4),fill=c);x+=int(s*1.5);continue
        for r,row in enumerate(G[ch]):
            for q,v in enumerate(row):
                if v=='1':d.rectangle((x+q*s,6+r*s,x+(q+1)*s,6+(r+1)*s-(5 if r%2 else 0)),fill=c)
        x+=int(s*(len(G[ch][0])+.6))
sign('num',282,120,num)
# trees behind the glass: a green belt closing the view, light yellow-green crowns, trunks below
W,H=1024,384;q=random.Random(12);im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
for x in range(-20,W+20,38):x+=q.randint(-8,8);d.line((x,H,x+q.randint(-6,6),H*.35),fill=(92,82,66,255),width=q.randint(3,6))
d.rectangle((0,H*.80,W,H),fill=(112,124,80,255))
for lay,(g0,y0_,y1_) in enumerate((((74,100,40),.20,.62),((108,136,56),.12,.66),((146,168,78),.08,.60),((184,196,112),.07,.52))):
    for _ in range(260):
        cx=q.uniform(-20,W+20);cy=H*q.uniform(y0_,y1_)+H*.05*math.sin(cx/61.)+H*.04*math.sin(cx/23.)
        for _ in range(26 if lay else 40):
            a=q.uniform(0,6.283);l=abs(q.gauss(0,13));x=cx+l*math.cos(a)*1.5;y=cy+l*math.sin(a);v=q.uniform(.85,1.12);d.ellipse((x-3,y-2,x+3,y+2),fill=(*(int(min(255,c*v)) for c in g0),255))
d.rectangle((0,H*.90,W,H),fill=(150,150,142,255));im.save(f'{T}ins_tam_lobby_trees.png',optimize=True)
# pale tower blocks behind the trees (photo 02), nearly lost in the light
W,H=640,400;im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
for x0,x1,y0_ in((20,190,120),(300,560,30),(570,640,170)):
    d.rectangle((x0,y0_,x1,H),fill=(206,214,220,255))
    for y in range(y0_+8,H,13):
        for x in range(x0+6,x1-6,13):d.rectangle((x,y,x+7,y+6),fill=(178,190,200,255))
im.save(f'{T}ins_tam_lobby_tower.png',optimize=True)
def screen(d,im):
    d.rectangle((14,20,114,120),fill=(206,214,220));d.line((24,100,56,40,90,64,104,30),fill=(120,130,140),width=3)
    for k in range(7):d.rectangle((20,150+k*22,20+random.randint(40,88),158+k*22),fill=(150,170,186))
sign('totem',128,384,screen,(30,54,74,255))
def disp(d,im):
    for k in range(3):d.rectangle((8+k*84,10,82+k*84,110),fill=[(40,52,86),(70,86,110),(34,60,84)][k]);[d.rectangle((16+k*84,24+j*14,16+k*84+random.randint(20,56),29+j*14),fill=(170,182,196)) for j in range(5)]
sign('disp',256,120,disp,(12,14,18,255))

# wall lettering of the collection show on the 4F (gallery photo 01): title, seal, a text too small to read (strokes)
def wall(d,im):
    c=(74,58,54,255)
    for k,t in enumerate(('清华大学','艺术博物馆','藏品展')):vt(d,330-112*k,14,t,F(SG,88),c,1.10)
    d.rounded_rectangle((430,14,520,530),14,outline=c,width=8)
    for k in range(5):
        for x in(446,480):d.rectangle((x,34+k*98,x+24,34+k*98+70),outline=c,width=5);d.line((x+12,34+k*98,x+12,104+k*98),fill=c,width=4)
    for k in range(17):y=30+k*30;d.rectangle((580,y,580+random.randint(250,400),y+(10 if k<4 else 6)),fill=(120,106,100,255))
sign('wall',1000,562,wall)
