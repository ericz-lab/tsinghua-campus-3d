"""西体育馆 前馆 (Roosevelt Memorial Gymnasium, 1916-19): the hall with the oval running gallery. Facts, photos and what is inferred: research/in_xiti_front.md
Frame: the visitor comes in from the portico in the middle of the EAST front; x = north, y = west (0 = inner face of the east wall), z = 0 on the court.
Sizes: measured plan 20 and section 21; heights of doors, beams, balcony, railing and lamps, and the places of the uprights solved from photos 02 (camera x=10.4, lens 865 px of 1267) and 04 (camera x=-12.6, 1148 px of 1080).
Textures and signs: <python with numpy and pillow> blender/in_xiti_front.py"""
import sys,os,math
I='in_xiti_front_'
def textures():
    import numpy as np
    from PIL import Image,ImageDraw,ImageFilter
    T=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','tex'))+'/';rg=np.random.default_rng(7)
    def noise(n,c,seed):
        """tileable value noise, c cells across"""
        r=np.random.default_rng(seed).random((c,c));x=np.arange(n)*c/n;i=x.astype(int);f=x-i;f=f*f*(3-2*f);a=r[i%c];b=r[(i+1)%c];g=lambda q:q[:,i%c]*(1-f)+q[:,(i+1)%c]*f;return g(a)*(1-f)[:,None]+g(b)*f[:,None]
    def fbm(n,c,seed,o=4):return sum(noise(n,c*2**k,seed+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
    def save(name,c,h,r,k):
        Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(T+I+name+'_c.jpg',quality=92)
        gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2)[:,:,None]
        Image.fromarray(((n*.5+.5)*255).astype('u1')).resize((1024,1024),1).save(T+I+name+'_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).resize((1024,1024),1).save(T+I+name+'_r.jpg',quality=90)
    n=2048
    # ---- oak herringbone: strips .047 x .283, two bands = .40 m (measured in photo 04); one tile = 12 bands = 2.4 m
    w,q=.4/6/math.sqrt(2),6;S=2.4;v,u=np.mgrid[0:n,0:n]*S/n;a=(u+v)/math.sqrt(2)/w;b=(v-u)/math.sqrt(2)/w;i,j=np.floor(a+1e-6).astype(int),np.floor(b+1e-6).astype(int);s=(i-j)%(2*q);H=s<q
    # strip id = its first cell; along the strip: t, across: e
    i0=np.where(H,i-s,i);j0=np.where(H,j,j-(q-1-(s-q)));t=np.where(H,a-i0,b-j0);e=np.where(H,b-j,a-i)
    # the tile repeats after (36,36) and (36,-36) strips in (i,j)
    P=(i0+j0)%72;M=(i0-j0)%72;key=P*72+M;R=rg.random(72*72+1);R2=rg.random(72*72+1);tone=R[key];off=R2[key]
    fine=fbm(n,64,11,4);rng2=np.random.default_rng(5).random((512,64))
    row=(np.floor(e*22)+off*400).astype(int)%512;col=t*3+off*64;ci=np.floor(col).astype(int);cf=col-ci;gr=rng2[row,ci%64]*(1-cf)+rng2[row,(ci+1)%64]*cf
    base=np.array([.800,.620,.255]);dark=np.array([.700,.500,.175]);lite=np.array([.875,.722,.350])
    m=np.clip(tone*1.15-.05,0,1)[:,:,None];c=dark*(1-m)+lite*m;c=c*.45+base*.55;c=c*(1+(gr-.5)*.13+(fine-.5)*.10)[:,:,None];c*=np.where(H,1.07,.90)[:,:,None]
    d=np.minimum(np.minimum(e,1-e),np.minimum(t,q-t))*w;g=np.clip(d/.0012,0,1);c*=(.62+.38*g)[:,:,None]
    save('floor',c,g+gr*.05,.24+.07*(1-g)+.06*(fine-.5)+.05*(tone-.5),.5)
    # ---- brick: 240x53, course .0667, joints .011; 2 m = 30 courses of 8 bricks, every sixth course headers
    def brick(name,cols,mortar,var,seed,stain,jd):
        rg=np.random.default_rng(seed);z,x=np.mgrid[0:n,0:n]*2./n;wob=(fbm(n,24,seed+3,3)-.5)*.004;x=x+wob;z=z+wob.T;k=np.floor(z/(2/30)).astype(int)%30;f=z/(2/30)-np.floor(z/(2/30));hd=k%6==5;N=np.where(hd,16,8);xx=x*N/2+np.where(hd,.25,(k%2)*.5);b=np.floor(xx).astype(int)%N;g=xx-np.floor(xx);L=2/N
        d=np.minimum(np.minimum(g,1-g)*L,np.minimum(f,1-f)*2/30);ed=.0052+(fbm(n,96,seed+9,2)-.5)*.003;q=np.clip((d-ed)/.0022,0,1);id_=k*16+b;r1=rg.random(600)[id_];r2=rg.random(600)[id_];C=np.array(cols);pk=np.minimum((r1*len(C)).astype(int),len(C)-1);c=C[pk]*(1+(r2-.5)*var)[:,:,None]
        s1=fbm(n,5,seed+20,5);s2=fbm(n,90,seed+30,3);c=c*(1+(s2-.5)*.38)[:,:,None];mo=np.array(mortar)*(1+(s2-.5)*.25)[:,:,None];c=mo*(1-q)[:,:,None]+c*q[:,:,None];c*=(1+(s1-.5)*stain)[:,:,None]
        bl=np.clip((fbm(n,9,seed+40,4)-.60)*5,0,1)[:,:,None];c=c*(1-bl*jd)+np.array([.66,.62,.56])*bl*jd
        save(name,c,q*.9+s2*.35,.86-.06*q+.05*(s2-.5),1.5)
    brick('brick',[(.450,.372,.312),(.482,.408,.345),(.425,.332,.274),(.528,.456,.388),(.412,.365,.314),(.462,.356,.294),(.394,.326,.276)],(.590,.548,.485),.16,21,.34,.30)
    brick('bricklow',[(.490,.378,.330),(.518,.390,.335),(.452,.344,.302),(.495,.400,.352),(.425,.328,.295),(.536,.410,.355)],(.535,.480,.428),.12,33,.30,.0)
    # ---- brown varnished wood for doors and benches (grain upright)
    x=np.arange(n)/n;gy=fbm(n,3,60,3);st=noise(n,128,61)*.5+noise(n,256,62)*.3+noise(n,64,63)*.2;st=np.repeat(st[:1],n,0);sh=(gy-.5)*40;idx=(np.arange(n)[None,:]+sh.astype(int))%n;st=st[0][idx];c=np.array([.350,.178,.135])*(1+(st-.5)*.34+(gy-.5)*.18)[:,:,None];save('door',c,st*.4,.36+.1*(st-.5),.6)
    # ---- cement at the corners, and the worn sand-coloured track
    f=fbm(n,6,70,6);g=fbm(n,120,80,3);save('cement',np.array([.56,.545,.515])*(1+(f-.5)*.35+(g-.5)*.12)[:,:,None],g,.9+0*f,.8)
    f=fbm(n,8,90,6);g=fbm(n,150,95,3);save('track',np.array([.590,.540,.430])*(1+(f-.5)*.16+(g-.5)*.10)[:,:,None],g*.5,.62+.1*(f-.5),.5)
    # ---- old paint: ceiling boards with faint seams 1.0 m apart, truss iron with grime, gusset plates with rivets 0.09 m apart
    f=fbm(n,4,110,6);g=fbm(n,40,115,4);y_,x_=np.mgrid[0:n,0:n]*3./n;d=np.abs((x_+.5)%1.-.5);q=np.clip(d/.006,0,1);save('ceil',np.array([.675,.685,.690])*((1+(f-.5)*.24+(g-.5)*.06)*(.86+.14*q))[:,:,None],q*.5+g*.2,.8+.1*(f-.5),.5)
    f=fbm(n,10,120,6);g=fbm(n,70,125,4);bl=np.clip((f-.56)*5,0,1)[:,:,None];tc=np.array([.700,.690,.640])*(1+(f-.5)*.30+(g-.5)*.16)[:,:,None];tc=tc*(1-bl*.30)+np.array([.42,.36,.29])*bl*.30;save('truss',tc,g*.4,.55+.2*(g-.5),.6)
    y_,x_=np.mgrid[0:n,0:n]*1.08/n;d=np.hypot((x_%.09)-.045,(y_%.09)-.045);q=np.clip(1-d/.016,0,1)**.5;rim=np.clip(1-np.abs(d-.018)/.004,0,1);save('gusset',tc*(1-.35*rim+.05*q)[:,:,None],q*2+g*.2,.55+.1*(g-.5),1.2)
    # ---- signs: wire mesh of the railing, clock, running man
    im=Image.new('RGBA',(1024,256),(52,54,54,0));dr=ImageDraw.Draw(im)
    for k in range(-8,34):
        for sgn in(1,-1):dr.line([(k*32,0),(k*32+sgn*256,256)],(52,54,54,235),2)
    im.save(T+'ins_xiti_front_mesh.png')
    s=1024;im=Image.new('RGBA',(s,s),(0,0,0,0));dr=ImageDraw.Draw(im);dr.ellipse((8,8,s-8,s-8),(28,28,30,255));dr.ellipse((70,70,s-70,s-70),(236,235,228,255))
    for k in range(60):
        t=k*math.pi/30;r0=350 if k%5==0 else 395;dr.line([(512+r0*math.sin(t),512-r0*math.cos(t)),(512+420*math.sin(t),512-420*math.cos(t))],(25,25,25,255),22 if k%5==0 else 7)
    for t,l,w_ in((10+10/60)*math.pi/6,230,30),(10*math.pi/30,340,20):dr.line([(512-40*math.sin(t),512+40*math.cos(t)),(512+l*math.sin(t),512-l*math.cos(t))],(20,20,20,255),w_)
    dr.ellipse((482,482,542,542),(20,20,20,255));im.resize((512,512),1).save(T+'ins_xiti_front_clock.png')
    from PIL import ImageFont
    im=Image.new('RGBA',(760,1024),(238,236,230,255));dr=ImageDraw.Draw(im);dr.rectangle((0,0,759,1023),outline=(150,30,30,255),width=16);F=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',86,index=1)
    for x,t in((590,'教授队租用全場'),(405,'請勿上楼免干扰'),(215,'請相互尊')):   # as in photo 09; the end of the third line is hidden there
        for k,c in enumerate(t):dr.text((x,64+k*96),c,font=F,fill=(32,30,30,255))
    im.save(T+'ins_xiti_front_board.png')
    # red cabinet: 消火栓 above, 灭火器箱 below (photos 02, 04); the small lines are not readable there and stay bars
    im=Image.new('RGBA',(400,1024),(240,236,230,0));dr=ImageDraw.Draw(im);W=(240,236,230,255)
    for t,y,z in(('消火栓',128,64),('灭火器箱',690,48)):F=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',z);dr.text((200-dr.textlength(t,font=F)/2,y),t,font=F,fill=W)
    for y,w,e in((222,150,14),(248,170,20),(392,110,12),(414,84,10),(768,160,20),(802,130,16)):dr.rectangle((200-w/2,y,200+w/2,y+e),W)
    im.save(T+'ins_xiti_front_cab.png')
    im=Image.new('RGBA',(768,300),(0,92,52,255));dr=ImageDraw.Draw(im);W=(232,255,240,255);dr.rectangle((8,8,760,292),outline=W,width=6)
    dr.ellipse((318,40,362,84),W);dr.line([(338,92),(318,160)],W,34);dr.line([(322,158),(368,196),(352,250)],W,20,'curve');dr.line([(314,160),(290,210),(236,222)],W,20,'curve');dr.line([(344,100),(384,132),(418,118)],W,16,'curve');dr.line([(330,100),(284,108),(262,146)],W,16,'curve')
    dr.rectangle((60,40,176,262),outline=W,width=12);dr.line([(500,150),(690,150)],W,22);dr.polygon([(720,150),(650,96),(650,204)],W);im.save(T+'ins_xiti_front_exit.png')
if __name__=='__main__':textures();sys.exit()
from inkit import *
FL,BR,BL,WD,CE,TR,CL,TS,GU=[I+n for n in('floor','brick','bricklow','door','cement','track','ceil','truss','gusset')]
kit.SIZE.update({FL:2.4,BR:2,BL:2,WD:1.4,CE:3,TR:3,CL:3,TS:2,GU:1.08})
h=lambda s:tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(s[i:i+2],16)/255 for i in(1,3,5)))
PLAIN.update(xf_pipe=(h('#d6d2d4'),.4,0),xf_lip=(h('#e4e4e1'),.45,0),xf_under=(h('#c8d0e0'),.7,0),xf_ridge=(h('#6f7c76'),.55,.2),xf_wood=(h('#3f2a20'),.6,0),xf_mull=(h('#6d7674'),.5,.1),xf_iron=(h('#1b1c1d'),.45,.3),xf_steel=(h('#4c1d19'),.5,0),
  xf_curt=(h('#5e0813'),.85,0),xf_pelm=(h('#680a16'),.85,0),xf_pad=(h('#92191e'),.55,0),xf_cab=(h('#841e1f'),.35,0),xf_rad=(h('#dcdad2'),.4,0),xf_frame=(h('#5e2119'),.5,0),xf_grid=(h('#7d8583'),.5,.1),xf_blind=(h('#f0efec'),.7,0),
  xf_line=(h('#f2f1ea'),.3,0),xf_lampg=(h('#8f9595'),.4,.5),xf_lampd=(h('#5a5f61'),.5,.4),xf_skirt=(h('#a88650'),.6,0),xf_green=(h('#0d7a55'),.6,0),xf_rim=(h('#e2531d'),.4,0),xf_net=(h('#eceae4'),.8,0),xf_bw=(h('#f3f3f0'),.4,0),xf_white=(h('#e6e4de'),.5,0),xf_txt=(h('#a83a30'),.7,0),
  xf_brass=(h('#b8b2a4'),.3,.8),xf_bench=(h('#a87a45'),.4,0),xf_wire=(h('#b9b3a8'),.5,.2),xf_duct=(h('#8c9294'),.5,.3),xf_dark=(h('#141212'),.9,0),xf_doord=(h('#3a241b'),.45,0),xf_tread=(h('#6f685e'),.7,0),xf_stair=(h('#26282a'),.55,.2),xf_bar=(h('#55595a'),.5,.2),xf_sbar=(h('#a3aaa6'),.5,.1),xf_sbard=(h('#4d5553'),.5,.2))
EMIT['in_sky']=((.86,.93,1.),4.);EMIT['xf_lamp']=((1.,.98,.94),9.)
X0,OW=15.3,9.235;RO,HS=6.93,6.07                    # half length, half width; radius of the gallery opening and half its straight part
ZU,ZL,ZT,ZW=2.85,3.52,4.2,2.85                      # underside of the gallery, lip, track at the wall, top of the lower wall
C=lambda o:12.95-.522*abs(o)                        # ceiling
LC=lambda o:9.43-3.45*(abs(o)/OW)**2.3                      # lower chord of a truss
UC=lambda o:12.70-.522*abs(o)                       # upper chord
WC=(-9.8,0,9.8);DW,DR,OD=3.3,9.95,5.747             # windows; cross gable over each: half width, ridge, where it meets the main slope
TX=(-13.15,-6.45,-3.4,3.4,6.45,13.15);LZ={-13.15:6.70,-6.45:6.12,-3.4:6.62};RC=.73;ST=((14.35,8.315,200),(-14.35,8.315,290))
P3=lambda x,o,z:V((x,o+OW,z))                       # x north, o west of the axis
def Q(b,pts,m,to,holes=(),uv=None,smooth=False):
    """a face that looks towards the point 'to'"""
    p=[V(q) for q in pts];n=V((0,0,0))
    for i in range(len(p)):n+=p[i].cross(p[(i+1)%len(p)])
    if n.dot(V(to)-sum(p,V())/len(p))<0:p=p[::-1];uv=uv and list(uv)[::-1]
    if len(p)>4 or holes:b.fill(p,m,holes)
    else:b.face(p,m,uv,smooth)
def beam(b,p,q,w,d,m,up=(0,0,1),ends=False):
    """hangs under the line p-q: width w, depth d"""
    p,q,up=V(p),V(q),V(up);a=(q-p).normalized();s=a.cross(up).normalized();u=s.cross(a);s=s*w/2;L=[p-s,p-s-u*d,p+s-u*d,p+s];M=[c+(q-p) for c in L]
    for i in range(3):b.face([L[i],L[i+1],M[i+1],M[i]][::-1],m)
    if ends:b.face(L[::-1],m);b.face(M,m)
def rod(b,p,q,r,m,n=4):
    """tube without ends"""
    p,q=V(p),V(q);d=q-p;b.push(Matrix.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4());b.lathe([(r,0),(r,d.length)],m,n,smooth=n>4);b.pop()
def loop(b,pts,r,m,n=6,closed=False):
    """a bent pipe"""
    P=[V(p) for p in pts];N=len(P);R=[]
    for i in range(N):
        d=(P[(i+1)%N] if closed or i<N-1 else P[i])-(P[i-1] if closed or i else P[i]);d.normalize();s=d.cross(V((0,0,1)) if abs(d.z)<.95 else V((1,0,0))).normalized();u=s.cross(d);R.append([P[i]+(s*math.cos(2*math.pi*k/n)+u*math.sin(2*math.pi*k/n))*r for k in range(n)])
    for i in range(N if closed else N-1):
        for k in range(n):b.face([R[i][k],R[i][(k+1)%n],R[(i+1)%N][(k+1)%n],R[(i+1)%N][k]][::-1],m,None,True)
def member(b,x,o0,z0,o1,z1,w,t,m=None):
    """straight bar in the plane of a truss: w across, t along the hall"""
    m=m or TS;p,q=P3(x,o0,z0),P3(x,o1,z1);a=(q-p).normalized();s=V((1,0,0));u=s.cross(a)*w/2;s=s*t/2;c=[p-s-u,p+s-u,p+s+u,p-s+u];d=[k+(q-p) for k in c]
    for i in range(4):j=(i+1)%4;b.face([c[i],c[j],d[j],d[i]],m)
def split(R,b,key):
    """adds a builder in pieces, one object per value of key(middle of the face): closed rings would waste the light map"""
    D={}
    for i,f in enumerate(b.f):
        p=[b.v[j] for j in f];g=sum((V(q) for q in p),V())/len(p);k=key(g)
        if k not in D:D[k]=B(b.name)
        c=D[k];n=len(c.v);c.v+=p;c.f.append(tuple(range(n,n+len(p))));c.uv.append(b.uv[i]);c.sm.append(b.sm[i]);m=b.mats[b.m[i]]
        if m not in c.mats:c.mats.append(m)
        c.m.append(c.mats.index(m))
    R.add(*D.values())
QUAD=lambda g:(abs(g.x)>HS+RO*.7071 and 2 or g.x>0,g.x>0,g.y>OW)
def oval(t,n=28):
    """outline of the opening moved t outwards, counter-clockwise from the south end of the west straight: (x,o,normal)"""
    out=[]
    for cx,a0 in((-HS,90),(HS,-90)):
        for i in range(n+1):
            a=math.radians(a0+180*i/n);out.append((cx+(RO+t)*math.cos(a),(RO+t)*math.sin(a)))
    return out
def along(s,t):
    """point of the oval at length s (0 = middle of the west side, going south), t outwards; returns x,o,normal"""
    U=4*HS+2*math.pi*RO;s%=U;a=math.pi*RO
    if s<HS:return -s,RO+t,(0,1)
    s-=HS
    if s<a:q=math.pi/2+s/RO;return -HS+(RO+t)*math.cos(q),(RO+t)*math.sin(q),(math.cos(q),math.sin(q))
    s-=a
    if s<2*HS:return -HS+s,-RO-t,(0,-1)
    s-=2*HS
    if s<a:q=-math.pi/2+s/RO;return HS+(RO+t)*math.cos(q),(RO+t)*math.sin(q),(math.cos(q),math.sin(q))
    return HS-(s-a),RO+t,(0,1)
PER=4*HS+2*math.pi*RO
SIDE=dict(E=(0,0,180),W=(0,2*OW,0),N=(X0,OW,-90),S=(-X0,OW,90))   # local x of a wall: E = -x, W = x, N = -o, S = o; -y points into the hall
def leafs(b,x,w,z0,h_,two=True,top=0,m=WD,dep=.12,hw=1):
    """panelled door in an opening of a wall, closed"""
    f=.07;zt=z0+h_
    for a,c in((x-w/2,x-w/2+f),(x+w/2-f,x+w/2)):b.box(a,c,dep-.03,dep+.02,z0,zt,'xf_frame','bn')
    b.box(x-w/2+f,x+w/2-f,dep-.03,dep+.02,zt-f,zt,'xf_frame','n');n=2 if two else 1;W=(w-2*f)/n
    for i in range(n):
        a=x-w/2+f+i*W;c=a+W;y=dep;b.face([(a,y+.012,z0),(c,y+.012,z0),(c,y+.012,zt-f),(a,y+.012,zt-f)],m)
        s=.1;H=[z0+.02,z0+.22,z0+h_*.47,z0+h_*.47+.12,zt-f-.13,zt-f-.01];g=.004
        for u0,u1,v0,v1 in((a+g,a+s,H[0],H[5]),(c-s,c-g,H[0],H[5]),(a+s,c-s,H[0],H[1]),(a+s,c-s,H[2],H[3]),(a+s,c-s,H[4],H[5])):b.box(u0,u1,y-.012,y+.012,v0,v1,m,'n')
        if hw:hx=(c-.05 if i==0 else a+.05);b.box(hx-.014,hx+.014,y-.06,y-.035,z0+.95,z0+1.2,'xf_brass');b.box(hx-.01,hx+.01,y-.036,y-.012,z0+.97,z0+1.0,'xf_brass','ns');b.box(hx-.01,hx+.01,y-.036,y-.012,z0+1.15,z0+1.18,'xf_brass','ns')
def reveal(b,o,m,d,floor=True):
    for i in range(len(o)):
        p,q=o[i],o[(i+1)%len(o)]
        if abs(p[1]-q[1])<1e-6 and i==0 and not floor:continue
        b.face([(p[0],0,p[1]),(p[0],d,p[1]),(q[0],d,q[1]),(q[0],0,q[1])][::-1],m)
def drape(b,x0,x1,top,bot,y,m,fold=.24,amp=.075,wave=0):
    """cloth in soft folds; top: height as a function of x"""
    n=max(4,round((x1-x0)/fold*5));P=[]
    for i in range(n+1):
        x=x0+(x1-x0)*i/n;t=2*math.pi*(x-x0)/fold;a=amp*(math.sin(t+.7*math.sin(.23*t))+.35*math.sin(.37*t+1));P.append((x,y+a*.35,y+a,top(x),(bot(x) if callable(bot) else bot)+wave*math.cos(t)))
    for a,c in zip(P,P[1:]):b.face([(a[0],a[2],a[4]),(c[0],c[2],c[4]),(c[0],c[1],c[3]),(a[0],a[1],a[3])],m,None,True)
# ------------------------------------------------------------------ furniture
def lamp():
    """bell-shaped hall lamp, 0.52 m, lower edge at z = 0"""
    b=B('lamp');b.lathe([(.26,0),(.263,.010),(.25,.04),(.215,.085),(.17,.125),(.13,.155),(.118,.165)],'xf_lampg',20);b.lathe([(.118,.165),(.118,.195),(.142,.20)],'xf_lampd',18);
    for z0,z1,m in((.195,.25,'xf_lampg'),(.25,.262,'xf_lampd'),(.262,.375,'xf_lampg'),(.375,.392,'xf_lampd')):b.lathe([(.145,z0),(.145,z1)],m,18)
    b.lathe([(.145,.392),(.06,.41),(.05,.45),(0,.455)],'xf_lampd',16,smooth=False)
    b.lathe([(.25,.02),(0,.021)],'xf_lamp',20);b.lathe([(.012,.45),(.012,.56)],'xf_lampd',6,smooth=False);return b.build()
def radiator():
    """white column radiator 2.0 m, z 0 to 0.7, wall at y = 0, front to -y"""
    b=B('radiator');n=25;w=2./n
    for i in range(n):x=-1+i*w;b.box(x+.017,x+w-.017,-.145,-.05,.0,.70,'xf_rad','b')
    b.box(-1,1,-.11,-.07,.06,.14,'xf_rad');b.box(-1,1,-.11,-.07,.56,.64,'xf_rad');b.face([(-.98,-.045,.03),(.98,-.045,.03),(.98,-.045,.67),(-.98,-.045,.67)],'xf_bar');return b.build()
def hoop():
    """glass backboard 1.8 x 1.05 with ring and net; front of the glass in the plane y = 0, court towards -y, real heights"""
    b=B('hoop');z0,z1=2.92,3.97;b.face([(-.86,.006,z0+.05),(.86,.006,z0+.05),(.86,.006,z1-.04),(-.86,.006,z1-.04)],'in_glass')
    for q in((-.9,-.855,-.012,.03,z0,z1),(.855,.9,-.012,.03,z0,z1),(-.855,.855,-.012,.03,z1-.045,z1),(-.855,.855,-.012,.03,z0,z0+.05)):b.box(*q,'xf_bw')
    b.box(-.93,.93,-.03,.045,z0-.045,z0+.045,'xf_green');b.box(-.935,-.88,-.03,.045,z0+.045,z0+.36,'xf_green','b');b.box(.88,.935,-.03,.045,z0+.045,z0+.36,'xf_green','b')
    for q in((-.295,-.262,3.07,3.52),(.262,.295,3.07,3.52),(-.262,.262,3.487,3.52),(-.262,.262,3.07,3.103)):b.box(q[0],q[1],-.004,-.001,q[2],q[3],'xf_bw')
    # ring, bracket, net
    r,yc,zr=.225,-.375,3.05;R=[(r*math.sin(2*math.pi*i/20),yc-r*math.cos(2*math.pi*i/20),zr) for i in range(20)];loop(b,R,.0125,'xf_rim',6,True);b.box(-.09,.09,-.16,-.012,zr-.055,zr-.012,'xf_rim');b.box(-.07,.07,-.03,-.012,zr-.12,zr+.1,'xf_rim')
    N=12;rr=[.215,.185,.155,.135,.13];zz=[zr-.012,zr-.13,zr-.24,zr-.34,zr-.43]
    for k in range(4):
        for i in range(N):
            for e in(-1,1):
                a0=2*math.pi*(i+.5*(k%2))/N;a1=a0+e*math.pi/N;rod(b,(rr[k]*math.sin(a0),yc-rr[k]*math.cos(a0),zz[k]),(rr[k+1]*math.sin(a1),yc-rr[k+1]*math.cos(a1),zz[k+1]),.0045,'xf_net',3)
    # iron arms back to the gallery
    for x in(-.6,.6):b.box(x-.022,x+.022,.10,.145,2.92,3.92,'xf_iron');b.box(x-.022,x+.022,.03,.36,3.72,3.77,'xf_iron');b.box(x-.022,x+.022,.03,.36,3.05,3.10,'xf_iron');rod(b,(x*1.5,.345,4.48),(x*1.1,.02,3.95),.005,'xf_wire')
    b.box(-.578,.578,.10,.14,3.72,3.76,'xf_iron');b.box(-.578,.578,.10,.14,3.05,3.10,'xf_iron');b.box(-.13,.13,.04,.10,3.0,3.2,'xf_iron');return b.build()
def bench():
    b=B('bench')
    for k in range(3):b.box(-.9,.9,-.17+k*.118,-.17+k*.118+.105,.40,.435,'xf_bench')
    for x in(-.7,.7):
        b.box(x-.02,x+.02,-.17,.17,.36,.40,'xf_iron')
        for y in(-.16,.13):b.box(x-.02,x+.02,y,y+.03,0,.36,'xf_iron','bt')
    b.box(-.7,.7,-.015,.015,.10,.13,'xf_iron');return b.build()
ITEMS=dict(lamp=lamp,radiator=radiator,hoop=hoop,bench=bench)
# ------------------------------------------------------------------ parts of the shell
def sidewall(R,s):
    """long wall: E with the door to the portico and three open windows, W with the door to the trophy hall, two drawn curtains and the blind in the middle"""
    b=B('wall_'+s);E=s=='E';dz=2.3
    with b.at(*SIDE[s][:2],0,SIDE[s][2]):
        e=X0 if E else X0-RC
        d=rect(-.8,.8,0,dz);b.fill([(x,0,z) for x,z in rect(-e,e,0,ZW)],BL,[[(x,0,z) for x,z in d]]);reveal(b,d,BL,.14,False);leafs(b,0,1.6,0,dz,m='xf_doord',dep=.13);b.box(-.98,.98,-.03,0,dz+.02,dz+.18,'xf_doord','n')
        for a,c in((-e,-.8),(.8,e)):b.box(a,c,-.025,0,0,.12,'xf_skirt','bn')
        gab=[];r=2.72;g=13.35
        for c in WC:gab+=[(c-DW,C(OW)),(c,DR),(c+DW,C(OW))]
        lun=[arch(c-r,c+r,5.78,5.83,20) for c in WC];b.fill([(x,0,z) for x,z in [(-g,ZT-.02),(g,ZT-.02),(g,C(OW))]+gab[::-1]+[(-g,C(OW))]],BR,[[(x,0,z) for x,z in o] for o in lun])
        for a,c in((-e,-g),(g,e)):b.face([(a,0,ZT-.02),(c,0,ZT-.02),(c,0,C(OW)),(a,0,C(OW))],CE)
        for c,o in zip(WC,lun):
            q=.05 if not E else .30
            reveal(b,o,BR if E else 'xf_frame',q)
            # red-brown frame and the ring of bricks on edge
            for r0,r1,y,m in((r-.005,r+.13,-.03,'xf_frame'),(r+.13,r+.40,-.006,BR)):
                k=20;A=[math.pi*i/k for i in range(k+1)];I_=[(c+r0,5.78-(.13 if m!=BR else 0))]+[(c+r0*math.cos(a),5.83+r0*math.sin(a)) for a in A]+[(c-r0,5.78-(.13 if m!=BR else 0))];O=[(c+r1,I_[0][1])]+[(c+r1*math.cos(a),5.83+r1*math.sin(a)) for a in A]+[(c-r1,I_[0][1])];l=0
                for i in range(len(I_)-1):
                    d=math.hypot(O[i+1][0]-O[i][0],O[i+1][1]-O[i][1]);b.face([(I_[i][0],y,I_[i][1]),(O[i][0],y,O[i][1]),(O[i+1][0],y,O[i+1][1]),(I_[i+1][0],y,I_[i+1][1])],m,[(.011,l/2),(.13,l/2),(.13,(l+d)/2),(.011,(l+d)/2)] if m==BR else None);l+=d
                    if m!=BR:b.face([(I_[i][0],y,I_[i][1]),(I_[i+1][0],y,I_[i+1][1]),(I_[i+1][0],0,I_[i+1][1]),(I_[i][0],0,I_[i][1])],m);b.face([(O[i][0],y,O[i][1]),(O[i][0],0,O[i][1]),(O[i+1][0],0,O[i+1][1]),(O[i+1][0],y,O[i+1][1])],m)
            b.box(c-r,c+r,-.03,0,5.65,5.78,'xf_frame','n')
            if E:
                window(b,o,.24,'xf_mull',1,1,.07,.03,.06,'in_sky')
                for u,w in((-1.55,.05),(-.52,.075),(.52,.075),(1.55,.05)):b.box(c+u-w/2,c+u+w/2,.225,.28,5.84,5.80+math.sqrt(r*r-u*u),'xf_mull','nbt')
                for z,w in((6.24,.045),(7.0,.026),(7.72,.06)):u=math.sqrt(r*r-max(0,z-5.83)**2)-.05;b.box(c-u,c+u,.235,.28,z-w/2,z+w/2,'xf_mull','nwe')
            else:b.fill([(x,.05,z) for x,z in o],'xf_blind')
            # curtains with a pelmet that follows the gable
            if E or c:
                tp=lambda x,c=c:DR-.10-.55*abs(x-c)
                for a0,a1 in((c-3.02,c-2.28),(c+2.28,c+3.02)) if E else((c-3.02,c+3.02),):drape(b,a0,a1,tp,4.45 if E else 4.75,-.15 if E else -.24,'xf_curt')
                pt=lambda x,c=c:DR-.03-.55*abs(x-c);PY=-.26 if E else -.34;n=30;xs=[c-3.12+6.24*i/n for i in range(n+1)]
                for f in range(n):
                    u0,u1=xs[f],xs[f+1]
                    for i in range(3):
                        a,d=u0+(u1-u0)*i/3,u0+(u1-u0)*(i+1)/3;G=lambda x:-.27-.03*math.sin(2*math.pi*(x-xs[0])/(xs[1]-xs[0]))-(0 if E else .08);bz=lambda x:pt(x)-.66-.05*math.sin(math.pi*((x-xs[0])/(xs[1]-xs[0])%1));b.face([(a,G(a)-.02,bz(a)),(d,G(d)-.02,bz(d)),(d,PY,pt(d)),(a,PY,pt(a))],'xf_pelm',None,True)
                for x in(c-3.12,c+3.12):b.face([(x,PY-.01,pt(x)-.66),(x,PY-.01,pt(x)),(x,0,pt(x)),(x,0,pt(x)-.66)],'xf_pelm')
            # radiator in its dark niche under the window
            if c:
                for q0,q1,z0,z1 in((-1.12,-1.03,4.25,5.2),(1.03,1.12,4.25,5.2),(-1.03,1.03,5.11,5.2)):b.box(c+q0,c+q1,-.16,0,z0,z1,'xf_steel','bn')
                b.face([(c-1.03,-.006,4.2),(c+1.03,-.006,4.2),(c+1.03,-.006,5.11),(c-1.03,-.006,5.11)],'xf_dark')
            else:b.box(-.32,.32,-.02,0,5.2,5.36,'xf_steel','n')
        if E:   # clock between the south and the middle window
            x=5.55;z=6.3;b.face([(x-.22,-.04,z-.22),(x+.22,-.04,z-.22),(x+.22,-.04,z+.22),(x-.22,-.04,z+.22)],'ins_xiti_front_clock',[(0,0),(1,0),(1,1),(0,1)])
            with b.at(x,0,z):b.push(Matrix.Rotation(math.pi/2,4,'X'));b.lathe([(.217,0),(.217,.038)],'xf_iron',24);b.pop()
            exitsign(b,.35,2.55)
        else:
            for x,z in((-4.35,6.75),(-4.3,5.5),(4.35,6.75)):b.box(x-.07,x+.07,-.05,0,z-.22,z+.22,'xf_wood','n');b.box(x-.03,x+.03,-.09,-.05,z-.03,z+.03,'xf_iron','n')
            # grey conduit along the wall, up and over the middle window
            P=[(-13.0,7.45),(-6.8,7.40),(-3.7,7.42),(-3.15,7.7),(-2.75,8.35),(-2.2,8.75)];loop(b,[(x,-.12,z) for x,z in P],.06,'xf_duct',8)
            exitsign(b,-.35,2.55)
        for x in(-9.6,9.6):rod(b,(x,-.05,.12),(x,-.05,2.6),.03,'xf_white',6)
        b.box(1.05,1.19,-.03,0,1.25,1.4,'xf_white','n')
        if E:
            for x in(-14.55,14.55):b.box(x-.3,x+.3,-.2,0,ZT,5.95,'xf_cab','nb')
    R.add(b);p=lambda x,z,y=-.30:tuple((Matrix.Translation(SIDE[s][:2]+(0,))@Matrix.Rotation(math.radians(SIDE[s][2]),4,'Z'))@V((x,y,z)))
    if E:
        for c in WC:R.window([p(c-2.2,5.9),p(c+2.2,5.9),p(c+2.2,8.0),p(c-2.2,8.0)],1.5)
    # radiators below the gallery and in the niches
    for x in(-11.25,-8.1,8.1,11.25):q=p(x,0,-.02);R.put('radiator',*q[:2],.30,SIDE[s][2])
    for c in WC[::2]:q=p(c,0,-.008);R.put('radiator',*q[:2],4.32,SIDE[s][2])
    for x in(-4.6,-2.4,2.4,4.6):q=p(x,0,-.32);R.put('bench',*q[:2],0,SIDE[s][2])
def exitsign(b,x,z):
    b.box(x-.2,x+.2,-.045,0,z-.08,z+.08,'xf_iron','n');b.face([(x-.19,-.05,z-.074),(x+.19,-.05,z-.074),(x+.19,-.05,z+.074),(x-.19,-.05,z+.074)],'ins_xiti_front_exit',[(0,0),(1,0),(1,1),(0,1)])
    b.box(x-.52,x-.27,-.07,0,z-.09,z+.05,'xf_white','n')
    for e in(-.46,-.33):b.lathe([(.02,0),(.045,.02),(.045,.07),(0,.08)],'xf_white',8,x+e,-.05) if 0 else b.box(x+e-.04,x+e+.04,-.10,-.02,z+.05,z+.13,'xf_white','b')
def endwall(R,s):
    """gable wall with the red-brown steel frame, the doors on three levels and the small balcony; west is lx < 0 at N, lx > 0 at S"""
    N=s=='N';w=-1 if N else 1;b=B('wall_'+s);S='xf_steel';UP=(2.62,4.75,7.0)
    low=[(6.1*w,.95,2.05,0),(0,1.6,2.1,1)]+([(4.1,2.4,2.1,1)] if N else [(-3.95,.95,2.05,0)])
    a0,a1=(-OW+RC,OW) if N else(-OW,OW-RC)          # the west corners are round
    with b.at(*SIDE[s][:2],0,SIDE[s][2]):
        ops=[rect(x-q/2,x+q/2,0,z) for x,q,z,_ in low];b.fill([(x,0,z) for x,z in rect(a0,a1,0,ZW)],BL,[[(x,0,z) for x,z in o] for o in ops])
        for o,(x,q,z,t) in zip(ops,low):reveal(b,o,BL,.12,False);leafs(b,x,q,0,z,bool(t),m='xf_doord',dep=.11)
        cut=sorted([a0,a1]+[v for x,q,_,_ in low for v in(x-q/2,x+q/2)])
        for i in range(0,len(cut),2):b.box(cut[i],cut[i+1],-.02,0,0,.1,'xf_skirt','bn')
        # upper wall: gallery door, balcony door with a flat arch
        cab=(-5.08 if N else 5.04);sd=(-6.12 if N else 6.1);g0=rect(-.8,.8,ZT-.02,6.43);g1=arch(-.9,.9,7.25,8.95,8,.22);zd=5.72 if N else 5.52;zc_=6.04 if N else 5.81;g2=rect(sd-.47,sd+.47,ZT-.02,zd)
        k=C(OW-RC);T=[(a1,C(a1)),(0,C(0)),(a0,C(a0))];b.fill([(x,0,z) for x,z in [(a0,ZT-.02),(a1,ZT-.02)]+T],BR,[[(x,0,z) for x,z in o] for o in(g0,g1,g2)])
        for o in(g0,g1,g2):reveal(b,o,BR,.12)
        leafs(b,0,1.6,ZT-.02,6.43-ZT+.02,dep=.11);leafs(b,sd,.94,ZT-.02,zd-ZT+.02,False,dep=.11);leafs(b,0,1.8,7.25,1.7,dep=.11);b.fill([(x,.09,z) for x,z in [(-.9,8.95)]+[(.9,8.95)]+g1[3:-1]],'xf_frame')
        # steel frame
        for u in UP:
            for q in(-u,u):b.box(q-.15,q+.15,-.03,0,ZT-.02,C(abs(q)+.15),S,'nb');b.box(q-.05,q+.05,-.12,-.03,ZT-.02,C(abs(q)+.05),S,'nb');b.box(q-.15,q+.15,-.15,-.12,ZT-.02,C(abs(q)+.15)-.02,S,'b')
            for q in(-u,u):
                if not(N and q==4.75):b.box(q-.15,q+.15,-.10,0,2.1,ZW,S,'nt')
        xs=[a0]+[v+e*.15 for v in(-7,-4.75,-2.62,2.62,4.75,7) for e in(-1,1)]+[a1]
        for z0,z1,lim in((6.45,6.61,99),(9.32,9.50,6.6)):
            for i in range(0,len(xs),2):
                p,q=max(xs[i],-lim),min(xs[i+1],lim)
                if q-p>.1:b.box(p,q,-.10,0,z0,z1,S,'nwe')
        def br(x0,z0,x1,z1,y=-.05):
            d=V((x1-x0,0,z1-z0)).normalized();u=V((-d.z,0,d.x))*.05;A,D=V((x0,y,z0)),V((x1,y,z1));b.face([A-u,D-u,D+u,A+u],S);b.face([A+u,D+u,D+u+V((0,.05,0)),A+u+V((0,.05,0))],S);b.face([D-u,A-u,A-u+V((0,.05,0)),D-u+V((0,.05,0))],S)
        for e in(-1,1):
            u0,u1=sorted((e*2.77,e*4.60))
            for z0,z1 in((ZT,6.45),(6.61,9.32)):
                br(u0,z0,u1,z1);br(u1,z0,u0,z1,-.06);m=(u0+u1)/2;zc=(z0+z1)/2;b.fill([(m,-.066,zc-.2),(m+.16,-.066,zc),(m,-.066,zc+.2),(m-.16,-.066,zc)],S)
            br(-2.47*e,9.5,2.47*e,11.65,-.05-.01*e)
        # balcony
        z=7.2;b.box(-1.98,1.98,-.95,0,z-.14,z,'xf_iron','n')
        for x in(-1.9,-.95,.95,1.9):
            b.box(x-.03,x+.03,-.85,0,z-.24,z-.14,'xf_iron','nt');b.box(x-.03,x+.03,-.07,0,z-.75,z-.24,'xf_iron','nt');rod(b,(x,-.04,z-.72),(x,-.78,z-.2),.022,'xf_iron')
        L=[(-1.95,0),(-1.95,-.92),(1.95,-.92),(1.95,0)]
        for p,q in zip(L,L[1:]):
            for zz in(z+.08,z+.92):b.tube((*p,zz),(*q,zz),.016,'xf_iron',4)
            l=math.hypot(q[0]-p[0],q[1]-p[1]);n=round(l/.13)
            for i in range(n):x,y=p[0]+(q[0]-p[0])*(i+.5)/n,p[1]+(q[1]-p[1])*(i+.5)/n;rod(b,(x,y,z+.08),(x,y,z+.92),.008,'xf_iron',3)
        # red hydrant cabinet beside the small door, pads, signs, little things
        b.box(cab-.38,cab+.38,-.24,-.0,ZT-.1,zc_,'xf_cab','nb');zm=ZT+(zc_-ZT)*.44;b.box(cab-.34,cab+.34,-.25,-.24,zm+.02,zc_-.05,'xf_cab','n');b.box(cab-.34,cab+.34,-.25,-.24,ZT+.05,zm-.02,'xf_cab','n');b.box(cab+.27,cab+.30,-.275,-.25,zm+.3,zm+.42,'xf_brass','n');b.box(cab+.27,cab+.30,-.275,-.25,zm-.4,zm-.28,'xf_brass','n')
        b.face([(cab-.34,-.254,ZT),(cab+.34,-.254,ZT),(cab+.34,-.254,zc_),(cab-.34,-.254,zc_)],'ins_xiti_front_cab',[(0,0),(1,0),(1,1),(0,1)])
        pads=[(-7.45,-6.82),(-5.17,-4.42),(-2.94,-.88),(2.33,2.84),(5.36,7.2)] if N else [(6.84,7.4),(4.45,5.2),(.88,2.94),(-2.94,-.88),(-7.4,-4.6)]
        for p,q in pads:b.box(p,q,-.14,0,.06,2.0,'xf_pad','n')
        exitsign(b,low[0][0],2.45);exitsign(b,0,2.45)
        for x,zz in((3.55*-w,2.45) if N else(3.7,2.45),(-1.25,1.35),(1.15,7.0)):b.box(x-.07,x+.07,-.04,0,zz-.07,zz+.07,'xf_white','n')
        x=1.35 if not N else -1.35;b.box(x-.03,x+.03,-.3,0,6.95,6.99,'xf_white','n');b.lathe([(0,6.78),(.06,6.80),(.075,6.86),(.075,6.95),(0,6.95)],'xf_white',10,x,-.27);rod(b,(x,-.03,ZT),(x,-.03,6.95),.015,'xf_white',4)
    # round west corners
    cx=(X0-RC)*(1 if N else -1);cy=OW-RC;A=[math.radians((0 if N else 90)+90*i/6) for i in range(7)];K=[(cx+RC*math.cos(a),cy+RC*math.sin(a)) for a in A]
    for z0,z1,m in((0,ZW,BL),(ZT-.02,0,CE)):
        l=0
        for p,q in zip(K,K[1:]):
            d=math.hypot(q[0]-p[0],q[1]-p[1]);k=kit.SIZE[m];t0,t1=(z1,z1) if z1 else(C(p[1]),C(q[1]));Q(b,[P3(*p,z0),P3(*q,z0),P3(*q,t1),P3(*p,t0)],m,P3(0,0,3),uv=[(l/k,z0/k),((l+d)/k,z0/k),((l+d)/k,t1/k),(l/k,t0/k)],smooth=True);l+=d
    R.add(b)
def court(R):
    b=B('floor');k=kit.SIZE[FL];c=[(-X0-.2,-OW-.2),(X0+.2,-OW-.2),(X0+.2,OW+.2),(-X0-.2,OW+.2)];b.face([P3(*p,0) for p in c],FL,[((p[1]+20)/k,(p[0]+20)/k) for p in c])   # bands run north-south
    oc=.04;z=.003;w=.025                             # court 28 x 15 m, axis and 6.75 m line as in photo 04
    def ln(x0,y0,x1,y1):
        a,d=V((x0,y0+oc)),V((x1,y1+oc));t=(d-a).normalized()*w;n=V((-t.y,t.x));Q(b,[P3(*(a-t-n),z),P3(*(d+t-n),z),P3(*(d+t+n),z),P3(*(a-t+n),z)],'xf_line',P3(0,0,5))
    def ar(cx,cy,r,a0,a1,n,dash=0):
        for i in range(n):
            if dash and i%2:continue
            p=[math.radians(a0+(a1-a0)*j/n) for j in(i,i+1)];Q(b,[P3(cx+q*math.cos(a),cy+oc+q*math.sin(a),z) for q,a in((r-w,p[0]),(r+w,p[0]),(r+w,p[1]),(r-w,p[1]))],'xf_line',P3(0,0,5))
    for e in(-1,1):
        ln(e*14,-7.5,e*14,7.5);ln(-14,e*7.5,14,e*7.5);f=e*(14-5.8);ln(f,-1.8,f,1.8);ln(e*14,-3,f,-1.8);ln(e*14,3,f,1.8);ar(f,0,1.8,90 if e>0 else -90,270 if e>0 else 90,24);ar(f,0,1.8,-90 if e>0 else 90,90 if e>0 else 270,18,1)
        g=math.degrees(math.acos(6.6/6.75));c=e*(14-1.575-6.75*math.sin(math.radians(g)));ln(e*14,-6.6,c,-6.6);ln(e*14,6.6,c,6.6);ar(e*(14-1.575),0,6.75,90+g if e>0 else -90+g,270-g if e>0 else 90-g,48)
    ln(0,-7.5,0,7.5);ar(0,0,1.8,0,360,40);R.add(b)
def gallery(R):
    b=B('gallery');M_=len(oval(0));up=lambda p:V((p[0],p[1],99));dn=lambda p:V((p[0],p[1],-99))
    def band(p0,p1,m,to,smooth=True):
        """surface between two offsets (t,z) all round"""
        A,D=oval(p0[0]),oval(p1[0]);l=0;k=kit.SIZE.get(m,1);d=math.hypot(p1[0]-p0[0],p1[1]-p0[1])
        for i in range(M_):
            j=(i+1)%M_;s=math.hypot(A[j][0]-A[i][0],A[j][1]-A[i][1]);n=max(1,round(s/1.6)) if s>2 else 1
            for q in range(n):
                f=lambda K,t:(K[i][0]+(K[j][0]-K[i][0])*t,K[i][1]+(K[j][1]-K[i][1])*t);t0,t1=q/n,(q+1)/n;a=[P3(*f(A,t0),p0[1]),P3(*f(A,t1),p0[1]),P3(*f(D,t1),p1[1]),P3(*f(D,t0),p1[1])];g=(a[0]+a[2])/2
                Q(b,a,m,V((0,OW,g.z)) if to=='in' else g+V((0,0,9 if to=='up' else -9)),uv=[((l+s*t0)/k,p0[0]/k),((l+s*t1)/k,p0[0]/k),((l+s*t1)/k,(p0[0]+d)/k),((l+s*t0)/k,(p0[0]+d)/k)],smooth=smooth)
            l+=s
    tm=OW-RO                                          # 2.305: here the track meets the walls
    for p,q in zip(*(lambda L:(L,L[1:]))([(.03,ZU-.03),(0,ZU-.01),(-.015,ZU+.05),(-.015,ZU+.13),(0,ZU+.15),(0,ZL-.12),(-.03,ZL-.09),(-.03,ZL-.02),(-.01,ZL)])):band(p,q,'xf_lip','in',False)
    band((-.01,ZL),(.14,ZL),'xf_lip','up',False);H=lambda t:ZL-.02+(ZT-ZL+.02)*max(0,(t-.14)/(tm-.14))**1.7;Z=[.14,.55,.95,1.3,1.65,2.0,tm]
    for p,q in zip(Z,Z[1:]):band((p,H(p)),(q,H(q)),TR,'up')
    band((.14,ZL),(.14,ZL-.02),'xf_lip','up',False);band((.03,ZU-.03),(.16,ZU),'xf_under','dn',False);band((.16,ZU),(tm,ZU),'xf_under','dn',False)
    # corners: level floor, underside, with the holes of the two spiral stairs
    for sx in(-1,1):
        for so in(-1,1):
            a=[(sx*(HS+OW*math.sin(t)),so*OW*math.cos(t)) for t in[math.pi/2*i/14 for i in range(15)]];co=[(sx*X0,so*OW)] if so<0 else[(sx*(X0-RC+RC*math.cos(t)),OW-RC+RC*math.sin(t)) for t in[math.pi/2*i/6 for i in range(7)]];hl=[]
            for x,o,_ in ST:
                if x*sx>0 and so>0:hl=[[(x+.88*math.cos(math.pi*i/12),o+.88*math.sin(math.pi*i/12)) for i in range(24)]]
            for z,m,t in((ZT,TR,9),(ZU,'xf_under',-9)):Q(b,[P3(*p,z) for p in a+co],m,P3(sx*13,so*8,z+t),[[P3(*p,z) for p in q] for q in hl])
            for q in hl:
                for i in range(24):Q(b,[P3(*q[i],ZU),P3(*q[(i+1)%24],ZU),P3(*q[(i+1)%24],ZT),P3(*q[i],ZT)],'xf_lip',P3(sum(p[0] for p in q)/24,sum(p[1] for p in q)/24,3.5),smooth=True)
    # brackets: out of the walls, tapering to the lip
    def bracket(x,y,dx,dy,l):
        s=V((-dy,dx,0))*.15;d=V((dx,dy,0));p=P3(x,y,ZU);P=[(0,0),(0,-.30),(l*.45,-.22),(l-.24,-.05),(l-.24,0)];F=[p+d*a+V((0,0,z)) for a,z in P]
        Q(b,[c-s for c in F],'xf_under',F[1]-s*9+d);Q(b,[c+s for c in F],'xf_under',F[1]+s*9+d)
        for a,c in zip(F[1:],F[2:]):Q(b,[a-s,c-s,c+s,a+s],'xf_under',(a+c)/2+d*.6-V((0,0,2)))
    for x in(-10.6,-8.25,-5.9,-3.54,-1.18,1.18,3.54,5.9,8.25,10.6):
        l=OW-(RO if abs(x)<HS else math.sqrt(RO**2-(abs(x)-HS)**2));bracket(x,-OW,0,1,l);bracket(x,OW,0,-1,l)
    for o in(-5.4,-3.4,-1.3,1.3,3.4,5.4):
        l=X0-HS-math.sqrt(RO**2-o*o);bracket(X0,o,-1,0,l);bracket(-X0,o,1,0,l)
    split(R,b,QUAD)
    # railing: 28 posts outside the lip with a pointed drop, two rails, wire mesh between lip and middle rail
    b=B('railing');I_='xf_iron';n=28;t=-.075
    for zz,r in((4.50,.022),(3.94,.018)):loop(b,[P3(*p,zz) for p in densify(oval(t))],r,I_,6,True)
    for i in range(n):
        x,o,nn=along((i+.5)*PER/n,t);p=P3(x,o,0)
        with b.at(p.x,p.y,0,math.degrees(math.atan2(nn[1],nn[0]))):b.box(-.022,.022,-.03,.03,3.16,4.52,I_,'b');b.lathe([(0,2.93),(.05,3.08),(.062,3.12),(.03,3.17),(.03,3.2)],I_,8);b.box(.022,.06,-.02,.02,3.30,3.36,I_,'ew')
        a=[along((i+.5+k/4)*PER/n,t+.0) for k in range(5)]
        for k in range(4):b.face([P3(*a[k][:2],3.54),P3(*a[k+1][:2],3.54),P3(*a[k+1][:2],3.93),P3(*a[k][:2],3.93)],'ins_xiti_front_mesh',[(k/4,0),((k+1)/4,0),((k+1)/4,.70),(k/4,.70)])
    for e in(-1,1):    # footrests between two posts on the straight sides (photos 04, 07)
        for f in(-1,1):b.tube(P3(e*1.5*PER/n,f*(RO+t),3.40),P3(e*2.5*PER/n,f*(RO+t),3.40),.017,I_,6)
    # rails round the stair holes
    for x,o,a0 in ST:
        m=math.radians(a0+15);A=[m+math.radians(38)+(2*math.pi-math.radians(76))*i/20 for i in range(21)]
        A=[a for a in A if abs(x+.95*math.cos(a))<X0-.05 and o+.95*math.sin(a)<OW-.05]
        for zz in(ZT+.95,ZT+.5):loop(b,[P3(x+.94*math.cos(a),o+.94*math.sin(a),zz) for a in A],.018,I_)
        for a in A[::3]+[A[-1]]:rod(b,P3(x+.94*math.cos(a),o+.94*math.sin(a),ZT),P3(x+.94*math.cos(a),o+.94*math.sin(a),ZT+.95),.018,I_,6)
    split(R,b,QUAD)
def densify(P):
    out=[]
    for i,p in enumerate(P):
        q=P[(i+1)%len(P)];n=max(1,round(math.hypot(q[0]-p[0],q[1]-p[1])/2.4));out+=[(p[0]+(q[0]-p[0])*k/n,p[1]+(q[1]-p[1])*k/n) for k in range(n)]
    return out
def spiral(R):
    """iron spiral stairs to the track: 24 risers of 0.175 m"""
    for x,o,a0 in ST:
        b=B('spiral');I_='xf_stair';N=24;dz=ZT/N;da=360/11.5;r=.80
        with b.at(x,o+OW):
            b.cyl(.045,0,ZT+1.0,I_,seg=10)
            hp=[]
            for k in range(1,N):
                z=k*dz;A=[math.radians(a0+da*(k-1)-2+(da+3)*i/3) for i in range(4)];f=lambda q,a,zz:(q*math.cos(a),q*math.sin(a),zz)
                top=[f(.04,A[0],z),*[f(r,a,z) for a in A],f(.04,A[-1],z)];b.fill(top,'xf_tread');b.fill([(p[0],p[1],z-.035) for p in top][::-1],I_)
                L=top+[top[0]]
                for p,q in zip(L,L[1:]):b.face([(p[0],p[1],z-.035),(q[0],q[1],z-.035),q,p],I_)
                a=math.radians(a0+da*(k-1));b.face([f(.04,a,z-dz),f(r,a,z-dz),f(r,a,z-.035),f(.04,a,z-.035)],I_)
                if k<=N-3:
                    if k>1:
                        if k%2==0:rod(b,f(r-.02,A[1],z),f(r-.02,A[1],z+.9),.012,I_,5)
                        hp+=[f(r-.02,A[0],z+.88),f(r-.02,A[2],z+.997)]
                    for i in range(3):    # string along the outer edge, pale upper edge
                        z0,z1=[z-dz+dz*q/3 for q in(i,i+1)];P=[f(r+.012,A[i],z0-.14),f(r+.012,A[i+1],z1-.14),f(r+.012,A[i+1],z1+.10),f(r+.012,A[i],z0+.10)]
                        if P[0][2]<0:P[0]=f(r+.012,A[i],0);P[1]=f(r+.012,A[i+1],max(0,z1-.14))
                        b.face(P,'xf_stair',None,True);b.face([f(r-.012,A[i],P[0][2]),f(r-.012,A[i+1],P[1][2]),f(r-.012,A[i+1],z1+.10),f(r-.012,A[i],z0+.10)][::-1],'xf_stair',None,True);b.face([P[3],P[2],f(r-.012,A[i+1],z1+.10),f(r-.012,A[i],z0+.10)],'xf_tread')
            loop(b,hp,.02,I_);loop(b,[(x_,y_,z_-.45) for x_,y_,z_ in hp],.014,I_)
        R.add(b)
def roof(R):
    b=B('roof');W=CL;sk=(.30,2.75);SX=12.5
    for e in(-1,1):   # e = -1 east slope, +1 west slope
        p=lambda x,o,d=0:P3(x,e*o,C(o)+d*.886)+V((0,e*d*.463,0))
        out=[(-X0,0),(X0,0),(X0,OW)]
        for c in WC[::-1]:out+=[(c+DW,OW),(c,OD),(c-DW,OW)]
        out+=[(-X0,OW)];ho=[(-SX,sk[0]),(SX,sk[0]),(SX,sk[1]),(-SX,sk[1])];Q(b,[p(*q) for q in out],W,(0,OW,2),[[p(*q) for q in ho]])
        for a,c in zip(ho,ho[1:]+ho[:1]):Q(b,[p(*a),p(*c),p(*c,.2),p(*a,.2)],'xf_lip',p(0,1.5,.1))
        Q(b,[p(*q,.2) for q in ho],'in_sky',(0,OW,2));n=76;nm=V((0,e*.463,.886))
        for i in range(1,n):x=-SX+2*SX*i/n;beam(b,p(x,sk[0],.2),p(x,sk[1],.2),.055,.06,'xf_sbar',nm)
        beam(b,p(-SX,1.42,.2),p(SX,1.42,.2),.085,.09,'xf_sbard',nm);beam(b,p(-SX,sk[0]+.05,.2),p(SX,sk[0]+.05,.2),.06,.09,'xf_sbard',nm)
        for x in TX:   # rafters over the trusses: painted like the ceiling, white iron inside the skylight
            beam(b,p(x,sk[0],.2),p(x,sk[1],.2),.14,.2,TS,nm);O0=sk[1];O1=OW if min(abs(x-c) for c in WC)>=DW else OD+(OW-OD)*min(abs(x-c) for c in WC)/DW;beam(b,p(x,O0),p(x,O1),.26,.10,W,nm)
        for x0,x1 in((-SX,0),(0,SX)):
            q=[p(x0,.35,-.02),p(x1,.35,-.02),p(x1,2.7,-.02),p(x0,2.7,-.02)];n_=(q[1]-q[0]).cross(q[3]-q[0]);R.window(q if n_.z<0 else q[::-1],1.1)
        # purlins, cut where the cross gables open
        for o in(2.90,3.96,5.28,6.60,7.91):
            cuts=[-X0]
            for c in WC:
                if o>OD:hw=DW*(o-OD)/(OW-OD);cuts+=[c-hw,c+hw]
            cuts+=[X0]
            for i in range(0,len(cuts),2):beam(b,p(cuts[i],o),p(cuts[i+1],o),.24,.17,W,nm)
        for c in WC:  # cross gables: two slopes, beams along ridge and valleys
            r0,ap=P3(c,e*OW,DR),P3(c,e*OD,DR)
            for f in(-1,1):
                s=P3(c+f*DW,e*OW,C(OW));Q(b,[s,ap,r0],W,(c,OW,3));beam(b,s,ap,.20,.17,W)
                for g in(.45,):m0=r0+(s-r0)*g;beam(b,m0,ap+(s-ap)*g,.12,.12,W)
            beam(b,r0,ap,.16,.16,W)
    beam(b,P3(-X0,0,C(0)),P3(X0,0,C(0)),.60,.22,W)
    beam(b,P3(-SX,0,C(0)-.221),P3(SX,0,C(0)-.221),.44,.05,'xf_ridge');[beam(b,P3(-SX+q*.5,-.24,C(0)-.225),P3(-SX+q*.5,.24,C(0)-.225),.05,.09,'xf_ridge') for q in range(1,50)];R.add(b)
    # trusses: arched lower chord, straight upper chord, posts, diagonals that rise towards the ridge, gusset plates
    k=OW/7
    for x in TX:
        b=B('truss')
        for e in(-1,1):
            for i in range(7):
                a,c=i*k,(i+1)*k;w=.095 if i<4 else .175;t=.06 if i<4 else .11
                [(member(b,x,e*p,LC(p),e*q,LC(q),.03,.19),member(b,x,e*p,LC(p)+.075,e*q,LC(q)+.075,.12,.03)) for p,q in((a,(a+c)/2),((a+c)/2,c))]
                member(b,x,e*a,UC(a)-.03,e*c,LC(c)+.03,w,t)
                if i:member(b,x,e*a,LC(a),e*a,UC(a)+.08,.075 if i<5 else .10,t*.8)
            member(b,x,e*(OW-.07),LC(OW),e*(OW-.07),UC(OW)+.08,.13,.18)
            for i in range(1,8):
                a=i*k-(.1 if i==7 else 0);q=.30 if i>4 else .20;d=V((0,e,0));P=[(a,LC(a)),(a-q*.95,LC(a-q*.95)),(a-q*.75,LC(a-q*.95)+q*1.0),(a-q*.15,LC(a)+q*1.35),(a+(.05 if i==7 else q*.3),LC(a)+q*1.1),(a+(.05 if i==7 else q*.4),LC(a))]
                for s in(-1,1):Q(b,[P3(x+s*(.065 if i>4 else .04),e*o,z) for o,z in P],GU,P3(x+s*9,e*a,LC(a)))
            # plates at the upper ends of the diagonals
                if i<7:
                    a=i*k;w=.30 if i>3 else .17;P=[(a-.06,UC(a)+.06),(a-.06,UC(a)-w*.9),(a+.06,UC(a)-w*.9),(a+w*.75,UC(a+w*.75)-w*.62),(a+w*.95,UC(a+w*.95)+.06)]
                    for s in(-1,1):Q(b,[P3(x+s*(.063 if i>4 else .038),e*o,z) for o,z in P],GU,P3(x+s*9,e*a,LC(a)))
        member(b,x,0,LC(0),0,UC(0),.10,.09);R.add(b)
        c=B('wires')
        for z in(7.55,7.12):o=OW*max(0,(9.43-z)/3.45)**(1/2.3);rod(c,P3(x+.1,-OW,z),P3(x+.1,OW,z),.009,'xf_wire',4);[rod(c,P3(x+.1,u-.12,z),P3(x+.1,u+.12,z),.02,'xf_wire',5) for u in(-2.2,2.6)]
        for i in range(-2 if x==-3.4 else -3,4):o=i*2.3;z=LZ.get(x,6.85);rod(c,P3(x,o,z+.55),P3(x,o,LC(o)),.008,'xf_lampd',3);R.put('lamp',x,o+OW,z,0)
        R.add(c)
    # long white pipes with cross pipes, hung from the trusses
    b=B('pipes');zp=7.68;G='xf_pipe'
    for o in(-6.1,-1.85,1.85,6.1):
        b.tube(P3(-9.76,o,zp),P3(9.76,o,zp),.05,G,8)
        for x in TX[1:-1]:rod(b,P3(x,o,zp),P3(x,o,LC(o)),.02,G,5);b.tube(P3(x-.05,o,zp),P3(x+.05,o,zp),.068,G,8)
    for x in(-9.7,9.7):b.tube(P3(x,-6.5,zp+.1),P3(x,6.5,zp+.1),.05,G,8);[rod(b,P3(x,o,zp),P3(x,o,min(C(o)-.05,C(abs(o)))),.02,G,5) for o in(-4.6,-1.1,1.1,4.6)]
    for x in(-2.7,2.7):b.tube(P3(x,-2.75,zp+.1),P3(x,2.75,zp+.1),.05,G,8)
    R.add(b)
    for x in TX:
        for i in range(-2 if x==-3.4 else -3,4):R.lamp(tuple(P3(x,i*2.3,LZ.get(x,6.85)-.03)),44,(.42,.42),5600,'area')
def corner(R):
    """white board, bin and boxes by the north-west stair (photos 04, 09)"""
    b=B('corner');b.box(10.55,11.0,2*OW-.62,2*OW-.2,4.12,4.75,'xf_dark','b');x=X0-.30;o0,o1=OW+6.95,OW+7.93;F=[(x,o1,.04),(x,o0,.04),(x+.10,o0,1.36),(x+.10,o1,1.36)];b.face(F,'ins_xiti_front_board',[(0,0),(1,0),(1,1),(0,1)]);b.face([(x+.10,o0,1.36),(x,o0,.04),(x+.03,o0,.04),(x+.13,o0,1.36)][::-1],'xf_cab');b.face([(x+.10,o0,1.36),(x+.13,o0,1.36),(x+.13,o1,1.36),(x+.10,o1,1.36)],'xf_cab')
    b.lathe([(.17,0),(.21,.62),(.225,.64)],'xf_white',18,12.95,2*OW-.42);b.lathe([(.235,.60),(.235,.665),(.20,.665),(.18,.3),(0,.3)],'xf_dark',18,12.95,2*OW-.42);R.add(b)
def build():
    R=Room('xiti_front','西体育馆前馆',spawn=(0,2.0,0,0),ev=0.)
    court(R);gallery(R);spiral(R);roof(R);corner(R)
    for s in'EW':sidewall(R,s)
    for s in'NS':endwall(R,s)
    li=.42
    R.put('hoop',HS+RO-li,OW,0,-90);R.put('hoop',-HS-RO+li,OW,0,90);R.put('hoop',0,OW-RO+li,0,180);R.put('hoop',0,OW+RO-li,0,0)
    R.exit(-.9,.9,0,.6)
    R.view('向南全景',(10.4,OW-.2,1.62),(-15.3,OW+.55,3.2),52);R.view('向北',(-12.6,OW+.33,1.6),(15.3,OW,3.95),42)
    R.view('东窗',(1.6,15.6,1.6),(-.6,0,3.0),52);R.view('旋梯',(6.6,11.2,1.6),(14.6,17.6,2.1),40)
    R.view('跑道',(-6.6,1.35,5.45),(9.6,9.9,4.9),58);R.view('屋架',(4.6,5.2,1.6),(-6.0,11.6,8.6),62)
    return R
