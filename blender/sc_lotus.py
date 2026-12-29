"""莲说 (mon_lotus): broken lotus pod of crumpled stainless steel with polished balls for seeds, thick stem to the west, on a round stone disc in the pool. FRONT = -y (south), origin on the pool floor in the middle of the disc.
The outlines are drawn in the pixels of mon_lotus_mp040.jpg and carried into space through its recovered camera. See research/sc_drum_lotus.md"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sc_crisp import *
ZT=.30;RD=1.506;D0=5.6;EYE=.593;XC=-.366;F_=1926*.647          # top of the disc, its radius, camera: distance to the disc's middle, height above its top, x; focal length in sketch pixels
HX,HY=(1000-60)*.647,(833-180)*.647          # vanishing point in sketch pixels (the picture 1100 px wide)
def pix(P):d=np.maximum(P[:,1]+D0,.5);return HX+(P[:,0]-XC)/d*F_,HY-(P[:,2]-ZT-EYE)/d*F_,d/F_
def ray(px,py,y):d=y+D0;return nr([XC+(px-HX)/F_*d,y,ZT+EYE-(py-HY)/F_*d])
def onplane(px,py,p0,n):o=nr([XC,-D0,ZT+EYE]);v=ray(px,py,0)-o;return o+v*(((p0-o)@n)/(v@n))
PL=dict(
 A=((610,400),.10,(-.06,-1,.10),.42,[(405,300),(440,283),(480,285),(505,272),(560,285),(580,312),(584,352),(612,372),(604,398),(642,400),(640,345),(656,310),(620,290),(625,262),(700,270),(780,274),(775,310),(796,342),(790,385),(768,430),(790,480),(807,535),(700,531),(600,528),(545,515),(500,480),(460,440),(440,405),(418,378),(405,350)],
    [(436,335,23),(530,338,26),(523,410,24),(615,430,21),(720,332,32),(703,427,29)]),
 B=((650,120),.20,(-.10,-.92,.38),.50,[(555,28),(620,20),(700,16),(755,45),(765,70),(808,105),(806,180),(780,192),(740,216),(700,206),(650,186),(600,200),(560,226),(510,236),(485,210),(490,165),(500,110),(525,60)],
    [(575,105,34),(625,43,22),(677,88,30),(758,129,22),(692,152,24),(700,27,17)]),
 C=((950,300),.34,(.48,-.86,.12),.62,[(895,75),(930,80),(985,90),(1030,140),(1045,190),(1040,230),(1062,265),(1078,320),(1078,390),(1050,430),(1000,470),(960,510),(850,523),(812,516),(800,470),(806,410),(840,395),(874,365),(893,332),(868,300),(832,268),(834,215),(862,175),(890,130)],
    [(962,152,32),(946,228,24),(865,255,22),(990,300,25),(946,372,24),(1034,370,21),(886,431,30)]))
for k,(c,y,n,t,pl,bl) in list(PL.items()):PL[k]=(ray(*c,y),unit(n),t,pl,bl)
BA=[]          # balls: centre, radius
for k,(p0,n,t,pl,bl) in PL.items():
    for x,y,r in bl:q=onplane(x,y,p0,n);rr=r/F_*(q[1]+D0);BA.append((q-n*rr*.30,rr))
HULL=[(500,470),(515,300),(535,262),(528,215),(560,70),(760,60),(800,150),(818,165),(850,140),(890,100),(1000,150),(1035,300),(1040,400),(950,500),(800,512),(560,505)]
CAV=[(560,440),(570,300),(560,200),(620,120),(740,120),(790,240),(850,260),(870,300),(850,380),(800,430),(700,450)]
ST=[(20,195,-.10,50),(75,203,-.08,48),(140,208,-.04,43),(210,222,.02,40),(280,240,.10,41),(330,272,.17,40),(365,312,.24,35),(388,352,.29,29),(395,392,.32,25)]
SP=spline([(*ray(a,b,y),r/F_*(y+D0)) for a,b,y,r in ST],30);NK=[ray(388,335,.27),ray(440,335,.33),ray(520,350,.45)]
DR=ray(401,449,.33);DR_=.047*(D0+.33)/F_/.047          # curled end: a smooth drop; metres per sketch pixel there
N1,N2=Noise(11,.42),Noise(12,.22)          # broad swells of the plates
def stem(P):
    """nearest place on the stem: length along it, offset, distance, radius"""
    b=np.full(len(P),1e9);L_=np.zeros(len(P));O=np.zeros((len(P),3));R_=np.zeros(len(P));l=0.
    for a,c in zip(SP,SP[1:]):e=c[:3]-a[:3];m=np.linalg.norm(e);t=np.clip((P-a[:3])@e/m**2,0,1);q=P-a[:3]-t[:,None]*e;d=np.linalg.norm(q,axis=1);k=d<b;b[k]=d[k];L_[k]=l+t[k]*m;O[k]=q[k];R_[k]=(a[3]+t*(c[3]-a[3]))[k];l+=m
    return L_,O,b,R_
def drop(P):return smin(ell(P,DR,(43*DR_,40*DR_,43*DR_)),limb(P,ray(396,380,.32),ray(400,425,.33),(24*DR_,30*DR_)),.05)
def f(P):
    px,py,s=pix(P);y=P[:,1];d=None
    h=poly2(px,py,HULL)*s;tp=np.clip((y-.35)/1.05,0,1.4);front=np.maximum(.34-y,np.maximum(*[(P-A(*PL[k][0]))@A(*PL[k][1])+.06 for k in 'BC']));cup=smax(smax(h+.80*tp**2.2,front,.06),y-1.42,.2)
    wall=np.interp(px,(560,640,700,780,850),(1.02,.92,.66,.50,.42))+.05*np.sin(px/31.+py/47.)          # the brown wall behind the gaps: near on the right, deep on the left
    cv=smax(poly2(px,py,CAV)*s+.10*np.clip(y-.4,0,2)+.80*tp**2.2,y-wall,.12);d=smax(cup,-cv,.05)
    for p0,n,t,pl,_ in PL.values():
        e=(P-A(*p0))@A(*n)+.022*N2(P)+.012*N1(P);q=poly2(px,py,pl)*s;d=smin(d,smax(smax(q,e,.045),-(e+t),.05),.04)
    d=d+.020*N1(P)*np.clip((y-.2)/.4,0,1)+.008*N2(P)
    d=smin(d,limb(P,(-.05,.62,ZT+.02),(0,.72,ZT+.55),(.24,.45)),.08)
    st=un([limb(P,a[:3],b[:3],(a[3],b[3])) for a,b in zip(SP,SP[1:])],.02);tip=A(*SP[0,:3]);st=smax(st,-(P-tip)@A(*unit(SP[2,:3]-SP[0,:3]))+.02*N2(P),.02);d=smin(d,st,.03);d=smin(d,chain(P,NK,(.12,.15,.16),.05),.05);d=smin(d,drop(P),.010)
    return smax(d,-balls(P,[c for c,_ in BA],[r*1.17 for _,r in BA]),.012)
M=sculpt(f,(-3.6,-.7,ZT-.05),(2.2,1.6,3.2),.020);M.smooth(2)
def halve(P,F):
    """every triangle into four"""
    e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);u,i=np.unique(e,axis=0,return_inverse=True);x,y,z=(i.ravel()+len(P)).reshape(3,-1);a,b,c=F.T;return np.vstack([P,P[u].mean(1)]),np.concatenate([np.stack(q,1) for q in((a,x,z),(x,b,y),(z,y,c),(x,y,z))])
B_=Mesh(*halve(M.P,M.F));P0=B_.P;N0=B_.lap(B_.N,14,.6);N0/=np.maximum(np.linalg.norm(N0,axis=1)[:,None],1e-9);px,py,s_=pix(P0)
LS,OS,DS,RS=stem(P0);SM=np.clip((RS*1.25+.03-DS)/.04,0,1)*np.clip((395-px)/30,0,1);DM=np.clip((.02-drop(P0.astype(np.float32)))/.015,0,1)*(py>372)*(px<452)*(1-SM)
out=np.minimum.reduce([poly2(px,py,PL[k][3])*s_ for k in 'ABC']);WL=np.clip((out-.002)/.03,0,1)*np.clip((P0[:,1]-.16)/.06,0,1)*(px>500)*np.clip((1.30-P0[:,1])/.15,0,1)*(N0[:,1]<.35)*(1-SM)*(1-DM)          # wall in the gaps
def crumple(Q,waves,seed,warp=.45):
    """height of a crushed sheet: folded waves (triangle waves) in many directions add up to flat facets with sharp creases that run on and meet; waves = (length, slope)"""
    g=np.random.default_rng(seed);h=np.zeros(len(Q))
    for i,(l,sl) in enumerate(waves):d=unit(g.normal(size=3));w=Noise(seed*50+i,l*3.2,8)(Q)*warp;m=np.clip(.65+.55*Noise(seed*50+30+i,l*3.6,8)(Q),0,1.5);h+=np.arcsin(np.sin(Q@d*2*math.pi/l*.8+w*2+g.uniform(0,6.28)))*2/math.pi*l/4*sl*m
    return h
fold=crumple(P0,((.30,.16),(.22,.18),(.13,.26),(.10,.34),(.082,.42),(.070,.48),(.060,.50),(.052,.52),(.046,.52),(.041,.50)),7)
tx=np.gradient(SP[:,:3],axis=0);tx/=np.linalg.norm(tx,axis=1)[:,None];ii=np.clip((LS/np.linalg.norm(np.diff(SP[:,:3],axis=0),axis=1).sum()*29).round().astype(int),0,29);b1=np.cross(tx[ii],[0,1.,0]);b1/=np.linalg.norm(b1,axis=1)[:,None]
FQ=np.stack([LS/9.,np.einsum('ij,ij->i',OS,b1),OS[:,1]],1);fib=crumple(FQ,((.12,.40),(.090,.55),(.070,.70),(.058,.78),(.050,.80),(.043,.80),(.037,.76)),8)          # the same, drawn out 9:1 along the stem
H_=fold*(1-SM)*(1-.60*WL)*(1-.55*DM)+fib*SM;H_=H_-B_.lap(H_,30,.6)*.6;FR=np.clip((.42-N0[:,1])/.5,0,1)*np.clip((1.25-P0[:,1])/.3,0,1);FR=np.maximum(FR,SM*np.clip((.75-N0[:,1])/.4,0,1));H_=H_*(.24+.76*FR)          # the back keeps only faint creases: the triangles go where people stand
full=Mesh(P0+N0*H_[:,None],B_.F);low=Mesh(P0+N0*(H_*np.where(SM>.5,.26,.20))[:,None],B_.F)
# tone: every bit of the skin mirrors another part of the surroundings; the tilt of the crease decides which
Nf=full.lap(full.N,1,.4);Nf/=np.maximum(np.linalg.norm(Nf,axis=1)[:,None],1e-9);EV=Noise(41,1.5,14)
hol=np.clip((B_.lap(H_,8,.6)-H_)/.0045,-1,1);swell=N2(P0)*.5+Noise(42,.30)(P0)*.5
STK=SM*(Noise(43,.036,16)(FQ)*.85+Noise(44,.11,16)(FQ)*.6)          # light and dark fibres of the stem
pal=lambda t,x,c:np.stack([np.interp(t,x,nr([lin(h) for h in c])[:,k]) for k in range(3)],1)
def tone(n,n0,j):
    """colour of a bit of skin with the normal n on a sheet with the normal n0; j = dense vertices there (m,) or (m,3): their mean hollow, wall, drop share"""
    v=lambda a:a[j] if j.ndim==1 else a[j].mean(1)
    rf=2*np.einsum('ij,ij->i',n,n0)[:,None]*n-n0;h,sw,wl,dm=v(hol),v(swell),v(WL)[:,None],v(DM)[:,None];t=TL+.60*(rf[:,2]-(.5+.35*v(SM))*n0[:,2])+.22*v(STK)+.36*EV(rf)-.15*h+.05*sw+.13*n0[:,2]
    a=pal(t,(0,.22,.42,.60,.78,1.0),('#1f1c1b','#4b4746','#7b7d82','#a6abb2','#d0d7df','#ffffff'));w=np.clip(.34*h+.90*np.clip(-n0[:,2]-.10,0,1)+.38*sw-.14,0,.85)[:,None];a=a*(1-w)+pal(t,(0,.35,.65,1.),('#2b2119','#5e4f3e','#8d7d69','#d9cfc0'))*w
    b=pal(t,(0,.25,.50,.75,1.),('#2e2116','#54402c','#77603f','#9d8462','#e6d8ba'))*(1.05+.25*sw)[:,None]*np.interp(v(px),(600,690,780),(.45,.80,1.0))[:,None];d=.36*pal(t,(0,.3,.6,1.),('#1c1614','#382c25','#5b4b40','#b8a894'));bk=np.clip((n0[:,1]-.1)/.5,0,1)[:,None]
    a=a*(1-wl)+b*wl;a=a*(1-dm)+d*dm;return np.clip(a*(1+.22*bk)+.015*bk,0,1)
TL=.41;K=tone(Nf,N0,np.arange(len(P0)))
class Fine:
    """light mesh with the normals of the dense one"""
    def __init__(s,*a):s.a=a
    def finish(s):P,N,C,F=s.a;x=P[F];n=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);k=np.linalg.norm(n,axis=1)>1e-9;return P,N,C,F[k]
    def n(s):return len(s.a[3])
def light(n,kp=None,damp=low,ln_=2):
    """collapsed on the full relief, so that the corners lie on the creases, then flattened to the shallow one"""
    p,q=reduce_(full.P,full.F,n,kp);t=KDTree(len(full.P));[t.insert(a,i) for i,a in enumerate(full.P)];t.balance();j=nr([t.find(a)[1] for a in p]);u,j2=np.unique(j,return_inverse=True);q=j2.ravel()[q];q=q[(q[:,0]!=q[:,1])&(q[:,1]!=q[:,2])&(q[:,0]!=q[:,2])];N=damp.lap(damp.N,ln_,.5)[u];N/=np.maximum(np.linalg.norm(N,axis=1)[:,None],1e-9);P=damp.P[u].copy();P[:,2]=np.maximum(P[:,2],ZT+.004);
    x=full.P[u][q];fn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1)[:,None],1e-9);W=tone(fn,N0[u][q].mean(1),u[q]);g=patches(q,fn,.972);ar=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1);W=np.stack([np.bincount(g,W[:,k]*ar)/np.bincount(g,ar) for k in range(3)],1)[g]          # one tone per flat patch: a crease is a sharp line between two tones
    vl=np.clip((hol[u]-.30)/.55,0,1)[:,None];C=np.round(((.45*K[u][q]+.55*W[:,None])*(1-.70*vl[q])+lin('#2a2019')*.25*vl[q])*400)/400;print('share of triangles in front',round(float((N0[u][q].mean(1)[:,1]<.3).mean()),2),'corners in creases',round(float((vl>.4).mean()),2));c3=np.c_[q.reshape(-1),np.repeat(g,3)];_,a,b=np.unique(c3,axis=0,return_index=True,return_inverse=True);q3=q.reshape(-1);return Fine(P[q3[a]],N[q3[a]],C.reshape(-1,3)[a],b.reshape(-1,3))
def patches(q,fn,c):
    """number of the flat patch of every triangle: neighbours joined while their normals agree"""
    m=len(q);e=np.sort(np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]]),1);o=np.lexsort((e[:,1],e[:,0]));f=np.tile(np.arange(m),3)[o];k=(e[o][1:]==e[o][:-1]).all(1);a,b=f[1:][k],f[:-1][k];k=np.einsum('ij,ij->i',fn[a],fn[b])>c;a,b=a[k],b[k];l=np.arange(m)
    while True:
        z=l.copy();np.minimum.at(z,a,l[b]);np.minimum.at(z,b,l[a]);z=z[z]
        if (z==l).all():break
        l=z
    return np.unique(l,return_inverse=True)[1].ravel()
print('dense',len(P0),round(time.time()-t0,1),'s');S=light(42600)
Q=Soup(60)          # polished balls: sky above, the dark horizon in the middle, ground below
for c,r in BA:
    b=np.linspace(-math.pi/2,math.pi/2,10);a=np.linspace(0,2*math.pi,16,endpoint=False);G=np.stack([np.stack([c[0]+r*math.cos(t)*np.cos(a),c[1]+r*math.cos(t)*np.sin(a),np.full(16,c[2]+r*math.sin(t))],1) for t in b]);z=np.sin(b);col=nr([lin(h) for h in('#3d3b38','#77777a','#4a4a4b','#121213','#4d5256','#c4cbd2','#ffffff')]);C=np.stack([np.interp(z,(-1,-.55,-.22,.0,.20,.46,1),col[:,k]) for k in range(3)],1);Q.grid(G,np.repeat(C[:,None],16,1),closed=True)
H=Soup(35);lathe_(H,[(RD,0,'#a7a49c'),(RD,.10,'#b9b6ae'),(RD,ZT-.03,'#c3c0b8'),(RD-.012,ZT-.008,'#cbc8c0'),(RD-.03,ZT,'#c4c1b9'),(RD-.10,ZT,'#bab7af'),(RD-.105,ZT-.004,'#6f6b65'),(1.05,ZT-.003,'#7b7771'),(.6,ZT-.002,'#716d67'),(.02,ZT-.001,'#69655f')],72,'#c3c0b8')
FA=Soup(35);p,q=reduce_(B_.P,B_.F,820);t=KDTree(len(P0));[t.insert(a,i) for i,a in enumerate(P0)];t.balance();KS=B_.lap(K,40,.6);FA.T.append(p[q]);FA.C.append(KS[[t.find(a)[1] for a in p]][q]*.92);FA.tag.append(np.zeros(len(q)));lathe_(FA,[(RD,0),(RD,ZT),(.02,ZT,'#77736d')],20,'#c0bdb5')
for c,r in BA:
    if r>.12:a=np.linspace(0,2*math.pi,5,endpoint=False);FA.grid(np.stack([np.stack([c[0]+r*k*np.cos(a),c[1]-r*h+0*a,c[2]+r*k*np.sin(a)],1) for k,h in((1,0),(.55,.85),(.02,1.))]),'#8f9091',closed=True)
print('skin',S.n(),'balls',Q.n(),'disc',H.n(),'far',FA.n())
def clean(name):
    """kit work-around: welding leaves triangles with a repeated corner, twins and edges used more than twice; Blender crashes on them when the custom normals are set"""
    f=DIR+name+('_draft' if DRAFT else '')+'.npz';z=dict(np.load(f))
    for l in '10':
        P,N,C,F=(z[k+l] for k in 'PNCF');F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];_,i=np.unique(np.sort(F,1),axis=0,return_index=True);F=F[np.sort(i)];d=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);_,v,c=np.unique(np.sort(d,1),axis=0,return_inverse=True,return_counts=True);_,v2,c2=np.unique(d,axis=0,return_inverse=True,return_counts=True);b=((c[v.ravel()]>2)|(c2[v2.ravel()]>1)).reshape(3,-1).any(0);k=F[b].ravel();n=len(P);F[b]=np.arange(n,n+len(k)).reshape(-1,3);P,N,C=(np.concatenate([x,x[k]]) for x in(P,N,C));u,j=np.unique(F.ravel(),return_inverse=True);z.update({'P'+l:P[u],'N'+l:N[u],'C'+l:C[u],'F'+l:j.reshape(-1,3).astype('i4')});print('CLEAN',name,l,len(F),'tris, own corners for',int(b.sum()))
    np.savez_compressed(f,**z)
save2('mon_lotus',[(S,None),(Q,None),(H,None)],FA,ao=.45,ao_r=.40);clean('mon_lotus')
