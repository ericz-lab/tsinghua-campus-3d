"""Textures and signs of 工字厅西厅, all drawn here (numpy + pillow). <python> tex/in_gongzi_west_make.py [name ...]"""
import numpy as np,os,sys,math,random
from PIL import Image,ImageDraw,ImageFilter,ImageFont
T=os.path.dirname(os.path.abspath(__file__))+'/';P_='in_gongzi_west_'
def noise(h,w,fy,fx,seed,oct=4,per=True):
    """tileable value noise 0..1; fy, fx = cells over the picture"""
    r=np.random.default_rng(seed);o=np.zeros((h,w));a=1;s=0
    for k in range(oct):
        gy,gx=max(1,int(fy*2**k)),max(1,int(fx*2**k));g=r.random((gy,gx));y=np.arange(h)/h*gy;x=np.arange(w)/w*gx;j=y.astype(int);i=x.astype(int);v=(y-j);u=(x-i);v=(v*v*(3-2*v))[:,None];u=(u*u*(3-2*u))[None];j2=(j+1)%gy;i2=(i+1)%gx
        o+=a*((g[j][:,i]*(1-u)+g[j][:,i2]*u)*(1-v)+(g[j2][:,i]*(1-u)+g[j2][:,i2]*u)*v);s+=a;a*=.5
    return o/s
def save(n,c,h=None,r=.5,k=2.,q=90):
    c=np.clip(c,0,255).astype('u1');Image.fromarray(c).save(T+P_+n+'_c.jpg',quality=q);H,W=c.shape[:2]
    h=np.zeros((H,W)) if h is None else h;gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;N=np.dstack([-gx,gy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
    Image.fromarray(((N*.5+.5)*255).astype('u1')).resize((512,512),3).save(T+P_+n+'_n.png');r=np.full((H,W),r) if np.isscalar(r) else r;Image.fromarray((np.clip(r,0,1)*255).astype('u1')).resize((512,512),3).save(T+P_+n+'_r.jpg',quality=88)
mix=lambda a,b,t:np.asarray(a,float)*(1-t[...,None])+np.asarray(b,float)*t[...,None]
def wood(n,a,b,c,rough,seed,fig=1.,k=.45):
    """grain runs along v"""
    S=1024;w=noise(S,S,2,5,seed,4);x=np.arange(S)[None]/S;l=(np.sin(2*np.pi*(x*9+w*3.2*fig))*.5+.5);fine=noise(S,S,10,220,seed+1,2);pore=noise(S,S,26,400,seed+2,1);big=noise(S,S,2,3,seed+3,3)
    t=np.clip(.45*l+.45*fine+.35*(big-.5),0,1);C=mix(a,b,t);C=mix(C,c,np.clip((pore-.78)*3,0,.55)*(fine>.4));save(n,C,fine*.5-pore*.3,rough+.10*(fine-.5),k)
def d_wood():
    wood('wood',(122,85,42),(148,106,55),(92,60,30),.33,1,.45);wood('mid',(98,65,38),(126,86,51),(66,42,26),.35,21,.6);wood('dark',(72,42,27),(98,59,37),(48,27,17),.36,5,.6);wood('black',(54,35,26),(78,51,37),(33,21,16),.38,9,.6);wood('lac',(42,13,10),(61,21,16),(29,10,9),.16,13,.6,.10);wood('desk',(82,46,26),(108,62,35),(56,30,18),.2,17,1.1)
def d_stone():
    S=1024;C=mix((176,167,150),(194,185,167),noise(S,S,6,6,21,5));sp=noise(S,S,150,150,22,2);C-=((sp>.68)*10)[...,None];r=np.random.default_rng(3);h=np.ones((S,S))
    for j in range(2):
        for i in range(2):C[j*512:(j+1)*512,i*512:(i+1)*512]+=r.normal(0,3.5)
    for k in(0,512):C[k:k+3]=(140,132,118);C[:,k:k+3]=(140,132,118);h[k:k+3]=0;h[:,k:k+3]=0
    save('stone',C,h,.32+.06*sp,1.)
# ------------------------------------------------------------------ carpet: one quarter, the pattern is mirrored about both axes (seen in the rectified photo 04)
CW,CL=2.55,4.05
def d_carpet():
    K=800;W,H=int(CW*K),int(CL*K);im=Image.new('RGB',(W,H),(226,194,112));d=ImageDraw.Draw(im);rg=random.Random(4);p=lambda q:(q[0]*K,q[1]*K)
    VI=(186,118,70);VD=(164,104,66);CR=(246,228,184);CO=(216,164,92);YE=(236,180,48);YL=(246,218,138);BR=(130,98,80);BO=(222,184,116)
    def cr(P,n=14):
        P=[P[0]]+list(P)+[P[-1]];o=[]
        for a,b,c,e in zip(P,P[1:],P[2:],P[3:]):
            for i in range(n):t=i/n;o.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in(0,1)))
        return o+[P[-2]]
    def line(L,w0,w1,c):
        for i,q in enumerate(L):
            r=(w0+(w1-w0)*i/len(L))*K/2;x,y=p(q);d.ellipse((x-r,y-r,x+r,y+r),fill=c)
            if i:d.line([p(L[i-1]),(x,y)],fill=c,width=max(1,int(2*r)))
    def curl(x,y,a,s,side):
        L=[]
        for i in range(26):
            t=i/25;L.append((x,y));a+=side*(.02+.30*t*t);st=s*.085*(1-.55*t);x+=st*math.cos(a);y+=st*math.sin(a)
        line(L,.008,.011,VI);r=.011*K;X,Y=p(L[-1]);d.ellipse((X-r,Y-r,X+r,Y+r),fill=VI)
    def leaf(x,y,a,s):
        """cream tulip leaf with three points"""
        q=[(0,0),(.30,.30),(.62,.36),(1.0,.52),(.80,.16),(1.18,0),(.80,-.16),(1.0,-.52),(.62,-.36),(.30,-.30)]
        for e,c in((1.12,CO),(.94,CR)):d.polygon([p((x+s*(math.cos(a)*(u*e-(e-1)*.5)-math.sin(a)*v*e),y+s*(math.sin(a)*(u*e-(e-1)*.5)+math.cos(a)*v*e))) for u,v in q],fill=c)
        d.line([p((x,y)),p((x+s*.7*math.cos(a),y+s*.7*math.sin(a)))],fill=(226,186,120),width=3)
    def vine(P,w=.016,dress=1):
        L=cr(P);line(L,w,w*.75,VI);n=len(L);k=5;sd=1
        while dress and k<n-6:
            a=math.atan2(L[k+1][1]-L[k][1],L[k+1][0]-L[k][0]);x,y=L[k];e=rg.random();b=a+sd*rg.uniform(.6,.95)
            if e<.72:
                m=(x+.055*math.cos(b),y+.055*math.sin(b));line(cr([(x,y),m,(m[0]+.045*math.cos(b+sd*.4),m[1]+.045*math.sin(b+sd*.4))],6),.009,.007,VI);leaf(m[0]+.045*math.cos(b+sd*.4),m[1]+.045*math.sin(b+sd*.4),b+sd*.4,rg.uniform(.085,.125))
            elif e<.86:hook(x,y,b,.11)
            else:curl(x,y,b,.22*rg.uniform(.8,1.1),sd)
            sd=-sd;k+=rg.randint(4,7)
    def hook(x,y,a,s=.10):
        """short twig that ends in two curls turned away from each other, the small anchors all over the photos"""
        X,Y=x+s*.7*math.cos(a),y+s*.7*math.sin(a);line([(x,y),(X,Y)],.009,.009,VD)
        for t in(-1,1):
            L=[];u,v,b=X,Y,a+t*.5
            for i in range(9):L.append((u,v));b+=t*.30;u+=s*.115*math.cos(b);v+=s*.115*math.sin(b)
            line(L,.009,.007,VD);r=.009*K;q=p(L[-1]);d.ellipse((q[0]-r,q[1]-r,q[0]+r,q[1]+r),fill=VD)
    def petals(x,y,r0,r1,n,o,c,e,kx=1.,ky=1.,w=.007):
        for i in range(n):
            a=i/n*2*math.pi+o;X,Y=p((x+r0*kx*math.cos(a),y+r0*ky*math.sin(a)))
            for q,cc in((r1+w,e),(r1,c)):d.ellipse((X-q*kx*K,Y-q*ky*K,X+q*kx*K,Y+q*ky*K),fill=cc)
    def rosette(x,y,s=1.):
        """brown flower, longer than wide: two rings of petals drawn round with a thin gold line, small pale heart (04 and 06 rectified, 09)"""
        kx,ky=.86,1.18
        petals(x,y,.108*s,.044*s,8,.39,BR,BO,kx,ky);petals(x,y,.058*s,.030*s,8,0,(150,116,96),BO,kx,ky,.005)
        for q,c in((.040,BO),(.032,(140,106,86)),(.017,(250,240,214))):X,Y=p((x,y));q*=K*s;d.ellipse((X-q*kx,Y-q*ky,X+q*kx,Y+q*ky),fill=c)
    def mum(x,y,a,s=1.):
        """yellow blossom seen from the side: scalloped petals, each with a pale rim"""
        R=lambda u,v:p((x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)))
        for v0,k,n,c in((.040,1.,2,YE),(-.030,.80,2,(238,196,96)),(.004,.55,1,(226,166,66))):
            for i in range(-n,n+1):
                t=i/n;X,Y=R(t*.125*s*k,v0*s*(1-t*t*.8));q=.040*s*(1-.30*abs(t))
                for z,cc in((q+.006,YL),(q,c)):d.ellipse((X-z*K,Y-z*K,X+z*K,Y+z*K),fill=cc)
        X,Y=R(0,-.03*s);q=.016*s*K;d.ellipse((X-q,Y-q,X+q,Y+q),fill=(204,126,58))
    def peony(x,y,s=1.):
        for r0,r1,n,c in((.125,.046,11,(238,206,132)),(.082,.042,9,(236,199,116)),(.040,.034,6,(240,210,138))):petals(x,y,r0*s,r1*s,n,r0*30,c,(246,224,164),.95,1.12,.005)
        X,Y=p((x+.03*s,y+.02*s));r=.020*s*K;d.ellipse((X-r,Y-r,X+r,Y+r),fill=(224,168,84))
    # stems on the centre line, then the big scrolls (metres: across, along; from the rectified photo)
    for v0 in(0,1.49,3.0):
        line(cr([(0,v0+.13),(0,v0+.36)]),.016,.014,VI)
        for P in([(0,.34),(.06,.44),(.13,.53),(.15,.63),(.12,.70)],[(0,.32),(.10,.40),(.20,.42),(.27,.38),(.26,.33)],[(0,.38),(.03,.48),(.055,.56),(.04,.63)]):line(cr([(u,v0+v) for u,v in P]),.013,.010,VI)
        leaf(.05,v0+.29,-.5,.075);leaf(.21,v0+.45,.9,.085);leaf(.085,v0+.72,1.5,.085);hook(.14,v0+.56,.15,.085)
        for t in(-1,1):       # the brackets on both sides of each brown flower
            hook(.155,v0+t*.055,t*.75,.095);line(cr([(.10,v0+t*.17),(.17,v0+t*.20),(.23,v0+t*.16),(.25,v0+t*.09)]),.010,.009,VI)
    vine([(.42,.0),(.62,.03),(.80,.13),(.90,.32),(.85,.55),(.70,.72)]);vine([(.33,.70),(.52,.74),(.70,.72),(.86,.80),(.94,.98),(.86,1.15),(.72,1.23),(.42,1.28)]);vine([(.94,.98),(1.12,1.0),(1.35,1.05),(1.56,1.14),(1.72,1.32)]);vine([(.88,.45),(1.02,.38),(1.12,.22),(1.14,.10)]);vine([(1.14,0),(1.30,.06),(1.42,.03)],.014)
    vine([(.33,1.86),(.48,1.88),(.60,1.94),(.67,2.08),(.60,2.32),(.40,2.40)]);vine([(.60,1.94),(.85,2.0),(1.03,1.85),(1.13,1.62),(1.15,1.53)]);vine([(.85,2.0),(1.05,2.08),(1.20,2.14)],.014);vine([(.60,2.32),(.80,2.38),(1.0,2.24),(1.25,2.32),(1.45,2.48),(1.50,2.62)]);vine([(1.0,2.24),(1.08,2.42),(1.06,2.66),(.96,2.86)]);vine([(.17,1.30),(.0,1.42)],.014,0)
    vine([(.33,2.42),(.17,2.48),(.09,2.60),(.05,2.72),(0,2.84)],.016,0);leaf(.10,2.60,.5,.10);leaf(.17,2.49,-1.2,.09);leaf(.08,1.10,1.0,.12);leaf(.19,.98,2.2,.11);vine([(.40,1.20),(.26,1.10),(.18,1.13)],.012,0);vine([(.42,2.98),(.62,3.0),(.82,3.12),(.92,3.32),(.86,3.55)]);vine([(.82,3.12),(1.05,3.05),(1.25,2.92),(1.38,2.78)]);vine([(1.60,.10),(1.74,.28),(1.70,.48),(1.55,.58)]);vine([(1.62,.70),(1.80,.86),(1.95,1.05),(1.88,1.35),(1.70,1.50)]);vine([(1.70,1.50),(1.82,1.72),(1.98,1.95),(1.86,2.2),(1.66,2.36)]);vine([(1.66,2.76),(1.85,2.90),(1.95,3.12),(1.80,3.36),(1.45,3.42),(1.18,3.30),(1.0,3.40)])
    for q in((0,0),(1.54,0),(0,1.49),(1.49,2.69),(1.41,1.94),(.36,3.08)):rosette(*q,1. if q!=(1.41,1.94) else .8)
    for x,y,a in((.39,0,1.57),(1.14,0,1.57),(.37,1.28,1.57),(.35,2.40,1.57),(1.15,1.49,0),(1.20,2.18,0),(1.75,1.44,.3),(.90,3.50,0)):mum(x,y,a)
    for q in((.33,.66),(.33,1.80),(1.52,.62),(1.62,2.40),(.34,3.52)):peony(*q)
    F0=np.array([226,194,112]);oc=(np.abs(np.asarray(im).astype(int)-F0).sum(2)>30);q8=8;oc=oc[:H//q8*q8,:W//q8*q8].reshape(H//q8,q8,W//q8,q8).any((1,3));dist=lambda x,y,r:oc[max(0,int((y-r)*K/q8)):int((y+r)*K/q8)+1,max(0,int((x-r)*K/q8)):int((x+r)*K/q8)+1].any()
    for rad,cnt in((.125,700),(.09,1800),(.065,2200)):
        for _ in range(cnt):
            x,y=rg.uniform(.05,2.05),rg.uniform(.05,3.55)
            if dist(x,y,rad) or x<(.24 if rad>.09 else .10):continue
            a=rg.random()*6.283;e=rg.random();l=rad*.8;P=[(x-l*math.cos(a),y-l*math.sin(a)),(x+l*.2*math.sin(a),y-l*.2*math.cos(a)),(x+l*.5*math.cos(a),y+l*.5*math.sin(a))]
            if rad>.12 and e<.35:mum(x,y,a,.62);curl(x-.05*math.cos(a),y-.05*math.sin(a),a+3.4,.2,1)
            elif e<.62:line(cr(P,6),.009,.008,VI);leaf(P[2][0],P[2][1],a,l*1.15)
            else:hook(P[0][0],P[0][1],a,l*1.5)
            b=rad*.95;oc[max(0,int((y-b)*K/q8)):int((y+b)*K/q8)+1,max(0,int((x-b)*K/q8)):int((x+b)*K/q8)+1]=True
    # border: two dark lines, a tan band with brown and cream motifs (seen behind the chairs in 02, 03, 09)
    b0,b1=.05,.36
    d.rectangle((*p((CW-b1-.05,0)),*p((CW,CL))),fill=(208,170,96));d.rectangle((*p((0,CL-b1-.05)),*p((CW,CL))),fill=(208,170,96))
    d.rectangle((*p((CW-b1,0)),*p((CW-b0,CL-b0))),fill=(202,158,88));d.rectangle((*p((0,CL-b1)),*p((CW-b0,CL-b0))),fill=(202,158,88))
    def motif(x,y,a):
        for s in(-1,1):
            q=[(0,0),(.05,.07*s),(.14,.085*s),(.105,.02*s)];d.polygon([p((x+math.cos(a)*u-math.sin(a)*v,y+math.sin(a)*u+math.cos(a)*v)) for u,v in q],fill=BR)
            q=[(0,.02*s),(-.05,.085*s),(-.12,.09*s),(-.08,.02*s)];d.polygon([p((x+math.cos(a)*u-math.sin(a)*v,y+math.sin(a)*u+math.cos(a)*v)) for u,v in q],fill=CR)
        r=.028*K;X,Y=p((x,y));d.ellipse((X-r,Y-r,X+r,Y+r),fill=(176,96,60))
    m=(b0+b1)/2
    for i in range(12):motif(CW-m,.02+i*.315,1.57)
    for i in range(7):motif(.02+i*.315,CL-m,0)
    rosette(CW-m,CL-m,.95)
    for o,w,c in((b1,.016,(110,74,58)),(b1+.045,.010,(150,96,66)),(b0,.018,(104,68,54))):
        k=int(w*K);d.line([p((CW-o,-.1)),p((CW-o,CL-o)),p((-.1,CL-o))],fill=c,width=k)
    A=np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)).resize((1024,1024),Image.LANCZOS)).astype(float);g=A.mean(2)
    f=noise(1024,1024,300,190,31,2);f2=noise(1024,1024,7,5,32,3);A*=(.90+.14*f+.08*(f2-.5))[...,None]
    h=f*.35+(np.abs(g-168)>14)*.0;save('carpet',A,h,.95,1.6,92)
def d_fab():
    """cream boucle: small knots, 4-7 mm, with darker gaps (02, 09)"""
    S=512;n=noise(S,S,74,74,41,2);m=noise(S,S,40,40,43,2);g=noise(S,S,5,5,44,2);t=np.clip((.6*n+.4*m-.30)*2.4,0,1);C=mix((204,193,172),(233,225,208),t);C*=(.96+.08*g)[...,None];save('fab',C,t,.95,1.2)
def d_lace():
    """cream net closely covered with curling brown acanthus leaves (03, 04 and 09 enlarged)"""
    S=1024;im=Image.new('RGB',(S,S),(228,217,194));d=ImageDraw.Draw(im);rg=random.Random(8);oc=np.zeros((S,S),bool);yy,xx=np.mgrid[:S,:S]
    def blob(P,w,c):
        for ox in(-S,0,S):
            for oy in(-S,0,S):
                if not(-90<P[0][0]+ox<S+90 and -90<P[0][1]+oy<S+90):continue
                for i,(x,y) in enumerate(P):
                    t=i/(len(P)-1);r=w*(math.sin(math.pi*min(1,t*1.05+.12))**.8)+.8;d.ellipse((x+ox-r,y+oy-r,x+ox+r,y+oy+r),fill=c)
    n=0
    for k in range(9000):
        x,y=rg.random()*S,rg.random()*S;a=rg.random()*6.28;q=[]
        for u,v in((0,0),(22,0),(44,0),(14,12),(14,-12)):q.append((int(x+u*math.cos(a)-v*math.sin(a))%S,int(y+u*math.sin(a)+v*math.cos(a))%S))
        if any(oc[j,i] for i,j in q):continue
        c=rg.choice(((124,100,84),(138,112,94),(112,90,76)));sd=rg.choice((-1,1))
        for z,l,w in((0,62,6.6),(.8*sd,42,5.2),(-.8*sd,34,4.8)):
            P=[];u,v,b=x,y,a+z
            for i in range(14):P.append((u,v));b+=sd*(.05+.018*i)*(1 if z==0 else 1.25)*(1 if z*sd>=0 else -1);u+=l/14*math.cos(b);v+=l/14*math.sin(b)
            blob(P,w,c)
            for u,v in P:
                i,j=int(u),int(v);r=11
                for dy in range(-r,r+1,3):
                    for dx in range(-r,r+1,3):oc[(j+dy)%S,(i+dx)%S]=True
        n+=1
    A=np.asarray(im.filter(ImageFilter.GaussianBlur(1.0))).astype(float);w=noise(S,S,256,256,42,1);A*=(.92+.12*w)[...,None];save('lace',A,A.mean(2)/400+w*.4,.94,1.8)
def d_net():
    """plain cream edging of the covers: a net with small holes"""
    S=256;y,x=np.mgrid[:S,:S];h=(np.sin(x*2*np.pi/32)*np.sin(y*2*np.pi/32));n=noise(S,S,60,60,45,1);C=mix((236,226,200),(186,170,136),np.clip((np.abs(h)-.45)*3,0,1));C*=(.93+.10*n)[...,None];save('net',C,-np.abs(h),.94,2.)
# ------------------------------------------------------------------ the woven hanging, 3.74 x 2.065 m; shapes traced by eye from 02, 03, 05 in fractions of width and height
def d_hang():
    W,H=2048,1130;y,x=np.mgrid[:H,:W].astype(float);u=x/W;v=y/H;r=np.random.default_rng(12);hz=.743;X=np.arange(W)/W
    C=mix((172,163,146),(220,199,162),np.clip(v/.34,0,1));C=mix(C,(230,206,162),np.clip((v-.34)/.25,0,1));C=mix(C,(222,202,146),np.clip((noise(H,W,6,3,51,3)-.45)*2.2,0,1)*np.clip(1-np.abs(v-.42)/.35,0,1)*.7)
    glow=np.exp(-(((u-.70)/.17)**2+((v-.17)/.13)**2));C=mix(C,(236,220,188),glow*.9);B0=C.copy()
    # cloud banks, painted from the top down: each a finite crest of several humps with a dark lower lip that fades out below it
    def bank(cx,y0,ln,amp,col,al,tau,seed):
        nonlocal C
        q=np.random.default_rng(seed);o=np.zeros(W);k=int(3+ln*12)
        for _ in range(k):c=cx+q.uniform(-.55,.55)*ln;w=q.uniform(.018,.055)*(1+ln);o=np.maximum(o,q.uniform(.35,1)*amp*np.exp(-np.abs((X-c)/w)**1.7))
        sl=q.uniform(-.05,.05);c=y0-o+sl*(X-cx);dv=v-c[None];m=np.clip(1.25-np.abs(X-cx)/(ln*.5),0,1);m=(m*m*(3-2*m))[None]*np.clip(.45+1.3*noise(4,W,1,7,seed+5000,2)[1],0,1)[None];sk=v<hz
        cov=np.clip(1-dv/.07,0,1)*(dv>0)*m*sk;C=mix(C,B0,cov*.75);g=np.exp(-np.maximum(dv,0)/tau)*(dv>0)*m*sk;C=mix(C,col,np.clip(g*al,0,1));C=mix(C,(238,224,192),np.exp(-np.abs(dv+.005)/.004)*m*.35*sk)
    J=[]
    for i in range(112):
        y0=.03+.66*r.random()**1.15;top=y0<.33;cx=r.uniform(-.05,1.05)
        if y0>.40 and .30<cx<.47 and r.random()<.7:continue
        if top and .58<cx<.82 and r.random()<.75:continue
        J.append((y0,cx,r.uniform(.16,.50) if top else r.uniform(.16,.42),r.uniform(.020,.050) if top else r.uniform(.018,.048),r.random(),r.uniform(.010,.026)))
    for i,(y0,cx,ln,amp,e,tau) in enumerate(sorted(J)):
        dark=y0<.33;col=((94,88,80),(112,102,86),(104,98,96))[int(e*3)] if dark else ((150,112,74),(132,100,70),(144,128,84))[int(e*3)];bank(cx,y0,ln,amp,col,(.80 if cx<.55 or cx>.8 else .5) if dark else   .72+.28*e,tau*1.1,700+i)
    # pale sun disc, a crescent: the sails cover its right part
    P2=lambda a,b:(300+a/3,20+b/3)
    U=lambda a:((a[0]-22)/961*W,(hz+(a[1]-238)/528)*H)
    o=U(P2(300,410));e=U(P2(528,410))[0]-o[0];dd=np.hypot(x-o[0],y-o[1])/e;edge=U(P2(395,0))[0]+(y-U(P2(0,180))[1])*.22;left=np.clip((edge-x)/60+.5,0,1);C=mix(C,(243,233,210),np.clip((1-dd)*16,0,1)*left*(v<hz)*.96)
    # sea: rows of rounded hills, warm light at the crest, dark where the next one covers them
    sea=mix((84,84,74),(110,108,92),np.clip((v-hz)/.08,0,1));C=np.where((v>=hz)[...,None],sea,C);C=np.where(((v>=hz)&(v<hz+.010))[...,None],C*.86,C)
    for i in range(12):
        t=i/11;y0=hz+.018+t**1.2*.245;c=np.full(W,9.);q=np.random.default_rng(300+i);w=.018+.050*t;a=.008+.052*t;s=q.random()*w*2;k=-1
        while k*w*2.1+s<1.25:
            cx=k*w*2.1+s+q.uniform(-.8,.8)*w;ww=w*q.uniform(.8,2.1);h_=a*q.uniform(.4,1.6);c=np.minimum(c,y0-h_*np.exp(-np.abs((X-cx)/ww)**1.8));k+=1
        dv=v-c[None];M=(dv>0)&(v>hz+.005);sh=np.clip(np.exp(-(np.maximum(dv,0)/(.010+.036*t))**1.25),0,1);tn=noise(H,W,6,9,330+i,2);lt=mix((116,110,92),mix((190,172,140),(150,150,130),np.clip(tn*1.6-.3,0,1)),np.full(v.shape,min(1,.30+1.0*t)));m=mix(mix((66,70,62),(80,84,84),np.clip(tn*2-.5,0,1)),lt,sh);C=np.where(M[...,None],m,C);C=np.where(((np.abs(dv+.0016)<.0016)&(v>hz+.005))[...,None],mix(C,(60,60,54),np.full(v.shape,.30)),C)
    # ship, points read from photo 02 enlarged three times
    def soft(P,b=1.6):m=Image.new('L',(W,H));ImageDraw.Draw(m).polygon([U(P2(*q)) for q in P],fill=255);return np.asarray(m.filter(ImageFilter.GaussianBlur(b)))/255.
    def lip(P,w,b):m=Image.new('L',(W,H));ImageDraw.Draw(m).line([U(P2(*q)) for q in P],fill=255,width=w,joint='curve');return np.asarray(m.filter(ImageFilter.GaussianBlur(b)))/255.
    def sail(P,dark,body=(186,168,134),dk=(122,102,76),al=.90,wd=26):
        """body tone, darkened along the edge 'dark' and fading into the cloth, thin outline"""
        nonlocal C
        m=soft(P);C=mix(C,body,m*al);C=mix(C,dk,np.clip(lip(dark,wd,13)*1.5,0,1)*m*.86);C=mix(C,(124,107,84),lip(P+[P[0]],3,1.1)*.45)
    sail([(537,55),(500,110),(465,175),(420,260),(380,330),(342,408),(380,445),(430,485),(500,503),(560,512),(625,540),(660,558),(600,490),(560,440),(505,370),(495,310),(480,215),(505,150)],[(537,55),(500,110),(465,175),(420,260),(380,330),(342,408)],wd=34)
    sail([(537,55),(500,110),(465,175),(455,210),(482,205),(505,150)],[(537,55),(500,110),(465,175),(470,215)],dk=(114,95,70),wd=22)
    sail([(450,122),(390,155),(335,210),(305,270),(298,330),(318,385),(345,330),(385,240),(420,165)],[(450,122),(390,155),(335,210),(305,270),(298,330),(318,385)],wd=40)
    sail([(700,92),(640,165),(590,225),(530,285),(492,325),(505,345),(560,338),(632,332),(632,240),(648,190)],[(700,92),(640,165),(632,240),(632,332)],wd=40)
    sail([(492,378),(560,378),(625,395),(650,420),(685,500),(712,560),(660,558),(600,490),(545,430)],[(500,378),(560,378),(625,395)],wd=20)
    sail([(278,492),(215,515),(180,560),(175,590),(190,630),(215,648),(245,590)],[(278,492),(215,515),(180,560),(175,590),(190,630)],wd=44)
    sail([(300,490),(360,490),(430,505),(380,520),(320,560),(275,610),(232,648),(265,575)],[(300,490),(360,490),(400,498),(265,575),(240,635)],wd=34)
    sail([(378,595),(420,578),(470,575),(520,590),(548,610),(590,580),(640,580),(690,610),(707,630),(695,656),(430,656),(395,625)],[(378,595),(400,620),(430,652),(420,580),(470,577),(520,592)],body=(178,153,116),wd=40)
    sail([(548,610),(590,580),(640,580),(690,610),(707,630),(695,656),(560,656)],[(548,612),(590,582),(640,582),(690,612)],body=(178,153,116),wd=24)
    for P,w,c,al in(([(357,60),(395,170),(425,270),(460,420),(495,580)],4,(120,104,82),.75),([(440,55),(462,150),(490,325)],3,(130,112,88),.6),([(480,180),(520,290),(560,440)],3,(130,112,88),.55),([(495,380),(530,440),(575,480),(605,580)],4,(126,108,84),.65),([(527,505),(535,582)],3,(130,112,88),.6),([(640,510),(660,558),(712,562)],3,(130,112,88),.55),([(300,488),(225,652)],10,(238,228,204),.95),([(352,320),(330,400)],9,(238,228,204),.9)):C=mix(C,c,np.clip(lip(P,w,1.2)*1.3,0,1)*al)
    im=Image.fromarray(np.clip(C,0,255).astype('u1'));d=ImageDraw.Draw(im)
    # seal at the lower right; its three characters cannot be read in the photos: strokes only
    X_,Y=.951*W,.655*H;d.rounded_rectangle((X_,Y,X_+34,Y+84),9,fill=(186,62,46))
    for k in range(3):
        for a in range(4):d.line((X_+6+(a%2)*3,Y+8+k*26+a*5,X_+27-(a%3)*3,Y+8+k*26+a*5),fill=(226,190,150),width=2)
        d.line((X_+16,Y+6+k*26,X_+16,Y+26+k*26),fill=(226,190,150),width=2)
    A=np.asarray(im).astype(float);wv=noise(H,W,H//3,W//7,61,1);wx=noise(H,W,H//2,W//2,62,1);wl=noise(H,W,H//5,40,64,1);A*=(.82+.12*wv+.09*wx+.05*wl)[...,None]
    for n,a in(('hangl',A[:,:1024]),('hangr',A[:,1024:])):a=np.asarray(Image.fromarray(np.clip(a,0,255).astype('u1')).resize((1024,1024),3)).astype(float);s=(0 if n=='hangl' else 1024);save(n,a,np.asarray(Image.fromarray((wv[:,s:s+1024]*255).astype('u1')).resize((1024,1024)))/255.*.7,.95,.7,93)
def d_garden():
    """what stands behind the lattice windows: a transparent sheet in front of the sky pane, three casements wide. n = lawn and trees (04), s = court with the red veranda columns and green rail (06)"""
    for n in'ns':
        W,H=1020,600;y,x=np.mgrid[:H,:W].astype(float);v=y/H;t=noise(H,W,5,8,400+ord(n),5);cr=np.clip((t-.42-.25*(v-.5))*5,0,1);C=mix((44,74,40),(112,146,84),noise(H,W,14,24,410+ord(n),3))if n=='n' else mix((26,46,34),(84,116,74),noise(H,W,14,24,410+ord(n),3));A=cr*np.clip(1.15-abs(v-.42)*1.5,0,1)*.80 if n=='n' else .55+.38*cr
        g=np.clip((v-.62)*14,0,1);C=mix(C,(142,176,108) if n=='n' else (150,166,128),g);A=np.maximum(A,g*.72)
        im=Image.fromarray(np.dstack([np.clip(C,0,255),np.clip(A,0,1)*255]).astype('u1'),'RGBA')
        if n=='s':
            d=ImageDraw.Draw(im)
            for q in(120,560,930):d.rectangle((q,0,q+62,H),fill=(92,24,20,250))
            d.rectangle((0,0,W,60),fill=(46,76,70,250));d.rectangle((0,430,W,444),fill=(40,92,84,250));d.rectangle((0,520,W,532),fill=(40,92,84,250))
            for q in range(0,W,46):d.rectangle((q,444,q+9,520),fill=(40,92,84,245))
        im.filter(ImageFilter.GaussianBlur(3)).save(T+f'ins_gongzi_west_garden_{n}.png')
def d_china():
    S=512;im=Image.new('RGB',(S*2,S),(226,230,236));d=ImageDraw.Draw(im);B1,B2=(38,58,128),(78,102,170);rg=random.Random(5)
    for y0,y1 in((0,26),(40,52),(440,456),(470,512)):d.rectangle((0,y0,2*S,y1),fill=B1)
    for i in range(16):d.arc((i*64,60,i*64+64,108),0,180,fill=B1,width=9);d.ellipse((i*64+22,62,i*64+42,82),fill=B2);d.polygon([(i*64,440),(i*64+32,384),(i*64+64,440)],fill=B2)
    for i in range(6):
        x,y=i*171+85,240
        for a in range(9):t=a/9*6.283;d.ellipse((x+40*math.cos(t)-22,y+40*math.sin(t)-22,x+40*math.cos(t)+22,y+40*math.sin(t)+22),fill=B1 if a%2 else B2)
        d.ellipse((x-22,y-22,x+22,y+22),fill=(226,230,236));d.ellipse((x-11,y-11,x+11,y+11),fill=B1)
        for s in(-1,1):
            for k in range(5):X,Y=x+s*(62+k*6),y-70+k*34;d.ellipse((X-15,Y-8,X+15,Y+8),fill=B1)
    save('china',np.asarray(im.filter(ImageFilter.GaussianBlur(1))),None,.12)
def d_signs():
    # clock: white square dial, 12 3 6 9, strokes between, small purple seal (blurred in the photo), hands at 2:16 as in photo 09
    S=512;im=Image.new('RGBA',(S,S),(236,238,238,255));d=ImageDraw.Draw(im);f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',92);c=S/2
    for t,x,y in(('12',c,58),('3',S-52,c),('6',c,S-58),('9',52,c)):d.text((x,y),t,font=f,fill=(26,28,34),anchor='mm')
    for h in range(12):
        if h%3:
            a=h*math.pi/6;s,q=math.sin(a),-math.cos(a);m=(c-34)/max(abs(s),abs(q));d.line((c+s*m*.84,c+q*m*.84,c+s*m,c+q*m),fill=(26,28,34),width=11)
    d.ellipse((c-26,c-120,c+26,c-68),outline=(110,70,130),width=6);d.ellipse((c-12,c-106,c+12,c-82),outline=(110,70,130),width=4)
    for a,l,w in((68,130,13),(96,180,8)):a=math.radians(a);d.line((c-math.sin(a)*24,c+math.cos(a)*24,c+math.sin(a)*l,c-math.cos(a)*l),fill=(20,20,26),width=w)
    d.ellipse((c-12,c-12,c+12,c+12),fill=(20,20,26));im.save(T+'ins_gongzi_west_clock.png')
    # folding screen: old gold leaf squares with a faint ink landscape, black edges, red seals on the last leaf
    W,H=1024,860;g=noise(H,W,5,7,71,4);C=mix((92,70,22),(148,116,42),g);ys,xs=np.mgrid[:H,:W]
    for k in range(0,H,72):C[k:k+2]*=.88
    for k in range(0,W,57):C[:,k:k+2]*=.90
    n1=noise(H,W,9,12,72,5);ink=np.clip((n1-.52)*3,0,1)*np.clip(1-np.abs(xs/W-.12)/.12,0,1);C=mix(C,(34,28,14),ink*.85)
    for i in range(6):
        q=np.random.default_rng(80+i);t=np.arange(W)/W;e=.52+.05*i-.10*np.exp(-((t-q.uniform(.45,1))/q.uniform(.06,.15))**2)-.05*np.exp(-((t-q.random())/.05)**2);dv=ys/H-e[None];C=mix(C,(52,42,18),np.exp(-np.abs(dv)*(16))*(dv>0)*.5*np.clip(noise(H,W,3,6,90+i,2)*1.8-.5,0,1))
    im=Image.fromarray(np.clip(C,0,255).astype('u1')).convert('RGBA');d=ImageDraw.Draw(im);L=W/6
    d.ellipse((W-92,50,W-50,92),outline=(150,44,20),width=8);d.line((W-84,71,W-58,71),fill=(150,44,20),width=5);d.rectangle((W-62,118,W-34,182),outline=(160,48,24),width=5)
    for k in range(4):d.line((W-56,130+k*14,W-40,130+k*14),fill=(160,48,24),width=4)
    for i in range(6):d.rectangle((i*L,0,(i+1)*L,H),outline=(14,12,10),width=6)
    d.rectangle((0,0,W,26),fill=(14,12,10));d.rectangle((0,H-30,W,H),fill=(14,12,10));im.save(T+'ins_gongzi_west_screen.png')
if __name__=='__main__':
    for n in sys.argv[1:] or [k[2:] for k in list(globals()) if k.startswith('d_')]:globals()['d_'+n]()
