"""Outdoor seats, tables, bins and the 情人坡 pergola, every one after a campus photo (ref/seats, research/seats.md).
ASSETS[name](lod) -> ONE object at the origin on z=0, real size.  Long side along x, the sitter faces -y (bins: opening on -y).  Bends: see each docstring.
Textures: `python3 blender/a_seats.py tex` writes tex/seat_*  and tex/leaf_wisteria.png."""
import sys,os,math,random
TEX=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex','')
# ================================================================ textures (plain python + numpy + PIL)
ATLAS=dict(  # px boxes in the 1024 atlas: x0,y0,x1,y1
  twin_l=(0,0,240,600),twin_r=(240,0,480,600),poster=(480,0,680,600),plate=(0,600,768,856),
  wblue=(690,0,850,220),wblack=(850,0,1010,220),wred=(690,220,850,440),wgreen=(850,220,1010,440),
  kgrey=(0,860,100,1020),kgreen=(100,860,240,1020),kblue=(240,860,400,1020),
  s_brown=(690,450,720,480),s_blue=(730,450,760,480),s_wblue=(770,450,800,480),s_wblack=(810,450,840,480),s_wred=(850,450,880,480),s_wgreen=(890,450,920,480),s_bin=(930,450,960,480),
  s_kgrey=(690,490,720,520),s_kgreen=(730,490,760,520),s_kblue=(770,490,800,520),s_purple=(810,490,840,520),s_plum=(850,490,880,520),s_cab=(890,490,920,520),s_cream=(930,490,960,520),s_black=(970,490,1000,520),s_bronze=(970,450,1000,480),s_dark=(690,530,720,560),s_lid=(730,530,760,560),s_bin2=(770,530,800,560))
COL=dict(s_brown=(76,69,68),s_blue=(28,136,176),s_wblue=(20,72,142),s_wblack=(38,40,44),s_wred=(196,34,30),s_wgreen=(28,96,54),s_bin=(30,142,62),s_kgrey=(84,88,92),s_kgreen=(118,200,44),s_kblue=(24,52,140),
  s_purple=(158,36,170),s_plum=(84,26,72),s_cab=(18,42,36),s_cream=(186,180,150),s_black=(16,16,17),s_bronze=(112,78,52),s_dark=(52,48,48),s_lid=(128,116,108),s_bin2=(24,112,50))
def textures():
    import numpy as np
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    def noise(h,w,su,sv,rng):
        fx=np.fft.fftfreq(w);fy=np.fft.fftfreq(h);k=np.exp(-2*math.pi**2*((fx[None]*su)**2+(fy[:,None]*sv)**2));a=np.fft.ifft2(np.fft.fft2(rng.standard_normal((h,w)))*k).real;return (a-a.mean())/a.std()
    def save(n,c,h,s,r):
        Image.fromarray((np.clip(c,0,1)*255).astype('uint8')).save(TEX+n+'_c.jpg',quality=92)
        dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,1,0)-np.roll(h,-1,0))*s;N=np.stack([-dx,-dy,np.ones_like(h)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)
        Image.fromarray(((N*.5+.5)*255).astype('uint8')).save(TEX+n+'_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('uint8')).convert('L').save(TEX+n+'_r.jpg',quality=92)
    # planks: u = 2 m along the grain, v = 8 boards; board i = v in [i/8,(i+1)/8] from the bottom
    def wood(n,base,dark,light,seed,var=.12,rough=.5,grey=None,greyk=0.):
        rng=np.random.default_rng(seed);H,W=512,1024;g=noise(H,W,60,1.1,rng);f=noise(H,W,14,.7,rng);l=noise(H,W,150,7,rng);base,dark,light=[np.array(q)/255. for q in(base,dark,light)]
        c=np.empty((H,W,3));hh=np.empty((H,W));P=H//8
        for i in range(8):
            y0=i*P;s=slice(y0,y0+P);t=np.roll(g+.7*l,int(rng.integers(W)),1)[s];ring=.5+.5*np.sin(1.5*t+l[s]*1.7+rng.uniform(0,6));v=1+rng.uniform(-var,var);q=np.clip(.37+.20*ring+.055*f[s]+.05*g[s],0,1)[...,None]
            x=np.where(q<.5,dark+(base-dark)*q*2,base+(light-base)*(q-.5)*2)*v
            if grey is not None:
                k=np.clip(greyk*(1+.8*l[s]+.35*f[s])+rng.uniform(-.12,.12),0,1)[...,None];x=x*(1-k)+np.array(grey)/255.*(1+.10*f[s][...,None])*k
            e=np.minimum(np.arange(P),np.arange(P)[::-1]);d=np.clip((e+.2)/2.2,0,1);c[s]=x*(.22+.78*d)[:,None,None];hh[s]=.25*f[s]+.25*g[s]+1.4*d[:,None]
        save(n,c,hh,.9,rough+.10*np.clip(f*.5,-1,1))
    wood('seat_woodred',(104,57,42),(74,40,30),(134,86,68),1,.15,.42,(118,98,94),.12)       # gift bench with back: red-brown stain
    wood('seat_woodbrown',(98,70,52),(66,46,34),(132,99,74),2,.14,.5,(116,100,86),.2)     # gift bench without back
    wood('seat_woodhoney',(148,102,69),(112,75,49),(178,132,94),3,.17,.5)                      # 2018-19 seats: fresh oiled hardwood
    wood('seat_woodgrey',(118,97,80),(88,71,58),(146,126,109),4,.14,.75,(128,117,107),.4)    # weathered
    wood('seat_woodcherry',(88,36,24),(62,24,16),(112,50,32),5,.18,.28)                        # varnished dark red, 主楼东侧
    # granites, 0.5 m
    def gran(n,cols,w,seed,size,rough,k=1.):
        rng=np.random.default_rng(seed);S=512;a=[noise(S,S,q,q,rng) for q in size];c=np.ones((S,S,3))*np.array(cols[0])/255.
        for col,t,m in zip(cols[1:],w,a):
            q=np.clip((m-t)*3,0,1)[...,None];c=c*(1-q)+np.array(col)/255.*q
        c*=1+.03*noise(S,S,1,1,rng)[...,None]+.02*noise(S,S,40,40,rng)[...,None];h=noise(S,S,1.2,1.2,rng);save(n,c,h,.18*k,rough+.05*np.clip(h,-1,1)*k)
    gran('seat_granite',[(146,146,146),(174,174,173),(102,103,106),(46,48,52)],(.5,.75,1.35),11,(2.1,1.8,1.3),.72)
    gran('seat_granitep',[(150,152,156),(182,183,186),(104,107,112),(46,48,53)],(.5,.6,1.2),12,(2.1,1.8,1.3),.16,.15)
    gran('seat_granitewarm',[(166,161,158),(198,193,190),(128,122,120),(74,70,70)],(.4,.75,1.4),13,(2.0,1.6,1.2),.6)
    gran('seat_terrazzo',[(150,136,124),(190,178,164),(104,88,78),(62,56,52)],(.35,.7,1.3),14,(3.0,2.2,1.4),.14,.12)
    gran('seat_granitepink',[(146,130,122),(178,162,153),(112,99,92),(66,60,58)],(.4,.7,1.3),15,(2.6,2.0,1.4),.75)
    gran('seat_stoneblue',[(136,150,152),(148,162,163),(122,136,139),(112,124,128)],(.6,.9,1.5),16,(9,4,1.4),.6,.3)
    rng=np.random.default_rng(17);v=noise(512,512,70,26,rng);w=noise(512,512,40,18,rng);vein=np.exp(-(np.abs(v)/.05)**1.2)[...,None];c=np.array((116,128,118))/255.*(1+.06*w[...,None]);c=c*(1-.28*vein)+np.array((205,210,200))/255.*(.28*vein);save('seat_marblegreen',c,w,.05,.34+.04*np.clip(w,-1,1))
    # brick faces of the 至善路 seats: 0.96 m, courses of 60 mm, running bond of 240 mm
    def brick(n,base,mort,seed,var,wm=.03,cw=128,ch=32,W=512):
        rng=np.random.default_rng(seed);c=np.empty((W,W,3));h=np.zeros((W,W));f=noise(W,W,1.5,1.5,rng);l=noise(W,W,30,14,rng);yy,xx=np.mgrid[0:W,0:W]
        row=yy//ch;x=(xx+(row%2)*cw//2)%W;col=x//cw;tone=rng.uniform(1-var,1+var,(64,64));warm=rng.uniform(-wm,wm,(64,64));t=tone[row,col];b=np.array(base)/255.
        dx=np.minimum(x%cw,cw-1-x%cw);dy=np.minimum(yy%ch,ch-1-yy%ch);d=np.clip((np.minimum(dx,dy)-1.2)/2,0,1);c=b*(t*(1+.05*f+.05*l))[...,None];c[...,0]+=warm[row,col];c=c*d[...,None]+np.array(mort)/255.*(1+.05*f[...,None])*(1-d[...,None]);save(n,c,d*2+.2*f,.7,np.full((W,W),.86))
    brick('seat_brickred',(158,74,48),(128,100,84),21,.14);brick('seat_brickgrey',(108,105,99),(66,64,60),22,.15,.006)
    # ---- atlas with bin fronts, labels, plate
    im=Image.new('RGB',(1024,1024),(90,90,90));D=ImageDraw.Draw(im);F=lambda s,b=0:ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc' if os.path.exists('/System/Library/Fonts/STHeiti Medium.ttc') else '/System/Library/Fonts/Hiragino Sans GB.ttc',s)
    for k,c in COL.items():
        x0,y0,x1,y1=ATLAS[k];D.rectangle((x0-4,y0-4,x1+4,y1+4),fill=c)
    def ct(x,y,t,s,c):D.text((x,y),t,font=F(s),fill=c,anchor='mm')
    def tri(cx,cy,r,c,w,gap=.17):
        P=[(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))) for a in(-90,30,150)]
        for i in range(3):
            a,b=P[i],P[(i+1)%3];l=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t);D.line([l(gap*.5),l(1-gap)],fill=c,width=w);q=l(1-gap*.35);n=((b[1]-a[1])/r*.12*r/1.7,-(b[0]-a[0])/r*.12*r/1.7);p=l(1-gap*1.15);D.polygon([q,(p[0]+n[0],p[1]+n[1]),(p[0]-n[0],p[1]-n[1])],fill=c)
    def twin(k,body,low,name,recyc):
        x0,y0,x1,y1=ATLAS[k];cx=(x0+x1)//2;D.rectangle((x0,y0,x1,y1),fill=body)
        if low:D.rectangle((x0,y0+205,x1,y1),fill=low)
        D.rounded_rectangle((cx-46,y0+222,cx+46,y0+246),4,fill=(228,232,232));ct(cx,y0+234,name,18,(60,60,64))
        D.rounded_rectangle((cx-72,y0+290,cx+72,y0+412),8,fill=(226,230,230));tri(cx,y0+348,40,(28,136,176) if recyc else (96,92,92),9);ct(cx,y0+398,'Recyclable' if recyc else 'Other waste',14,(70,70,74))
        for j in range(2):
            for i in range(3):
                X=cx-72+i*52;Y=y0+440+j*62;D.rounded_rectangle((X,Y,X+40,Y+48),5,fill=(222,226,226));c=(28,136,176) if recyc else (96,92,92);[D.ellipse((X+12,Y+10,X+28,Y+34),outline=c,width=3),D.rectangle((X+11,Y+14,X+29,Y+32),outline=c,width=3),D.polygon([(X+20,Y+9),(X+31,Y+33),(X+9,Y+33)],outline=c)][0];D.rectangle((X+15,Y+(16 if i%2 else 20),X+25,Y+26),fill=c)
    twin('twin_l',COL['s_brown'],None,'其他垃圾',0);twin('twin_r',COL['s_lid'],COL['s_blue'],'可回收物',1)
    x0,y0,x1,y1=ATLAS['poster'];D.rectangle((x0,y0,x1,y1),fill=COL['s_lid']);D.rectangle((x0+16,y0+50,x1-16,y1-60),fill=(236,240,238));D.ellipse((x0+60,y0+66,x0+140,y0+120),fill=(150,206,120));ct((x0+x1)//2,y0+160,'垃圾分类',30,(60,140,70));ct((x0+x1)//2,y0+200,'从我做起',24,(60,120,150))
    for i in range(5):D.rectangle((x0+44,y0+240+i*20,x1-44-14*(i%3),y0+246+i*20),fill=(170,180,180))
    for i,(c,a,b) in enumerate([((48,150,90),40,400),((40,120,190),110,384),((206,48,40),62,452),((36,70,150),118,460),((90,180,90),40,480)]):D.ellipse((x0+a,y0+b,x0+a+42,y0+b+48),fill=c)
    for k,sw,name,en,sg in(('wblue','s_wblue','可回收物','Recyclable',0),('wblack','s_wblack','其他垃圾','Residual Waste',0),('wred','s_wred','有害垃圾','Hazardous Waste',1),('wgreen','s_wgreen','厨余垃圾','Food Waste',2)):
        x0,y0,x1,y1=ATLAS[k];D.rectangle((x0,y0,x1,y1),fill=COL[sw]);cx=(x0+x1)//2;c=(226,230,230)
        if sg==0:tri(cx,y0+70,44,c,8)
        elif sg==1:[D.line([(cx,y0+58),(cx+34*math.cos(a),y0+58+34*math.sin(a))],fill=c,width=9) for a in(.785,2.356,3.927,5.498)];D.ellipse((cx-8,y0+50,cx+8,y0+66),fill=COL[sw])
        else:D.ellipse((cx-22,y0+20,cx+22,y0+58),outline=c,width=7);D.arc((cx-30,y0+48,cx+30,y0+96),180,360,fill=c,width=7);D.line([(cx,y0+58),(cx,y0+90)],fill=c,width=7)
        ct(cx,y0+116,name,24,c);ct(cx,y0+138,en,13,c);ct(cx,y0+182,'清华大学',26,tuple(int(q*.55+v*.45) for q,v in zip(c,COL[sw])))
    for k,sw,name,c in(('kgrey','s_kgrey','其他垃圾',(176,60,52)),('kgreen','s_kgreen','厨余物品',(150,40,40)),('kblue','s_kblue','可回收物',(170,60,60))):
        x0,y0,x1,y1=ATLAS[k];D.rectangle((x0,y0,x1,y1),fill=COL[sw]);cx=(x0+x1)//2;w=(x1-x0)*.3;ct(cx,y0+30,name,int((x1-x0)*.17),c);o=(230,190,40) if k=='kblue' else (30,40,36) if k=='kgreen' else (150,70,66);D.rounded_rectangle((cx-w,y0+56,cx+w,y0+56+2*w),6,outline=o,width=3);tri(cx,y0+56+w*1.05,w*.62,o,4)
    # donation plate 300 x 100 mm: seal left, line, lettering right.  The name line is neutral, the small lines are only strokes.
    x0,y0,x1,y1=ATLAS['plate'];W,H=(x1-x0)*2,(y1-y0)*2;h=Image.new('L',(W,H),70);d=ImageDraw.Draw(h);d.rectangle((0,0,W,H),outline=230,width=26);d.rectangle((30,30,W-30,H-30),outline=30,width=6);cx,cy,R=300,H//2,196
    for r,w in((R,9),(R-14,4),(R*.66,6),(R*.62,3),(R*.28,5)):d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=235,width=w)
    for i in range(64):a=i*math.pi/32;d.line([(cx+(R-4)*math.cos(a),cy+(R-4)*math.sin(a)),(cx+(R-14)*math.cos(a+.05),cy+(R-14)*math.sin(a+.05))],fill=235,width=4)
    for i in range(8):a=i*math.pi/4;d.line([(cx+R*.28*math.cos(a),cy+R*.28*math.sin(a)),(cx+R*.62*math.cos(a),cy+R*.62*math.sin(a))],fill=235,width=4)
    d.polygon([(cx+(R*.2 if i%2==0 else R*.08)*math.sin(i*math.pi/5),cy-(R*.2 if i%2==0 else R*.08)*math.cos(i*math.pi/5)) for i in range(10)],fill=240)
    def arc(t,r,a0,step,s,fl=0):
        for i,ch in enumerate(t):
            a=math.radians(a0+i*step);g=Image.new('L',(80,80),0);ImageDraw.Draw(g).text((40,40),ch,font=F(s),fill=255,anchor='mm');g=g.rotate(-(a0+i*step)+(180 if fl else 0),resample=Image.BICUBIC);h.paste(240,(int(cx+r*math.sin(a))-40,int(cy-r*math.cos(a))-40),g)
    arc('清华大学',R*.82,-48,32,50);arc('TSINGHUA',R*.82,-100,-8.5,26,1);arc('UNIVERSITY',R*.82,170,-8.5,26,1);arc('自强不息厚德载物',R*.46,22.5,45,34)
    d.line([(540,50),(540,H-50)],fill=235,width=6);d.text((590,64),'座椅捐赠',font=F(44),fill=235);d.text((800,70),'Bench Donation',font=F(38),fill=225);d.text((590,140),'清华大学校友',font=F(96),fill=250)
    r=np.random.default_rng(5)
    for y,n,s in((262,26,30),(316,24,32),(376,30,22),(410,36,18),(438,34,18)):
        x=594
        for i in range(n):
            w=int(s*r.uniform(.7,1.));d.line([(x,y),(x+w-6,y)],fill=200,width=3);d.line([(x+w//3,y-s//2+2),(x+w//3,y+s//2-2)],fill=205,width=3);d.line([(x,y+s//3),(x+w-7,y+s//3)],fill=190,width=3);x+=w+3+(12 if r.random()<.12 else 0)
    h=h.resize((x1-x0,y1-y0),Image.LANCZOS);a=np.asarray(h,float)/255;n=noise(y1-y0,x1-x0,30,.8,r)[...,None];lo,hi=np.array((78,54,38)),np.array((176,134,92));im.paste(Image.fromarray(np.clip((lo+(hi-lo)*a[...,None])*(1+.05*n),0,255).astype('uint8')),(x0,y0))
    c=np.asarray(im,float)/255;hh=np.zeros((1024,1024));hh[y0:y1,x0:x1]=a;rg=np.full((1024,1024),.42);rg[y0:y1,x0:x1]=.38;save('seat_atlas',c,hh,1.5,rg)
    # ---- wisteria cards: 2x2 sprays of pinnate leaves
    S=1024;im=Image.new('RGBA',(S,S),(74,104,38,0));R=random.Random(3)
    def leaf(dr,x,y,a,l,w,c):
        p=[]
        for t,s in((0,0),(.2,.75),(.45,1),(.75,.62),(1,0),(.75,-.62),(.45,-1),(.2,-.75)):p.append((x+math.cos(a)*l*t-math.sin(a)*w*s,y+math.sin(a)*l*t+math.cos(a)*w*s))
        dr.polygon(p,fill=c)
    for gy in range(2):
        for gx in range(2):
            C=Image.new('RGBA',(S//2,S//2),(74,104,38,0));dr=ImageDraw.Draw(C);m=S//4
            for k in range(26):
                a=R.uniform(0,2*math.pi);x,y=m+max(-105,min(105,R.gauss(0,72))),m+max(-105,min(105,R.gauss(0,72)));L=R.uniform(110,170);b=R.uniform(-.5,.5);sh=.55+.5*k/26+R.uniform(-.06,.06);c=(int(92*sh),int(128*sh),int(44*sh),255)
                for i in range(7):
                    t=(i+1)/7;aa=a+b*t;px,py=x+math.cos(aa)*L*t,y+math.sin(aa)*L*t;ln=44*(1-.25*abs(t-.5));dr.line([(x,y),(px,py)],fill=(int(70*sh),int(90*sh),30,255),width=3)
                    for s in(1,-1):leaf(dr,px,py,aa+s*1.05,ln,9.5,tuple(int(q*R.uniform(.9,1.12)) if j<3 else 255 for j,q in enumerate(c)))
                leaf(dr,px,py,aa,46,10,c)
            im.paste(C,(gx*S//2,gy*S//2))
    a=np.asarray(im).copy();al=a[...,3];b=np.asarray(Image.fromarray(a[...,:3]).filter(ImageFilter.GaussianBlur(6)));a[...,:3]=np.where((al>0)[...,None],a[...,:3],b);Image.fromarray(a).save(TEX+'leaf_wisteria.png')
if __name__=='__main__' and 'tex' in sys.argv:textures();sys.exit()
# ================================================================ geometry
import bpy,kit
from kit import B,V,Matrix,PLAIN,SIZE,mat
from props import pipe
PLAIN.update(seat_iron=((.016,.016,.018),.46,.25),seat_steel=((.020,.024,.031),.42,.3),seat_zinc=((.42,.43,.44),.4,.75),seat_post=((.42,.43,.44),.4,.6),seat_rust=((.085,.045,.028),.8,.1),seat_rubber=((.02,.02,.021),.75,0),seat_beam=((.040,.028,.022),.7,0),seat_green=((.016,.075,.052),.4,.1))
SIZE.update({k:.5 for k in('seat_granite','seat_granitep','seat_granitewarm','seat_terrazzo','seat_granitepink','seat_stoneblue')});SIZE.update(seat_marblegreen=1.,seat_brickred=.96,seat_brickgrey=.96)
RED,BROWN,HONEY,GREY,CHERRY='seat_woodred','seat_woodbrown','seat_woodhoney','seat_woodgrey','seat_woodcherry'
END={RED:'seat_endred',BROWN:'seat_endbrown',HONEY:'seat_endhoney',GREY:'seat_endgrey',CHERRY:'seat_endcherry'}
PLAIN.update(seat_endred=((.035,.014,.010),.8,0),seat_endbrown=((.040,.024,.015),.8,0),seat_endhoney=((.15,.075,.036),.8,0),seat_endgrey=((.13,.095,.068),.85,0),seat_endcherry=((.05,.012,.007),.5,0))
R=random.Random(1)
def new(name,lod):
    global R,LV;R=random.Random(name);LV=lod;return B(name)
def at_uv(k,u=.5,v=.5):
    x0,y0,x1,y1=ATLAS[k];x0+=2;y0+=2;x1-=2;y1-=2;return ((x0+(x1-x0)*u)/1024,1-(y1-(y1-y0)*v)/1024)
def sw(b,pts,k,smooth=False):b.face(pts,'seat_atlas',[at_uv(k)]*len(pts),smooth)
def label(b,pts,k):b.face(pts,'seat_atlas',[at_uv(k,0,0),at_uv(k,1,0),at_uv(k,1,1),at_uv(k,0,1)])
def swbox(b,x0,x1,y0,y1,z0,z1,k,skip='b'):
    a,b_,c,d,e,f,g,h=(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)
    for q,F in dict(b=(d,c,b_,a),t=(e,f,g,h),s=(a,b_,f,e),e=(b_,c,g,f),n=(c,d,h,g),w=(d,a,e,h)).items():
        if q not in skip:sw(b,F,k)
def frame(o,l,w):
    """matrix: local x along l, local y along w, local z = l x w; origin o"""
    l=V(l).normalized();w=V(w);w=(w-l*w.dot(l)).normalized();n=l.cross(w);M=Matrix((l,w,n)).transposed().to_4x4();M.translation=V(o);return M
def slat(b,L,w,t,m,c=.005,ends=True,bottom=True,row=None):
    if LV<1:ends=False
    """board in the local frame: x 0..L, y -w/2..w/2, top z=0, underside -t; one of the 8 boards of the texture, grain along x"""
    r=R.randrange(8) if row is None else row;u0=R.random();h=w/2
    if LV>1 and c:S=[(-h,-c),(-h,-t+c),(-h+c,-t),(h-c,-t),(h,-t+c),(h,-c),(h-c,0),(-h+c,0)]
    else:S=[(-h,0),(-h,-t),(h,-t),(h,0)]
    n=len(S);P=[0]
    for i in range(n):P.append(P[-1]+math.dist(S[i],S[(i+1)%n]))
    vv=lambda s:(r+.06+.88*min(1,s/max(w,t)))/8
    for i in range(n):
        p,q=S[i],S[(i+1)%n];d=math.dist(p,q)
        if not bottom and abs(p[1]+t)<1e-6 and abs(q[1]+t)<1e-6:continue
        o=(p[0]+h) if abs(p[1]-q[1])<1e-6 else (P[i]*.37)%(max(w,t)-d+1e-6);v0,v1=vv(o),vv(o+d)
        if abs(p[1]-q[1])<1e-6:v0,v1=vv(p[0]+h),vv(q[0]+h)
        b.face([(0,p[0],p[1]),(L,p[0],p[1]),(L,q[0],q[1]),(0,q[0],q[1])][::-1],m,[(u0,v0),(u0+L/2,v0),(u0+L/2,v1),(u0,v1)][::-1])
    if ends:
        uv=[(u0,(r+.35+.3*(y+h)/w)/8) for y,z in S];e=m if LV<1 else END[m];b.face([(0,y,z) for y,z in S][::-1],e,uv[::-1]);b.face([(L,y,z) for y,z in S],e,uv)
def board(b,o,l,w_,L,w,t,m,**k):b.push(frame(o,l,w_));slat(b,L,w,t,m,**k);b.pop()
def bolt(b,p,n,r=.009,h=.004,m='seat_zinc',seg=8):
    q=V(n).to_track_quat('Z','Y').to_matrix().to_4x4();b.push(Matrix.Translation(V(p))@q);b.lathe([(r,0),(r*.8,h),(0,h)],m,seg);b.pop()
def spline(P,k):
    """Catmull-Rom through tuples (any length), k steps per span"""
    out=[];n=len(P)
    for i in range(n-1):
        a,b_,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,n-1)]
        for j in range(k):
            t=j/k;out.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b_,c,d)))
    return out+[tuple(P[-1])]
def ribbon(b,P,x,th,m,ch=.006,caps=True):
    """cast bar in the y-z plane at x: P=[(y,z,width)], thickness th along x, chamfered edges, smooth along the run"""
    n=len(P);R_=[];c=ch if LV>1 else 0
    for i in range(n):
        p,q=P[max(i-1,0)],P[min(i+1,n-1)];d=V((q[0]-p[0],q[1]-p[1]));d.normalize();N=(d.y,-d.x);w=P[i][2]/2;h=th/2
        S=[(-w,-h+c),(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c)] if c else [(-w,-h),(w,-h),(w,h),(-w,h)]
        R_.append([V((x+q_,P[i][0]+N[0]*s,P[i][1]+N[1]*s)) for s,q_ in S])
    k=len(R_[0])
    for i in range(n-1):
        for j in range(k):b.face([R_[i][j],R_[i+1][j],R_[i+1][(j+1)%k],R_[i][(j+1)%k]],m,None,LV>1)
    if caps:b.face(R_[0],m);b.face(R_[-1][::-1],m)
def quadbar(b,p,q,w,th,m):
    """plain 4-sided bar in the y-z plane, thickness along x (x of p)"""
    ribbon(b,[(p[1],p[2],w),(q[1],q[2],w)],p[0],th,m,0,False)
def bar(b,p,q,w,t,m,up=(0,0,1),caps=True):
    """straight rectangular bar p->q, width w (sideways), thickness t (along up), centred on the axis"""
    p,q=V(p),V(q);d=q-p;L=d.length;s=V(up).cross(d);b.push(frame(p,d,s));b.box(0,L,-w/2,w/2,-t/2,t/2,m,'' if caps else 'we');b.pop()
def tube(b,x,y,z0,z1,w,m,d=None,skip='bt'):d=d or w;b.box(x-w/2,x+w/2,y-d/2,y+d/2,z0,z1,m,skip)
def plate(b,x,y,r=0):
    """the bronze donation plate 300 x 100 mm, let into the paving; read from the front (-y)"""
    with b.at(x,y,0,r) as q:
        z=.004;P=[(-.15,-.05,z),(.15,-.05,z),(.15,.05,z),(-.15,.05,z)];label(b,P,'plate')
        if LV>1:
            for i in range(4):
                p,s=P[i],P[(i+1)%4];sw(b,[(p[0],p[1],-.002),(s[0],s[1],-.002),s,p],'s_bronze')
def finish(b):
    o=b.build();o.data.set_sharp_from_angle(angle=math.radians(34));return o
# ---------------------------------------------------------------- 2016 alumni gift benches
def _frame_a(b,x):
    m='seat_iron';k=5 if LV>1 else 2
    if LV<1:
        for p,q,w in(((-.35,.0),(-.25,.385),.05),((.35,0),(.27,.40),.05),((.27,.40),(.475,.955),.045),((-.27,.17),(.27,.17),.04)):
            P=[]
            d=V((q[0]-p[0],q[1]-p[1])).normalized();N=(d.y*w/2,-d.x*w/2);F=[(x,p[0]-N[0],p[1]-N[1]),(x,p[0]+N[0],p[1]+N[1]),(x,q[0]+N[0],q[1]+N[1]),(x,q[0]-N[0],q[1]-N[1])];b.face([(x-.006,y,z) for _,y,z in F][::-1],m);b.face([(x+.006,y,z) for _,y,z in F],m)   # thin plate, both sides
        return
    # one big arch foot to foot, the two outer legs with their knobs, the sagging bow under the seat, the short web with the bolt
    ribbon(b,spline([(-.355,.015,.036),(-.30,.115,.042),(-.215,.190,.038),(-.11,.232,.032),(0,.246,.034),(.11,.232,.032),(.215,.190,.038),(.30,.115,.042),(.355,.015,.036)],k),x,.032,m)
    ribbon(b,spline([(-.268,.135,.030),(-.262,.200,.034),(-.272,.262,.036),(-.305,.312,.050),(-.268,.352,.040),(-.236,.392,.046)],k),x,.036,m)
    ribbon(b,spline([(.268,.135,.030),(.272,.195,.036),(.312,.250,.050),(.290,.300,.036),(.262,.345,.040),(.262,.392,.050),(.292,.470,.044),(.345,.600,.038),(.412,.790,.036),(.452,.905,.032),(.470,.965,.026)],k),x,.036,m)
    ribbon(b,spline([(-.250,.386,.036),(-.16,.350,.032),(0,.322,.034),(.16,.350,.032),(.262,.392,.036)],k),x,.030,m)
    ribbon(b,[(0,.232,.060),(0,.262,.036),(0,.300,.036),(0,.326,.062)],x,.026,m,0,False)
    if LV>1:
        for y,z,r in((-.315,.314,.021),(.322,.250,.021),(.476,.972,.020)):
            q=V((1,0,0)).to_track_quat('Z','Y').to_matrix().to_4x4();b.push(Matrix.Translation((x-.021,y,z))@q);b.lathe([(0,0),(r*.8,0),(r,.006),(r,.036),(r*.8,.042),(0,.042)],m,12);b.pop()
        for s in(-1,1):bolt(b,(x+s*.016,0,.246),(s,0,0),.011,.006)
    for s in(-1,1):
        y=s*.362;b.box(x-.026,x+.026,y-.052,y+.052,0,.016,m,'b')
        if LV>1:bolt(b,(x,y+s*.032,.016),(0,0,1),.011,.008,m)
def seat_gift_a(lod):
    """2016 gift bench with back (清华路 E part etc.): 5 + 5 slats, two cast frames, no armrests; plate in the paving at the front right corner"""
    b=new('seat_gift_a',lod);L=1.52;m=RED;f=(-L/2+.17,L/2-.17);w=.083
    seat=[(-.236+i*.1045,.424+(-.006,0,-.006,0,.011)[i],(6,-2,0,3,6)[i]) for i in range(5)]   # y,z of the slat centre (top), tilt
    for y,z,a in seat:
        t=math.radians(a);board(b,(-L/2,y,z),(1,0,0),(0,math.cos(t),math.sin(t)),L,w,.034,m,c=.006,bottom=lod>0)
        if lod>1:
            for x in f:bolt(b,(x,y,z),(0,-math.sin(t),1),.0095,.0025)
    back=[(.300,.490),(.345,.600),(.386,.712),(.427,.825),(.462,.932)]
    for i,(y,z) in enumerate(back):
        d=V((0,.36,.93)).normalized();n=V((0,-d.z,d.y));o=V((-L/2,y,z))+n*.052;board(b,o,(1,0,0),d,L,.084,.034,m,c=.006)
        if lod>1:
            for x in f:bolt(b,V((x,o.y,o.z)),n,.0095,.0025)
    for x in f:_frame_a(b,x)
    if lod>0:plate(b,.52,-.62)
    return finish(b)
def _frame_b(b,x,brace):
    m='seat_iron';k=5 if LV>1 else 2
    if LV<1:
        for s in(-1,1):quadbar(b,(x,s*.235,0),(x,s*.175,.40),.062,.05,m)
        return quadbar(b,(x,-.19,.19),(x,.19,.19),.035,.03,m)
    for s in(-1,1):
        P=spline([(s*.232,.0,.088),(s*.212,.075,.074),(s*.182,.170,.060),(s*.170,.260,.056),(s*.172,.330,.060),(s*.178,.398,.074)],k);ribbon(b,P,x,.056 if s<0 else .0562,m,.008)
    ribbon(b,spline([(-.200,.075,.020),(-.170,.135,.040),(-.10,.190,.036),(0,.212,.036),(.10,.190,.036),(.170,.135,.040),(.200,.075,.020)],k),x,.042,m,.006,False)
    b.box(x-.022,x+.022,-.205,.205,.386,.398,m,'t')
    if lodbolt():
        for s in(-1,1):bolt(b,(x+s*.021,0,.212),(s,0,0),.013,.006)
    for s in brace:   # curved stay from the middle of the arch up to a cross bar under the slats
        n=6 if LV>1 else 3;P=[]
        for i in range(n+1):
            a=math.pi/2*i/n;P.append(V((x+s*(.02+.25*(1-math.cos(a))),0,.212+.172*math.sin(a))))
        for p,q in zip(P,P[1:]):bar(b,p,q,.034,.012,m,(-s*.7,0,.7),False)
        b.box(x+s*.27-.02,x+s*.27+.02,-.19,.19,.386,.397,m,'t')
def lodbolt():return LV>1
def seat_gift_b(lod):
    """2016 gift bench without back (清华路 W part): 4 slats on three cast frames; plate in the paving in front"""
    b=new('seat_gift_b',lod);L=2.0;f=(-L/2+.17,0,L/2-.17)
    for i in range(4):
        y=-.1755+i*.117;board(b,(-L/2,y,.438),(1,0,0),(0,1,0),L,.091,.042,BROWN,c=.007,bottom=lod>0)
        if lod>1:
            for x in f:
                z=.4385;s=.013;b.box(x-s,x+s,y-s,y+s,.437,.4400,'seat_zinc','b')
    for x,br in zip(f,((1,),(),(-1,))):_frame_b(b,x,br)
    if lod>0:plate(b,.62,-.62)
    return finish(b)
def seat_gift_rail(lod):
    """low dark-green steel rail beside the gift benches, one 1.25 m field along x"""
    b=new('seat_gift_rail',lod);L=1.25;m='seat_green'
    for x in(0,L):
        tube(b,x,0,0,.42,.05,m)
        if lod>1:b.box(x-.031,x+.031,-.031,.031,.42,.428,m,'');b.ball(.022,x,0,.448,m,10)
        else:b.box(x-.03,x+.03,-.03,.03,.42,.45,m,'b')
    for z in(.35,.13):b.box(.025,L-.025,-.02,.02,z-.02,z+.02,m,'we')
    tube(b,L/2,0,.15,.33,.034,m);return finish(b)
# ---------------------------------------------------------------- tables with four stools
def _thin(b,x,y,z,m):
    """far-distance leg: a flat strip seen from both sides"""
    for s in(-1,1):b.face([(x-.03*s,y+.01*s,0),(x+.03*s,y+.01*s,0),(x+.03*s,y+.01*s,z),(x-.03*s,y+.01*s,z)][::-1],m)
def _stool18(b):
    m='seat_steel';w=.107
    for i in range(3):board(b,(-.25,-.1225+i*.1225,.420),(1,0,0),(0,1,0),.50,w,.046,HONEY,c=.004,bottom=False)
    for x in(-.195,.195):
        for y in(-.140,.140):tube(b,x,y,0,.374,.05,m)
        if LV>0:b.box(x-.025,x+.025,-.115,.115,.334,.373,m,'sn');b.box(x-.022,x+.022,-.115,.115,0,.008,m,'bsn')
    if LV>0:
        for y in(-.14,.14):b.box(-.17,.17,y-.02,y+.02,.334,.3735,m,'we')
        if LV>1:
            for x in(-.195,.195):
                for y in(-.06,.06):bolt(b,(x,y,.008),(0,0,1),.010,.010)
def table_granite(lod):
    """1–4号楼 courtyard, 2018-19: flamed light granite top 1.0 x 1.0 with an incised border, black square legs with a lattice rail, four 3-slat stools"""
    b=new('table_granite',lod);g='seat_granitewarm';m='seat_steel';h=.51;z0,z1=.68,.76
    if lod>1:
        c=.004
        for i in range(4):
            with b.at(0,0,0,90*i):
                b.face([(-h,-h,z0),(h,-h,z0),(h,-h,z1-c),(-h,-h,z1-c)],g);b.face([(-h,-h,z1-c),(h,-h,z1-c),(h-c,-h+c,z1),(-h+c,-h+c,z1)],g)
                a,e,d=h-.042,h-.055,.004;b.face([(-h+c,-h+c,z1),(h-c,-h+c,z1),(a,-a,z1),(-a,-a,z1)],g);b.face([(-a,-a,z1),(a,-a,z1),(a,-a,z1-d),(-a,-a,z1-d)],g);b.face([(-a,-a,z1-d),(a,-a,z1-d),(e,-e,z1-d),(-e,-e,z1-d)],'seat_steel');b.face([(-e,-e,z1-d),(e,-e,z1-d),(e,-e,z1),(-e,-e,z1)],g)
        b.face([(-e,-e,z1),(e,-e,z1),(e,e,z1),(-e,e,z1)],g);b.face([(-h,h,z0),(h,h,z0),(h,-h,z0),(-h,-h,z0)],g)
    else:b.box(-h,h,-h,h,z0,z1,g,'b' if lod<1 else '')
    l=.40
    for x in(-l,l):
        for y in(-l,l):tube(b,x,y,0,z0,.05,m,skip='bt' if lod else 'bt')
    if lod>0:
        for i in range(4):
            with b.at(0,0,0,90*i):
                b.box(-l+.025,l-.025,-l-.02,-l+.02,.47,.51,m,'we');b.box(-l+.025,l-.025,-l-.02,-l+.02,.64,.679,m,'we')
                for x in(-.20,-.145,.145,.20) if lod>1 else(-.17,.17):b.box(x-.015,x+.015,-l-.015,-l+.015,.51,.64,m,'bt')
    for i in range(4):
        with b.at(0,0,0,90*i),b.at(.03,-.90,0,(1.5,-2,1,-1)[i]):
            if lod>0:_stool18(b)
            else:b.box(-.25,.25,-.18,.18,.374,.42,HONEY,'b');[_thin(b,x,-.13,.374,m) for x in(-.195,.195)]
    return finish(b)
def _leg2(b,x,y,z1,a=0,w=.050,gap=.034,foot=.30,gusset=True,wt=.022):
    """the campus steel leg: a square tube and a thin bar beside it, two small spacers, on a flat foot; local x is the direction of the foot"""
    m='seat_steel'
    with b.at(x,y,0,a):
        tube(b,-.012,0,.010,z1,w,m);xb=-.012+w/2+gap+wt/2
        if LV>0:
            tube(b,xb,0,.010,z1,wt,m,.040);b.box(-foot/2,foot/2,-.03,.03,0,.010,m,'b')
            for z in(.56,.68):b.box(-.012+w/2,xb-wt/2,-.009,.009,z1*z-.009,z1*z+.009,m,'we')
        if LV>1:
            for s in(-1,1):bolt(b,(s*(foot/2-.022),0,.010),(0,0,1),.009,.012)
        if gusset and LV>0:   # bracket under the seat with sloping lower edges
            h=.05;f=foot/2+.03;P=[(-f,z1),(-f,z1-.014),(-.045,z1-h),(xb+.02,z1-h),(f,z1-.014),(f,z1)];b.xz(P,-.012,.012,m)
def _slats4(b,L,W,z,t,n,m,g=.014):
    w=(W-(n-1)*g)/n
    for i in range(n):board(b,(-L/2,-W/2+w/2+i*(w+g),z),(1,0,0),(0,1,0),L,w,t,m,c=.005,bottom=LV>0)
def table_terrazzo(lod):
    """情人坡憩园: polished granite top about 1.1 m with chamfered corners, legs of paired black steel posts at the corners, four 4-slat stools on paired posts"""
    b=new('table_terrazzo',lod);g='seat_terrazzo';m='seat_steel';h=.57;c=.095;z1=.765;P=[(-h+c,-h),(h-c,-h),(h,-h+c),(h,h-c),(h-c,h),(-h+c,h),(-h,h-c),(-h,-h+c)]
    if lod<1:P=[(-h,-h),(h,-h),(h,h),(-h,h)]
    if lod>1:
        prof=[(0,z1-.058)]+[(.022*math.sin(math.pi*i/6),z1-.029-.029*math.cos(math.pi*i/6)) for i in range(1,6)]+[(0,z1)]
        b.sweep(P,prof,g,True);b.fill([(*p,z1) for p in P],g);b.fill([(*p,z1-.058) for p in P[::-1]],g)
    else:b.prism(P,z1-.055,z1,g,bottom=lod>0)
    l=.405;zt=z1-.058
    for i in range(4):
        with b.at(0,0,0,90*i):
            if lod>0:
                for x,y in((-l,-l+.105),(-l+.105,-l)):tube(b,x,y,.01,zt,.055,m)   # two square tubes either side of the corner, thin bars inside, spacers
                if lod>1:
                    tube(b,-l+.105,-l+.105,.01,zt,.022,m)
                    for z in(.42,.47):b.box(-l-.005,-l+.018,-l+.018,-l+.078,z,z+.012,m);b.box(-l+.018,-l+.078,-l-.005,-l+.018,z,z+.012,m)
                b.box(-l-.045,-l+.15,-l-.045,-l+.15,0,.010,m,'b')
                b.box(-l+.13,l-.13,-l-.016,-l+.016,zt-.028,zt-.002,m,'we');b.box(-l+.13,l-.13,-l-.012,-l+.012,zt-.085,zt-.065,m,'we')
                if lod>1:
                    for k in range(9):x=-.30+k*.075;b.box(x-.012,x+.012,-l-.008,-l+.008,zt-.065,zt-.028,m,'bt')
            else:tube(b,-l,-l,0,zt,.08,m)
            with b.at(0,-.93,0,0):
                if lod>0:
                    _slats4(b,.46,.40,.435,.052,4,GREY if i%2 else BROWN)
                    for x in(-.13,.13):_leg2(b,x,0,.383,90,.048,foot=.34)
                else:b.box(-.23,.23,-.2,.2,.383,.435,BROWN,'b');[_thin(b,x,0,.383,m) for x in(-.13,.13)]
    return finish(b)
def _stone_drum(b,x,y,seg,r=.165,h=.43):
    P=[(r*.80,0),(r*.80,.02),(r*.90,.05),(r*1.0,h*.35),(r*1.02,h*.5),(r*1.0,h*.65),(r*.90,h-.05),(r*.82,h-.018),(r*.76,h),(0,h)] if LV>0 else [(r*.82,0),(r,h/2),(r*.80,h),(0,h)]
    b.lathe(P,'seat_granite',seg,x,y)
    if LV>1:
        for z in(.055,h-.06):   # rows of studs and a carved frieze
            for i in range(24):a=i*math.pi/12;rr=r*.935;b.ball(.0085,x+rr*math.cos(a),y+rr*math.sin(a),z,'seat_granite',6)
        for i in range(4):
            a0=i*math.pi/2+.4
            for j in range(3):
                Q=[V((x+(r*1.012)*math.cos(a0+(j-1)*.28+.13*math.cos(t)*(1+.4*math.sin(2*t))),y+(r*1.012)*math.sin(a0+(j-1)*.28+.13*math.cos(t)*(1+.4*math.sin(2*t))),h*.5+.055*math.sin(t+j)+.015*(j-1))) for t in [k*2*math.pi/14 for k in range(14)]];pipe(b,Q,.0065,'seat_granite',5,closed=True)
def table_stone_round(lod):
    """观荷台: round stone table on a turned waisted foot with four carved drum stools (石鼓凳)"""
    b=new('table_stone_round',lod);g='seat_granite';s=40 if lod>1 else 16 if lod else 8
    if lod>0:b.lathe([(.285,0),(.285,.035),(.25,.075),(.155,.20),(.105,.32),(.100,.36),(.125,.375),(.125,.405),(.100,.42),(.125,.435),(.125,.46),(.105,.475),(.135,.55),(.24,.645),(.27,.665),(.40,.665),(.418,.68),(.418,.745),(.405,.76),(0,.76)] if lod>1 else [(.285,0),(.15,.21),(.11,.40),(.25,.66),(.415,.665),(.415,.76),(0,.76)],g,s)
    else:b.lathe([(.28,0),(.11,.4),(.415,.67),(.415,.76),(0,.76)],g,s)
    for i in range(4):
        a=math.radians(38+90*i)
        if lod>0:_stone_drum(b,.74*math.cos(a),.74*math.sin(a),32 if lod>1 else 12)
        else:b.lathe([(.16,0),(.16,.43),(0,.43)],g,5,.74*math.cos(a),.74*math.sin(a))
    return finish(b)
# ---------------------------------------------------------------- ribbon-shaped seats along a plan path
def resample(P,step):
    """points at equal arc length; returns [(x,y,tx,ty)] and the length"""
    S=[0]
    for p,q in zip(P,P[1:]):S.append(S[-1]+math.dist(p[:2],q[:2]))
    n=max(1,round(S[-1]/step));out=[];j=0
    for i in range(n+1):
        s=S[-1]*i/n
        while j<len(P)-2 and S[j+1]<s:j+=1
        t=(s-S[j])/max(S[j+1]-S[j],1e-9);out.append((P[j][0]+(P[j+1][0]-P[j][0])*t,P[j][1]+(P[j+1][1]-P[j][1])*t))
    r=[]
    for i in range(n+1):
        p,q=out[max(i-1,0)],out[min(i+1,n)];d=math.hypot(q[0]-p[0],q[1]-p[1]);r.append((*out[i],(q[0]-p[0])/d,(q[1]-p[1])/d))
    return r,S[-1]
def off(p,o):return (p[0]+p[3]*o,p[1]-p[2]*o)      # o to the right of travel (= front when the path runs along +x)
def cells(b,P,o0,o1,z,t,gap,m,front=0,back=0,zb=0,ends=True,var=None):
    """one board per path step, across the path: top (thickness t) from offset o0 (right, front) to o1 (left, back); front/back=1: the board turns down to zb"""
    n=len(P)-1
    for i in range(n):
        p,q=P[i],P[i+1];l=math.dist(p[:2],q[:2])
        def ed(o,k):   # inset end of the cell at offset o
            a,c=off(p,o),off(q,o);g=min(.45,gap/2/max(math.dist(a,c),1e-6));return (a[0]+(c[0]-a[0])*(g if k==0 else 1-g),a[1]+(c[1]-a[1])*(g if k==0 else 1-g))
        A,B_,C,D=ed(o0,0),ed(o0,1),ed(o1,1),ed(o1,0);r=R.randrange(8);u=R.random();W=abs(o0-o1)/2;v0,v1=(r+.06)/8,(r+.94)/8;zl=z-t
        b.face([(*A,z),(*B_,z),(*C,z),(*D,z)],m,[(u,v0),(u,v1),(u+W,v1),(u+W,v0)])
        if front:b.face([(*A,zb),(*B_,zb),(*B_,z),(*A,z)],m,[(u-(z-zb)/2,v0),(u-(z-zb)/2,v1),(u,v1),(u,v0)])
        else:b.face([(*A,zl),(*B_,zl),(*B_,z),(*A,z)],m,[(u-t/2,v0),(u-t/2,v1),(u,v1),(u,v0)])
        if back:b.face([(*C,zb),(*D,zb),(*D,z),(*C,z)],m,[(u-(z-zb)/2,v1),(u-(z-zb)/2,v0),(u,v0),(u,v1)])
        else:b.face([(*C,zl),(*D,zl),(*D,z),(*C,z)],m,[(u-t/2,v1),(u-t/2,v0),(u,v0),(u,v1)])
        if LV>0:   # visible sides inside the gaps
            for X,Y in((D,A),(B_,C)):b.face([(*X,zl),(*Y,zl),(*Y,z),(*X,z)],m,[(u,v0),(u+W,v0),(u+W,v0+.1*(v1-v0)),(u,v0+.1*(v1-v0))])
            if LV>1:
                if front:
                    fr=off((*A,p[2],p[3]),-t);fr2=off((*B_,p[2],p[3]),-t);b.face([(*fr,zb),(*A,zb),(*A,z),(*fr,z-t)],m,[(u,v0)]*4);b.face([(*B_,zb),(*fr2,zb),(*fr2,z-t),(*B_,z)],m,[(u,v0)]*4)
                if back:
                    fr=off((*D,p[2],p[3]),t);fr2=off((*C,p[2],p[3]),t);b.face([(*D,zb),(*fr,zb),(*fr,z-t),(*D,z)],m,[(u,v0)]*4);b.face([(*fr2,zb),(*C,zb),(*C,z),(*fr2,z-t)],m,[(u,v0)]*4)
def solid(b,P,o0,o1,z0,z1,m,ends=True,skip=''):
    """solid of rectangular section along the path; UV runs along the arc"""
    if 'wood' in m:
        s=R.random();h=(z1-z0)/2;w=abs(o0-o1)/2
        for p,q in zip(P,P[1:]):
            A,B_,C,D=off(p,o0),off(q,o0),off(q,o1),off(p,o1);l=math.dist(p[:2],q[:2])/.8
            if 's' not in skip:b.face([(*A,z0),(*B_,z0),(*B_,z1),(*A,z1)],m,[(0,s),(0,s+l),(h,s+l),(h,s)],True)
            if 'n' not in skip:b.face([(*C,z0),(*D,z0),(*D,z1),(*C,z1)],m,[(0,s+l),(0,s),(h,s),(h,s+l)],True)
            b.face([(*A,z1),(*B_,z1),(*C,z1),(*D,z1)],m,[(h,s),(h,s+l),(h+w,s+l),(h+w,s)]);s+=l
        if ends:
            a,d=off(P[0],o0),off(P[0],o1);b.face([(*d,z0),(*a,z0),(*a,z1),(*d,z1)],m,[(0,0),(0,w*2/.8),(h,w*2/.8),(h,0)]);a,d=off(P[-1],o0),off(P[-1],o1);b.face([(*a,z0),(*d,z0),(*d,z1),(*a,z1)],m,[(0,0),(0,w*2/.8),(h,w*2/.8),(h,0)])
        return
    k=SIZE.get(m,1);s=0;H=(z1-z0)/k;W=abs(o0-o1)/k
    for p,q in zip(P,P[1:]):
        A,B_,C,D=off(p,o0),off(q,o0),off(q,o1),off(p,o1);l=math.dist(p[:2],q[:2])/k
        if 's' not in skip:b.face([(*A,z0),(*B_,z0),(*B_,z1),(*A,z1)],m,[(s,0),(s+l,0),(s+l,H),(s,H)],True)
        if 'n' not in skip:b.face([(*C,z0),(*D,z0),(*D,z1),(*C,z1)],m,[(s+l,0),(s,0),(s,H),(s+l,H)],True)
        if 't' not in skip:b.face([(*A,z1),(*B_,z1),(*C,z1),(*D,z1)],m,[(s,0),(s+l,0),(s+l,W),(s,W)])
        s+=l
    if ends:
        a,d=off(P[0],o0),off(P[0],o1);b.face([(*d,z0),(*a,z0),(*a,z1),(*d,z1)],m);a,d=off(P[-1],o0),off(P[-1],o1);b.face([(*a,z0),(*d,z0),(*d,z1),(*a,z1)],m)
def arcpath(rad,half,n):
    """arc bulging to -y, middle at the origin, travelling +x; half = half length"""
    a=half/rad;return [(rad*math.sin(-a+2*a*i/n),rad-rad*math.cos(-a+2*a*i/n)) for i in range(n+1)]
def _joint(b,P,o0,o1,z,every):
    """stone joints: thin dark lines on front and top"""
    if LV<2:return
    s=0;nx=every
    for p,q in zip(P,P[1:]):
        l=math.dist(p[:2],q[:2])
        if s+l>=nx:
            t=(nx-s)/l;c=(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,p[2],p[3]);w=.002;d=lambda o,e:(off(c,o)[0]+p[2]*e,off(c,o)[1]+p[3]*e)
            A,B_=d(o0+.0012,-w),d(o0+.0012,w);b.face([(*A,0),(*B_,0),(*B_,z+.001),(*A,z+.001)],'seat_rubber');C,D=d(o1,w),d(o1,-w);b.face([(*A,z+.0012),(*B_,z+.0012),(*C,z+.0012),(*D,z+.0012)],'seat_rubber');nx+=every
        s+=l
def _curved(b,L,Lt,rad,H,W,m,back=False,wood=(None,None),cross=True):
    st=12 if LV<2 else 40;q0=7;w0,w1=wood if wood[0] is not None else (-Lt/2,Lt/2)
    P,_=resample(arcpath(rad,L/2,st if LV else q0),L/(st if LV else q0));g='seat_granite'
    solid(b,P,W/2,-W/2,0,H,g);_joint(b,P,W/2,-W/2,H,.9)
    A=[p for p in arcpath(rad,L/2,200) if w0<=p[0]<=w1];t=.048
    if LV>0:
        Q,_=resample(A,.080 if LV>1 else .16);cells(b,Q,W/2+.012,-W/2+.03,H+t,t,.014,m)
    else:
        Q,l=resample(A,L/q0);solid(b,Q,W/2+.01,-W/2+.02,H,H+t,m,False,'n');
    if back:
        P2,_=resample(A,Lt/(10 if LV else 2));g2='seat_post'
        for k,z in enumerate((.66,.80)):
            for i,(p,q) in enumerate(zip(P2,P2[1:])):
                pass
            o=-W/2-.01;r=R.randrange(8);v0,v1=(r+.06)/8,(r+.94)/8;s=0;h=.115;P3=P2
            for p,q in zip(P3,P3[1:]):
                l=math.dist(p[:2],q[:2])/2;a0,a1,c0,c1=off(p,o+.03),off(q,o+.03),off(p,o),off(q,o)
                b.face([(*a0,z),(*a1,z),(*a1,z+h),(*a0,z+h)],m,[(s,v0),(s+l,v0),(s+l,v1),(s,v1)],True);b.face([(*c1,z),(*c0,z),(*c0,z+h),(*c1,z+h)],m,[(s+l,v0),(s,v0),(s,v1),(s+l,v1)],True)
                b.face([(*a0,z+h),(*a1,z+h),(*c1,z+h),(*c0,z+h)],m,[(s,v0),(s+l,v0),(s+l,v0+.02),(s,v0+.02)])
                if LV>0:b.face([(*c0,z),(*c1,z),(*a1,z),(*a0,z)],m,[(s,v0),(s+l,v0),(s+l,v0+.02),(s,v0+.02)])
                s+=l
            for p,e in((P3[0],0),(P3[-1],1)):
                a,c=off(p,o+.03),off(p,o);F=[(*c,z),(*a,z),(*a,z+h),(*c,z+h)];b.face(F if not e else F[::-1],m,[(0,v0),(.02,v0),(.02,v1),(0,v1)])
        for f in(.2,.8) if Lt<2.2 else(.12,.5,.88):
            p=P2[int(round(f*(len(P2)-1)))];x,y=off(p,-W/2-.020);b.push(frame((x,y,0),(p[2],p[3],0),(-p[3],p[2],0)));b.box(-.03,.03,-.006,.008,H*.0+(.0 if LV else .4),.925,g2,'b');b.pop()
    return P
def seat_curved_back(lod):
    """紫荆公寓14–17号楼 courtyards (type D): cross slats on the curved granite planter wall, low back of two boards on grey posts; wall 3.6 m, planted side +y, wall bulges to -y"""
    b=new('seat_curved_back',lod);_curved(b,3.6,1.9,7,.40,.46,HONEY,True);return finish(b)
def seat_curved_flat(lod):
    """same place, without back (type E): 3.6 m of slats on a 6 m wall"""
    b=new('seat_curved_flat',lod);_curved(b,6,3.6,9,.40,.46,GREY,False);return finish(b)
def seat_curved_granite(lod):
    """1–4号楼 courtyard (type K): 6 m curved granite wall with timber over nearly the whole length"""
    b=new('seat_curved_granite',lod);_curved(b,6.2,5.9,11,.40,.45,HONEY,False);return finish(b)
def _long(b,x0,x1,H,W,m,n=5,t=.05):
    """straight granite wall along x (centre line y=0) with lengthwise slats, split into 2 m boards"""
    b.box(x0,x1,-W/2,W/2,0,H,'seat_granite','b');k=max(1,round((x1-x0)/2.4)) if LV>0 else 1;l=(x1-x0)/k
    if LV<1:b.box(x0,x1,-W/2,W/2,H,H+t,m,'b');return
    w=(W-(n-1)*.018)/n
    b.face([(x0,-W/2+.01,H+.003),(x1,-W/2+.01,H+.003),(x1,W/2-.01,H+.003),(x0,W/2-.01,H+.003)],'seat_beam')
    for j in range(k):
        for i in range(n):board(b,(x0+j*l+.002,-W/2+w/2+i*(w+.018),H+t),(1,0,0),(0,1,0),l-.004,w,t,m,c=.005,bottom=False)
def seat_corner_granite(lod):
    """1–4号楼 courtyard (type K long): L of two straight granite walls with lengthwise slats, 4.6 m along x (y=0) and 5 m from its right end towards -y; plaza inside the L"""
    b=new('seat_corner_granite',lod);W=.46
    with b.at(-4.6-W/2,0):_long(b,0,4.6,.40,W,HONEY)
    with b.at(0,W/2,0,-90):_long(b,0,5.2,.40,W,GREY)
    return finish(b)
def seat_tree_ring(lod):
    """校河二期 (type F): granite ring 4 m across round a tree, two arcs of radial slats, soil inside; stands round the trunk (origin)"""
    b=new('seat_tree_ring',lod);n=64 if lod>1 else 28 if lod else 12;r=1.98;W=.42;H=.40;t=.048;P,_=resample([(r*math.cos(2*math.pi*i/200),r*math.sin(2*math.pi*i/200)) for i in range(201)],2*math.pi*r/n);g='seat_granite'
    P[0]=P[-1]=(r,0,0,1);solid(b,P,W/2,-W/2,0,H,g,False);_joint(b,P,W/2,-W/2,H,1.1)
    for a0,a1 in((205,318),(48,128)) if lod else((210,330),(60,120)):
        A=[(r*math.cos(math.radians(a0+(a1-a0)*i/60)),r*math.sin(math.radians(a0+(a1-a0)*i/60))) for i in range(61)]
        if lod>0:Q,_=resample(A,.085 if lod>1 else .17);cells(b,Q,W/2+.012,-W/2+.02,H+t,t,.013,HONEY)
        else:Q,l=resample([(r*math.cos(math.radians(q)),r*math.sin(math.radians(q))) for q in range(a0,a1+1,30)],1.037);solid(b,Q,W/2,-W/2+.0,H,H+t,HONEY,True,'n')
    ri=r-W/2;b.face([(ri*math.cos(2*math.pi*i/n)*.999,ri*math.sin(2*math.pi*i/n)*.999,.27) for i in range(n)],'soil');return finish(b)
# ---------------------------------------------------------------- 至善路: brick
def _brickgrid(b,x0,x1,y,z0,courses,ch,cw,m,dep=.10):
    """openwork front facing -y: every second brick of a course is left out (pushed back), behind it dark"""
    n=round((x1-x0)/cw)
    for j in range(courses):
        for i in range(n):
            xa=x0+(x1-x0)*i/n;xb=x0+(x1-x0)*(i+1)/n;za,zb=z0+j*ch,z0+(j+1)*ch
            if (i+j)%2==0:b.box(xa,xb,y,y+dep,za+.003,zb-.003,m,'n')
    b.face([(x0,y+dep,z0),(x1,y+dep,z0),(x1,y+dep,z0+courses*ch),(x0,y+dep,z0+courses*ch)],'seat_rubber')
def seat_brick_block(lod):
    """至善路 (type H): brick box 1.5 x 0.62 with chequer openings in both long sides and a framed timber lid of six long slats"""
    b=new('seat_brick_block',lod);L,W,H=1.5,.60,.42;m='seat_brickred';e=.24;ch=.06
    if lod<1:b.box(-L/2,L/2,-W/2,W/2,0,H,m,'bt');[b.box(-L/2+e,L/2-e,s*W/2-.002,s*W/2+.002,.12,.30,'seat_plumd','bt') for s in(-1,1)]
    else:
        for r in(0,180):
            with b.at(0,0,0,r):
                y=-W/2;b.face([(-L/2,y,0),(L/2,y,0),(L/2,y,.12),(-L/2,y,.12)],m);b.face([(-L/2,y,.36),(L/2,y,.36),(L/2,y,H),(-L/2,y,H)],m)
                for a,c in((-L/2,-L/2+e),(L/2-e,L/2)):b.face([(a,y,.12),(c,y,.12),(c,y,.36),(a,y,.36)],m)
                _brickgrid(b,-L/2+e,L/2-e,y,.12,4,ch,.1275,m,.11)
                b.face([(-L/2+e,y+.11,.12),(-L/2+e,y,.12),(-L/2+e,y,.36),(-L/2+e,y+.11,.36)][::-1],m);b.face([(L/2-e,y,.12),(L/2-e,y+.11,.12),(L/2-e,y+.11,.36),(L/2-e,y,.36)][::-1],m);b.face([(-L/2+e,y,.12),(L/2-e,y,.12),(L/2-e,y+.11,.12),(-L/2+e,y+.11,.12)],m)
                b.face([(L/2,y,0),(L/2,-y,0),(L/2,-y,H),(L/2,y,H)],m)
    t=.055;o=.012;m2=GREY
    if lod<1:b.box(-L/2-o,L/2+o,-W/2-o,W/2+o,H,H+t,m2,'b');return finish(b)
    f=.07;X,Y=L/2+o,W/2+o
    for s in(-1,1):board(b,(s*(X-f/2),-Y,H+t),(0,1,0),(-1,0,0),2*Y,f,t,m2,bottom=False)
    b.face([(-X,-Y,H+.004),(X,-Y,H+.004),(X,Y,H+.004),(-X,Y,H+.004)],'seat_beam');iw=2*Y;n=6;w=(iw-(n-1)*.018)/n
    for i in range(n):board(b,(-X+f+.002,-Y+w/2+i*(w+.018),H+t),(1,0,0),(0,1,0),2*(X-f)-.004,w,t,m2,ends=False,bottom=False)
    return finish(b)
PLAIN['seat_plumd']=((.075,.026,.016),.9,0)
def seat_planter_brick(lod):
    """至善路 (type G): two ribbed red-brick planters with granite caps, between them a 2.6 m openwork brick seat with cross slats and a low slatted back returning at both ends"""
    b=new('seat_planter_brick',lod);m='seat_brickred';g='seat_granite';S=1.32;PW=1.22;PD=1.05;y0=-.52
    for s in(-1,1):
        xa,xb=(S,S+PW) if s>0 else(-S-PW,-S);ya,yb=y0-.02,y0-.02+PD;H=.70;cx=(xa+xb)/2
        b.box(xa,xb,ya,yb,0,H,m,'bt')
        if lod>0:   # sawtooth of upright bricks in a sunk panel -> ribs standing proud between the corner piers
            for y,sg,ax in((ya,-1,0),):
                n=9 if lod>1 else 6;p0,p1=xa+.13,xb-.13;w=(p1-p0)/n;d=.04
                for i in range(n):
                    a=p0+i*w;b.face([(a,ya-.002,.09),(a+w*.55,ya-d,.09),(a+w*.55,ya-d,H-.07),(a,ya-.002,H-.07)],m);b.face([(a+w*.55,ya-d,.09),(a+w,ya-.002,.09),(a+w,ya-.002,H-.07),(a+w*.55,ya-d,H-.07)],m)
                    if lod>1:b.face([(a,ya-.002,H-.07),(a+w*.55,ya-d,H-.07),(a+w,ya-.002,H-.07)],m);b.face([(a+w,ya-.002,.09),(a+w*.55,ya-d,.09),(a,ya-.002,.09)],m)
            for x0,x1,z0_,z1_ in((xa,xa+.12,0,H),(xb-.12,xb,0,H),(xa+.12,xb-.12,0,.08),(xa+.12,xb-.12,H-.06,H)):b.box(x0,x1,ya-.045,ya,z0_,z1_,m,'nbt' if z1_-z0_>.3 else 'nweb')
        o=.05;e=.22;zt=.84
        ro=[(xa-o,ya-o-.045),(xb+o,ya-o-.045),(xb+o,yb+o),(xa-o,yb+o)];ri=[(xa+e,ya+e),(xb-e,ya+e),(xb-e,yb-e),(xa+e,yb-e)]
        b.prism(ro,H,zt,g,top=False,bottom=lod>0)
        for i in range(4):
            p,q=ro[i],ro[(i+1)%4];u,v=ri[i],ri[(i+1)%4];b.face([(*p,zt),(*q,zt),(*v,zt),(*u,zt)],g)
            if lod>0:b.face([(*v,zt-.05),(*u,zt-.05),(*u,zt),(*v,zt)],g)
        b.face([(*p,zt-(.05 if lod else 0)) for p in ri],'soil')
    # the seat
    H=.36;Y0,Y1=y0+.12,y0+.68
    if lod>0:
        for z0_,z1_ in((0,.12),(.30,H)):b.face([(-S,Y0,z0_),(S,Y0,z0_),(S,Y0,z1_),(-S,Y0,z1_)],m)
        e=.27
        for a,c in((-S,-S+e),(S-e,S)):b.face([(a,Y0,.12),(c,Y0,.12),(c,Y0,.30),(a,Y0,.30)],m)
        _brickgrid(b,-S+e,S-e,Y0,.12,3,.06,.105 if lod>1 else .21,m,.09);b.face([(-S+e,Y0,.12),(S-e,Y0,.12),(S-e,Y0+.09,.12),(-S+e,Y0+.09,.12)],m)
        b.face([(S,Y1,0),(-S,Y1,0),(-S,Y1,.70),(S,Y1,.70)],m)
    else:b.face([(-S,Y0,0),(S,Y0,0),(S,Y0,H),(-S,Y0,H)],m);b.face([(S,Y1,0),(-S,Y1,0),(-S,Y1,.70),(S,Y1,.70)],m)
    P,_=resample([(-S,(Y0+Y1)/2),(S,(Y0+Y1)/2)],.068 if lod>1 else .15 if lod else 3);h=(Y1-Y0)/2
    if lod>0:cells(b,P,h+.015,-h+.05,H+.045,.045,.018,GREY)
    else:solid(b,P,h+.015,-h,H,H+.045,GREY,False,'n')
    n=round(2*S/(.068 if lod>1 else .15)) if lod else 1;w=2*S/n
    for i in range(n):
        x=-S+w*(i+.5)
        if lod>0:board(b,(x,Y1-.055,H+.045),(0,0,1),(-1,0,0),.28,w-.018,.03,GREY,c=0,ends=False,bottom=False)
        else:b.face([(-S,Y1-.05,H),(S,Y1-.05,H),(S,Y1-.05,.70),(-S,Y1-.05,.70)],GREY)
    board(b,(-S,Y1-.03,.725),(1,0,0),(0,1,0),2*S,.10,.04,GREY,bottom=False)
    if lod>0:
        for s in(-1,1):
            for z in(.475,.565,.655):b.push(frame((s*(S-.01),Y0+.02 if s<0 else Y1-.06,z),(0,1 if s<0 else -1,0),(0,0,1)));slat(b,Y1-Y0-.10,.078,.04,GREY,c=0,ends=True);b.pop()
    return finish(b)
# ---------------------------------------------------------------- granite, 青桐林 and 绿园
def cbox(b,x0,x1,y0,y1,z0,z1,m,c=.008,mt=None,skip=''):
    """box with a small chamfer round the top"""
    mt=mt or m
    if LV<2:return b.box(x0,x1,y0,y1,z0,z1,m,'b' if z0<.01 else '')
    o=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];i=[(x0+c,y0+c),(x1-c,y0+c),(x1-c,y1-c),(x0+c,y1-c)]
    b.prism(o,z0,z1-c,m,top=False,bottom=z0>.01)
    for k in range(4):p,q,u,v=o[k],o[(k+1)%4],i[k],i[(k+1)%4];b.face([(*p,z1-c),(*q,z1-c),(*v,z1),(*u,z1)],m)
    b.face([(*p,z1) for p in i],mt)
def seat_granite_slab(lod):
    """青桐林广场 (type J): polished-top granite slab 2.4 x 0.42 x 0.13 on three granite blocks"""
    b=new('seat_granite_slab',lod);g='seat_granite'
    for x in(-1.0,0,1.0):b.box(x-.15,x+.15,-.155,.155,0,.31,g,'bt')
    cbox(b,-1.2,1.2,-.21,.21,.31,.445,g,.006,'seat_granitep')
    if lod<2:b.face([(-1.2,-.21,.4455),(1.2,-.21,.4455),(1.2,.21,.4455),(-1.2,.21,.4455)],'seat_granitep')
    return finish(b)
def seat_granite_ends(lod):
    """绿园 (type I): five long slats between two granite blocks with a big rounded outer top edge and a sunk square on the sides"""
    b=new('seat_granite_ends',lod);g='seat_granite';H=.46;W=.46;D=.44;r=.17;i0=.80;n=10 if lod>1 else 4 if lod else 2;hw=W/2;st=.045
    for s in(-1,1):
        with b.at(0,0,0,0 if s>0 else 180):
            # profile in x-z, notch for the slats at the inner top edge
            P=[(i0,0),(i0+D,0)]+[(i0+D-r+r*math.cos(math.pi/2*k/n),H-r+r*math.sin(math.pi/2*k/n)) for k in range(n+1)]+[(i0+.05,H),(i0+.05,H-st-.05),(i0,H-st-.05)]
            if lod>1:
                q=[(i0+.09,.07),(i0+.35,.07),(i0+.35,.33),(i0+.09,.33)];q2=[(i0+.125,.105),(i0+.315,.105),(i0+.315,.295),(i0+.125,.295)];q3=[(i0+.16,.14),(i0+.28,.14),(i0+.28,.26),(i0+.16,.26)];d=.032
                b.xz(P,-hw,hw,g,holes=[q])
                for y,sg in((-hw,1),(hw,-1)):
                    f=lambda L,yy:[(x,yy,z) for x,z in(L if sg>0 else L[::-1])]
                    b.fill(f(q,y+sg*d),g,[f(q2,y+sg*d)]);b.fill(f(q2,y+sg*.004),g,[f(q3,y+sg*.004)]);b.fill(f(q3,y+sg*d),g)
                    for L,ya,yb in((q2,y+sg*d,y+sg*.004),):
                        for k in range(4):
                            u,v=L[k],L[(k+1)%4];F=[(u[0],ya,u[1]),(v[0],ya,v[1]),(v[0],yb,v[1]),(u[0],yb,u[1])];b.face(F if sg>0 else F[::-1],g)
                    for k in range(4):
                        u,v=q3[k],q3[(k+1)%4];F=[(u[0],y+sg*.004,u[1]),(v[0],y+sg*.004,v[1]),(v[0],y+sg*d,v[1]),(u[0],y+sg*d,u[1])];b.face(F if sg>0 else F[::-1],g)
            else:b.xz(P,-hw,hw,g)
    w=(W-.02-4*.022)/5
    for i in range(5):board(b,(-i0-.045,-hw+.010+w/2+i*(w+.022),H-.004),(1,0,0),(0,1,0),2*i0+.09,w,st,BROWN,c=.005,bottom=lod>0,ends=False)
    if lod>1:
        for x in(-.35,.35):b.box(x-.02,x+.02,-hw+.03,hw-.03,H-st-.012,H-st-.0045,'seat_steel')
    return finish(b)
def seat_granite_wall_l(lod):
    """绿园 (type L): L of granite walls with slats let into the top, one arm ends in a ramp; tree pit with granite kerb inside the L (tree at x -1.9, y -1.55)"""
    b=new('seat_granite_wall_l',lod);g='seat_granite';H=.45;W=.44;t=.05;n=4
    def lid(x0,x1):
        if lod<1:return b.box(x0,x1,-W/2,W/2,H-t,H,BROWN,'bwe')
        w=(W-(n-1)*.018)/n;k=max(1,round((x1-x0)/1.5)) if lod>1 else 1;b.face([(x0,-W/2+.01,H-t+.003),(x1,-W/2+.01,H-t+.003),(x1,W/2-.01,H-t+.003),(x0,W/2-.01,H-t+.003)],'seat_beam')
        for j in range(k):
            for i in range(n):board(b,(x0+(x1-x0)*j/k+.002,-W/2+w/2+i*(w+.018),H),(1,0,0),(0,1,0),(x1-x0)/k-.004,w,t,BROWN,c=.005,bottom=False,ends=lod>1)
    with b.at(-3.3,0):   # arm A along x with a block at its free end
        cbox(b,0,.5,-W/2,W/2,0,H+.0,g);b.box(.5,3.3+W/2,-W/2,W/2,0,H-t,g,'bw');lid(.5,3.3+W/2)
    with b.at(0,-W/2,0,-90):  # arm B towards -y: slats then the ramp
        b.box(0,1.9,-W/2,W/2,0,H-t,g,'bwe');lid(.0,1.9);b.xz([(1.9,0),(3.6,0),(3.6,.06),(2.25,H),(1.9,H)],-W/2,W/2,g)
    k=.10;x0,x1,y0,y1=-2.7,-1.1,-2.35,-.75
    for a,c,d,e in((x0,x1,y0,y0+k),(x0,x1,y1-k,y1),(x0,x0+k,y0+k,y1-k),(x1-k,x1,y0+k,y1-k)):b.box(a,c,d,e,0,.10,g,'b' if a==x0 and c==x1 else 'bns')
    b.face([(x0+k,y0+k,.05),(x1-k,y0+k,.05),(x1-k,y1-k,.05),(x0+k,y1-k,.05)],'soil');return finish(b)
def seat_granite_lid(lod):
    """绿园 before the pavilion (type M): 3 m granite block, half of its top sunk for a framed lid of five slats"""
    b=new('seat_granite_lid',lod);g='seat_granite';H=.46;W=.46;t=.075;x0,x1,x2=-1.5,.12,1.5
    b.box(x0,x1,-W/2,W/2,0,H-t,g,'be');cbox(b,x1,x2,-W/2,W/2,0,H,g)
    if lod<1:b.box(x0-.01,x1,-W/2-.01,W/2+.01,H-t,H,BROWN,'be');return finish(b)
    w=(W+.02-4*.016)/5;L=x1-x0;b.face([(x0,-W/2,H-.044),(x1,-W/2,H-.044),(x1,W/2,H-.044),(x0,W/2,H-.044)],'seat_beam')
    for i in range(5):board(b,(x0-.01,-W/2-.01+w/2+i*(w+.016),H),(1,0,0),(0,1,0),L+.006,w,.038,BROWN,c=.005,bottom=False,ends=False)
    b.box(x0-.012,x1-.002,-W/2-.012,W/2+.012,H-t,H-.036,'seat_beam','tb')
    for s in(-1,1):board(b,(x0-.012,s*(W/2+.012),H-.019),(1,0,0),(0,0,-s),L+.008,.037,.01,BROWN,c=0,bottom=False)
    board(b,(x0-.013,W/2+.01,H-.019),(0,-1,0),(0,0,1),W+.02,.037,.01,BROWN,c=0,bottom=False)
    return finish(b)
# ---------------------------------------------------------------- 主楼 west garden
def _drum(b,r0,r1,H,ns,m):
    """round timber drum: tapering side slats, top of parallel boards clipped to the circle, thin rim"""
    n=ns;g=.10 if LV else 0
    b.lathe([(r0-.02,0),(r1-.02,H-.05)],'seat_beam',n if LV<2 else n,0,0)
    for i in range(n):
        a0=2*math.pi*(i+g/2)/n;a1=2*math.pi*(i+1-g/2)/n;r=R.randrange(8);u=R.random();v0,v1=(r+.06)/8,(r+.94)/8
        P=lambda rr,a,z:(rr*math.cos(a),rr*math.sin(a),z)
        b.face([P(r0,a0,.0),P(r0,a1,.0),P(r1,a1,H-.045),P(r1,a0,H-.045)],m,[(u,v0),(u,v1),(u+H/2,v1),(u+H/2,v0)])
        if LV>1:
            b.face([P(r0-.03,a0,0),P(r0,a0,0),P(r1,a0,H-.045),P(r1-.03,a0,H-.045)],m,[(u,v0)]*4);b.face([P(r0,a1,0),P(r0-.03,a1,0),P(r1-.03,a1,H-.045),P(r1,a1,H-.045)],m,[(u,v0)]*4)
    rr=r1+.012;N=64 if LV>1 else 24 if LV else 12;k=SIZE.get(m,1)
    b.lathe([(rr,H-.045),(rr,H-.004)] if LV else [(rr,H-.045),(rr,H)],m,N,uvr=rr/2)
    if LV<1:return b.face([(rr*math.cos(2*math.pi*i/N),rr*math.sin(2*math.pi*i/N),H) for i in range(N)],m,[(rr*math.cos(2*math.pi*i/N)/2,rr*math.sin(2*math.pi*i/N)/.8) for i in range(N)])
    # top boards along x
    c=.105 if LV>0 else .3;nb=round(2*rr/c);c=2*rr/nb;gp=.007 if LV>0 else 0
    for i in range(nb):
        y0,y1=-rr+i*c+gp,-rr+(i+1)*c-gp;ns=6 if LV>1 else 2 if LV else 1;ys=[y0+(y1-y0)*j/ns for j in range(ns+1)];X=lambda y:math.sqrt(max(0,rr*rr-y*y));r=R.randrange(8);u=R.random();v0,v1=(r+.06)/8,(r+.94)/8
        P=[(X(y),y) for y in ys]+[(-X(y),y) for y in ys[::-1]];b.face([(x,y,H) for x,y in P],m,[(u+x/2,v0+(v1-v0)*(y-y0)/(y1-y0)) for x,y in P])
    if LV>0:b.face([((rr-.004)*math.cos(2*math.pi*i/N),(rr-.004)*math.sin(2*math.pi*i/N),H-.014) for i in range(N)],'seat_beam')
def seat_drum(lod):
    """主楼 west garden (type N): round timber drum seat, 1.24 m across the top, tapering to 0.98"""
    b=new('seat_drum',lod);_drum(b,.49,.61,.44,40 if lod>1 else 20 if lod else 12,HONEY);return finish(b)
def _woodbox(b,x0,x1,y0,y1,H,m,sw=.092,wrap='e',z0=0):
    """timber box: top boards along x that turn down as upright boards on the x ends, long sides of lying boards"""
    if LV<1:
        v=(y1-y0)/.8;b.face([(x0,y0,H),(x1,y0,H),(x1,y1,H),(x0,y1,H)],m,[(0,0),((x1-x0)/2,0),((x1-x0)/2,v),(0,v)]);v=(H-z0)/.8;b.face([(x0,y0,z0),(x1,y0,z0),(x1,y0,H),(x0,y0,H)],m,[(0,0),((x1-x0)/2,0),((x1-x0)/2,v),(0,v)]);b.face([(x1,y1,z0),(x0,y1,z0),(x0,y1,H),(x1,y1,H)],m,[(0,0),((x1-x0)/2,0),((x1-x0)/2,v),(0,v)])
        for x,s in((x0,-1),(x1,1)):F=[(x,y0,z0),(x,y1,z0),(x,y1,H),(x,y0,H)];b.face(F if s>0 else F[::-1],m,[(0,0),(0,(y1-y0)/.8),(H/2,(y1-y0)/.8),(H/2,0)] if s>0 else [(0,(y1-y0)/.8)]*4)
        return
    b.box(x0+.035,x1-.035,y0+.035,y1-.035,z0,H-.03,'seat_beam','b')
    n=max(1,round((y1-y0)/sw));w=(y1-y0)/n;g=.008;t=.03
    for i in range(n):
        y=y0+(i+.5)*w;r=R.randrange(8);board(b,(x0,y,H),(1,0,0),(0,1,0),x1-x0,w-g,t,m,c=.004,bottom=False,row=r)
        board(b,(x1,y,H-t-.0),(0,0,-1),(0,1,0),H-t-z0,w-g,t,m,c=0,bottom=False,ends=False,row=r);board(b,(x0,y,z0),(0,0,1),(0,1,0),H-t-z0,w-g,t,m,c=0,bottom=False,ends=False,row=r)
    n=round((H-z0-t)/sw);w=(H-z0-t)/n
    for i in range(n):
        z=z0+(i+.5)*w
        board(b,(x0+.031,y0,z),(1,0,0),(0,0,1),x1-x0-.062,w-g,t,m,c=0,bottom=False,ends=False);board(b,(x1-.031,y1,z),(-1,0,0),(0,0,1),x1-x0-.062,w-g,t,m,c=0,bottom=False,ends=False)
def seat_timber_block(lod):
    """主楼 west garden (type O): big timber block 1.6 x 0.95 with a blue-grey stone slab against one end"""
    b=new('seat_timber_block',lod);_woodbox(b,-.70,.86,-.46,.46,.45,HONEY,.105);cbox(b,-.86,-.703,-.47,.47,0,.45,'seat_stoneblue',.006);return finish(b)
def seat_deck_long(lod):
    """主楼 west garden (type O, long): row of blue-grey stone blocks and timber boxes in an L on the edge of a timber deck 6.6 x 4.4 m with a tree opening (tree at x -1.75, y 1.0)"""
    b=new('seat_deck_long',lod);dk=GREY;X0,X1,Y0,Y1=-3.3,3.3,-2.2,2.2;h=.07;hx0,hx1,hy0,hy1=-2.45,-1.05,.55,1.45
    n=round((Y1-Y0)/(.14 if lod>1 else .30 if lod else 1.1));w=(Y1-Y0)/n
    def strip(xa,xb,ya,yb):
        r=R.randrange(8);u=R.random();q=(yb-ya)/.8 if lod<1 else .88/8;v=(r+.06)/8;g=.004 if lod else 0;b.face([(xa,ya+g,h),(xb,ya+g,h),(xb,yb-g,h),(xa,yb-g,h)],dk,[(u,v),(u+(xb-xa)/2,v),(u+(xb-xa)/2,v+q),(u,v+q)])
    if lod>0:b.fill([(X0,Y0,h-.02),(X1,Y0,h-.02),(X1,Y1,h-.02),(X0,Y1,h-.02)],'seat_beam',[[(hx0,hy0,h-.02),(hx1,hy0,h-.02),(hx1,hy1,h-.02),(hx0,hy1,h-.02)]])
    ys=[Y0+i*w for i in range(n+1)]
    if lod<1:ys=[Y0,hy0,hy1,Y1]
    for ya,yb in zip(ys,ys[1:]):
        if yb<=hy0+1e-6 or ya>=hy1-1e-6:strip(X0,X1,ya,yb)
        else:
            a,c=max(ya,Y0),yb
            strip(X0,hx0,a,c);strip(hx1,X1,a,c)
            if a<hy0:strip(hx0,hx1,a,hy0)
            if c>hy1:strip(hx0,hx1,hy1,c)
    b.box(X0,X1,Y0,Y1,0,h-.002,'seat_beam','tb')
    if lod>0:
        for a,c,d,e in((hx0-.04,hx1+.04,hy0-.04,hy0+.02),(hx0-.04,hx1+.04,hy1-.02,hy1+.04),(hx0-.04,hx0+.02,hy0+.02,hy1-.02),(hx1-.02,hx1+.04,hy0+.02,hy1-.02)):b.box(a,c,d,e,h-.06,h+.05,HONEY,'b')
    b.face([(hx0,hy0,.03),(hx1,hy0,.03),(hx1,hy1,.03),(hx0,hy1,.03)],'soil')
    T=h+.43;st='seat_stoneblue'
    _woodbox(b,-3.25,-.95,1.60,2.12,T,HONEY,.10,z0=h)                      # back left, long timber box
    cbox(b,-.94,1.05,1.50,2.12,h,T,st)                                     # long stone
    _woodbox(b,.0,1.75,2.30,2.75,T+.10,HONEY,.10,z0=0)                      # higher box behind
    _woodbox(b,1.06,2.10,1.15,2.12,T,HONEY,.10,z0=h);cbox(b,2.11,3.24,.75,1.42,h,T,st);return finish(b)
def _pathseat(b,P,w,z0,z1,m,sw=.095,under=0,o0=None,back=True):
    """timber seat with upright boards on both sides and cross boards on top"""
    st=sw if LV>1 else sw*3 if LV else 1.15
    Q,L=resample(P,st);o0=w/2 if o0 is None else o0
    if LV>0:
        cells(b,Q,o0,o0-w,z1,.03,.010 if LV>1 else .014,m,1,1 if back else 0,z0);solid(b,Q,o0-.03,o0-w+.03,z0,z1-.03,'seat_beam',False,'t')
        solid(b,Q,o0-.012,o0-w+.012,z1-.031,z1-.028,'seat_beam',False,'sn')
    else:solid(b,Q,o0,o0-w,z0,z1,m,False)
    k=SIZE.get(m,1)
    return Q
def _cap(b,p,o0,o1,z0,z1,m,end):
    a,c=off(p,o0),off(p,o1);n=max(1,round(abs(o0-o1)/.095)) if LV>1 else 1
    if LV>0:
        e=.004*(1 if not end else -1);A,C=(a[0]+p[2]*e,a[1]+p[3]*e),(c[0]+p[2]*e,c[1]+p[3]*e);F=[(*C,z0),(*A,z0),(*A,z1-.002),(*C,z1-.002)];b.face(F if not end else F[::-1],'seat_beam')
    for i in range(n):
        s=[(a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t) for t in((i+.05)/n,(i+.95)/n)];F=[(*s[1],z0),(*s[0],z0),(*s[0],z1),(*s[1],z1)];r=R.randrange(8);uv=[(0,(r+.94)/8),(0,(r+.06)/8),(.2,(r+.06)/8),(.2,(r+.94)/8)]
        b.face(F if not end else F[::-1],m,uv if not end else uv[::-1])
def seat_curved_twostep(lod):
    """主楼 west garden (type P): stepped timber seat, 5 m, one rounded end; lower step 0.42, upper 0.74, upright boards"""
    b=new('seat_curved_twostep',lod);k=8
    q=lambda cx,cy,r_:[(cx-r_*math.cos(a*math.pi/12),cy-r_*math.sin(a*math.pi/12)) for a in range(7)]
    lo=[(-2.42,.80)]+q(-1.75,.35,.67)+spline([(-1.75,-.32),(-.6,-.33),(.6,-.24),(2.55,.04)],k)[1:];hi=[(-1.67,1.15)]+q(-1.10,.86,.57)+spline([(-1.10,.29),(-.2,.29),(.7,.35),(1.62,.47)],k)[1:]
    for P,w,z,o in((lo,.62,.42,0),(hi,.50,.74,0)):Q=_pathseat(b,P,w,0,z,HONEY,.10,o0=o,back=True);_cap(b,Q[0],o,o-w,0,z,HONEY,0);_cap(b,Q[-1],o,o-w,0,z,HONEY,1)
    return finish(b)
def seat_wave(lod):
    """主楼 east garden (type Q): two parallel dark-red varnished ribbons of upright boards, 11 m, swinging in an S; the rear one a little higher"""
    b=new('seat_wave',lod);k=8
    lo=spline([(-5.6,1.05),(-4.2,1.18),(-3.0,1.05),(-2.25,.55),(-1.75,-.10),(-.95,-.55),(.2,-.62),(1.8,-.42),(3.6,-.18),(5.4,.0)],k);hi=spline([(-4.7,1.78),(-3.4,1.78),(-2.4,1.62),(-1.72,1.12),(-1.15,.42),(-.35,.06),(.7,.06),(2.0,.24),(3.4,.42)],k)
    for P,w,z in((lo,.46,.45),(hi,.52,.60)):Q=_pathseat(b,P,w,0,z,CHERRY,.095);_cap(b,Q[0],w/2,-w/2,0,z,CHERRY,0);_cap(b,Q[-1],w/2,-w/2,0,z,CHERRY,1)
    return finish(b)
def seat_wood_ring(lod):
    """主楼 east garden (type Q): open C round a tree (origin), inner diameter 3.1 m, opening to -y, both ends swelling into round heads"""
    b=new('seat_wood_ring',lod);m=CHERRY;H=.45;r=1.86;hw=.30;ae=math.radians(38);N=48 if lod>1 else 20 if lod else 9
    # outline of the C (outer side first, CCW), widening towards the ends
    def W(t):e=max(0,1-min(t,1-t)/.16);return hw+.13*e*e*(3-2*e)
    A=[(-math.pi/2+ae+(2*math.pi-2*ae)*i/N,i/N) for i in range(N+1)]
    outer=[((r+W(t))*math.cos(a),(r+W(t))*math.sin(a)) for a,t in A];inner=[((r-W(t))*math.cos(a),(r-W(t))*math.sin(a)) for a,t in A]
    def head(a,s,w):   # half round cap
        c=V((r*math.cos(a),r*math.sin(a)));o=V((math.cos(a),math.sin(a)));t=V((-math.sin(a),math.cos(a)))*s;n=9 if lod>1 else 4 if lod else 2;return [tuple(c+o*w*math.cos(math.pi*i/n)+t*w*.95*math.sin(math.pi*i/n)) for i in range(1,n)]
    ring=outer+head(A[-1][0],1,W(1))+inner[::-1]+head(A[0][0],-1,W(0))[::-1]
    S=[0]
    for p,q in zip(ring,ring[1:]+ring[:1]):S.append(S[-1]+math.dist(p,q))
    if lod>0:   # upright boards all round
        n=round(S[-1]/(.095 if lod>1 else .26));cl=ring+[ring[0]];pt=[];j=0
        def at(s):
            j=max(i for i in range(len(ring)) if S[i]<=s+1e-9);t=(s-S[j])/(S[j+1]-S[j]);return (cl[j][0]+(cl[j+1][0]-cl[j][0])*t,cl[j][1]+(cl[j+1][1]-cl[j][1])*t)
        for i in range(n):
            p,q=at(S[-1]*(i+.05)/n),at(S[-1]*(i+.95)/n);rw=R.randrange(8);u=R.random();v0,v1=(rw+.06)/8,(rw+.94)/8;b.face([(*p,0),(*q,0),(*q,H-.03),(*p,H-.03)],m,[(u,v0),(u,v1),(u+.21,v1),(u+.21,v0)])
        b.prism([(x*1.0,y*1.0) for x,y in _inset(ring,.012 if lod>1 else .055)],0,H-.029,'seat_beam',top=False)
        b.prism(ring,H-.03,H,m,top=False)
    else:
        for i,(p,q) in enumerate(zip(ring,ring[1:]+ring[:1])):b.face([(*p,0),(*q,0),(*q,H),(*p,H)],m,[(0,S[i]/.8),(0,S[i+1]/.8),(H/2,S[i+1]/.8),(H/2,S[i]/.8)])
    # top: radial boards
    for i in range(N):
        o0,o1,i1,i0=outer[i],outer[i+1],inner[i+1],inner[i];rows=4 if lod>1 else 1
        for k in range(rows):
            f=lambda p,q,t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t);t0,t1=k/rows,(k+1)/rows;rw=R.randrange(8);u=R.random();v0,v1=(rw+.0)/8,(rw+1)/8;l=W(0)/rows;b.face([(*f(o0,i0,t0),H),(*f(o1,i1,t0),H),(*f(o1,i1,t1),H),(*f(o0,i0,t1),H)],m,[(u,v0),(u,v1),(u+l,v1),(u+l,v0)])
    for a,s,w,O,I in((A[-1][0],1,W(1),outer[-1],inner[-1]),(A[0][0],-1,W(0),outer[0],inner[0])):
        P=[O]+head(a,s,w)+[I];P=P if s>0 else P[::-1];o=V((math.cos(a),math.sin(a)));b.face([(*p,H) for p in P],m,[((p[0]*o.x+p[1]*o.y)/2,(-p[0]*o.y+p[1]*o.x)/.8) for p in P])
    return finish(b)
def _inset(P,d):
    out=[];n=len(P)
    for i in range(n):
        a,c=P[i-1],P[(i+1)%n];l=max(math.dist(a,c),1e-9);out.append((P[i][0]-(c[1]-a[1])/l*d,P[i][1]+(c[0]-a[0])/l*d))
    return out
# ---------------------------------------------------------------- slat benches on paired steel posts, 世纪林 bench, 观荷台
def seat_steel_slats(lod,L=1.5,name='seat_steel_slats'):
    """情人坡 pergola bench: four chunky slats, backless, on two paired steel posts with flat feet"""
    b=new(name,lod);_slats4(b,L,.42,.44,.055,4,HONEY if name=='seat_steel_slats' else BROWN,.016)
    for x in(-L/2+.30,L/2-.30):
        if lod>0:_leg2(b,x,0,.385,90,.052,foot=.40)
        else:tube(b,x,0,0,.385,.07,'seat_steel')
    return finish(b)
def seat_steel_slats_short(lod):
    """紫荆雕塑苑: the same bench, 1.2 m"""
    return seat_steel_slats(lod,1.2,'seat_steel_slats_short')
def seat_frame_slats(lod):
    """世纪林: backless bench, five long orange-brown slats in a black flat-steel portal frame"""
    b=new('seat_frame_slats',lod);L=1.8;m='seat_steel';_slats4(b,L-.03,.42,.45,.04,5,HONEY,.010)
    for s in(-1,1):
        x=s*(L/2-.005)
        for y in(-.19,.19):b.box(x-.006,x+.006,y-.03,y+.03,0,.40,m,'bt')
        b.box(x-.006,x+.006,-.22,.22,.40,.458,m,'')
        if lod>0:b.box(x-.006,x+.006,-.16,.16,.0,.012,m,'b')
    for y in(-.19,.19):b.box(-L/2+.01,L/2-.01,y-.015,y+.015,.378,.4095,m,'we')
    return finish(b)
_glyph={}
def glyphs(b,chars,h,m,x,z,y,font='/System/Library/Fonts/Supplemental/Arial Unicode.ttf'):
    """upright flat lettering facing -y, one column from the top"""
    for i,ch in enumerate(chars):
        if ch not in _glyph:
            c=bpy.data.curves.new('t','FONT');c.body=ch;c.font=bpy.data.fonts.load(font,check_existing=True);c.size=1;c.align_x='CENTER';c.resolution_u=2;o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update()
            me=bpy.data.meshes.new_from_object(o);_glyph[ch]=[[tuple(me.vertices[v].co) for v in p.vertices] for p in me.polygons];bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
        for f in _glyph[ch]:b.face([(x+p[0]*h,y,z-i*h*1.12+p[1]*h) for p in f],m)
def seat_guanhe(lod):
    """观荷台, class of 1937: green marble cube 0.62 m with bevelled top and two granite slab benches at right angles (to +x and to +y)"""
    b=new('seat_guanhe',lod);m='seat_marblegreen';h=.31;z0,z1=.07,.62;g='seat_granite';b.box(-h+.07,h-.07,-h+.07,h-.07,0,z0,g,'bt' if lod else 'bt')
    b.prism([(-h,-h),(h,-h),(h,h),(-h,h)],z0,z1-.02,m,top=False,bottom=lod>0)
    o=[(-h,-h),(h,-h),(h,h),(-h,h)];i=[(p[0]*.55,p[1]*.55) for p in o]
    for k in range(4):
        p,q,u,v=o[k],o[(k+1)%4],i[k],i[(k+1)%4];b.face([(*p,z1-.02),(*q,z1-.02),(*v,z1+.015),(*u,z1+.015)],m)
        if lod>0:b.face([(*v,z1+.005),(*u,z1+.005),(*u,z1+.015),(*v,z1+.015)],m)
        if lod>1:b.box(0,0,0,0,0,0,m) if 0 else None
    b.face([(*p,z1+(.005 if lod else .015)) for p in i],m)
    if lod>1:
        glyphs(b,'一九三七',.062,'seat_green',.13,.44,-h-.0012);glyphs(b,'級校友立',.062,'seat_green',.03,.40,-h-.0012)
        b.box(-.045,-.041,-h-.0014,-h,z0,z1-.02,'seat_post','nbt')   # joint between two slabs
    for r,s in((0,1),(90,-1)):
        with b.at(0,0,0,r):
            y=-.02*s;b.push(Matrix.Translation((0,y,0)));cbox(b,h+.005,h+1.12,-.17,.17,.32,.445,g,.007)
            for x in(h+.24,h+.86):b.box(x-.085,x+.085,-.11,.11,0,.32,g,'bt')
            b.pop()
    return finish(b)
# ---------------------------------------------------------------- bins
def bin_twin(lod):
    """紫荆 W楼 courtyard: two sorting boxes side by side, left 其他垃圾, right blue 可回收物; poster on the left side"""
    b=new('bin_twin',lod);w=.44;d=.44;H=1.02
    for s,k,kb in((-1,'twin_l','s_brown'),(1,'twin_r','s_lid')):
        xa,xb=(-w-.012,-.012) if s<0 else(.012,w+.012);ya,yb=-d/2,d/2;zf=.93
        label(b,[(xa,ya,.02),(xb,ya,.02),(xb,ya,zf),(xa,ya,zf)],k)
        P=[(ya,zf),(ya+.05,zf+.05),(ya+.16,H),(yb-.06,H),(yb,zf+.03)] if lod>0 else [(ya,zf),(ya+.14,H),(yb,zf+.03)]
        for p,q in zip(P,P[1:]):sw(b,[(xa,p[0],p[1]),(xb,p[0],p[1]),(xb,q[0],q[1]),(xa,q[0],q[1])],'s_lid')
        sw(b,[(xb,yb,.02),(xa,yb,.02),(xa,yb,zf+.03),(xb,yb,zf+.03)],kb)
        S=[(ya,.02),(yb,.02)]+[p for p in P[::-1]]
        sw(b,[(xb,y,z) for y,z in S],kb)
        sw(b,[(xa,y,z) for y,z in S][::-1],kb)
        if lod>0:
            x=(xa+xb)/2;y=ya-.003
            if s<0:
                swbox(b,x-.165,x+.165,y-.002,y+.002,.655,.835,'s_cab','nb') if 0 else sw(b,[(x-.165,y,.665),(x+.165,y,.665),(x+.165,y,.845),(x-.165,y,.845)],'s_black');sw(b,[(x-.155,y-.012,.690),(x+.09,y-.012,.690),(x+.09,y-.012,.835),(x-.155,y-.012,.835)],'s_cream');sw(b,[(x-.20,y,.77),(x-.172,y,.77),(x-.172,y,.83),(x-.20,y,.83)],'s_wred')
            else:   # round hole with a cross-shaped widening
                n=24 if lod>1 else 8;sw(b,[(x+(.078+(.028 if i%(n//4)==0 else 0))*math.cos(2*math.pi*i/n),y,.775+(.078+(.028 if i%(n//4)==0 else 0))*math.sin(2*math.pi*i/n)) for i in range(n)],'s_black')
            if lod>1:   # steel edging and door line
                for q in(xa,xb):swbox(b,q-.006,q+.006,ya-.006,ya+.004,.02,zf,'s_lid')
                swbox(b,xa+.006,xb-.006,ya-.005,ya,.63,.636,'s_black');swbox(b,xa+.03,xb-.03,ya+.03,yb-.03,0,.02,'s_black')
    x=-w-.0145;label(b,[(x,d/2-.02,.08),(x,-d/2+.02,.08),(x,-d/2+.02,.93),(x,d/2-.02,.93)],'poster');return finish(b)
def bin_green(lod):
    """情人坡憩园: bright green plastic box on a slightly narrower foot, projecting rim, pitched lid with two flaps"""
    b=new('bin_green',lod);k='s_bin'
    def ring(P):return [[(sx*x,sy*y,z) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for x,y,z in P]
    L=ring([(.245,.20,0),(.275,.23,.72),(.305,.26,.722),(.31,.265,.775)] if lod>0 else [(.245,.20,0),(.30,.25,.775)])
    for a,c in zip(L,L[1:]):
        for i in range(4):sw(b,[a[i],a[(i+1)%4],c[(i+1)%4],c[i]],k)
    x,y=.31,.265;zr=1.0;ry=.09
    F=[(-x,-y,.775),(x,-y,.775),(x-.03,ry,zr),(-x+.03,ry,zr)];sw(b,F,k);G=[(x,y,.775),(-x,y,.775),(-x+.03,ry,zr),(x-.03,ry,zr)];sw(b,G,k);sw(b,[(x,-y,.775),(x,y,.775),(x-.03,ry,zr)],k);sw(b,[(-x,y,.775),(-x,-y,.775),(-x+.03,ry,zr)],k)
    if lod>0:
        for s in(-1,1):
            f=lambda u,v,h:tuple(V((s*.145+u,-y+(y+ry)*v,.775+(zr-.775)*v))+V((0,-.535,.845))*h);q=lambda a,c,d,e,h:[f(a,d,h),f(c,d,h),f(c,e,h),f(a,e,h)]
            for a,c,d,e in((-.115,.115,.16,.22),(-.115,.115,.78,.84),(-.115,-.09,.22,.78),(.09,.115,.22,.78)):
                sw(b,q(a,c,d,e,.012),'s_bin')
                if lod>1:sw(b,[f(a,d,0),f(c,d,0),f(c,d,.012),f(a,d,.012)],k)
            sw(b,q(-.09,.09,.22,.78,.003),'s_bin2')
    return finish(b)
def bin_wood(lod):
    """绿园 pavilion: brown timber box with a hipped cap on four short posts"""
    b=new('bin_wood',lod);m=BROWN;h=.20;H=.70;f='seat_rust'
    if lod>0:
        b.box(-h+.012,h-.012,-h+.012,h-.012,.05,H-.02,'seat_beam','b')
        n=5 if lod>1 else 3;w=(2*h-.05)/n
        for i in range(4):
            with b.at(0,0,0,90*i):
                for k in range(n):board(b,(-h+.025+(k+.5)*w,-h,.06),(0,0,1),(-1,0,0),H-.06,w-.006,.014,RED,c=0,ends=False,bottom=False)
                b.box(-h-.008,h+.008,-h-.008,-h+.004,.13,.16,f,'n');b.box(-h-.008,h+.008,-h-.008,-h+.004,H-.05,H-.01,f,'n');tube(b,-h+.012,-h+.012,0,.90,.030,f)
        b.fill([(-h,-h,H-.001),(h,-h,H-.001),(h,h,H-.001),(-h,h,H-.001)],f,[[(-.13,-.13,H-.001),(.13,-.13,H-.001),(.13,.13,H-.001),(-.13,.13,H-.001)]]);b.face([(-.13,-.13,H-.012),(.13,-.13,H-.012),(.13,.13,H-.012),(-.13,.13,H-.012)],'seat_rubber')
    else:
        b.box(-h,h,-h,h,0,H,f,'bsnwe')
        for i in range(4):
            with b.at(0,0,0,90*i):b.face([(-h,-h,0),(h,-h,0),(h,-h,H),(-h,-h,H)],RED,[(0,0),(0,.5),(H/2,.5),(H/2,0)])
        [tube(b,x,y,H,.9,.03,f) for x,y in((-.18,-.18),(.18,.18))]
    o=.27;z=.90;t=.05;P=[(-o,-o),(o,-o),(o,o),(-o,o)];b.prism(P,z,z+.02,f,top=False,bottom=True)
    for i in range(4):p,q=P[i],P[(i+1)%4];u,v=[(a*t/o,c*t/o) for a,c in(p,q)];b.face([(*p,z+.02),(*q,z+.02),(*v,z+.115),(*u,z+.115)],f)
    b.box(-t,t,-t,t,z+.115,z+.13,f,'b');return finish(b)
def bin_cabinet(lod):
    """lawn road, 2015 (probably a double litter bin): dark green cabinet, arched pale outline on both faces, small overhanging top, stepped foot"""
    b=new('bin_cabinet',lod);w,d,H=.21,.24,1.0;k='s_cab'
    n=10 if lod>1 else 4 if lod else 2
    def out(o,zb):return [(-w+o,zb),(w-o,zb)]+[((w-o)*math.cos(math.pi*i/n),H-.09-o*.0+(.13-o*.6)*math.sin(math.pi*i/n)) for i in range(n+1)]
    for s in(1,-1):
        with b.at(0,0,0,0 if s>0 else 180):
            A=out(0,.10);y=-d;b.face([(x,y,z) for x,z in A],'seat_atlas',[at_uv(k)]*len(A))
            if lod>0:
                for o,c,e in((.026,'s_cream',.0015),(.036,k,.003)):Q=out(o,.10+o);b.face([(x,y-e,z) for x,z in Q],'seat_atlas',[at_uv(c)]*len(Q))
            for p,q in list(zip(A,A[1:]+A[:1]))[1:]:
                sw(b,[(p[0],y,p[1]),(p[0],0,p[1]),(q[0],0,q[1]),(q[0],y,q[1])],k)
    swbox(b,-w-.05,w+.05,-d+.07,d-.07,.10,.86,'s_cream');swbox(b,-w-.09,w+.09,-d+.05,d-.05,.86,.93,k,'')
    swbox(b,-w-.03,w+.03,-d-.03,d+.03,.05,.10,k);swbox(b,-w-.06,w+.06,-d-.05,d+.05,0,.05,k);
    if lod>0:swbox(b,-w-.04,w+.04,-d+.08,d-.08,.93,.99,k)
    return finish(b)
def _wheelie(col):
    def f(lod):
        name='bin_wheelie_'+col;b=new(name,lod);k='s_w'+col;hb,hd,ht=.215,.245,.29;hd2=.35;Z=.98;zt=.98
        def rnd(w,d,r,z,yo=0):
            n=3 if lod>1 else 0;P=[]
            if not n:return [(w,-d+yo,z),(w,d+yo,z),(-w,d+yo,z),(-w,-d+yo,z)]
            for cx,cy,a in((w-r,-d+r,-90),(w-r,d-r,0),(-w+r,d-r,90),(-w+r,-d+r,180)):P+=[(cx+r*math.cos(math.radians(a+90*i/n)),cy+r*math.sin(math.radians(a+90*i/n))+yo,z) for i in range(n+1)]
            return P
        def loft(A,C,kk=k,sm=True):
            for i in range(len(A)):sw(b,[A[i],A[(i+1)%len(A)],C[(i+1)%len(A)],C[i]],kk,sm and lod>1)
        fr=lambda z:-(hd+(.31-hd)*z/Z)   # y of the front face at height z
        A=rnd(hb,hd,.045,.30);C=rnd(.262,.305,.05,Z-.06);loft(rnd(hb+.0,hd,.045,.30) if 0 else A,C)
        # lower part goes on tapering; foot-pedal recess in the front
        if lod>0:
            q=.095;A0=rnd(.194,.218,.045,0);z=.30;n=len(A);F=lambda x,z:(x,-.218-.027*z/.30,z)
            for i in range(n-1):sw(b,[A0[i],A0[i+1],A[i+1],A[i]],k,lod>1)
            for a0,a1,x0,x1 in((-q,A0[-1][0],-q,A[-1][0]),(A0[0][0],q,A[0][0],q)):sw(b,[F(min(a0,a1),0),F(max(a0,a1),0),F(max(x0,x1),z),F(min(x0,x1),z)],k)
            sw(b,[F(-q,.21),F(q,.21),F(q,z),F(-q,z)],k);yr=-.02;h=.21
            sw(b,[(q,yr,0),F(q,0),F(q,h),(q,yr,h)],k);sw(b,[F(-q,0),(-q,yr,0),(-q,yr,h),F(-q,h)],k);sw(b,[(-q,yr,0),(q,yr,0),(q,yr,h),(-q,yr,h)],'s_black');sw(b,[(-q,yr,h),(q,yr,h),F(q,h),F(-q,h)],'s_black')
            swbox(b,-.075,.075,-.205,-.05,.035,.055,'s_black','')
        else:
            q=rnd(hb,hd,.0,0);loft(q,A)
        # rim, lid, hinge handle
        loft(C,rnd(.29,.335,.05,Z-.055));loft(rnd(.29,.335,.05,Z-.055),rnd(.29,.335,.05,Z))
        r1=rnd(.30,.355,.05,Z+.004,-.005);r2=rnd(.30,.355,.05,Z+.045,-.005);r3=rnd(.235,.27,.05,Z+.085,-.005)
        if lod>0:sw(b,rnd(.30,.355,.05,Z+.004,-.005)[::-1],k)
        loft(r1,r2);loft(r2,r3);sw(b,r3,k)
        if lod>0:
            swbox(b,-.11,.11,-.255,-.215,Z+.083,Z+.108,k);swbox(b,-.13,-.11,-.29,-.215,Z+.065,Z+.108,k);swbox(b,.11,.13,-.29,-.215,Z+.065,Z+.108,k)
            for s in(-1,1):swbox(b,s*.20-.02,s*.20+.02,.33,.40,Z-.03,Z+.03,k)
            b.push(Matrix.Translation((-.22,.395,Z))@Matrix.Rotation(math.pi/2,4,'Y'));b.lathe([(0,0),(.014,0),(.014,.44),(0,.44)],'seat_rubber',8 if lod>1 else 4);b.pop()
            n=20 if lod>1 else 8
            for s in(-1,1):
                b.push(Matrix.Translation((s*.262-.024,.255,.10))@Matrix.Rotation(math.pi/2,4,'Y'));b.lathe([(0,0),(.055,.0),(.085,.002),(.10,.010),(.10,.038),(.085,.046),(.055,.048),(0,.048)] if lod>1 else [(0,0),(.10,0),(.10,.048),(0,.048)],'seat_rubber',n);b.pop()
            f1=lambda x,z,e=.003:(x,-(.245+(.305-.245)*(z-.30)/(Z-.36))-e,z)
            if lod>1:   # stiffening ribs beside the label field
                for s in(-1,1):
                    for x in(.165,.195):sw(b,[f1(s*x-.004,.32,.005),f1(s*x+.004,.32,.005),f1(s*x+.004,.88,.005),f1(s*x-.004,.88,.005)],k)
            label(b,[f1(-.13,.46),f1(.13,.46),f1(.13,.82),f1(-.13,.82)],'w'+col)
        else:label(b,[(-.13,-.265,.46),(.13,-.265,.46),(.13,-.300,.82),(-.13,-.300,.82)],'w'+col)
        return finish(b)
    f.__doc__='wheeled 240 l bin with foot pedal, '+col+' (sorting colours since May 2020)';return f
def bin_kiosk(lod):
    """staff housing, 2019: purple steel collection cabinet 4.6 x 1.1 x 2.55, doors three grey, one light green, one blue, slot row above, roof leaning forward"""
    b=new('bin_kiosk',lod);X=2.3;yb=.55;yf=-.25;zd=1.72;zf=2.02;zt=2.55;p='s_purple';q='s_plum'
    # side cheeks: slanting front edge, a dark sunk panel
    for s in(-1,1):
        P=[(yb,0),(yb,2.15),(-.80,zt),(yf-.30,1.6),(yf-.30,0)];P=[(yf-.12,0),(yb,0),(yb,2.12),(-.85,zt),(yf-.12,2.0)]
        for x,o in((s*X,1),(s*(X-.05),-1)):F=[(x,y,z) for y,z in P];sw(b,F if s*o>0 else F[::-1],p)
        F=[(yf-.12,0),(yf-.12,2.0),(-.85,zt)]
        for a,c in zip(F,F[1:]):
            G=[(s*X,a[0],a[1]),(s*(X-.05),a[0],a[1]),(s*(X-.05),c[0],c[1]),(s*X,c[0],c[1])];sw(b,G if s<0 else G[::-1],p)
        if lod>0:
            for ya,yc in((.0,.17),(.30,.44)):F=[(s*(X+.002),ya,.02),(s*(X+.002),yc,.02),(s*(X+.002),yc,2.05),(s*(X+.002),ya,2.10)];sw(b,F if s>0 else F[::-1],q)
    sw(b,[(-X,-.85,zt),(X,-.85,zt),(X,yb+.02,2.12),(-X,yb+.02,2.12)],p);sw(b,[(-X+.05,yf,zf),(X-.05,yf,zf),(X-.05,-.85,zt-.02),(-X+.05,-.85,zt-.02)],q);sw(b,[(-X,-.85,zt-.05),(X,-.85,zt-.05),(X,-.85,zt),(-X,-.85,zt)],p);sw(b,[(X,yb,0),(-X,yb,0),(-X,yb,2.12),(X,yb,2.12)],p)
    x0,x1=-X+.05,X-.05
    if lod>0:sw(b,[(x0,yf,0),(x1,yf,0),(x1,yf,zf),(x0,yf,zf)],q);sw(b,[(x0,yf-.004,zd+.02),(x1,yf-.004,zd+.02),(x1,yf-.004,zf-.02),(x0,yf-.004,zf-.02)],q)
    else:sw(b,[(x0,yf,zd),(x1,yf,zd),(x1,yf,zf),(x0,yf,zf)],q)
    W=[('kgrey','s_kgrey',.70)]*3+[('kgreen','s_kgreen',1.10),('kblue','s_kblue',1.30)];x=x0;g=.022 if lod else 0
    for lb,k,w in W:
        a,c=x+g,x+w-g;x+=w;y=yf-(.012 if lod else 0)
        if lod>0:swbox(b,a,c,y,yf,.10,1.22,k,'n');swbox(b,a,c,y,yf,1.26,zd,k,'n')
        else:sw(b,[(a,y,0),(c,y,0),(c,y,zd),(a,y,zd)],k)
        m=(a+c)/2;lw=min(.42,(c-a)*.62)/2
        if lod>0:
            y-=.002;label(b,[(m-lw,y,.62),(m+lw,y,.62),(m+lw,y,.62+lw*2*1.15),(m-lw,y,.62+lw*2*1.15)],lb);sw(b,[(m-lw*.9,y,1.36),(m+lw*.9,y,1.36),(m+lw*.9,y,1.62),(m-lw*.9,y,1.62)],'s_black' if lb=='kblue' else 's_dark' if lb=='kgrey' else 's_bin');swbox(b,a+.05,a+.075,y-.014,y,.55,.70,'s_black')
    if lod>0:swbox(b,-X+.04,X-.04,yf-.03,yb-.02,0,.08,'s_dark','bt')
    return finish(b)
# ---------------------------------------------------------------- 情人坡: parapet seat and pergola
def seat_brick_parapet(lod):
    """情人坡憩园: 3.6 m of the grey-brick parapet with two staggered rows of square holes and a continuous board seat on a brick base in front"""
    b=new('seat_brick_parapet',lod);m='seat_brickgrey';L=1.8;Y0,Y1=.05,.29
    b.box(-L,L,-.36,Y0,0,.38,m,'bnt' if lod else 'bnt');k=3 if lod>1 else 1
    for i in range(k):
        for j in range(3):board(b,(-L+2*L*i/k+.002,-.38+.07+j*.147,.44),(1,0,0),(0,1,0),2*L/k-.004,.137,.055,BROWN,bottom=False,ends=lod>0)
    b.box(-L,L,Y0-.001,Y1,.0,.56,m,'bt');b.box(-L-.0,L+.0,Y0-.03,Y1+.03,.90,.96,'seat_granite','' if lod else 'b')
    hs=.12;P=.36;n=round(2*L/P)
    if lod<2:
        b.box(-L,L,Y0,Y1,.56,.90,m,'bt')
        for i in range(n if lod else 0):
            for z,o in((.60,.09),(.75,.27)):
                for y,s in((Y0-.002,1),(Y1+.002,-1)):x=-L+i*P+o;F=[(x-.06,y,z),(x+.06,y,z),(x+.06,y,z+.11),(x-.06,y,z+.11)];b.face(F if s>0 else F[::-1],'seat_rubber')
    else:
        H=[]
        for i in range(n):
            for z,o in((.60,.09),(.75,.27)):x=-L+i*P+o;H.append([(x-.06,z),(x+.06,z),(x+.06,z+.11),(x-.06,z+.11)])
        b.xz([(-L,.56),(L,.56),(L,.90),(-L,.90)],Y0,Y1,m,holes=H)
    return finish(b)
def pergola_qingrenpo(lod):
    """情人坡 pergola (photo Feb 2021): 4 bays of 3.9 m along x, two rows of raked grey-brick piers on pink granite plinths, dark beams and rafters, old wisteria stems, leaves on top, two slat benches per bay in both rows, granite kerbs.
    -y is the lawn side.  Set PERGOLA_BARE=1 for the leafless winter state."""
    import kit as _k
    b=new('pergola_qingrenpo',lod);nb=4;bay=3.9;W=2.7;X0=-nb*bay/2;m='seat_brickgrey';pk='seat_granitepink';T=2.62;h=.33;hp=.37;zp=.55
    xs=[X0+i*bay for i in range(nb+1)]
    for sy in(-1,1):
        y=sy*W/2
        if lod>0:b.box(X0-.55,-X0+.55,y-.42,y+.42,0,.035,'seat_granitewarm','b')
        for x in xs:
            cbox(b,x-hp,x+hp,y-hp,y+hp,0,zp,pk,.01) if lod>0 else b.box(x-hp,x+hp,y-hp,y+hp,0,zp,pk,'bt')
            if lod>1:   # single courses, joints raked back, every course slightly out of line
                ch=.066;n=int((T-.09-zp)/ch);k=.96;b.box(x-h+.018,x+h-.018,y-h+.018,y+h-.018,zp,T-.08,'seat_beam','bt')
                for j in range(n):
                    z=zp+j*ch;o=h-R.uniform(0,.012);dx,dy=R.uniform(-.004,.004),R.uniform(-.004,.004);half=(j%2)*.12
                    for q in range(4):
                        with b.at(x+dx,y+dy,0,90*q):
                            a=[-o,-o+.12+half,-o+.36+half,o] if half==0 else [-o,-o+.24,-o+.48,o]
                            for c0,c1 in zip(a,a[1:]):
                                u=R.randrange(4)*.24+.01;v=(R.randrange(16)*.06+.008)/k;g=.005;F=[(c0+(g if c0>-o else 0),-o,z+.006),(c1-(g if c1<o else 0),-o,z+.006),(c1-(g if c1<o else 0),-o,z+ch-.006),(c0+(g if c0>-o else 0),-o,z+ch-.006)];w=min(.21,c1-c0);b.face(F,m,[(u/k,v),((u+w)/k,v),((u+w)/k,v+.046),(u/k,v+.046)])
                    for zz,fl in((z+.006,1),(z+ch-.006,0)):F=[(x+dx-o,y+dy-o,zz),(x+dx+o,y+dy-o,zz),(x+dx+o,y+dy+o,zz),(x+dx-o,y+dy+o,zz)];b.face(F[::-1] if fl else F,'seat_stonep')
                b.box(x-h-.01,x+h+.01,y-h-.01,y+h+.01,T-.085,T,'seat_stonep','')
            else:b.box(x-h,x+h,y-h,y+h,zp,T,m,'bt')
        # beams on the piers
        for o in((-.16,.16) if lod>0 else(0,)):b.box(X0-.75,-X0+.75,y+o-.05,y+o+.05,T,T+.26,'seat_beam','' if lod else 'b')
        # benches: two in every bay, each beside a pier
        if lod>0:
            for i in range(nb):
                for s in(-1,1):
                    xm=xs[i]+bay/2+s*(bay/2-hp-.05-.70)
                    with b.at(xm,y,.035,0):
                        if lod>1:_slats4(b,1.36,.42,.44,.055,4,HONEY,.016);[_leg2(b,x,0,.385,90,.052,foot=.40) for x in(-.42,.42)]
                        else:b.box(-.68,.68,-.21,.21,.385,.44,HONEY,'');[tube(b,x,0,0,.385,.08,'seat_steel') for x in(-.42,.42)]
    zr=T+.26;n=round(nb*bay/(.60 if lod>1 else .78 if lod else 3.9));
    for i in range(n+1):
        x=X0-.5+(nb*bay+1)*i/n;b.box(x-.04,x+.04,-W/2-.75,W/2+.75,zr,zr+.17,'seat_beam','' if lod>0 else 'bt')
    if lod>1:
        for y in(-.55,.55):b.box(X0-.7,-X0+.7,y-.025,y+.025,zr+.17,zr+.22,'seat_beam','')
    # stems
    rr=random.Random(5);bk='bark' if lod>0 else 'bark'
    if lod>0:
        for i,x in enumerate(xs):
            for sy in(-1,1):
                if rr.random()<.25 and lod<2:continue
                y=sy*W/2;ns=3 if lod>1 else 1;a_=rr.uniform(0,6.28)
                for s in range(ns):
                    a=a_+s*2.1;P=[]
                    x0,y0=x-.12+.05*s*(lod>1),y+sy*(hp+.14)
                    for t in range(9 if lod>1 else 5):
                        z=t/(8 if lod>1 else 4)*(zr+.1);am=.10 if .3<z<2.4 else .04;P.append((x0+am*math.cos(a+z*3.1)+rr.uniform(-.03,.03)+.06*min(z,1),y0+am*math.sin(a+z*3.1),z))
                    e=rr.choice((-1,1));P+=[(x0+e*.5,y0-sy*.3,zr+.24),(x0+e*1.3,y0-sy*rr.uniform(.6,1.4),zr+.24)]
                    pipe(b,spline(P,4 if lod>1 else 1),.034-.006*s,bk,7 if lod>1 else 4,r2=.014)
        for i in range(48 if lod>1 else 6):   # tangle on the rafters
            x,y=rr.choice(xs)+rr.uniform(-.5,.5),rr.choice((-1,1))*(W/2+.1);a=rr.uniform(0,6.28);P=[(x,y,zr+.20)]
            for t in range(5):a+=rr.uniform(-1.1,1.1);x+=.42*math.cos(a);y+=.42*math.sin(a);x=max(X0-.7,min(-X0+.7,x));y=max(-W/2-.8,min(W/2+.8,y));P.append((x,y,zr+.20+rr.uniform(-.12,.14)))
            pipe(b,spline(P,2 if lod>1 else 1),rr.uniform(.010,.022),bk,5 if lod>1 else 3,r2=.006,cap=False)
    if not os.environ.get('PERGOLA_BARE'):
        cn='card_wisteria'
        try:
            import plants;plants.card_mat('wisteria')
        except Exception as e:print('no card material',e);cn='seat_green'
        if lod<1:
            x,y,z=-X0+.8,2.25,zr+.30;lf='seat_leaf';b.box(-x+.1,x-.1,-y+.15,y-.15,z-.12,z+.02,lf)
            for u0,u1,F in((0,9,[(-x,-y,z-.40),(x,-y,z-.40),(x,-y+.1,z+.12),(-x,-y+.1,z+.12)]),(0,9,[(x,y,z-.40),(-x,y,z-.40),(-x,y-.1,z+.12),(x,y-.1,z+.12)]),(0,2.5,[(x,-y,z-.40),(x,y,z-.40),(x-.1,y,z+.12),(x-.1,-y,z+.12)]),(0,2.5,[(-x,y,z-.40),(-x,-y,z-.40),(-x+.1,-y,z+.12),(-x+.1,y,z+.12)])):b.face(F,'card_wisteria',[(u0,.22),(u1,.22),(u1,.78),(u0,.78)])
            b.face([(-x,-y,z+.10),(x,-y,z+.10),(x,y,z+.10),(-x,y,z+.10)],'card_wisteria',[(0,0),(9,0),(9,2.5),(0,2.5)])
        else:
            for i in range(1650 if lod>1 else 330):
                x,y=rr.uniform(X0-.9,-X0+.9),rr.uniform(-W/2-.95,W/2+.95);z=zr+.22+rr.gauss(.10,.10);edge=abs(y)>W/2+.55 or abs(x)>-X0+.55
                if edge:z-=rr.uniform(0,.45)
                s=rr.uniform(.25,.37)*(1. if lod>1 else 1.9);nz=V((rr.gauss(0,.45),rr.gauss(0,.45)+(y*.5 if edge else 0),1)).normalized();t=nz.orthogonal().normalized();t.rotate(__import__('mathutils').Quaternion(nz,rr.uniform(0,6.28)));u=nz.cross(t);c=V((x,y,z));q0,q1=rr.choice((0,.5)),rr.choice((0,.5))
                F=[c-t*s-u*s,c+t*s-u*s,c+t*s+u*s,c-t*s+u*s];uv=[(q0,q1),(q0+.5,q1),(q0+.5,q1+.5),(q0,q1+.5)];b.face(F,cn,uv)
    o=finish(b);a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',[.74,.76,.74,1.]*len(o.data.vertices));return o
PLAIN['seat_leaf']=((.050,.095,.020),.7,0);PLAIN['seat_stonep']=((.105,.100,.090),.85,0)
ASSETS=dict(seat_gift_a=seat_gift_a,seat_gift_b=seat_gift_b,seat_gift_rail=seat_gift_rail,table_granite=table_granite,table_terrazzo=table_terrazzo,table_stone_round=table_stone_round,seat_guanhe=seat_guanhe,
  seat_curved_back=seat_curved_back,seat_curved_flat=seat_curved_flat,seat_curved_granite=seat_curved_granite,seat_corner_granite=seat_corner_granite,seat_tree_ring=seat_tree_ring,seat_planter_brick=seat_planter_brick,seat_brick_block=seat_brick_block,
  seat_granite_slab=seat_granite_slab,seat_granite_ends=seat_granite_ends,seat_granite_wall_l=seat_granite_wall_l,seat_granite_lid=seat_granite_lid,seat_drum=seat_drum,seat_timber_block=seat_timber_block,seat_deck_long=seat_deck_long,seat_curved_twostep=seat_curved_twostep,
  seat_wave=seat_wave,seat_wood_ring=seat_wood_ring,seat_steel_slats=seat_steel_slats,seat_steel_slats_short=seat_steel_slats_short,seat_frame_slats=seat_frame_slats,seat_brick_parapet=seat_brick_parapet,pergola_qingrenpo=pergola_qingrenpo,
  bin_twin=bin_twin,bin_green=bin_green,bin_wood=bin_wood,bin_cabinet=bin_cabinet,bin_kiosk=bin_kiosk,**{'bin_wheelie_'+c:_wheelie(c) for c in('blue','black','red','green')})
def build():
    """preview: A_ONLY=name,name (else everything), A_LOD=2|1|0; stands on y=0, 2 m gaps along x (A_GAP=20: origins every 20 m); prints face and triangle counts"""
    only=os.environ.get('A_ONLY');N=only.split(',') if only else list(ASSETS);lod=int(os.environ.get('A_LOD',2));x=None;O=[]
    for n in N:
        try:o=ASSETS[n](lod)
        except Exception:
            import traceback;print('FAILED',n);traceback.print_exc();continue
        X=[v.co.x for v in o.data.vertices];lo,hi=min(X),max(X)
        if x is None:x=0.
        else:x+=2-lo
        if os.environ.get('A_GAP'):x=len(O)*float(os.environ['A_GAP']);hi=0
        o.location.x=x;tr=sum(len(p.vertices)-2 for p in o.data.polygons);print(f'STAT {n} lod{lod} faces {len(o.data.polygons)} tris {tr} x {x:.1f} size {hi-lo:.2f} x {max(v.co.y for v in o.data.vertices)-min(v.co.y for v in o.data.vertices):.2f} x {max(v.co.z for v in o.data.vertices):.2f}',flush=True);x+=hi;O.append(o)
    return O
def cullcheck():
    """preview --fn cullcheck: faces seen from behind come out red (they vanish on the web)"""
    O=build();m=bpy.data.materials.new('cull');m.use_nodes=True;nt=m.node_tree;g=nt.nodes.new('ShaderNodeNewGeometry');x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=(.5,.5,.5,1);x.inputs[7].default_value=(1,0,0,1);b=nt.nodes['Principled BSDF']
    nt.links.new(g.outputs['Backfacing'],x.inputs[0]);nt.links.new(x.outputs[2],b.inputs['Base Color']);nt.links.new(x.outputs[2],b.inputs['Emission Color']);nt.links.new(g.outputs['Backfacing'],b.inputs['Emission Strength'])
    for o in O:
        for i,k in enumerate(o.data.materials):
            if k and not k.name.startswith('card'):o.data.materials[i]=m
