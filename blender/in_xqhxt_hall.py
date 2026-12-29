"""新清华学堂 观众厅 (New Tsinghua Hall, the large theatre). Facts, photos and what is inferred: research/in_xqhxt_hall.md
Written in the stage frame of the sheet: x across, d = metres from the proscenium line towards the rear, z from the stage floor; P() turns it into the room frame
(x, YD-d, z-ZD): y = 0 at the rear door of level 1, z = 0 on the floor there. Seats from plans 10-12, heights and ceiling lamps solved from photo 01 (lens 462 px, camera d=-2.25 z=1.0 pitch 25.5).
Textures: python blender/in_xqhxt_hall.py (numpy, PIL) writes tex/in_xqhxt_hall_* and ins_xqhxt_hall_exit.png"""
import sys,os
if __name__=='__main__':
    import numpy as np
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../tex/in_xqhxt_hall_');N=1024;rg=np.random.default_rng(5)
    def noise(fx,fy,o=4):
        """tileable noise, fx/fy = waves across the tile"""
        a=np.zeros((N,N));X,Y=np.meshgrid(np.arange(N)/N,np.arange(N)/N)
        for k in range(o):
            f=np.fft.fft2(rg.standard_normal((N,N)));u=np.abs(np.fft.fftfreq(N)*N);w=np.exp(-((u[None,:]/(fx*2**k))**2+(u[:,None]/(fy*2**k))**2));q=np.fft.ifft2(f*w).real;a+=q/q.std()*.6**k
        return a/a.std()
    def save(n,c,h,r,st=1.5):
        Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(T+n+'_c.jpg',quality=90)
        gx=(np.roll(h,-1,1)-np.roll(h,1,1))*st;gy=(np.roll(h,1,0)-np.roll(h,-1,0))*st;q=np.dstack([-gx,-gy,np.ones_like(h)]);q/=np.linalg.norm(q,axis=2)[:,:,None];Image.fromarray(((q*.5+.5)*255).astype('u1')).save(T+n+'_n.png')
        Image.fromarray((np.clip(r,0,1)*255).astype('u1')).save(T+n+'_r.jpg',quality=88)
    hexc=lambda s:np.array([int(s[i:i+2],16)/255 for i in(0,2,4)])
    def veneer(n,a,b,cols,rows,jw,dark,var):
        """panels of veneer, grain level, thin joints"""
        g=.5*noise(2,60)+.35*noise(1,170,2)+.3*noise(2,9);t=np.clip(.5+.19*g,0,1);c=hexc(a)*(1-t[...,None])+hexc(b)*t[...,None];h=np.zeros((N,N));w,q=N//cols,N//rows
        for j in range(rows):
            for i in range(cols):s=(slice(j*q,(j+1)*q),slice(i*w,(i+1)*w));k=1+var*rg.uniform(-1,1);c[s]=np.roll(c[s],rg.integers(0,q),0)*k*np.array([1,1+var*.25*rg.uniform(-1,1),1])
        if jw:
            for j in range(rows):c[(j*q)%N:(j*q)%N+jw]*=dark;h[j*q:j*q+jw]=-1
            for i in range(cols):c[:,i*w:i*w+jw]*=dark;h[:,i*w:i*w+jw]=-1
        save(n,c,h+g*.03,.42+.05*g+(h<0)*.3)
    veneer('wood','906634','C09052',2,4,2,.70,.022);veneer('dark','4C2816','693D24',1,1,0,1,0);veneer('honey','B08A58','D2AE7C',1,1,0,1,0)
    def boards(n,a,b,k,seam,wear,ro):
        g=.6*noise(1.5,90)+.4*noise(3,5);t=np.clip(.5+.18*g,0,1);c=hexc(a)*(1-t[...,None])+hexc(b)*t[...,None];h=np.zeros((N,N));w=N//k
        for j in range(k):
            s=slice(j*w,(j+1)*w);c[s]*=1+.07*rg.uniform(-1,1);x=rg.integers(0,N);c[s,x:x+2]*=seam;c[j*w:j*w+1]*=seam;h[j*w:j*w+1]=-.6
        if wear:
            q=noise(2,3,5);c=c*(1+.05*q[...,None]);l=noise(40,1,3);c=c*(1+.05*l[...,None])
        save(n,c,h,ro+.05*g)
    boards('floor','A27A48','BE955E',12,.7,0,.36);boards('stage','16343F','254A57',10,.78,1,.58)
    g=noise(140,140,2);k=noise(4,4);c=hexc('6E529C')*(1+.07*g+.03*k)[...,None];save('cloth',c,g*.25,np.full((N,N),.95))
    I=Image.new('RGBA',(512,192),(255,255,255,0));D=ImageDraw.Draw(I);f=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',88);D.text((150,44),'安全出口',font=f,fill=(240,255,245,255))
    D.ellipse((72,30,96,54),fill=(240,255,245,255))
    for p,q in(((84,58),(72,104)),((72,104),(94,132)),((94,132),(86,166)),((72,104),(52,132)),((52,132),(28,136)),((82,66),(110,84)),((80,66),(54,84))):D.line((p,q),fill=(240,255,245,255),width=13)
    I.save(T.replace('in_xq','ins_xq')+'exit.png')
    I=Image.new('RGBA',(1000,1000),(0,0,0,0));D=ImageDraw.Draw(I);f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',92)      # row numbers 1-25, 5 x 5 discs
    for i in range(25):x,y=i%5*200+100,i//5*200+100;D.ellipse((x-92,y-92,x+92,y+92),fill=(70,52,34,255));D.ellipse((x-82,y-82,x+82,y+82),fill=(206,184,138,255));D.text((x,y),str(i+1),font=f,fill=(38,28,22,255),anchor='mm')
    I.save(T.replace('in_xq','ins_xq')+'num.png');sys.exit()
from inkit import *
I_='in_xqhxt_hall_';WD,DK,HN,FL,SG,CL=[I_+n for n in('wood','dark','honey','floor','stage','cloth')]
kit.SIZE.update({WD:2.4,DK:2.,HN:1.4,FL:1.5,SG:2.,CL:.6})
PLAIN.update(xq_white=((.74,.75,.75),.8,0),xq_panel=((.72,.79,.83),.8,0),xq_back=((.27,.140,.062),.38,0),xq_black=((.006,.006,.007),.7,0),xq_void=((.012,.013,.016),.35,0),xq_glassd=((.010,.014,.018),.05,0),xq_door=((.085,.030,.014),.4,0),xq_shell=((.10,.038,.020),.38,0),xq_strip=((.66,.46,.25),.42,0),xq_ped=((.02,.02,.022),.4,.4),xq_clo=((.156,.085,.33),.92,0),xq_cloD=((.11,.058,.24),.92,0),
  xq_disc=((.62,.62,.58),.4,0),xq_brass=((.60,.44,.22),.28,.85),xq_grille=((.20,.21,.22),.7,.2),xq_grille2=((.155,.15,.165),.7,.2),xq_vent=((.21,.20,.13),.7,.1),xq_nose=((.62,.48,.28),.5,0),xq_yellow=((.60,.41,.030),.85,0),xq_yellowD=((.44,.29,.018),.85,0),xq_screen=((.72,.82,.90),.7,0),xq_led=((.60,.67,.70),.6,0),xq_red=((.30,.018,.016),.75,0),xq_louv=((.16,.040,.016),.5,0),
  xq_cream=((.72,.66,.54),.75,0),xq_gran=((.46,.38,.28),.25,0),xq_gold=((.26,.14,.035),.35,.7),xq_body=((.07,.07,.075),.5,.2),xq_metal=((.55,.55,.55),.3,.8),xq_key=((.7,.7,.68),.4,0))
EMIT.update(xq_dl=((1.,.93,.82),16.),xq_ring=((1.,.97,.90),4.2),xq_cove=((1.,.97,.93),.62),xq_field=((1.,.64,.34),.95),xq_petal=((1.,.74,.34),1.6),xq_petal2=((1.,.84,.50),2.3),xq_rose=((1.,.45,.45),1.4),xq_bulb=((1.,.86,.60),7.),xq_nine=((1.,.98,.93),4.5),xq_cone=((1.,.98,.95),1.25),xq_exit=((.01,.42,.14),.9),xq_work=((.35,.50,1.),7.),xq_mon=((.45,.70,1.),1.3))
ZD=2.8;XE=6.1;WA,WB_,WC=16.8,14.8,20.5
WR=lambda x:WC+WB_*math.sqrt(max(0,1-(x/WA)**2))       # rear wall, the same on the three levels
YD=WR(XE);Z1=-.85                                      # Z1: floor of row 1
P=lambda x,d,z:(x,YD-d,z-ZD)
def Q(b,pts,m,to,uv=None,sm=False):
    """a face that looks towards 'to'; everything in the stage frame"""
    p=[V(P(*q)) for q in pts];n=V((0,0,0))
    for i in range(len(p)):n+=p[i].cross(p[(i+1)%len(p)])
    if n.dot(V(P(*to))-sum(p,V())/len(p))<0:p=p[::-1];uv=uv and list(uv)[::-1]
    b.face(p,m,uv,sm)
def flat(b,pts,z,m,up=1,holes=()):
    """level polygon with holes"""
    p=[V((x,YD-d,z-ZD)) for x,d in pts];a=sum(p[i].x*p[(i+1)%len(p)].y-p[(i+1)%len(p)].x*p[i].y for i in range(len(p)))
    if a*up<0:p=p[::-1]
    b.fill(p,m,[[(x,YD-d,z-ZD) for x,d in h] for h in holes])
def box(b,x0,x1,d0,d1,z0,z1,m,skip=''):b.box(x0,x1,YD-d1,YD-d0,z0-ZD,z1-ZD,m,skip)      # n = towards the stage
def lens(L):
    s=[0]
    for p,q in zip(L,L[1:]):s.append(s[-1]+math.dist(p,q))
    return s
def path(b,L,z0,z1,m,to=(0,12),ops=(),sm=False,u0=0):
    """upright wall along L [(x,d)] with openings (s0,s1,za,zb,kind,depth): kind = material of the back or '' (left open)"""
    S=lens(L);k=kit.SIZE.get(m,1)
    def at(s):
        for i in range(len(L)-1):
            if s<=S[i+1]+1e-9:t=(s-S[i])/(S[i+1]-S[i]);return (L[i][0]+(L[i+1][0]-L[i][0])*t,L[i][1]+(L[i+1][1]-L[i][1])*t)
        return L[-1]
    c=sorted({round(q,4) for q in[*S,*[o[0] for o in ops],*[o[1] for o in ops]]})
    for a,e in zip(c,c[1:]):
        if e-a<.002:continue
        p,q=at(a),at(e);H=[(o[2],o[3]) for o in ops if o[0]<=a+1e-3 and o[1]>=e-1e-3];z=z0
        for h0,h1 in sorted(H)+[(z1,z1)]:
            if h0>z+.001:Q(b,[(*p,z),(*q,z),(*q,h0),(*p,h0)],m,(*to,(z+h0)/2),[((a+u0)/k,z/k),((e+u0)/k,z/k),((e+u0)/k,h0/k),((a+u0)/k,h0/k)],sm)
            z=h1
    for s0,s1,za,zb,mb,dp in ops:
        p,q=at(s0),at(s1);n=V((q[1]-p[1],p[0]-q[0],0)).normalized();n=n if n.dot(V((*to,0))-V((*p,0)))<0 else -n;p2,q2=(p[0]+n.x*dp,p[1]+n.y*dp),(q[0]+n.x*dp,q[1]+n.y*dp);c_=((p[0]+q[0])/2,(p[1]+q[1])/2,(za+zb)/2)
        for f in([(*p,za),(*p2,za),(*p2,zb),(*p,zb)],[(*q,za),(*q2,za),(*q2,zb),(*q,zb)],[(*p,zb),(*q,zb),(*q2,zb),(*p2,zb)],[(*p,za),(*q,za),(*q2,za),(*p2,za)]):Q(b,f,m if mb!='xq_glassd' else 'xq_door',c_)
        if mb:Q(b,[(*p2,za),(*q2,za),(*q2,zb),(*p2,zb)],mb,c_)
        if mb=='xq_door':door(b,p2,q2,za,zb,-n)
        if not mb:o=n*.08;Q(b,[(p[0]+o.x,p[1]+o.y,zb+.15),(q[0]+o.x,q[1]+o.y,zb+.15),(*q2,zb+1.3),(*p2,zb+1.3)],'xq_black',(*to,zb-9))      # hidden, keeps the walk map from counting the lintel as a storey
        if mb in('xq_door','') and dp!=.12:      # .12: the stage doors under the loudspeakers, no sign in photos 04, 05
           
            e=V((*p,0)).lerp(V((*q,0)),.5)-n*.012;t=(V((*q,0))-V((*p,0))).normalized();sign(b,e,t,zb+.17,-n)
    return at
def sign(b,e,t,z,n,w=.26,h=.10):
    f=lambda a,c,o:(e.x+t.x*a+n.x*o,e.y+t.y*a+n.y*o,z+c);to=(e.x+n.x*5,e.y+n.y*5,z);Q(b,[f(-w,-h,0),f(w,-h,0),f(w,h,0),f(-w,h,0)],'xq_exit',to)
    r=V((-n.y,n.x,0))  # to the right of a reader (stage frame is mirrored: d runs against y)
    k=-1 if t.dot(r)>0 else 1;Q(b,[f(-w*k,-h,.005),f(w*k,-h,.005),f(w*k,h,.005),f(-w*k,h,.005)],'ins_xqhxt_hall_exit',to,[(0,0),(1,0),(1,1),(0,1)])
def door(b,p,q,za,zb,n):
    """two leaves: seams, kick plates and pull bars on the back of an opening"""
    p,q=V((*p,0)),V((*q,0));t=(q-p).normalized();L=(q-p).length
    def r(a,c,z0,z1,m,o=.006):Q(b,[(*(p+t*u+n*o).xy,z) for u,z in((a,z0),(c,z0),(c,z1),(a,z1))],m,(*(p+t*L/2+n*4).xy,(z0+z1)/2))
    r(L/2-.006,L/2+.006,za,zb,'xq_black')
    for s in(-1,1):
        c=L/2+s*L/4;r(c-L/4+.03,c+L/4-.03,za+.02,za+.22,'xq_brass');h=L/2+s*.10;r(h-.016,h+.016,za+.85,za+1.35,'xq_metal',.05)
# ---- curves in plan
RS=lambda x,R:-19+math.sqrt(R*R-x*x)                   # stalls rows: rings round (0,-19)
RR=lambda r:27.2+.987*(r-1) if r<20 else 47.4+.92*(r-20)
ZR=lambda r:round(Z1+.098*(r-1)+.0035*(r-1)**2,3) if r<20 else 2.2+.12*(r-20)
def front(n=26):
    """balcony front, right half from the axis to the pier: superellipse, then straight arm"""
    L=[]
    for i in range(n+1):a=math.pi/2*i/n;L.append((13.5*math.sin(a)**(2/2.4),18.3+8.74*max(0,math.cos(a))**(2/2.4)))
    return L[:-1]+[(13.5,18.3-9.55*i/8) for i in range(9)]
FR=front();FS=lens(FR)
def nrm(i):
    if i==0:return V((0,1,0))
    if i>=26:return V((1,0,0))
    a,c=FR[i-1],FR[i+1];return V((a[1]-c[1],c[0]-a[0],0)).normalized()
FN=[nrm(i) for i in range(len(FR))]
def emax(i):
    p,n=FR[i],FN[i];e=0
    while e<12:
        x,d=p[0]+n.x*e,p[1]+n.y*e
        if x>WA or (d>WC and (x/WA)**2+((d-WC)/WB_)**2>1):break
        e+=.01
    return e
EM=[emax(i) for i in range(len(FR))]
off=lambda i,e:(FR[i][0]+FN[i].x*e,FR[i][1]+FN[i].y*e)
def on(e,x=None,s=None,d=None):
    """point and normal on the offset curve e, given by its x, its arc length from the axis or its d"""
    L=[off(i,e) for i in range(len(FR))];S=lens(L)
    for i in range(len(L)-1):
        a,c=L[i],L[i+1]
        if (x is not None and a[0]<=x<=c[0]) or (s is not None and S[i]<=s<=S[i+1]) or (d is not None and c[1]<=d<=a[1] and a[1]>c[1]):
            t=(x-a[0])/(c[0]-a[0]) if x is not None else (d-a[1])/(c[1]-a[1]) if d is not None else (s-S[i])/(S[i+1]-S[i]);n=FN[i].lerp(FN[i+1],t).normalized();return (a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t),n,S[i]+(S[i+1]-S[i])*t
    return L[-1],FN[-1],S[-1]
PIER=[(16.8,10.84),(13.1,8.5)];EAR=[(13.1,8.5),(13.25,8.55),(14.6,7.1)]
def arc(p,q,h,n):
    """bulging line from p to q, h towards the hall"""
    p,q=V((*p,0)),V((*q,0));m=(p+q)/2;t=q-p;u=V((t.y,-t.x,0)).normalized();u=u if u.dot(V((0,14,0))-m)>0 else -u;c=t.length/2;R=(c*c+h*h)/(2*h);o=m-u*(R-h);a=math.asin(min(1,c/R));w=t.normalized()
    return [tuple((o+u*R*math.cos(-a+2*a*i/n)+w*R*math.sin(-a+2*a*i/n)).xy) for i in range(n+1)]
S1=arc((14.6,7.1),(13.55,5.55),.62,10);S2=arc((13.55,5.55),(11.45,3.65),.95,14);S3=arc((11.15,2.95),(9.,0.),.55,12);CO=[(11.45,3.65),(11.50,3.95),(10.90,3.40),(11.15,2.95)]
AP=[(9.8*i/12,RS(9.8*i/12,25.9)) for i in range(13)]    # front edge of the stage
OW=[(-10.90,3.40),(-10.3,2.5),(-9.0,2.08),(-7,1.92),(7,1.92),(9.,2.08),(10.3,2.5),(10.90,3.40)]   # wall over the opening
RC=[(13.55,5.55),(14.3,4.6),(12.3,2.75),(11.45,3.65)]  # recess with the door under the loudspeaker
mir=lambda L,s:[(s*x,d) for x,d in L]
# ---- furniture
def prof(b,L,x0,x1,m,caps=True,sm=False):
    """side outline [(y,z)] run across x"""
    for i in range(len(L)):
        a,c=L[i],L[(i+1)%len(L)];b.face([(x0,*a),(x1,*a),(x1,*c),(x0,*c)],m,None,sm)
    if caps:b.fill([(x0,*p) for p in L][::-1],m);b.fill([(x1,*p) for p in L],m)
def cw(L):
    a=sum(L[i][0]*L[(i+1)%len(L)][1]-L[(i+1)%len(L)][0]*L[i][1] for i in range(len(L)));return L if a<0 else L[::-1]
def seat():
    """faces +y; purple cloth, red-brown shell, light strip along the top, one round pedestal"""
    b=B('seat');w=.235
    prof(b,cw([(-.20,.43),(-.115,.40),(-.10,.50),(-.135,.62),(-.21,.78),(-.255,.90),(-.29,.925),(-.325,.915)]),-w,w,CL)
    prof(b,cw([(-.225,.30),(-.20,.30),(-.325,.945),(-.355,.945)]),-.262,.262,'xq_back')
    prof(b,cw([(-.362,.935),(-.318,.935),(-.300,.965),(-.312,.982),(-.350,.982)]),-.266,.266,'xq_strip')
    prof(b,cw([(-.14,.40),(.27,.435),(.315,.42),(.325,.375),(.29,.335),(-.12,.335)]),-w,w,CL)
    prof(b,cw([(-.16,.338),(.28,.338),(.20,.27),(-.10,.25)]),-w+.015,w-.015,'xq_shell')
    prof(b,cw([(-.25,.575),(.19,.605),(.235,.59),(.215,.555),(-.22,.535)]),-.290,-.238,'xq_shell');prof(b,cw([(-.23,.54),(.02,.56),(-.06,.33),(-.17,.33)]),-.278,-.250,'xq_shell')
    b.lathe([(.12,.0),(.115,.018),(.045,.03),(.04,.26)],'xq_ped',9);return b.build()
def seat_lo():
    b=B('seat_lo');w=.24
    for f,m in(([(-w,.02-.12,.42),(w,-.10,.42),(w,-.25,.92),(-w,-.25,.92)],'xq_clo'),([(-w,-.12,.41),(w,-.12,.41),(w,.30,.43),(-w,.30,.43)],'xq_clo'),([(-w,.30,.43),(w,.30,.43),(w,.27,.33),(-w,.27,.33)],'xq_cloD'),([(w+.02,-.20,.28),(-w-.02,-.20,.28),(-w-.02,-.34,.94),(w+.02,-.34,.94)],'xq_back'),([(-w-.028,-.34,.975),(-w-.028,-.24,.975),(w+.028,-.24,.975),(w+.028,-.34,.975)][::-1],'xq_strip'),([(-w-.028,-.24,.915),(w+.028,-.24,.915),(w+.028,-.24,.975),(-w-.028,-.24,.975)],'xq_strip'),([(w+.028,-.34,.92),(-w-.028,-.34,.92),(-w-.028,-.34,.975),(w+.028,-.34,.975)],'xq_strip'),([(w,-.16,.33),(-w,-.16,.33),(-w,.27,.33),(w,.27,.33)],'xq_shell')):b.face(f if f[0][1]!=-.34 or m!='xq_strip' or f[1][1]==-.34 else f,m)
    b.box(-.285,-.245,-.24,.22,.55,.60,'xq_shell','b');b.box(-.03,.03,-.08,-.02,0,.33,'xq_ped','bt');return b.build()
def endp():
    """panel at the end of a row; the number discs are quads of the shell (chairs/end)"""
    b=B('endp');prof(b,cw([(-.26,.10),(-.05,.06),(.02,.30),(.20,.55),(.215,.60),(-.23,.60),(-.352,.945),(-.38,.945),(-.36,.60)]),0,.035,'xq_shell');return b.build()
def dl():
    b=B('dl');n=10;c=[(math.cos(a*2*math.pi/n),math.sin(a*2*math.pi/n)) for a in range(n)];b.face([(x*.085,y*.085,-.006) for x,y in c][::-1],'xq_dl')
    for i in range(n):p,q=c[i],c[(i+1)%n];b.face([(p[0]*.085,p[1]*.085,-.006),(q[0]*.085,q[1]*.085,-.006),(q[0]*.125,q[1]*.125,-.010),(p[0]*.125,p[1]*.125,-.010)][::-1],'xq_white')
    return b.build()
def bead():
    """gilt cluster with a small bulb in the ring round the lotus"""
    b=B('bead');b.ball(.085,0,0,-.07,'xq_bulb',8)
    for a in range(5):t=a*2*math.pi/5;b.ball(.10,.17*math.cos(t),.17*math.sin(t),-.05,'xq_gold',6)
    return b.build()
def chair():
    b=B('chair')
    for x in(-.24,.20):b.box(x,x+.04,-.24,-.20,0,.95,'xq_door','b');b.box(x,x+.04,.18,.22,0,.44,'xq_door','b')
    b.box(-.24,.24,-.22,.24,.42,.49,'xq_red');b.box(-.20,.20,-.245,-.20,.55,.95,'xq_red');return b.build()
ITEMS=dict(seat=seat,seat_lo=seat_lo,endp=endp,dl=dl,bead=bead,chair=chair)

# ---- the shell
WALL=[(-x,d) for x,d in [off(i,EM[i]) for i in range(1,33)]][::-1]+[off(i,EM[i]) for i in range(0,33)]
WALL=[(-16.8,10.84)]+[p for p in WALL if p[1]>11]+[(16.8,10.84)];WALL0=WALL
def fold(n=8,h=.17):
    """right half of the folded wall between the side door and the small window: 8 leaves, every second one turned the other way"""
    f=lambda t:(WA*math.cos(t),WC+WB_*math.sin(t));t0,t1=math.asin((22.75-WC)/WB_),math.acos(11.15/WA);T=[t0+(t1-t0)*i/400 for i in range(401)];S=lens([f(t) for t in T]);L=[]
    for k in range(n+1):
        t=T[min(range(401),key=lambda i:abs(S[i]-S[-1]*k/n))];x,d=f(t);q=V((-math.cos(t)*WB_,-math.sin(t)*WA)).normalized()*(h if k%2 else 0);L.append((x+q.x,d+q.y))
    return L
FO=fold();WALL=[p for p in WALL0 if p[0]<-16.4 and p[1]<22.7]+[(-x,d) for x,d in FO]+[p for p in WALL0 if abs(p[0])<11.1]+FO[::-1]+[p for p in WALL0 if p[0]>16.4 and p[1]<22.7];WS=lens(WALL)
def sx(x):
    """arc length on the rear wall at x"""
    for i in range(len(WALL)-1):
        a,c=WALL[i],WALL[i+1]
        if a[0]<=x<=c[0] and c[0]>a[0]:return WS[i]+(WS[i+1]-WS[i])*(x-a[0])/(c[0]-a[0])
def sd(d,s):
    """arc length where the side wall s=-1/1 has the depth d"""
    for i in range(len(WALL)-1) if s<0 else range(len(WALL)-2,-1,-1):
        a,c=WALL[i],WALL[i+1]
        if (a[0]+c[0])*s>0 and min(a[1],c[1])<=d<=max(a[1],c[1]) and abs(a[1]-c[1])>1e-6:return WS[i]+(WS[i+1]-WS[i])*(d-a[1])/(c[1]-a[1])
def EK(k):return .14 if k==0 else .55+.967*k           # front edges of the balcony rows; the seats stand at 1.1+.967k
def strips(b,m,z,E0,E1,cond=None,s=1,up=1):
    for i in range(len(FR)-1):
        a0,a1=min(E0,EM[i]),min(E1,EM[i]);c0,c1=min(E0,EM[i+1]),min(E1,EM[i+1])
        if a1-a0<1e-3 and c1-c0<1e-3:continue
        if cond and not cond(i):continue
        L=[off(i,a0),off(i+1,c0),off(i+1,c1),off(i,a1)];L=[q for j,q in enumerate(L) if math.dist(q,L[j-1])>1e-3]
        flat(b,mir(L,s),z,m,up)
def tier(R,n,z0,rs,zt,zb,ops):
    """one balcony: hull, parapet with rail, stepped floor, underside, wall"""
    b=B(n);h=B(n+'_hull');Z=lambda k:z0+rs*k
    for s in(1,-1):
        H=[(.95,zb),(.55,zb+.10),(.26,zb+.40),(.08,zb+.85),(0,zt-.12),(0,zt)];hs=[0]
        for p,q in zip(H,H[1:]):hs.append(hs[-1]+math.dist(p,q))
        for i in range(len(FR)-1):
            for j in range(5):
                (e0,y0),(e1,y1)=H[j],H[j+1];L=[(*off(i,e0),y0),(*off(i+1,e0),y0),(*off(i+1,e1),y1),(*off(i,e1),y1)];Q(h,[(s*x,d,z) for x,d,z in L],DK if j<4 else HN,(0,16,6),[(FS[i]/2,hs[j]/2),(FS[i+1]/2,hs[j]/2),(FS[i+1]/2,hs[j+1]/2),(FS[i]/2,hs[j+1]/2)],j<4)
            Q(b,[(s*x,d,z) for (x,d),z in((off(i,.14),z0),(off(i+1,.14),z0),(off(i+1,.14),zt),(off(i,.14),zt))],WD,(s*off(i,3)[0],off(i,3)[1],zt),[(FS[i]/2.4,0),(FS[i+1]/2.4,0),(FS[i+1]/2.4,.35),(FS[i]/2.4,.35)])
        strips(b,HN,zt,0,.14,None,s);strips(b,'xq_white',zb,.95,20,None,s,-1)
        for k in range(8):
            if k<7:strips(b,FL,Z(k),EK(k),20 if k==6 else EK(k+1),(lambda i:off(i,7)[0]>=4.2) if k==6 else None,s)
            if k==6:strips(b,FL,Z(6),EK(6),EK(7),lambda i:off(i,7)[0]<4.2,s)
            if k==7:strips(b,FL,Z(7) if n=='L2' else Z(6),EK(7),20,lambda i:off(i,7)[0]<4.2,s)
            if k and not(k==7 and n!='L2'):
                for i in range(len(FR)-1):
                    if EK(k)<min(EM[i],EM[i+1])+.2 and not(k==7 and off(i,7)[0]>=4.2):p,q=off(i,min(EK(k),EM[i])),off(i+1,min(EK(k),EM[i+1]));Q(b,[(s*p[0],p[1],Z(k-1)),(s*q[0],q[1],Z(k-1)),(s*q[0],q[1],Z(k)),(s*p[0],p[1],Z(k))],HN,(0,14,20))
        if n=='L2':    # steep baffles in the hollow under the rear rows: without them the walk map takes the hollow for a storey and runs out of its 4 levels below level 3
            for i in range(16):
                for h_ in(0,1):
                    q0,q1=[tuple((V((*off(i,min(e,EM[i])),0)).lerp(V((*off(i+1,min(e,EM[i+1])),0)),(h_+t)/2)).xy) for t in(0,1) for e in(4.2,20)][:2],[tuple((V((*off(i,min(e,EM[i])),0)).lerp(V((*off(i+1,min(e,EM[i+1])),0)),(h_+t)/2)).xy) for t in(0,1) for e in(4.2,20)][2:]
                    Q(b,[(s*q0[0][0],q0[0][1],5.95),(s*q0[1][0],q0[1][1],5.95),(s*q1[1][0],q1[1][1],7.25),(s*q1[0][0],q1[0][1],7.25)],'xq_black',(0,16,0))
        # aisle steps: behind the rear doors and between wing and arm
        nsub=math.ceil(rs/.18)-1
        for A in(dict(x=(5.5,6.62)),dict(d=(20.0,21.1))):
            for k in range(1,7 if 'x' in A else 4):
                for j in range(1,nsub+1):
                    e0,e1=EK(k)-.3*(nsub+1-j),EK(k);z=Z(k-1)+rs*j/(nsub+1);w=[on(e,**{q:v})[0] for q,(v0,v1) in A.items() for e in(e0,e1) for v in(v0,v1)];p,q,r,t=w;f=[(s*x,d) for x,d in w]
                    flat(b,[f[0],f[1],f[3],f[2]],z,FL);z_=z-rs/(nsub+1);Q(b,[(*f[0],z_),(*f[1],z_),(*f[1],z),(*f[0],z)],'xq_nose',(0,14,20))
                    for u,v,to in((f[0],f[2],f[1]),(f[1],f[3],f[0])):Q(b,[(*u,Z(k-1)),(*v,Z(k-1)),(*v,z),(*u,z)],HN,(2*u[0]-to[0],2*u[1]-to[1],z))
        # brass rail on posts
        L=[off(i,.07) for i in range(len(FR))];r=B(n+'_rail')
        for i in range(len(FR)-1):
            p,q=V(P(s*L[i][0],L[i][1],zt+.17)),V(P(s*L[i+1][0],L[i+1][1],zt+.17));r.push(Matrix());r.M[-1]=Matrix();t=q-p;m=t.to_track_quat('Z','Y').to_matrix().to_4x4();r.push(Matrix.Translation(p)@m);r.lathe([(.024,0),(.024,t.length)],'xq_brass',6);r.pop();r.pop()
            if i%3==0:c=P(s*L[i][0],L[i][1],zt);r.box(c[0]-.012,c[0]+.012,c[1]-.012,c[1]+.012,c[2],c[2]+.16,'xq_brass','bt')
        R.add(r)
    path(b,WALL,z0-.05,{'L2':10.8,'L3':18.7}[n],WD,(0,16),ops);R.add(b,h);return Z
def fins(b,R,L,z0,zt,s):
    """wood fins on the side walls: the upper corner of each stands off, a warm lamp above"""
    for d in L:
        x=16.8;w=1.16;A,Bt,C,D=(x-.02,d,z0),(x-.02,d+w,z0),(x-.02,d+w,zt),(x-.24,d,zt);to=(0,d,z0)
        Q(b,[(s*p[0],*p[1:]) for p in(A,Bt,C,D)],WD,to);Q(b,[(s*p[0],*p[1:]) for p in(A,D,(x,d,zt))],DK,(s*10,d-6,z0))
        R.lamp(P(s*(x-.62),d+w*.45,zt-.06),46,.04,2500,'spot',(s*.42,0,-1),angle=80);R.put('dl',*P(s*(x-.62),d+w*.45,zt),0)
def build():
    R=Room('xqhxt_hall','新清华学堂',spawn=(-6.55,1.75,0,0));N={}
    b=B('stalls')
    # floor of the stalls and of the centre block of level 1: one ring per row
    X=sorted({round(q,3) for q in[*[k*1.0 for k in range(-13,14)],*[t*v for t in(-1,1) for v in(4.5,5.5,7.05,7.6,10.5,11.9,12.75,13.05)]]});RF=lambda r:RR(r)-.55
    lim=lambda x:11.8+math.sqrt(16.55**2-x*x) if abs(x)<=12.76 else 22.30
    for r in range(1,26):
        z=ZR(r) if r>1 else Z1
        for x0,x1 in zip(X,X[1:]):
            mid=abs(x0+x1)/2<7.05
            if r>19 and not mid:continue
            if r==1:continue
            A=[RS(x,RF(r)) for x in(x0,x1)];C=[(WR(x)+.03 if r==25 else RS(x,RF(r+1))) for x in(x0,x1)]
            if not mid:A=[min(a,lim(x)) for a,x in zip(A,(x0,x1))];C=[min(a,lim(x)) for a,x in zip(C,(x0,x1))]
            if max(C[0]-A[0],C[1]-A[1])<.01:continue
            f=[(x0,A[0]),(x1,A[1]),(x1,C[1]),(x0,C[0])];f=[q for j,q in enumerate(f) if math.dist(q,f[j-1])>1e-3];flat(b,f,z,FL)
            Q(b,[(x0,A[0],ZR(r-1)),(x1,A[1],ZR(r-1)),(x1,A[1],z),(x0,A[0],z)],HN,(0,-30,z))
    cx=lambda s,a,c,R1,R2,z,zl:(flat(b,[(s*a,RS(a,R1)),(s*c,RS(c,R1)),(s*c,RS(c,R2)),(s*a,RS(a,R2))],z,FL),Q(b,[(s*a,RS(a,R1),zl),(s*c,RS(c,R1),zl),(s*c,RS(c,R1),z),(s*a,RS(a,R1),z)],'xq_nose',(0,-30,z)))
    for s in(1,-1):
        for r in range(2,26):
            for a,c in((6.03,7.04),(11.96,13.04)):
                if a>7 and r>15:continue
                d_=ZR(r)-ZR(r-1)
                if d_>.165:cx(s,a,c,RF(r)-.34,RF(r)-.0,ZR(r)-d_/2,ZR(r-1))
                z=ZR(r);R1=RF(r);Q(b,[(s*a,RS(a,R1)-.004,z-.035),(s*c,RS(c,R1)-.004,z-.035),(s*c,RS(c,R1)-.004,z),(s*a,RS(a,R1)-.004,z)],'xq_nose',(0,-30,z))
    i0=min(range(13),key=lambda i:abs(S3[i][0]-9.8)+(S3[i][1]<1.2)*9);foot=S3[:i0+1]
    half=AP+[foot[-1]]+foot[::-1][1:]+CO[::-1][1:]+[RC[2],RC[1],RC[0]]+S1[::-1][1:]+EAR[::-1][1:]+[(13.05,8.47),(13.05,RS(13.05,RF(2)))]
    back=[(x,RS(x,RF(2))) for x in X if 0<x<13.0][::-1];flat(b,half+back+mir(back,-1)[::-1]+[q for q in mir(half,-1)[::-1]][:-1],Z1,FL)
    # wings of level 1
    Rw=lambda f:next(q*.02 for q in range(700,1400) if q*.02*math.sin(f)>WA or q*.02*math.cos(f)+11.8>WC and (q*.02*math.sin(f)/WA)**2+((q*.02*math.cos(f)+11.8-WC)/WB_)**2>1)
    G=[16.67]+[17.45+.93*k-.52 for k in range(1,6)]+[26.];n=16
    pt=lambda R_,u:(lambda f:(min(R_,Rw(f)+.03)*math.sin(f),11.8+min(R_,Rw(f)+.03)*math.cos(f)))(math.asin(7.05/R_)+u*(math.acos(10.58/R_)-math.asin(7.05/R_)))
    for s in(1,-1):
        for k in range(6):
            for i in range(n):
                u,v=i/n,(i+1)/n
                if k==5:
                    a,c=pt(G[5],u),pt(G[5],v);g=lambda q:(lambda f:((Rw(f)+.03)*math.sin(f),11.8+(Rw(f)+.03)*math.cos(f)))(math.atan2(q[0],q[1]-11.8));f=[a,c,g(c),g(a)]
                    if u==0:f=[a,c,g(c),(7.05,WR(7.05)+.03)]
                else:f=[pt(G[k],u),pt(G[k],v),pt(G[k+1],v),pt(G[k+1],u)]
                f=[q for j,q in enumerate(f) if math.dist(q,f[j-1])>1e-2]
                if len(f)>2:flat(b,mir(f,s),2.2+.12*k,FL)
                if k:p,q=pt(G[k],u),pt(G[k],v);Q(b,[(s*p[0],p[1],2.08+.12*k),(s*q[0],q[1],2.08+.12*k),(s*q[0],q[1],2.2+.12*k),(s*p[0],p[1],2.2+.12*k)],HN,(0,0,3))
        ar=lambda R_,j:(lambda f:(R_*math.sin(f),11.8+R_*math.cos(f)))(math.asin(7.05/16.55)+j/14*(math.acos(10.5/16.55)-math.asin(7.05/16.55)));o=[ar(16.55,j) for j in range(15)];i_=[ar(16.67,j) for j in range(15)]
        path(b,mir(o,s),.9,2.98,WD,(0,12));path(b,mir(i_,s),2.2,2.98,WD,(s*16,34))
        for j in range(14):flat(b,mir([o[j],o[j+1],i_[j+1],i_[j]],s),2.98,HN)
        box(b,*sorted((s*7.05,s*7.12)),26.77,27.35,1.9,2.98,WD,'b')
        for k in range(1,6):      # the wings share the aisle with the centre block: close the small offset of the steps
            e,f=RS(7.05,RF(20+k)),pt(G[k],0)[1];Q(b,[(s*7.05,e,2.08+.12*k),(s*7.05,f,2.08+.12*k),(s*7.05,f,2.2+.12*k),(s*7.05,e,2.2+.12*k)],HN,(s*(9 if e<f else 0),30,3))
        # passage from the side door down to the stalls
        zq=(ZR(16)+ZR(17))/2;nr=8;x1=15.75-.28*(nr-1);dm=min(22.33,max(20.42,RS(13.05,RF(17))));flat(b,mir([(13.05,20.42),(x1,20.42),(x1,22.33),(13.05,22.33)],s),zq,FL)      # landing between the two stalls levels it meets
        Q(b,[(s*13.05,20.42,ZR(16)),(s*13.05,dm,ZR(16)),(s*13.05,dm,zq),(s*13.05,20.42,zq)],'xq_nose',(0,21,zq));Q(b,[(s*13.05,dm,zq),(s*13.05,22.33,zq),(s*13.05,22.33,ZR(17)),(s*13.05,dm,ZR(17))],HN,(s*15,21,2))
        for j in range(nr):
            x1=15.75-.28*(nr-1-j);z=zq+(2.8-zq)*(j+1)/nr;x2=x1+.28 if j<nr-1 else 16.85
            flat(b,mir([(x1,20.42),(x2,20.42),(x2,22.33),(x1,22.33)],s),z,FL);Q(b,[(s*x1,20.42,z-(2.8-zq)/nr),(s*x1,22.33,z-(2.8-zq)/nr),(s*x1,22.33,z),(s*x1,20.42,z)],'xq_nose',(0,21,z))
        x1=15.75-.28*(nr-1)
        for dd,to in((22.33,18),(20.42,26)):
            Q(b,[(s*(12.7 if to==18 else 13.05),dd,.9),(s*16.9,dd,.9),(s*16.9,dd,3.55),(s*(12.7 if to==18 else 13.05),dd,2.98 if to==18 else 2.7)],WD,(s*14,to,2))
        Q(b,[(s*12.7,22.45,2.1),(s*16.9,22.45,2.1),(s*16.9,22.45,3.55),(s*12.7,22.45,2.98)],WD,(s*14,30,3));Q(b,[(s*12.7,22.33,2.98),(s*16.9,22.33,3.55),(s*16.9,22.45,3.55),(s*12.7,22.45,2.98)],HN,(s*14,22,30))
        # side box: three files
        path(b,mir([(13.05,8.47),(13.05,20.42)],s),Z1,2.7,WD,(0,14));path(b,mir([(13.17,8.6),(13.17,20.3)],s),1.75,2.7,WD,(s*16,14));flat(b,mir([(13.05,8.47),(13.05,20.42),(13.17,20.42),(13.17,8.5)],s),2.7,HN)
        Q(b,[(s*13.17,20.30,1.75),(s*16.8,20.30,1.75),(s*16.8,20.30,3.55),(s*13.17,20.30,2.7)],WD,(s*14,14,3));Q(b,[(s*13.17,20.30,2.7),(s*16.8,20.30,3.55),(s*16.8,20.42,3.55),(s*13.17,20.42,2.7)],HN,(s*14,22,30))
        for x0,x1,z,zl in((13.17,14.5,1.75,0),(14.5,15.42,2.12,1.75),(15.42,16.82,2.5,2.12)):
            da=lambda x:8.5+(x-13.1)*.632;flat(b,mir([(x0,da(x0)),(x1,da(x1)),(x1,20.3),(x0,20.3)],s),z,FL)
            if zl:Q(b,[(s*x0,da(x0),zl),(s*x0,20.3,zl),(s*x0,20.3,z),(s*x0,da(x0),z)],HN,(0,14,z))
        fins(b,R,[12.75+1.25*k for k in range(6)],3.75,5.62,s)
    # wall of level 1: doors, control window in the middle, two smaller ones
    dr=lambda x,z,k='xq_door',w=.8:(sx(x)-w,sx(x)+w,z,z+2.3,k,.22 if k else .3);sdr=lambda d,z,s,w=.75,k='xq_door':(sd(d,s)-w,sd(d,s)+w,z,z+2.25,k,.25)
    win=lambda x0,x1,z0,z1:(sx(x0),sx(x1),z0,z1,'xq_glassd',.12)
    ops=lambda z:[dr(-XE,z),dr(XE,z,'')]
    path(b,WALL,2.3,5.7,WD,(0,16),ops(2.8)+[win(-2.4,2.4,4.25,5.45),win(-11,-8.2,4.3,5.35),win(8.2,11,4.3,5.35)]+[sdr(21.4,2.8,s) for s in(-1,1)]+[sdr(11.75,2.5,s,.65) for s in(-1,1)])
    for s in(-1,1):      # greenish grille over two leaves of the folded wall
        for i,t0,t1 in((2,.22,1),(3,0,.8)):
            p,q=V((s*FO[i][0],FO[i][1],0)),V((s*FO[i+1][0],FO[i+1][1],0));n=V((-s*.75,-.66,0))*.025;e=[(p.lerp(q,t)+n).xy for t in(t0,t1)];Q(b,[(*e[0],4.05),(*e[1],4.05),(*e[1],5.6),(*e[0],5.6)],'xq_vent',(0,16,5))
    R.add(b)
    # balconies
    T2=tier(R,'L2',6.35,.30,7.2,5.7,ops(8.15)+[win(-2.45,2.45,9.7,10.7),win(-11,-8.2,9.75,10.7),win(8.2,11,9.75,10.7)]+[sdr(20.55,6.95,s,.55,'xq_void') for s in(-1,1)])
    T3=tier(R,'L3',11.65,.52,12.65,10.8,ops(14.77)+[win(-2.45,2.45,16.2,18.0),win(-11,-8.2,16.4,18.1),win(8.2,11,16.4,18.1)]+[sdr(20.55,12.69,s,.55,'xq_void') for s in(-1,1)]+[sdr(12.6,14.1,s,.5,'xq_void') for s in(-1,1)])
    b=B('front')
    for s in(1,-1):
        fins(b,R,[11.6+1.22*k for k in range(6)],8.75,10.72,s)
        box(b,*sorted((s*14.93,s*15.05)),9.3,14.2,11.6,14.3,WD,'b');box(b,*sorted((s*15.05,s*16.8)),14.08,14.2,12.1,14.3,WD,'b');flat(b,mir([(15.05,9.7),(16.8,10.84),(16.8,14.1),(15.05,14.1)],s),14.1,FL)
        for d in(13.7,19.7):  # vents under the ceiling, over the two openings (photo 01)
            x=16.79;box(b,*sorted((s*(x-.02),s*(x+.03))),d,d+.75,17.0,18.1,'xq_vent','tb')
        sign(b,V((s*16.79,20.55,0)),V((0,1,0)),12.69+2.25+.17,V((-s,0,0)))      # photo 04
        # pier, ear lights, shafts, recess with the small door, curved jamb of the opening
        path(b,mir(PIER,s),Z1,18.7,WD,(0,16))
        path(b,mir(EAR[:2],s),Z1,18.7,WD,(0,0));L=mir(EAR[1:],s);w=lens(L)[-1];path(b,L,Z1,18.7,WD,(0,0),[(.06,w-.02,z0,z1,'xq_void',.6) for z0,z1 in((2.75,5.2),(5.95,8.35),(9.1,11.45))]+[(.12,w-.10,Z1+.05,1.75,'xq_louv',.03)])
        for j in range(22):e=[(s*(EAR[1][0]+(EAR[2][0]-EAR[1][0])*t),EAR[1][1]+(EAR[2][1]-EAR[1][1])*t-.045) for t in(.08,.94)];z=-.72+j*.112;Q(b,[(*e[0],z),(*e[1],z),(e[1][0],e[1][1]+.03,z+.075),(e[0][0],e[0][1]+.03,z+.075)],'xq_louv',(0,-3,8))
        for z in(4.6,7.6,10.8):  # a few spots behind the ear openings
            for t in(.25,.5,.75):x=s*(EAR[1][0]+(EAR[2][0]-EAR[1][0])*t);d=EAR[1][1]+(EAR[2][1]-EAR[1][1])*t;b.push(Matrix.Translation(P(x,d+.10,z)));b.box(-.12,.12,-.18,.18,-.14,.14,'xq_black');b.pop()
        c=B('shaft');path(c,mir(S1,s),Z1,18.7,WD,(0,14),sm=True);R.add(c)
        c=B('shaft');path(c,mir(S2,s),2.0,18.7,WD,(0,14),sm=True);R.add(c);c=B('jamb');path(c,mir(S3,s),Z1,14.0,WD,(0,12),sm=True);R.add(c)
        sp=lambda o:[(p[0]-.55*o,p[1]+.83*o) for p in S2[3:13]];c=B('speaker');path(c,mir(sp(.03),s),2.15,4.85,'xq_grille',(0,14),sm=True);R.add(c)
        for z in(2.07,4.80):path(b,mir(sp(.05),s),z,z+.10,HN,(0,14));Q(b,[(s*p[0],p[1],z+.05) for p in(sp(.05)[0],sp(.05)[-1],sp(-.2)[-1],sp(-.2)[0])],HN,(0,9,z*9-20))
        for j in(0,9):x,d=sp(.03)[j];box(b,s*x-.02,s*x+.02,d-.03,d+.025,2.15,4.85,DK,'tb')
        flat(b,mir(S2+[RC[2],RC[1]],s),2.0,WD,-1);path(b,mir(CO,s),Z1,18.7,WD,(0,12));RL=mir([RC[3],RC[2],RC[1],RC[0]],s);l=lens(RL);path(b,RL,Z1,2.0,WD,(s*12.4,5.5),[(l[1]+.75,l[1]+1.95,Z1,Z1+2.2,'xq_door',.12)])
        x=s*13.6;d=8.82;b.push(Matrix.Translation(P(x-s*.05,d+.06,3.05)));b.box(-.09,.09,-.09,.09,-.07,.07,'xq_metal');b.ball(.06,0,-.02,-.10,'xq_body',8);b.pop()      # camera on the pier
        for d in(11.5,17.5):sign(b,V((s*13.05,d,0)),V((0,1,0)),ZR(round((d-8.2)/.987)+1)+.75,V((-s,0,0)),.15,.06)
        for d in(20.46,22.29):b.tube(P(s*13.75,d,2.50),P(s*15.75,d,3.72),.022,'xq_brass',6)
    # control desk behind the last row (photo 08, tech sheet: 一层观众席最后)
    box(b,-1.7,1.7,34.1,34.65,2.8+.70,2.8+.75,'xq_door');box(b,-1.7,1.7,34.1,34.14,2.8,3.5,'xq_door','b')
    for x in(-1.68,1.62):box(b,x,x+.06,34.14,34.65,2.8,3.5,'xq_door','b')
    box(b,-.75,.35,34.18,34.6,3.55,3.66,'xq_body','b')
    for i in range(14):box(b,-.70+i*.073,-.68+i*.073,34.24,34.42,3.66,3.668,'xq_key','b')
    for x in(.65,1.2):box(b,x-.22,x+.22,34.30,34.33,3.68,3.98,'xq_body');Q(b,[(x-.20,34.335,3.70),(x+.20,34.335,3.70),(x+.20,34.335,3.96),(x-.20,34.335,3.96)],'xq_mon',(x,40,3.8));box(b,x-.03,x+.03,34.30,34.34,3.55,3.68,'xq_body','b')
    # wall over the opening and the canopy
    path(b,OW,13.9,18.7,WD,(0,14));c=B('canopy');K=[(1.9,13.95),(2.85,13.95),(3.08,13.80),(3.08,13.42),(2.82,12.9),(2.35,12.3),(1.75,11.72),(1.1,11.25),(.5,10.95),(.0,10.8)];ks=lens(K);hw=lambda d:9.0+d*.617;SG_=[-1,*[-.66+1.32*i/9 for i in range(10)],1]
    for j in range(len(K)-1):
        (d0,z0),(d1,z1)=K[j],K[j+1]
        for i in range(11):
            t0,t1=SG_[i],SG_[i+1];g=0<i<10 and 1<j;m='xq_grille2' if g else WD;gp=.02 if g else 0;u=[t0*hw(d0)+gp,t1*hw(d0)-gp,t1*hw(d1)-gp,t0*hw(d1)+gp]
            Q(c,[(u[0],d0,z0),(u[1],d0,z0),(u[2],d1,z1),(u[3],d1,z1)],m,(0,9,2) if j>1 else (0,2.4,30),[(u[0]/2.4,ks[j]/2.4),(u[1]/2.4,ks[j]/2.4),(u[2]/2.4,ks[j+1]/2.4),(u[3]/2.4,ks[j+1]/2.4)],j>1)
            if g and i<9:x0,x1=t1*hw(d0),t1*hw(d1);Q(b,[(x0-.02,d0,z0+.02),(x0+.02,d0,z0+.02),(x1+.02,d1,z1+.02),(x1-.02,d1,z1+.02)],'xq_black',(0,9,2))
    R.add(c)
    for s in(1,-1):
        for j in range(1,len(K)-1):(d0,z0),(d1,z1)=K[j],K[j+1];Q(b,[(s*hw(d0),d0,z0),(s*hw(d1),d1,z1),(s*hw(d1),d1,14.0),(s*hw(d0),d0,14.0)] if d0>2.0 else [(s*hw(d0),d0,z0),(s*hw(d1),d1,z1),(s*hw(d1),d1,z1+.4)],WD,(s*30,6,11))
        flat(b,mir([(10.90,3.40),(11.15,2.95),(9.9,1.5),(8.9,1.5),(8.9,2.08),(10.3,2.5)],s),13.93,WD,-1)
        flat(b,mir([(hw(2.85)-.1,2.85),(10.0,2.2),(11.15,2.95)],s),13.95,WD,1)
    for x in(-8.3,-5.5,0,5.5,8.3):R.put('dl',*P(x,2.75,18.7));R.lamp(P(x,2.72,18.6),120,.05,2500,'spot',(0,.16,-1),angle=88)
    # ---- ceiling
    EL=lambda a,c,n=72:[(a*math.cos(2*math.pi*i/n),18.1+c*math.sin(2*math.pi*i/n)) for i in range(n)]
    Lc=WALL0[1:-1]+[PIER[0],PIER[1],EAR[1]]+S1+S2[1:]+[CO[1]]+OW[::-1]+mir([*PIER,EAR[1],*S1,*S2[1:],CO[1]],-1)[::-1]
    R.add(b);b=B('ceiling');flat(b,Lc,18.7,'xq_white',-1,[EL(13.95,12.95)])
    c=B('cove');I,O,M=EL(13.3,12.3),EL(13.95,12.95),EL(13.42,12.42)
    for i in range(72):
        j=(i+1)%72
        for A,C,z0,z1 in((I,M,17.5,17.85),(M,O,17.85,18.7)):Q(c,[(*A[i],z0),(*A[j],z0),(*C[j],z1),(*C[i],z1)],'xq_cove',(A[i][0]*2,18.1+(A[i][1]-18.1)*2,17),None,True)
    R.add(c)
    sl=[[(-8.95,14.1),(-4.7,15.35),(0,15.95),(4.7,15.35),(8.95,14.1),(10.4,15.95),(5.3,17.1),(0,17.5),(-5.3,17.1),(-10.4,15.95)],[(-8.5,18.3),(-4.6,19.4),(0,19.95),(4.6,19.4),(8.5,18.3),(10.4,20.0),(5.2,21.6),(0,22.1),(-5.2,21.6),(-10.4,20.0)]]
    def fine(L):  # rounder curves through the measured points
        g=lambda a,m,c,t:(a[0]*(1-t)*(1-2*t)+4*m[0]*t*(1-t)+c[0]*t*(2*t-1),a[1]*(1-t)*(1-2*t)+4*m[1]*t*(1-t)+c[1]*t*(2*t-1));return [g(L[0],L[2],L[4],i/14) for i in range(15)]+[g(L[5],L[7],L[9],i/14) for i in range(15)]
    sl=[fine(q) for q in sl];ci=lambda r,n=72:[(r*math.cos(2*math.pi*i/n),11.2+r*math.sin(2*math.pi*i/n)) for i in range(n)]
    NL=[(s*x,d) for x,d in((0,27.35),(3.2,26.8),(6.25,25.7),(9.,24.),(11.2,21.75)) for s in((1,-1) if x else(1,))];nc=lambda x,d,r,n=28:[(x+r*(.93 if abs(x)>11 else 1)*math.cos(2*math.pi*i/n),d+r*(.93 if abs(x)>11 else 1)*math.sin(2*math.pi*i/n)) for i in range(n)]
    flat(b,EL(13.3,12.3),17.5,'xq_panel',-1,sl+[ci(3.42)]+[nc(x,d,1.32) for x,d in NL])
    for q in sl:
        m=(sum(p[0] for p in q)/30,sum(p[1] for p in q)/30)
        for i in range(30):p,r=q[i],q[(i+1)%30];Q(b,[(*p,17.5),(*r,17.5),(*r,17.8),(*p,17.8)],'xq_white',(*m,17.6));Q(b,[(*p,17.8),(*r,17.8),(*r,18.6),(*p,18.6)],'xq_black',(*m,17.9))
        flat(b,q,18.55,'xq_black',-1)
        for i in range(24):
            t=(i+.5)/24;x=-9.2+18.4*t;d=(q[7][1]+q[22][1])/2-.0215*x*x;b.push(Matrix.Translation(P(x,d,18.1)));b.box(-.15,.15,-.28,.28,-.2,.18,'xq_void');b.pop()
    # chandelier: glowing ring, gold field, lotus with 16 petals, gilt clusters
    c=B('chand')
    def ring(r0,z0,r1,z1,m,sm=False,n=72):
        A,C=ci(r0,n),ci(r1,n)
        for i in range(n):j=(i+1)%n;Q(c,[(*A[i],z0),(*A[j],z0),(*C[j],z1),(*C[i],z1)],m,(0,11.2,8),None,sm)
    ring(3.42,17.5,3.30,17.80,'xq_white',True);ring(3.30,17.80,2.72,17.80,'xq_ring');ring(2.72,17.80,2.66,17.68,'xq_gold');ring(2.66,17.68,2.56,17.68,'xq_gold');ring(2.56,17.68,2.50,18.0,'xq_field',True);ring(2.50,18.0,.01,18.12,'xq_field')
    def petal(a,L,w,z0,z1,m):
        q=[(.12,.10),(.45,.62),(.72,.98),(.88,.70),(1,0),(.88,-.70),(.72,-.98),(.45,-.62),(.12,-.10)];ca,sa=math.cos(a),math.sin(a)
        f=lambda k,o:[(L*(u*k+(1-k)*.55)*ca-v*w*k*sa,11.2+L*(u*k+(1-k)*.55)*sa+v*w*k*ca,z0+(z1-z0)*u-o) for u,v in q];A=f(1,0);C=f(.84,.012);Q(c,A,'xq_gold',(0,11.2,5));Q(c,C,m,(0,11.2,5))
        for r in(-.33,0,.33):p,e=(L*.16*ca,11.2+L*.16*sa),(L*.86*ca-r*w*1.2*sa,11.2+L*.86*sa+r*w*1.2*ca);g=(-.012*sa,.012*ca);Q(c,[(p[0]-g[0],p[1]-g[1],z0-.02+(z1-z0)*.16),(p[0]+g[0],p[1]+g[1],z0-.02+(z1-z0)*.16),(e[0]+g[0],e[1]+g[1],z0-.02+(z1-z0)*.86),(e[0]-g[0],e[1]-g[1],z0-.02+(z1-z0)*.86)],'xq_gold',(0,11.2,5))
    for i in range(16):petal(2*math.pi*i/16,1.50,.27,17.84,17.98,'xq_petal')
    for i in range(12):petal(2*math.pi*(i+.5)/12,1.02,.24,17.70,17.90,'xq_petal2')
    c.push(Matrix.Translation(P(0,11.2,17.66)));c.ball(.26,0,0,0,'xq_rose',12);c.pop();R.add(c)
    for i in range(20):t=2*math.pi*i/20;R.put('bead',*P(2.12*math.cos(t),11.2+2.12*math.sin(t),18.03),math.degrees(-t))
    for i in range(30):t=2*math.pi*(i+.5)/30;R.put('dl',*P(4.05*math.cos(t),11.2+4.05*math.sin(t),17.5))
    for i in range(24):t=2*math.pi*(i+.5)/24;R.put('dl',*P(3.0*math.cos(t),11.2+3.0*math.sin(t),17.775))
    # small lamps, unprojected from photo 01 (right half; mirrored)
    IN=[(5.3,11.75),(6.4,11.87),(7.45,12.),(8.5,12.1),(9.6,12.25),(10.65,12.4),(11.7,12.5),(5.3,10.5),(6.35,10.4),(7.4,10.3),(8.5,10.2),(9.55,10.05),(5.05,9.4),(6.05,9.),(7.05,8.65),(4.6,8.35),(5.5,7.75),(3.9,7.4),(5.1,12.9),(6.1,13.25),(7.1,13.6),(7.9,13.85),(4.62,14.),(5.55,14.5),(4.,14.9),(1.65,19.),(3.35,18.8),(5.1,18.42),(7.1,17.9),(10.15,17.35),(11.05,17.9),(12.,18.45),(2.6,23.75),(5.1,22.9),(7.35,21.6),(3.2,24.95),(5.75,23.95),(8.0,22.5)]
    OUT=[(9.2,8.05),(10.2,7.7),(11.25,7.35),(12.2,7.0),(7.,6.3),(7.95,6.3),(8.8,5.8),(9.75,5.2),(5.55,5.0),(6.4,4.6),(3.9,4.85),(4.5,4.3),(1.3,4.6),(2.7,4.7),(11.9,9.85),(12.9,9.75),(14.05,12.9),(15.6,12.6),(14.35,14.5),(15.8,14.25),(14.7,16.3),(15.8,16.2),(14.85,18.25),(14.8,20.25),(16.,19.95),(15.3,24.7),(14.6,27.2),(13.4,29.2),(12.2,28.9),(10.8,29.95),(11.7,31.0),(8.95,31.4),(6.85,32.6),(4.65,33.4),(2.4,34.)]
    for s in(1,-1):
        for x,d in IN:R.put('dl',*P(s*x,d,17.5))
        for x,d in OUT:R.put('dl',*P(s*x,d,18.7))
    R.put('dl',*P(0,19.1,17.5));R.put('dl',*P(0,24.6,17.5));R.put('dl',*P(0,34.2,18.7))
    for x,d in NL:
        A,C,D_=nc(x,d,1.42),nc(x,d,1.32),nc(x,d,1.02)
        for i in range(28):
            j=(i+1)%28;flat(b,[A[i],A[j],C[j],C[i]],17.485,'xq_white',-1);Q(b,[(*A[i],17.485),(*A[j],17.485),(*A[j],17.5),(*A[i],17.5)],'xq_white',(2*A[i][0]-x,2*A[i][1]-d,17.4));Q(b,[(*C[i],17.485),(*C[j],17.485),(*D_[j],17.88),(*D_[i],17.88)],'xq_cone',(x,d,17.3),None,True)
        flat(b,D_,17.88,'xq_nine',-1);q=nc(x,d,1.17,12)
        for i in range(12):y=P(*q[i],17.655);b.face([(y[0]+.07*math.cos(-g*math.pi/3),y[1]+.07*math.sin(-g*math.pi/3),y[2]) for g in range(6)],'xq_bulb')
    # lamps under the balconies: columns 1.85 m apart along the front, 2 deep at the sides, 3-5 at the rear
    for z,E in((5.7,(1.25,3.1,5.7)),(10.8,(1.4,3.0,4.45,6.0,7.5))):
        n=0;S=on(1.25,s=99)[2]
        while n*1.85<S-1:
            p,q,_=on(1.25,s=n*1.85+.01);i=min(range(len(FR)),key=lambda i:math.dist(off(i,1.25),p))
            for e in E:
                if e<EM[i]-.45 and not(n==0 and z>6 and e==99):
                    for s in((1,-1) if n else (1,)):R.put('dl',*P(s*(p[0]+q.x*(e-1.25)),p[1]+q.y*(e-1.25),z))
            n+=1
    R.add(b);stage(R);stairs(R);chairs(R)
    # ---- light
    for x,d,w,sx_,sy_ in((0,11.3,2200,21,5.2),(0,19,650,19,1),(0,25.,850,21,2.4)):R.lamp(P(x,d,17.3),w,(sx_,sy_),5300,'area')
    for s in(1,-1):
        for x,d,w,a,c in((14.8,16,200,2,9),(11.5,30.,220,4,3)):R.lamp(P(s*x,d,18.5),w,(a,c),4900,'area')
        for x,d,w,a,c in((14.6,15,80,1.4,8),(11.3,26.8,120,5,3.4)):
            for z in(5.6,10.7):R.lamp(P(s*x,d,z),w,(a,c),4900,'area')
    for z in(5.6,10.7):R.lamp(P(0,31.3,z),270,(14.4,4),4900,'area')
    for s in(1,-1):      # lamps on the folded wall of level 3
        for x,d in((15.3,24.7),(14.6,27.2),(13.4,29.2),(11.7,31.0)):n=V((x*WB_/WA,(d-WC)*WA/WB_,0)).normalized();R.lamp(P(s*(x-n.x*.12),d-n.y*.12,18.6),70,.05,2500,'spot',(s*n.x*.30,-n.y*.30,-1),angle=84)
    R.lamp(P(0,18,12.9),430,(17,15),6000,'area',(0,0,1))      # what the walls and floor throw back to the ceiling, kept neutral as in photo 01
    R.exit(-XE-.85,-XE+.95,-.35,.72,0)
    R.view('台上回望',P(0,-1.8,1.6),P(0,20,12.0),80)
    R.view('望舞台',P(0,27.44,T2(0)+1.6),P(0,0,6.2),62)
    R.view('池座后排',P(10.1,24.45,2.05+1.6),P(-8.5,9,8.6),80)
    R.view('二层侧座',P(15.9,20.6,T2(2)+1.6),P(-7.5,11,7.0),80)
    R.view('三层看台',P(15.9,20.6,T3(2)+1.6),P(-9,20.2,11.0),76)
    R.view('池座座椅',P(6.5,9.8,ZR(3)+1.6),P(-7,18.5,1.6),50)
    R.view('仰望莲灯',P(-6.5,19.0,ZR(12)+1.6),P(.6,12.6,17.5),62)
    return R
def stage(R):
    b=B('stage');s3=S3[min(range(13),key=lambda i:abs(S3[i][0]-9.8)+(S3[i][1]<1.2)*9):]
    AI=[(9.62*i/12,RS(9.62*i/12,25.68)) for i in range(13)]
    h=AI+[(9.62,s3[0][1]-.1)]+s3[1:]+[(9.0,-.2),(12.,-.2),(12.,-7.)];flat(b,h+mir(h,-1)[::-1][:-1],0,SG)
    for s in(1,-1):
        for i in range(12):flat(b,mir([AP[i],AP[i+1],AI[i+1],AI[i]],s),0,HN)
        flat(b,mir([(9.8,AP[-1][1]),(9.62,AI[-1][1]),(9.62,s3[0][1]-.1),(9.8,s3[0][1])],s),0,HN);path(b,mir([(9.8,AP[-1][1]),(9.8,s3[0][1]-.05)],s),Z1,0,WD,(s*12,4))
        for j in range(4):x=9.8+.28*j;box(b,*sorted((s*x,s*(x+.28))),3.35,4.55,Z1,-.17*(j+1),HN,'b'+('w' if s>0 else 'e'))
        # black legs and masking
        for d,x0 in((-.5,9.3),(-2.3,9.3),(-4.1,9.4)):Q(b,[(s*x0,d,0),(s*12,d,0),(s*12,d,13),(s*x0,d,13)],'xq_void',(0,9,5))
        Q(b,[(s*12,-7,0),(s*12,0,0),(s*12,0,13),(s*12,-7,13)],'xq_black',(0,-3,5));Q(b,[(s*8.95,.01,0),(s*9.35,-.5,0),(s*9.35,-.5,13),(s*8.95,.01,13)],'xq_black',(0,-1,5))
    F=mir(AP,-1)[::-1]+AP[1:];w=lens(F)[-1];path(b,F,Z1,0,WD,(0,20),[(w/2+x-.24,w/2+x+.24,-.52,-.36,'xq_black',.05) for x in(-7.7,-4.7,-1.7,1.7,4.7,7.7)])
    Q(b,[(-12,-.05,10.8),(12,-.05,10.8),(12,-.05,13),(-12,-.05,13)],'xq_black',(0,9,5));flat(b,[(-12,0),(12,0),(12,-7),(-12,-7)],12.6,'xq_black',-1)
    Q(b,[(-12,-6.3,0),(12,-6.3,0),(12,-6.3,13),(-12,-6.3,13)],'xq_black',(0,9,5))
    box(b,-7.6,7.6,-.42,-.30,9.3,10.8,'xq_led','t')                               # title screen
    c=B('drape');L=[(-9.6+19.2*i/220,-5.9+.10*math.sin(i*.95)+.03*math.sin(i*.31)) for i in range(221)];path(c,L,0,11.6,'xq_yellow',(0,9),sm=True);R.add(c)
    Q(b,[(-7.,-5.2,1.6),(7.,-5.2,1.6),(7.,-5.2,9.4),(-7.,-5.2,9.4)],'xq_screen',(0,9,5))
    for a in((-7.12,7.12,1.48,1.6),(-7.12,7.12,9.4,9.52),(-7.12,-7,1.6,9.4),(7,7.12,1.6,9.4)):box(b,a[0],a[1],-5.24,-5.19,a[2],a[3],'xq_black','s')
    box(b,-2.35,2.35,-3.5,-2.65,0,.77,'xq_red','b')                                # red-draped table
    for i in range(23):x=-2.3+i*.2;Q(b,[(x,-2.645,.02),(x+.06,-2.62,.02),(x+.06,-2.635,.7),(x,-2.645,.7)],'xq_red',(x,9,.5))
    for x in(-.75,.75):R.put('chair',*P(x,-3.85,0),0);b.push(Matrix.Translation(P(x,-2.85,.77)));b.box(-.06,.06,-.04,.04,0,.02,'xq_body','b');b.tube((0,0,.02),(0,.10,.34),.006,'xq_body',5);b.pop();x_=P(x+.35,-2.9,.77);b.cyl(.04,x_[2],x_[2]+.10,'white',x_[0],x_[1],8)
    c=P(-7.0,-1.0,0);b.push(Matrix.Translation(c)@Matrix.Rotation(math.radians(14),4,'Z'));b.box(-.28,.28,-.2,.2,0,.06,HN,'b');b.box(-.22,.22,-.15,.15,.06,1.02,HN,'bt');b.box(-.33,.33,-.27,.24,1.02,1.12,HN);b.tube((-.05,.1,1.12),(-.05,.16,1.45),.006,'xq_body',5);b.pop()
    for x in(-3.9,-3.1):c=P(x,-3.0,0);b.push(Matrix.Translation(c));prof(b,[(-.22,0),(-.22,.18),(.02,.40),(.24,.10),(.24,0)][::-1],-.30,.30,'xq_ped');b.pop()
    R.add(b);R.lamp(P(0,-2.6,12.3),520,(13,2.),4300,'area',(0,.22,-1))
def stairs(R):
    """plain enclosed stair outside the rear door at +x, one door per level: position after the ring stairs of plans 10-12, form inferred"""
    b=B('stairs');C,G='xq_cream','xq_gran';x0,x3=4.95,10.6;W3=lambda x:WR(x)+.33
    zz=[2.8,8.15,14.77];top=17.7;cv=[x0+(x3-x0)*i/8 for i in range(9)];cur=lambda a,c:[(x,W3(x)) for x in[a]+[q for q in cv if a<q<c]+[c]]
    for z0,z1,zd in((2.8,8.15,2.8),(8.15,14.77,8.15),(14.77,top,14.77)):
        path(b,cur(x0,XE-.76),z0,z1,C,(8,40));path(b,cur(XE+.76,x3 if z0>3 else 7.75),z0,z1,C,(8,40));p,q=XE-.76,XE+.76;Q(b,[(p,W3(p),zd+2.3),(q,W3(q),zd+2.3),(q,W3(q),z1),(p,W3(p),z1)],C,(8,40,z1))
    dn=36.25
    def land(xa,xb,z,th=.16):flat(b,cur(xa,xb)+[(xb,dn),(xa,dn)],z,G);flat(b,cur(xa,xb)+[(xb,dn),(xa,dn)],z-th,C,-1);Q(b,[(xa,dn,z-th),(xb,dn,z-th),(xb,dn,z),(xa,dn,z)],C,(xa,60,z))
    def flight(xa,xb,z,n,r,d0,dr):
        for j in range(n):
            d=d0+dr*.28*j;zb=z+r*j;Q(b,[(xa,d,zb),(xb,d,zb),(xb,d,zb+r),(xa,d,zb+r)],C,(xa,d-dr*9,zb))
            if j<n-1:flat(b,[(xa,d),(xb,d),(xb,d+dr*.28),(xa,d+dr*.28)],zb+r,G)
        e=d0+dr*.28*(n-1);Q(b,[(xa,d0,z-.12),(xb,d0,z-.12),(xb,e,z+r*(n-1)-.12),(xa,e,z+r*(n-1)-.12)],C,(xa,d0,-99));b.tube(P(xa+.09,d0,z+1.0),P(xa+.09,e,z+r*(n-1)+1.0),.022,'xq_door',6);b.tube(P(xb-.09,d0,z+1.0),P(xb-.09,e,z+r*(n-1)+1.0),.022,'xq_door',6)
    def shaft(xa,z0,z1,n,last):
        r=(z1-z0)/(4*n);xm=xa+1.35;de=dn+.28*(n-1);xb=xa+2.7
        for k in(0,2):flight(xa,xm-.05,z0+k*n*r,n,r,dn,1);flight(xm+.05,xb,z0+(k+1)*n*r,n,r,de,-1)
        for k in(1,3):
            z=z0+k*n*r;flat(b,[(xa,de),(xb,de),(xb,de+1.3),(xa,de+1.3)],z,G);flat(b,[(xa,de),(xb,de),(xb,de+1.3),(xa,de+1.3)],z-.16,C,-1);Q(b,[(xa,de,z-.16),(xb,de,z-.16),(xb,de,z),(xa,de,z)],C,(xa,0,z))
        flat(b,[(xm,dn),(xb,dn),(xb,de+1.3),(xa,de+1.3),(xa,de),(xm,de)],z0,G);box(b,xa,xm-.05,dn,dn+.08,z1-.16,z1+1.05,C,'b')
        zt=last;box(b,xm-.05,xm+.05,dn,de,z0-.02,z1+1.0,C,'b');Q(b,[(xa,dn,z0-.2),(xa,de+1.3,z0-.2),(xa,de+1.3,zt),(xa,dn,zt)],C,(xa+1,38,z0));Q(b,[(xb,dn,z0-.2),(xb,de+1.3,z0-.2),(xb,de+1.3,zt),(xb,dn,zt)],C,(xa+1,38,z0));Q(b,[(xa,de+1.3,z0-.2),(xb,de+1.3,z0-.2),(xb,de+1.3,zt),(xa,de+1.3,zt)],C,(xa+1,30,z0));flat(b,[(xa,dn),(xb,dn),(xb,de+1.3),(xa,de+1.3)],zt,C,-1)
        return z0+2*n*r,de
    m1,e1=shaft(x0,2.8,8.15,8,11.4);m2,e2=shaft(7.9,8.15,14.77,10,top)
    flat(b,cur(x0,7.75)+[(7.75,dn+.02),(x0,dn+.02)],2.8,G);land(x0,7.75,m1);land(x0,x3,8.15);land(7.75,x3,m2);land(x0,x3,14.77);flat(b,cur(x0,x3)+[(x3,dn),(x0,dn)],top,C,-1)
    for x,z0,z1,s in((x0,2.8,top,1),(7.75,2.8,8.0,-1),(x3,8.15,top,-1)):Q(b,[(x,W3(x),z0),(x,dn,z0),(x,dn,z1),(x,W3(x),z1)],C,(x+s*2,35,z0))
    Q(b,[(7.75,W3(7.75),m2-.16),(7.75,dn,m2-.16),(7.75,dn,m2+1.05),(7.75,W3(7.75),m2+1.05)],C,(6,35,m2));Q(b,[(7.80,W3(7.8),m2),(7.80,dn,m2),(7.80,dn,m2+1.05),(7.80,W3(7.8),m2+1.05)],C,(9,35,m2))
    box(b,7.65,7.9,dn-.0,dn+.1,2.8,top,C,'bt')
    Q(b,[(x0,dn,11.4),(7.75,dn,11.4),(7.75,dn,top),(x0,dn,top)],C,(6,30,12))       # nothing to climb beyond level 3
    for x,d,z in((6.3,35.3,m1-.2),(6.3,38.9,8.0),(9.2,39.4,11.3),(7.8,35.2,17.6)):
        R.lamp(P(x,d,z-.1),75,.18,4000);R.put('dl',*P(x,d,z-.0))
    R.add(b)
def chairs(R):
    """1887 seats after plans 10-12 (698 + 374 + 427 + 388)"""
    n={}
    nb=B('nums');W0,W1=[(x,d) for x,d in WALL]+[(0,0)],len(WALL)+1
    def inside(x,d):
        c=False
        for i in range(W1):
            (a,e),(f,g)=W0[i],W0[i-1]
            if (e>d)!=(g>d) and x<(f-a)*(d-e)/(g-e)+a:c=not c
        return c
    def clear(x,d,tx,td):
        """moves a seat forward until its back is clear of the folded wall"""
        l=math.hypot(tx-x,td-d);u,v=(tx-x)/l,(td-d)/l
        if abs(x)>9 and d>21.8:
            for _ in range(10):
                if all(inside(x-u*.40+v*o,d-v*.40-u*o) for o in(-.28,0,.28)):break
                x+=u*.03;d+=v*.03
        return x,d
    def put(k,x,d,z,tx,td,lo=True):x,d=clear(x,d,tx,td);n[k]=n.get(k,0)+1;R.put('seat_lo' if lo else 'seat',x,YD-d,z-ZD,math.degrees(math.atan2(-(tx-x),(YD-td)-(YD-d))))
    def end(x,d,z,tx,td,side,num=0):
        """side +1: the outer end on the seat's right"""
        x,d=clear(x,d,tx,td);a=math.atan2(-(tx-x),d-td);c_,s_=math.cos(a),math.sin(a)
        if num:
            o=.329 if side>0 else -.329;f=lambda v,w:(x+o*c_-v*s_,YD-d+o*s_+v*c_,z-ZD+w);i,j=(num-1)%5,(num-1)//5;v0,v1=(-.155,-.045) if side>0 else(-.045,-.155);nb.face([f(v0,.375),f(v1,.375),f(v1,.485),f(v0,.485)],'ins_xqhxt_hall_num',[(i/5,.8-j/5),(i/5+.2,.8-j/5),(i/5+.2,1-j/5),(i/5,1-j/5)])
        R.put('endp',x+math.cos(a)*.29*side,YD-d+math.sin(a)*.29*side,z-ZD,math.degrees(a)) if side>0 else R.put('endp',x-math.cos(a)*.325,YD-d-math.sin(a)*.325,z-ZD,math.degrees(a))
    PT=.546;SIDE=[5,6,7,8]+[9]*11+[8,7,5]
    def ring(k,R0,c0,z,A,lo,T=None):
        """seats at the angles A on the ring round (0,c0); T: number of the row"""
        for i,a in enumerate(A):
            x,d=R0*math.sin(a),c0+R0*math.cos(a);put(k,x,d,z,0,c0,lo)
        for i,sd_ in((0,-1),(-1,1)):x,d=R0*math.sin(A[i]),c0+R0*math.cos(A[i]);end(x,d,z,0,c0,sd_,T)
    # looking towards the stage the seat's right is +x
    for r in range(1,20):
        c=22 if r%2==0 else 21;st=PT/RR(r);ring('stalls',RR(r),-19,ZR(r) if r>1 else Z1,[(i-(c-1)/2)*st for i in range(c)],False,r)
        if r<19:
            a0=math.asin(7.33/RR(r));A=[a0+i*st for i in range(SIDE[r-1])];ring('stalls',RR(r),-19,ZR(r) if r>1 else Z1,A,False,r);ring('stalls',RR(r),-19,ZR(r) if r>1 else Z1,[-a for a in A[::-1]],False,r)
    for r in range(20,26):c=22 if r<25 else 20;st=PT/RR(r);ring('l1',RR(r),-19,ZR(r),[(i-(c-1)/2)*st for i in range(c)],True,r)
    for k,m in enumerate((12,13,14,14,14,12)):
        R_=17.45+.93*k;a0=math.asin(7.55/R_);A=[a0+i*PT/R_ for i in range(m)];A=[a for a in A if (lambda x,d:d>22.95 and x<WA-.62 and (d<WC or (x/(WA-.55))**2+((d-WC)/(WB_-.55))**2<1))(R_*math.sin(a),11.8+R_*math.cos(a))]
        ring('l1',R_,11.8,2.2+.12*k,A,True,20+k);ring('l1',R_,11.8,2.2+.12*k,[-a for a in A[::-1]],True,20+k)
    def file(k,x,d0,c,z):
        for s in(1,-1):
            for i in range(c):put(k,s*x,d0+i*PT,z,0,d0+i*PT)
            for i,o in((0,1),(c-1,-1)):end(s*x,d0+i*PT,z,0,d0+i*PT,o*s)
    file('l1',14.03,10.6,17,1.75);file('l1',14.95,11.1,16,2.12);file('l1',16.32,12.5,14,2.5)
    def rows(k,z0,rs,cen,wing,arms):
        for i,c in enumerate(cen):
            e=1.1+.967*i;z=z0+rs*i;L=[]
            for j in range(c):
                p,q,_=on(e,s=abs((j-(c-1)/2)*PT)+1e-6);s=1 if j>=(c-1)/2 else -1;L.append((s*p[0],p[1],s*q.x,q.y));put(k,s*p[0],p[1],z,s*(p[0]-q.x),p[1]-q.y)
            for (x,d,u,v),o in((L[0],-1),(L[-1],1)):end(x,d,z,x-u,d-v,o,i+1)
        for i,c in enumerate(wing):
            e=1.1+.967*i;z=z0+rs*i;s0=on(e,x=6.95)[2];L=[]
            for j in range(c):
                p,q,_=on(e,s=s0+j*PT);t=min(range(len(FR)),key=lambda t:math.dist(off(t,e),p))
                if p[1]<21.55 or p[0]>WA-.45 or (p[1]>WC and (p[0]/(WA-.42))**2+((p[1]-WC)/(WB_-.42))**2>1):break
                L.append((p,q))
            for s in(1,-1):
                for p,q in L:put(k,s*p[0],p[1],z,s*(p[0]-q.x),p[1]-q.y)
                if L:
                    for (p,q),o in((L[0],-1),(L[-1],1)):end(s*p[0],p[1],z,s*(p[0]-q.x),p[1]-q.y,o*s,i+1)
        for i,(d0,c) in enumerate(arms):file(k,14.6+.9*i,d0,c,z0+rs*i)
    rows('l2',6.35,.30,[20]*7+[15],[16,17,17,16,14,11,8],[(11.2,16),(11.7,15),(12.2,14)])
    rows('l3',11.65,.52,[20]*7,[15,16,17,15,13,10,8],[(10.6,17),(14.6,10),(14.6,10)])
    R.add(nb);print('SEATS',n,sum(n.values()),'LAMPS',len(R.lamps))
