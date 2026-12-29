"""百年誌慶 bronze drum (mon_drum): cast disc on two frog-shaped legs and two flared supports, pale granite plinth, tiled lower step. FRONT = -y, origin on the ground in the middle of the step.
Sizes from a joint camera fit of mon_drum_mp009.jpg and ref/street/mp010.jpg, anchored on the 3.5 m step (satellite). See research/sc_drum_lotus.md"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sc_crisp import *
import a_monuments as MO;MO.L=1
R=1.216;ZS=.977;ZT=.50;ZC=ZS+1.406;YF=-.33;T=.60          # disc radius, top of plinth, top of the step, disc centre, front face, thickness
OR,DI,MA,CR,CH,ST='#58290f','#452a1d','#463e42','#8c765e','#463e41','#4f515e'          # lacquer, dirty lacquer, bare metal, primer, relief, star
N1,N2,N3,N4=Noise(3,.34),Noise(4,.10),Noise(5,.035),Noise(6,.6)
at=lambda u,z,d:np.stack([np.asarray(u,float),YF-np.asarray(d,float),ZC+np.asarray(z,float)],-1)
def pol(r,t):t=np.radians(t);return np.stack([R*np.asarray(r)*np.sin(t),R*np.asarray(r)*np.cos(t)],-1)     # clockwise from the top, seen from the front
def mixc(a,b,t):t=np.clip(np.asarray(t,float),0,1)[...,None];return col3(a)*(1-t)+col3(b)*t
from mathutils.geometry import delaunay_2d_cdt
S=Soup(40);D_=Soup(40);L=Soup(62);G=Soup(40)          # bronze; painted faces of the disc; lettering (rounded edges); stone
# ---------------------------------------------------------------- ground of the disc: orange lacquer, flaked off to grey-brown metal with cream rests at the edges of the flakes
PHI=lambda x:.5*(1+np.sign(x)*np.sqrt(1-np.exp(-2*x*x/math.pi)))          # share of a normal variable below x
def quant(p):p=np.clip(p,.004,.996);x=np.linspace(-3.5,3.5,1401);return np.interp(p,PHI(x),x)
def mixn(*q):
    """sum of noises, scaled to variance 1"""
    k=math.sqrt(sum(w*w for w,_ in q));return lambda P:sum(w*n(P) for w,n in q)/k
# shares of lacquer (clean + dirty) and primer measured in mon_drum_mp009.jpg, 16 sectors clockwise from the top: hub, inner fields, letter ring, S-band, plain margin
SH_R=nr([.12,.40,.74,.91,.98])
SH_O=nr([[0,0,0,7,50,60,5,1,1,5,3,1,4,0,1,0],[20,5,8,50,30,24,36,58,48,31,21,17,22,12,1,6],[24,38,54,55,44,56,36,61,90,84,76,52,40,3,12,14],[8,18,26,52,47,8,53,73,71,62,45,66,26,3,11,10],[25,40,55,82,49,40,80,67,94,81,35,19,4,2,8,12]])/100.
SH_C=nr([[0,0,3,10,24,12,4,0,5,24,12,31,9,0,0,0],[17,7,11,14,22,24,10,8,13,20,23,31,21,29,10,12],[32,20,5,10,6,4,3,6,3,1,3,9,22,17,26,31],[14,14,7,3,2,1,3,8,4,1,1,3,11,3,24,24],[10,10,6,2,2,1,4,10,5,7,8,4,1,8,16,14]])/100.
COV=nr([.10,.30,.36,.30,0])[:,None]          # part of each ring that the relief hides: it is metal in the photograph and must not count as bare ground
SH_M=np.clip(1-SH_O-SH_C-COV,.02,1);SH_O,SH_C=SH_O/(SH_O+SH_C+SH_M),SH_C/(SH_O+SH_C+SH_M)
def share(Tb,r,t):
    u=(t/22.5-.5)%16;i=np.floor(u).astype(int);w=u-i;j=(i+1)%16;v=np.interp(r,SH_R,np.arange(5));k=np.minimum(np.floor(v).astype(int),3);z=np.clip((v-k-.5)*3+.5,0,1);return (Tb[k,i]*(1-w)+Tb[k,j]*w)*(1-z)+(Tb[k+1,i]*(1-w)+Tb[k+1,j]*w)*z
def flakes(Q,so,sc,sp=1.,k=1.,seed=0):
    """0 lacquer, 2 bare metal, 3 primer at the points Q (n,3); so, sc shares of lacquer and primer; k = size of the flakes, sp = amount of specks"""
    n=lambda i,w:Noise(100+seed*20+i,w*k,14);a=mixn((.62,n(0,.30)),(.66,n(1,.135)),(.44,n(2,.055)),(.27,n(3,.024)))(Q);b=mixn((.8,n(4,.10)),(.6,n(5,.042)))(Q);thr=quant(1-so-.5*sc);d=a-thr          # d>0 lacquer
    w=np.clip(.74*sc/(2*np.exp(-thr*thr/2)/2.507),0,.75);lab=np.where(d>0,0,2);s1,s2=n(8,.024)(Q),n(9,.021)(Q);g=n(10,.22)(Q);lab[(d>0)&(s1>2.10-.35*g*sp-.25*(sp-1))]=2;lab[(d>0)&(s2>2.16-.35*g*sp-.25*(sp-1))]=3;lab[(d<0)&(s2<-2.3)]=0;lab[np.abs(d+.10*b)<w*(.75+1.5*b)]=3;return lab
def outlines(lab,tol):
    """borders between the labels of a raster as simplified polylines in cell units (x,y): common borders stay common"""
    H,W=lab.shape;a=np.argwhere(lab[:,1:]!=lab[:,:-1]);b=np.argwhere(lab[1:]!=lab[:-1]);id_=lambda x,y:y*(W+1)+x;E=np.concatenate([np.stack([id_(a[:,1]+1,a[:,0]),id_(a[:,1]+1,a[:,0]+1)],1),np.stack([id_(b[:,1],b[:,0]+1),id_(b[:,1]+1,b[:,0]+1)],1)]).tolist();nb={}
    for u,v in E:nb.setdefault(u,[]).append(v);nb.setdefault(v,[]).append(u)
    done=set();O=[];ky=lambda u,v:(u,v) if u<v else (v,u)
    def walk(u,v):
        c=[u,v];done.add(ky(u,v))
        while len(nb[c[-1]])==2 and c[-1]!=c[0]:
            x,y=nb[c[-1]];n=y if x==c[-2] else x
            if ky(c[-1],n) in done:break
            done.add(ky(c[-1],n));c.append(n)
        return c
    J=[u for u in nb if len(nb[u])!=2]
    for q in(J,list(nb)):
        for u in q:
            for v in nb[u]:
                if ky(u,v) not in done:O.append(walk(u,v))
    R_=[]
    for c in O:
        p=np.stack([nr(c)%(W+1),nr(c)//(W+1)],1).astype(float);cl=c[0]==c[-1]
        if cl and len(c)<7:continue          # a single cell
        for _ in range(1):
            if cl:q=p[:-1];q=(np.roll(q,1,0)+2*q+np.roll(q,-1,0))/4;p=np.vstack([q,q[:1]])
            elif len(p)>2:p=np.vstack([p[:1],(p[:-2]+2*p[1:-1]+p[2:])/4,p[-1:]])
        keep={0,len(p)-1};st=[(0,len(p)-1)]
        if cl:m=int(np.argmax(np.linalg.norm(p-p[0],axis=1)));keep.add(m);st=[(0,m),(m,len(p)-1)]
        while st:
            i,j=st.pop()
            if j-i<2:continue
            e=p[j]-p[i];l=np.hypot(*e);q=p[i+1:j]-p[i];d=np.abs(q[:,0]*e[1]-q[:,1]*e[0])/l if l>1e-6 else np.hypot(*q.T);m=int(d.argmax())
            if d[m]>tol:m+=i+1;keep.add(m);st+=[(i,m),(m,j)]
        k=sorted(keep)
        if cl and len(k)<4:continue
        R_.append(p[k])
    return R_
def skin(lab,lo,h,tol,extra,bound,inside):
    """triangles (points 2D, faces, label of each face) that follow the flakes; bound = closed polygon round the piece, extra = further points for soft tones"""
    V_=[];E=[]
    for p in outlines(lab,tol):
        q=p*h+lo;k=inside(q);n=len(V_);V_+=q.tolist();E+=[(n+i,n+i+1) for i in range(len(q)-1) if k[i] and k[i+1]]
    n=len(V_);V_+=list(map(list,bound));E+=[(n+i,n+(i+1)%len(bound)) for i in range(len(bound))];V_=nr(V_+[list(e) for e in extra]);ok=inside(V_);ok[n:n+len(bound)]=1;m=np.cumsum(ok)-1;E=[(int(m[a]),int(m[b])) for a,b in E if ok[a] and ok[b]]
    P,_,F,*_=delaunay_2d_cdt([V(p) for p in V_[ok]],E,[],0,1e-5);P=nr([tuple(p) for p in P]);F=nr([f for f in F if len(f)==3]);x=P[F];ar=(x[:,1,0]-x[:,0,0])*(x[:,2,1]-x[:,0,1])-(x[:,1,1]-x[:,0,1])*(x[:,2,0]-x[:,0,0]);F[ar<0]=F[ar<0][:,::-1];F=F[np.abs(ar)>2e-8];x=P[F];vt=np.zeros((len(F),4))
    for w in((1,1,1),(4,1,1),(1,4,1),(1,1,4),(2,2,1),(1,2,2),(2,1,2)):q=np.einsum('i,nij->nj',nr(w)/sum(w),x);i=np.clip(((q-lo)/h).astype(int),0,nr(lab.shape)[::-1]-1);vt[np.arange(len(F)),lab[i[:,1],i[:,0]]]+=1.+(w==(1,1,1))*.5
    return P,F,vt.argmax(1)
def tones(Q,F,l):
    """colour per corner: every coat has its own soft variation"""
    v=N2(Q)*.5+N3(Q)*.5;big=N4(Q);n=Noise(8,.05)(Q);dn=.7*Noise(9,.24)(Q)+.7*Noise(10,.09)(Q);K=[mixc(mixc(OR,'#64331d',.35+.35*v+.2*big),DI,np.clip(.62*dn-.10,0,.85)),mixc(DI,'#573424',.4+.45*n),mixc(mixc(MA,'#5b5259',.35+.35*v+.25*n),'#453229',np.clip(.8*Noise(13,.11)(Q)-.45,0,.6)),mixc('#a68c64','#5c4d44',.75+.55*Noise(12,.07)(Q)+.15*n)];return np.stack(K)[l[:,None],F]
def ground():
    h=.0033;n=int(2*R/h)+2;lo=nr([-n*h/2]*2);y,x=np.meshgrid(lo[1]+(np.arange(n)+.5)*h,lo[0]+(np.arange(n)+.5)*h,indexing='ij');x,y=x.ravel(),y.ravel();r=np.hypot(x,y)/R;t=np.degrees(np.arctan2(x,y))%360;Q=np.stack([x,y,0*x],1).astype(np.float32);lab=flakes(Q,share(SH_O,r,t),share(SH_C,r,t),np.interp(t,(0,120,180,250,360),(.9,1.,1.,.7,.9)));lab[((r>.538)&(r<.586))|((r>.245)&(r<.275))|(r<.060)|(r>1.02)]=2;lab=lab.reshape(n,n)
    hid=np.zeros((n,n),bool)          # no flakes where a letter covers the ground
    for t_ in np.concatenate(L.T)[:,:,[0,2]]-nr([0,ZC]):
        q=(t_-lo)/h-.5;i0,j0=np.floor(q.min(0)).astype(int);i1,j1=np.ceil(q.max(0)).astype(int)+1;X_,Y_=np.meshgrid(np.arange(i0,i1),np.arange(j0,j1));e=[(q[(k+1)%3,0]-q[k,0])*(Y_-q[k,1])-(q[(k+1)%3,1]-q[k,1])*(X_-q[k,0]) for k in range(3)];hid[j0:j1,i0:i1]|=((e[0]>=0)&(e[1]>=0)&(e[2]>=0))|((e[0]<=0)&(e[1]<=0)&(e[2]<=0))
    hid=hid&np.roll(hid,2,0)&np.roll(hid,-2,0)&np.roll(hid,2,1)&np.roll(hid,-2,1)
    for _ in range(40):
        if not hid.any():break
        for ax,d in((0,1),(1,1),(0,-1),(1,-1)):k=hid&~np.roll(hid,d,ax);lab[k]=np.roll(lab,d,ax)[k];hid&=~k
    m=lab[(r<1).reshape(n,n)];print('ground shares lacquer, -, metal, primer',np.round(np.bincount(m,minlength=4)/len(m),3))
    a=np.linspace(0,2*math.pi,88,endpoint=False);Rb=R-.010;g=np.random.default_rng(2);ex=[((i+.5*(j%2))*.092+g.uniform(-.025,.025),j*.080+g.uniform(-.025,.025)) for i in range(-14,15) for j in range(-15,16)];P,F,l=skin(lab,lo,h,.0052/h,ex,np.stack([Rb*np.sin(a),Rb*np.cos(a)],1),lambda q:np.hypot(*q.T)<Rb-.012);Q=np.c_[P,0*P[:,0]].astype(np.float32);D_.tri(at(P[:,0],P[:,1],0*P[:,0]),F,np.zeros(3));D_.C[-1]=tones(Q,F,l)
# rim and back
def lathey(So,prof,seg,col,cf=None):
    """prof (r, y) from the front edge backwards, about the disc's axis"""
    a=np.linspace(0,2*math.pi,seg,endpoint=False);P=np.stack([np.stack([r*np.sin(a),np.full(seg,y),ZC+r*np.cos(a)],1) for r,y in prof]);C=np.broadcast_to(col3(col),P.shape).copy()
    if cf:C=cf(P.reshape(-1,3)).reshape(P.shape)
    So.grid(P,C,closed=True,flip=True)
B0=YF+T;lathey(S,[(R-.010,YF),(R,YF+.010)],88,'#563225');lathey(S,[(R,B0-.010),(R-.010,B0)],64,'#4c3630');lathey(S,[(R*.955,B0),(R*.955,B0+.014),(R*.94,B0+.014),(R*.94,B0)],64,CH)
def rim_back():
    h=.012;U=2*math.pi*R;W,H=int(U/h)+1,int((T-.02)/h)+1;y,u=np.meshgrid((np.arange(H)+.5)*h,(np.arange(W)+.5)*h,indexing='ij');a=u/R;Q=np.stack([R*np.sin(a),y,R*np.cos(a)],-1).reshape(-1,3).astype(np.float32);so=(.44+.20*np.clip(-np.cos(a),-1,1)).ravel();lab=flakes(Q,so,0*so+.07,.3,2.9,1).reshape(H,W);T1=T-.02;m=88;b=[(U*i/m,0) for i in range(m)]+[(U,0),(U,T1/2),(U,T1)]+[(U*i/m,T1) for i in range(m-1,-1,-1)]+[(0,T1/2)];ex=[(U*(i+.5)/m,T1*v) for i in range(m) for v in(.3,.7)];P,F,l=skin(lab,nr([0.,0.]),h,1.5,ex,b,lambda q:(q[:,0]>.01)&(q[:,0]<U-.01)&(q[:,1]>.008)&(q[:,1]<T1-.008))
    a=P[:,0]/R;X=np.stack([R*np.sin(a),YF+.010+P[:,1],ZC+R*np.cos(a)],1);D_.tri(X,F,np.zeros(3),flip=True);D_.C[-1]=tones(np.stack([X[:,0],X[:,1],X[:,2]-ZC],1).astype(np.float32),F,l)[:,::-1]
    h=.012;Rb=R-.010;n=int(2*R/h)+2;lo=nr([-n*h/2]*2);y,x=np.meshgrid(lo[1]+(np.arange(n)+.5)*h,lo[0]+(np.arange(n)+.5)*h,indexing='ij');Q=np.stack([x.ravel(),0*x.ravel()+9,y.ravel()],1).astype(np.float32);so=.46+.10*N4(Q);lab=flakes(Q,so,0*so+.08,.3,2.7,2).reshape(n,n);a=np.linspace(0,2*math.pi,64,endpoint=False);ex=[((i+.5*(j%2))*.17,j*.147) for i in range(-8,9) for j in range(-9,10)];P,F,l=skin(lab,lo,h,1.5,ex,np.stack([Rb*np.sin(a),Rb*np.cos(a)],1),lambda q:np.hypot(*q.T)<Rb-.012);D_.tri(at(P[:,0],P[:,1],0*P[:,0]-T),F,np.zeros(3),flip=True);D_.C[-1]=tones(np.c_[P,0*P[:,0]+5].astype(np.float32),F,l)[:,::-1]
rim_back()
# ---------------------------------------------------------------- relief
def ringline(r,w,h,n,col=CH):p=pol(r,np.linspace(0,360,n,endpoint=False));sweep(S,at,p,w,h,[(-1,0,0),(0,1,0),(1,0,0)],col,sm=False,closed=True)
for r,w,h,n in((.955,.0085,.013,84),(.865,.0085,.013,84),(.597,.007,.010,64),(.527,.007,.010,64),(.284,.0055,.008,44),(.236,.0055,.008,44)):ringline(r,w,h,n)
rg=np.random.default_rng(5);P4=[(-1,0,0),(-.55,1,0),(.55,1,0),(1,0,0)]
for i in range(80):          # outer band: single S-shaped strands between the two rings, open cells
    t=360*(i+.5)/80+rg.uniform(-.25,.25);c=mixc(CH,'#5f565a',nr(rg.uniform(0,.8)));sweep(S,at,pol([.953,.943,.923,.910,.897,.877,.867],nr([-2.7,-1.35,-.45,0,.45,1.35,2.7])+t),[.006,.0085,.010,.0105,.010,.0085,.006],[.010,.013,.014,.014,.014,.013,.010],P4,c,sm=False,ends=False)
def twist(r0,r1,n,h,sl):
    """closed cord: strands lying side by side"""
    q=[(-.5,.12),(-.30,.86),(0,1.),(.30,.86)];a=(np.arange(n)[:,None]+nr([x for x,_ in q])[None]).ravel()*360/n;e=np.tile([y for _,y in q],n);U=np.linspace(0,1,5);rr=r0+(r1-r0)*U;V=nr([.0,.80,1.,.80,.0]);A_=a[None]+sl*(U-.5)[:,None]*360/n;p=pol(rr[:,None],A_);H=h*V[:,None]*(.30+.70*e[None]);C=mixc('#383133',CH,e[None]*.9+.1*(V[:,None]))
    S.grid(at(p[...,0],p[...,1],H-(V[:,None]==0)*.004),C,closed=True,flip=False)
twist(.534,.590,71,.020,1.6);twist(.2415,.2785,48,.014,1.5)
for j,t in enumerate((2.,47.5,92.,136.,180.5,226.,272.,317.)):          # eight radial cords
    n=10;q=[(-.5,.10),(-.28,.82),(0,1.),(.28,.82)];s=(np.arange(n)[:,None]+nr([x for x,_ in q])[None]).ravel()/n;s=np.r_[s+.5/n,1.];e=np.r_[np.tile([y for _,y in q],n),.1];V_=nr([0,1.,1.,0]);u=nr([-1,-.5,.5,1])*.0275;r=R*(.290+(.520-.290)*s)[:,None]+(1-(u/.0275)**2)[None]*.011;a=rad(t);x=r*math.sin(a)+u[None]*math.cos(a);z=r*math.cos(a)-u[None]*math.sin(a);H=.019*V_[None]*(.30+.70*e[:,None])-(V_[None]==0)*.004;S.grid(at(x,z,H),mixc('#383133',CH,e[:,None]*.95*np.ones(4)[None]),flip=False)
    for m in(-1,1):b=.0305*m;sweep(S,at,[(R*r*math.sin(a)+b*math.cos(a),R*r*math.cos(a)-b*math.sin(a)) for r in(.288,.52)],.0035,.006,[(-1,0,0),(0,1,0),(1,0,0)],CH,sm=False,ends=False)
# star, five faceted points
p=[(R*(.185 if i%2==0 else .072)*math.sin(math.pi*i/5),R*(.185 if i%2==0 else .072)*math.cos(math.pi*i/5)) for i in range(10)];P=np.concatenate([at(*nr(p).T,np.full(10,-.004)),at(*nr(p).T,np.full(10,.022)),at(*(nr(p).T*.93),np.full(10,.028)),at(nr([0.]),nr([0.]),nr([.046]))]);i=np.arange(10);j=(i+1)%10
S.tri(P,np.concatenate([np.stack(q,1) for q in((i,j,j+10),(i,j+10,i+10),(i+10,j+10,j+20),(i+10,j+20,i+20),(i+20,j+20,np.full(10,30)))])[:,::-1],np.r_[np.tile(lin('#34353d')[None],(10,1)),np.tile(lin(ST)[None],(21,1))])
# ---------------------------------------------------------------- raised letters with bevelled arrises
def relief(ch,font,w,h,d,bev,off=0.,lim=296):
    """triangles (x,z,height) of one character in a box w x h"""
    c=bpy.data.curves.new('t','FONT');c.body=ch;c.font=bpy.data.fonts.load(MO.FONT[font],check_existing=True);c.size=1;c.resolution_u=2;c.fill_mode='FRONT';o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o);v=np.array([q.co[:2] for q in me.vertices]);lo,hi=v.min(0),v.max(0);bpy.data.meshes.remove(me);k=h/(hi[1]-lo[1])
    c.extrude=d/k/2;c.bevel_depth=bev/k;c.bevel_resolution=0;c.offset=(off-bev)/k;bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o);me.calc_loop_triangles();P=np.array([q.co[:] for q in me.vertices]);F=np.array([q.vertices for q in me.loop_triangles]);bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    P[:,:2]=(P[:,:2]-(lo+hi)/2)*nr([w/(hi[0]-lo[0]),k]);P[:,2]*=k;P[:,2]+=d-P[:,2].max();n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-15);z=P[F][:,:,2];keep=(n[:,2]>-.3)&(z.max(1)>.001);F=F[keep];return (P,F) if len(F)<lim else reduce_(P,F,lim)
def on(ch,r,t,w,h,d,font,col,inw=False,bev=.004,off=0.,rot=None):
    P,F=relief(ch,font,w,h,d,bev,off);a=rad(t if rot is None else rot)+(math.pi if inw else 0);c=pol(r,t);x=c[0]+P[:,0]*math.cos(a)+P[:,1]*math.sin(a);z=c[1]-P[:,0]*math.sin(a)+P[:,1]*math.cos(a);L.tri(at(x,z,P[:,2]),F,mixc('#2d2729',mixc(col,'#574f53',.5+.5*N2(at(x,z,0*x))),P[:,2]/d*1.25))
for ch,t,w in(('慶',300.5,.262),('誌',324.3,.262),('年',350.8,.262),('百',18.,.262),('華',42.2,.285),('清',66.6,.270)):on(ch,.742,t,w,.220,.022,'wei',CH,bev=.0065,off=.0100)          # read from right to left: 清華百年誌慶
for ch,t,w in(('自',25.5,.150),('強',70.5,.195),('不',113.5,.200),('息',159.5,.175),('物',203,.180),('載',248,.205),('德',295.5,.205),('厚',341.,.165)):on(ch,.418,t,w*1.02,.186,.0175,'wei',CH,bev=.0065,off=.0100,rot=dict(自=9.,厚=347.).get(ch))
L_=[*zip('TSINGHUA',(279.2,271.6,265.0,257.0,246.8,236.4,226.0,215.5)),*zip('1911',(207.3,201.5,195.6,190.0)),*zip('2011',(173.6,166.9,161.3,157.0)),*zip('UNIVERSITY',(150.4,142.5,136.4,130.3,121.8,114.2,106.4,99.8,93.0,86.2))]
WD=dict(I=.026,N=.088,G=.090,H=.082,U=.080,A=.092,S=.076,T=.078,V=.086,E=.066,R=.080,Y=.084,**{'1':.036,'9':.062,'2':.064,'0':.064})
for ch,t in L_:g=ch in '12019';on(ch,.742 if not g else .728,t,WD[ch],.112 if not g else .108,.018,'lat',CH,True,.003)
for t,w,h in((286.6,.026,.026),(79.5,.026,.026)):c=pol(.745,t);dome(S,at,c,(.015,.015),.014,CH,8,2)
sweep(S,at,pol(.728,[176.6,180.4,184.2]),.010,.016,[(-1,0,0),(-.8,1,0),(.8,1,0),(1,0,0)],CH,sm=False)
ground();print('front',D_.n())
# ---------------------------------------------------------------- legs: on each side one frog, two legs in front and behind, snout and eyes looking outward
YM=(-.255+.335)/2
def loft(So,ring,col,cf=None,cap0=False,cap1=False,flip=False):
    """ring (n,m,3) closed rows"""
    P=nr(ring);C=np.broadcast_to(col3(col),P.shape).copy() if cf is None else cf(P.reshape(-1,3)).reshape(P.shape);So.grid(P,C,closed=True,flip=flip)
    for k,c in((0,cap0),(-1,cap1)):
        if c:m=P.shape[1];i=np.arange(1,m-1);So.tri(P[k],np.stack([0*i,i,i+1],1),C[k],flip=flip^(k==0))
def tube(p,r,col,m=6):
    p=nr(p,float);n=len(p);r=np.interp(np.linspace(0,1,n),np.linspace(0,1,np.size(r)),np.atleast_1d(r));t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];u=np.cross(t,[0,0,1.]);bad=np.linalg.norm(u,axis=1)<.2;u[bad]=np.cross(t[bad],[1.,0,0]);u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(t,u);a=np.linspace(0,2*math.pi,m,endpoint=False);S.grid(p[:,None]+r[:,None,None]*(u[:,None]*np.cos(a)[None,:,None]+v[:,None]*np.sin(a)[None,:,None]),col,closed=True,flip=True)
# one casting: side view (x outwards, z above the plinth) taken from mp009, left and right leg averaged
SIL=[(.668,-.02),(.668,.05),(.660,.14),(.634,.225),(.585,.285),(.560,.34),(.60,.355),(.70,.418),(.80,.490),(.884,.548),(.957,.585),(1.02,.602),(1.075,.608),(1.13,.600),(1.168,.590),(1.172,.580),(1.135,.553),(1.082,.513),(1.000,.432),(.943,.346),(.876,.272),(.832,.199),(.810,.14),(.802,.05),(.802,-.02)]
FN=[Noise(21,.05,14),Noise(22,.022,14),Noise(23,.07,14),Noise(24,.02,14)]
LEG=[]
class Fine:
    """light mesh with the normals of the dense one"""
    def __init__(s,*a):s.a=a
    def finish(s):P,N,C,F=s.a;x=P[F];n=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);k=np.linalg.norm(n,axis=1)>1e-9;return P,N,C,F[k]
def leg(sg):
    def f(P):
        x,y,z=P[:,0]*sg,P[:,1]-YM,P[:,2]-ZS;d=poly2(x,z,SIL);w=np.interp(x,(.55,.86,.92,.98,1.04,1.10,1.15,1.18),(.296,.300,.292,.262,.200,.122,.066,.034))+.006*np.clip((z-.25)/.1,0,1)-.012*np.clip((.2-z)/.2,0,1);top=np.clip((z-.33)/.13,0,1);k=.012+.10*top*np.clip((1.16-x)/.2,.25,1)          # crisp on the leg, round on the back of the animal
        d=smax(d,np.abs(y)-w,k);tn=np.maximum(np.abs(y)-(.140+.03*np.clip((.05-z)/.05,0,1)),-(.245-z));tn=rbox(P,(sg*.74,YM,ZS+.10),(.30,.142,.155),.07);return smax(d,-tn,.02)
    M=sculpt(f,(min(.54*sg,1.2*sg),YM-.33,ZS+.001),(max(.54*sg,1.2*sg),YM+.33,ZS+.64),.0085);M.smooth(2);X=lambda x,y,z:nr([sg*x,y,ZS+z])
    LN=[]          # raised lines (kept as thin tubes: the light mesh cannot carry them): flutes of the legs, creases behind the eye
    for frm in((0,-1,0),(0,1,0)):
        for u,w,c in((.075,.0058,'#2b211e'),(.925,.0058,'#2b211e'),(.455,.0046,'#2f2320'),(.545,.0046,'#2f2320'),(.50,.0050,'#4a2a1c')):
            z_=np.linspace(.004,.290 if u in(.075,.925) else .270,9);xi=np.interp(z_,(0,.05,.14,.225,.285,.34),(.668,.668,.660,.634,.60,.575));xo=np.interp(z_,(0,.05,.14,.199,.272,.346),(.802,.802,.810,.832,.876,.943));p=M.cast([(sg*(a+(b-a)*u),0,ZS+z) for a,b,z in zip(xi,xo,z_)],frm)
            if len(p)>4:LN.append((p,[w,w,w,w*.8,.0008],c))
    for g_ in range(9):
        x0=.830+.024*g_;p=M.cast([(sg*(x0+.022*math.sin(3*v)),0,ZS+.395+.050*(g_/8)+(.062+.010*g_)*v) for v in np.linspace(0,1,6)],(0,-1,0))
        if len(p)>4:LN.append((p-nr([0,-.0004,0]),[.0004,.0020,.0024,.0020,.0004],'#2f2725' if g_%2 else '#574c4c'))
    for p,w,c in LN:tube(p,w,c,5)
    P=M.P;N_=M.N;x,y,z=P[:,0]*sg,P[:,1]-YM,P[:,2]-ZS;Q=P.astype(np.float32);v=.6*N2(Q)+.2*N3(Q);n1,n2,n3,n4=(n(Q) for n in FN);body=np.clip((z-.285+.030*n1)/.055,0,1);K=mixc(mixc(OR,'#6d3a20',.4+.4*v),'#4a2c1f',np.clip(.5*n3-.1,0,.7));B_=mixc(mixc('#332a28','#40383b',.5+.4*v),'#6d656e',np.clip((x-1.02)/.14,0,1)*.8+.15*np.clip(n3,0,1));C=K*(1-body[:,None])+B_*body[:,None]
    def put(c,m):
        nonlocal C;m=np.clip(m,0,1)[:,None];C=C*(1-m)+lin(c)*m
    put('#4a4146',(n1*.7+n2*.7-1.15)*3*(1-body));put('#8a7a6c',(n4-1.55)*1.1*(1-.6*body));put('#6e2f1a',(n1*.6+n2*.6-1.25)*3*body*.3)
    lip=np.exp(-((z-.318-.10*np.clip(x-.8,0,1))/.010)**2)*np.clip(n2+.5,0,1);put('#7b716e',.28*lip)          # worn seam where the leg starts
    ed=np.clip(M.lap(np.clip(np.einsum('ij,ij->i',P-M.lap(P,6,.6),N_)/.0022,0,1),1),0,1);put('#29211f',.85*ed*(z<.30)*(z>.0));put('#8b838c',.55*ed*(z>.36));put('#1f1a19',np.clip(1-(z-.004)/(.020+.006*n1),0,1)*.9);put('#2a2220',np.clip((.20-np.abs(y))/.05,0,1)*(z<.29)*.55)
    p,q=reduce_(P,M.F,1500);t=KDTree(len(P));[t.insert(a,i) for i,a in enumerate(P)];t.balance()
    for _ in range(4):          # corners every 4 cm on the sides one can see, for the colours; all edges stay shared
        e=np.sort(np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]]),1);u,iv=np.unique(e,axis=0,return_inverse=True);mi=p[u].mean(1);lim=np.where((np.abs(mi[:,1]-YM)<.15)|(mi[:,1]>YM+.05)&(mi[:,2]<ZS+.3),.30,.050);k=np.linalg.norm(p[u[:,0]]-p[u[:,1]],axis=1)>lim
        if not k.any():break
        n=np.where(k,len(p)+np.cumsum(k)-1,-1)[iv.ravel()].reshape(3,-1).T;p=np.vstack([p,mi[k]]);O=[]
        for (a,b_,c),(x_,y_,z_) in zip(q.tolist(),n.tolist()):
            m=(x_>=0)+(y_>=0)+(z_>=0)
            if m==0:O.append((a,b_,c))
            elif m==3:O+=[(a,x_,z_),(x_,b_,y_),(z_,y_,c),(x_,y_,z_)]
            else:
                while x_<0 or (m==2 and z_>=0):a,b_,c=b_,c,a;x_,y_,z_=y_,z_,x_
                O+=[(a,x_,c),(x_,b_,c)] if m==1 else [(x_,b_,y_),(a,x_,y_),(a,y_,c)]
        q=nr(O)
    j=[t.find(a)[1] for a in p];Nd=M.lap(M.N,2,.5)[j];Nd/=np.linalg.norm(Nd,axis=1)[:,None];LEG.append(Fine(P[j],Nd,C[j],q));print('leg',len(q))
    for m in(-1,1):sph(X(1.050,YM+m*.080,.602),.029,'#1f1715',12,7)
def sph(c,r,col,m=12,k=7):
    b=np.linspace(-math.pi/2,math.pi/2,k);a=np.linspace(0,2*math.pi,m,endpoint=False);S.grid(np.stack([np.stack([c[0]+r*math.cos(t)*np.cos(a),c[1]+r*math.cos(t)*np.sin(a),np.full(m,c[2]+r*math.sin(t))],1) for t in b]),col,closed=True)
for s_ in(-1,1):leg(s_)
# flared supports under the middle: fluted, wide at the foot
for yc,fr in((-.185,-1),(.265,1)):
    rows=[]
    for z,w,d in((0,.210,.095),(.03,.196,.088),(.08,.168,.078),(.14,.143,.070),(.215,.128,.066)):
        u=nr([-1,-.9,-.80,-.34,-.27,-.20,.20,.27,.34,.80,.9,1]);h=nr([0,1,0,0,1,0,0,1,0,0,1,0])*.014;x=.0+u*w;rows.append(np.stack([np.r_[x,x[-1],x[0]],np.r_[yc+fr*(d+h),yc-fr*d,yc-fr*d],np.full(14,ZS+z)],-1))
    def sc_(P):Q=P.astype(np.float32);return mixc('#46271b','#3a2e2c',.5+.6*N2(Q))
    loft(S,rows,OR,sc_,flip=fr>0)
# ---------------------------------------------------------------- plinth and step: hard stone
b=B('p');bx=MO.bx;co=dict(cap='#999a9d',die='#96989d',bas='#919398',shad='#8f8a87',top='#b9b9b9',edge='#8f9190',gr1='#a3a5a7',gr2='#94979a',gr3='#adafb0',pk1='#b89d92',pk2='#ae9287',pk3='#c0a89d',joint='#837d78',gold='#97700c')
bx(b,-1.175,1.175,-.535,.535,ZT+.10,ZS-.12,'die',.003);bx(b,-1.2135,1.2135,-.572,.572,ZT,ZT+.106,'bas',.006);bx(b,-1.194,1.194,-.553,.553,ZT+.106,ZT+.142,'bas',.010)
bx(b,-1.193,1.193,-.552,.552,ZS-.150,ZS-.118,'die',.004);bx(b,-1.208,1.208,-.567,.567,ZS-.122,ZS-.094,'cap',.004);bx(b,-1.2255,1.2255,-.582,.582,ZS-.096,ZS,'cap',.005)
Y0,Y1=-.625,.635;b.box(-1.735,1.735,Y0+.015,Y1-.015,0,ZT-.03,'joint','b');r=np.random.default_rng(3)
nx,ny=14,5
for row,(z0,z1) in enumerate(((0,.187),(.190,.487))):
    for i in range(nx):
        for y,s in((Y0,-1),(Y1,1)):
            x=-1.75+.25*i;m=('gr%d'%r.integers(1,4)) if row==0 or 5<=i<=8 else 'pk%d'%r.integers(1,4);c=(min(y,y-s*.02),max(y,y-s*.02));b.box(x+.003,x+.247,*c,z0,z1,m,'b'+('n' if s<0 else 's'))
    for i in range(ny):
        w=(Y1-Y0-.04)/ny
        for x,s in((-1.75,-1),(1.75,1)):y=Y0+.02+w*i;m='gr%d'%r.integers(1,4) if row==0 else 'pk%d'%r.integers(1,4);b.box(min(x,x-s*.02),max(x,x-s*.02),y+.003,y+w-.003,z0,z1,m,'b'+('e' if s<0 else 'w'))
for i in range(7):          # paving slabs on the step
    for j in range(2):x=-1.755+3.51/7*i;y=Y0-.005+(Y1-Y0+.01)/2*j;bx(b,x+.002,x+3.51/7-.002,y+.002,y+(Y1-Y0+.01)/2-.002,ZT-.014,ZT,'top',.002)
bx(b,-1.75,1.75,Y0,Y1,ZT-.028,ZT-.012,'edge',.002)
for ch,x in zip('九州大同明德以鼓',(-.692,-.497,-.297,-.108,.112,.294,.490,.713)):MO.say(b,ch,x,ZT+.243,.160,'gold','xing',-.5365)
G.hard(b,co,.26)
gg=np.random.default_rng(9)          # grains of the granite on the faces one stands before: single small triangles, dark and light
for y0,x1,z0,z1,n in((-.5358,1.17,ZT+.145,ZS-.155,470),(-.5828,1.22,ZS-.090,ZS-.006,170),(-.5728,1.208,ZT+.006,ZT+.100,190)):
    c=np.stack([gg.uniform(-x1,x1,n),gg.uniform(z0,z1,n)],1);a=gg.uniform(0,6.28,n)[:,None]+nr([0,2.1,4.2])+gg.uniform(-.5,.5,(n,3));q=gg.uniform(.003,.0075,(n,1))*gg.uniform(.7,1.3,(n,3));x=c[:,:1]+q*np.sin(a);z=np.clip(c[:,1:]+q*np.cos(a),z0,z1);t_=np.stack([x,np.full((n,3),y0-.0002),z],-1);fl=np.cross(t_[:,1]-t_[:,0],t_[:,2]-t_[:,0])[:,1]>0;t_[fl]=t_[fl][:,::-1];K=np.stack([lin(h) for h in('#5a5c62','#74767b','#c9cbce')])[gg.choice(3,n,p=[.45,.30,.25])];G.T.append(t_);G.C.append(np.repeat(K[:,None],3,1));G.tag.append(np.zeros(n))
gl=lin(co['gold']);SP_=[Noise(31,.045,16),Noise(32,.09,14)]
for i,C in enumerate(G.C):          # speckled grey granite, a little dirt at the foot and under the bronze; worn gilding
    P=G.T[i].reshape(-1,3).astype(np.float32);c=C.reshape(-1,3);gd=np.abs(c-gl).max(1)<1e-6;v=.5*N2(P)+.3*N1(P);s1,s2=SP_[0](P),SP_[1](P);sp=np.clip(np.abs(s1)-.35,0,1.4)*np.sign(s1);k=(1+.06*v+.04*sp+.04*s2)*(1-.28*np.clip(1-P[:,2]/.12,0,1)*np.clip(.6+.5*v,0,1));k=np.where(gd,1+.16*s1,k);G.C[i]=(c*k[:,None]).reshape(C.shape)
# ---------------------------------------------------------------- far level
FA=Soup(35);W=S;S_=S
def far():
    a=np.linspace(0,2*math.pi,40,endpoint=False);c=np.r_[at(R*np.sin(a),R*np.cos(a),0*a),at(R*.86*np.sin(a),R*.86*np.cos(a),0*a),at(R*.56*np.sin(a),R*.56*np.cos(a),0*a),at(R*.25*np.sin(a),R*.25*np.cos(a),0*a),at(nr([0.]),nr([0.]),nr([.01])),at(R*np.sin(a),R*np.cos(a),0*a-T),at(nr([0.]),nr([0.]),nr([-T]))];i=np.arange(40);j=(i+1)%40;q=lambda k,l,c_:FA.tri(c,np.concatenate([np.stack([k+i,l+j,k+j],1),np.stack([k+i,l+i,l+j],1)]),c_)
    q(0,40,'#46342f');q(40,80,'#4f3026');q(80,120,'#4b3b38');FA.tri(c,np.stack([120+i,0*i+160,120+j],1),'#4b464c');FA.tri(c,np.concatenate([np.stack([i,j,161+j],1),np.stack([i,161+j,161+i],1)]),'#4c332a');FA.tri(c,np.stack([161+i,161+j,0*i+201],1),'#4c332a')
    for s in(-1,1):
        for y0,y1 in((-.255,-.10),(.18,.335)):
            f=B('f');f.xz([(s*x,ZS+z) for x,z in((.65,0),(.806,0),(.80,.12),(.85,.29),(.93,.40),(.56,.36),(.63,.2))][::s],y0,y1,'l');FA.hard(f,dict(l='#532e1e'),9)
        f=B('f');f.xz([(s*x,ZS+z) for x,z in((.60,.25),(.80,.345),(.96,.40),(1.165,.58),(1.075,.608),(.96,.582),(.80,.478),(.60,.342))][::s],YM-.24,YM+.24,'l');FA.hard(f,dict(l='#554846'),9)
    f=B('f');f.xz([(-.21,ZS),(.21,ZS),(.13,ZS+.215),(-.13,ZS+.215)],-.27,.34,'l');bx(f,-1.175,1.175,-.535,.535,ZT+.10,ZS-.12,'die',0);bx(f,-1.2135,1.2135,-.572,.572,ZT,ZT+.12,'bas',0);bx(f,-1.2255,1.2255,-.582,.582,ZS-.12,ZS,'cap',0);f.box(-1.75,1.75,Y0,Y1,ZT-.02,ZT,'top','b')
    for x0,x1,m in((-1.75,-.5,'pk1'),(-.5,.5,'gr1'),(.5,1.75,'pk1')):f.box(x0,x1,Y0,Y1,.188,ZT-.02,m,'bt'+('w' if x0>-1.7 else '')+('e' if x1<1.7 else ''))
    f.box(-1.75,1.75,Y0,Y1,0,.188,'gr2','bt');FA.hard(f,{**co,'l':'#40291f'},9)
far();print('tris bronze',S.n(),'faces',D_.n(),'letters',L.n(),'stone',G.n(),'far',FA.n())
def clean(name):
    """kit work-around: welding leaves triangles with a repeated corner, twins and edges used more than twice; Blender crashes on them when the custom normals are set"""
    f=DIR+name+('_draft' if DRAFT else '')+'.npz';z=dict(np.load(f))
    for l in '10':
        P,N,C,F=(z[k+l] for k in 'PNCF');F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];_,i=np.unique(np.sort(F,1),axis=0,return_index=True);F=F[np.sort(i)]
        e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);_,v,c=np.unique(e,axis=0,return_inverse=True,return_counts=True);d=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);_,v2,c2=np.unique(d,axis=0,return_inverse=True,return_counts=True);b=((c[v.ravel()]>2)|(c2[v2.ravel()]>1)).reshape(3,-1).any(0);k=F[b].ravel();n=len(P);F[b]=np.arange(n,n+len(k)).reshape(-1,3);P,N,C=(np.concatenate([x,x[k]]) for x in(P,N,C));u,j=np.unique(F.ravel(),return_inverse=True);z.update({'P'+l:P[u],'N'+l:N[u],'C'+l:C[u],'F'+l:j.reshape(-1,3).astype('i4')});print('CLEAN',name,l,len(F),'tris, own corners for',int(b.sum()))
    np.savez_compressed(f,**z)
save2('mon_drum',[(D_,None),(S,None),*[(x,None) for x in LEG],(L,None),(G,None)],FA,ao=.55,ao_r=.16)
clean('mon_drum')
