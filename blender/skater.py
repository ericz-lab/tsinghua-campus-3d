"""The skater of the web page's skating mode: blender -b -P blender/skater.py            -> web/public/c/skater.json + skater.bin
                                             blender -b -P blender/skater.py -- test <sheet> ...   renders the written files in test poses -> out/sk_<sheet>.jpg
A student on urban inline skates, in one rest pose with smooth skin weights; web/skate.ts turns the joints.  No real person is shown, no brand is shown.
Built from signed distance fields (helpers of a_people_walk.py); normals come from the fields themselves, so no facets show.  Built here facing -y, z up; written for three.js: y up, facing +z, own left +x."""
import sys,os,math,json,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
import a_people_walk as W
from a_people_walk import smin,smax,ell,limb,rbox,Loft,Noise,mesh_sdf,reduce_,cut,length,Rx,Ry,Rz
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));OUT=os.environ.get('SK_OUT') or ROOT+'/web/public/c/skater';t0=time.time()
A=lambda *a:np.array(a,np.float32);un=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-9)
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def lin(h):return np.array([(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4))])
# ------------------------------------------------------------------ skeleton
H=1.74;Y0=.035;HX=.090;ZA,ZK,ZH=.178,.598,1.020;SX,SZ=.172,1.478;UA,FA=.288,.250;ARM=37
NAMES='pelvis spine chest neck head shoulderL elbowL wristL shoulderR elbowR wristR hipL kneeL ankleL hipR kneeR ankleR'.split()+[f'wheel{s}{i}' for s in'LR' for i in(1,2,3,4)]+['handTipL','handTipR']
PAR=dict(pelvis=None,spine='pelvis',chest='spine',neck='chest',head='neck',**{k+s:v for s in'LR' for k,v in(('shoulder','chest'),('elbow','shoulder'+s),('wrist','elbow'+s),('hip','pelvis'),('knee','hip'+s),('ankle','knee'+s),('handTip','wrist'+s))},**{f'wheel{s}{i}':'ankle'+s for s in'LR' for i in(1,2,3,4)})
ID={n:i for i,n in enumerate(NAMES)};NJ=len(NAMES);WR=.040;WY=[-.0275-.1215,-.0275-.0405,-.0275+.0405,-.0275+.1215]   # wheel 1 is the front one
J=dict(pelvis=A(0,Y0,1.045),spine=A(0,Y0+.015,1.135),chest=A(0,Y0+.018,1.290),neck=A(0,Y0+.018,1.560),head=A(0,Y0+.002,1.682))
SIDE=(('L',1),('R',-1));UD={};FD={};PN={};TH={}
for n,s in SIDE:
    u=A(s*math.sin(math.radians(ARM)),0,-math.cos(math.radians(ARM)));e=math.radians(4);f=u*math.cos(e)+A(0,-1,0)*math.sin(e);S=A(s*SX,Y0+.008,SZ);E=S+u*UA;Wr=E+f*FA
    q=A(-s,0,0);q=q-(q@f)*f;UD[n],FD[n],PN[n]=u,f,un(q).astype('f4');t=np.cross(PN[n],f)*s;TH[n]=un(t if t[1]<0 else -t).astype('f4')
    J['shoulder'+n],J['elbow'+n],J['wrist'+n],J['handTip'+n]=S,E,Wr,Wr+f*.185
    J['hip'+n],J['knee'+n],J['ankle'+n]=A(s*HX,Y0,ZH),A(s*HX,Y0,ZK),A(s*HX,Y0,ZA)
    for i,y in enumerate(WY):J[f'wheel{n}{i+1}']=A(s*HX,y,WR)
# ------------------------------------------------------------------ colours (linear) and roughness
C=dict(skin=((.60,.372,.262),.50),lip=((.47,.19,.155),.42),eyew=((.62,.60,.57),.25),iris=((.045,.025,.015),.10),iris2=((.012,.007,.005),.10),lid=((.10,.055,.042),.5),brow=((.030,.021,.016),.7),hair=((.030,.0225,.0185),.56),hood=(lin('6d5494'),.90),hood2=(lin('5a437d'),.92),lace=(lin('d8d4de'),.8),tee=(lin('d9d6d0'),.9),
  trou=(lin('3d4048'),.88),trou2=(lin('32353c'),.9),shell=(lin('c9cbcc'),.34),black=(lin('2f3135'),.42),strap=(lin('3a3c41'),.55),liner=(lin('34363b'),.92),alu=(lin('b9bdc2'),.28),steel=(lin('8b8f94'),.3),tyre=(lin('a9d8cc'),.35),tyred=(lin('6e7f7c'),.5),ink=(lin('3f6f66'),.4),lipd=((.31,.115,.10),.5),pupil=((.006,.005,.005),.08),hub=(lin('e6e8ea'),.4),guard=(lin('303238'),.75),plate=(lin('55585f'),.35),accent=(lin('6d5494'),.45),helm=(lin('d5d7d8'),.3),foam=(lin('2b2d31'),.9))
# ------------------------------------------------------------------ skin weights: one field in space for all layers, so that nested layers stay nested
def seg(P,a,b):d=b-a;t=np.clip((P-a)@d/(d@d),0,1);return length(P-a-t[:,None]*d)
def spinew(P):
    w=np.zeros((len(P),NJ));z=P[:,2]+.10*(P[:,1]-Y0);a=sst(1.055,1.205,z);b=sst(1.215,1.375,z);w[:,0],w[:,1],w[:,2]=1-a,a*(1-b),a*b;return w
def bodyw(P,arms=True,legs=True):
    w=spinew(P)
    if legs:
        for n,s in SIDE:
            h,k=J['hip'+n],J['knee'+n];x=P[:,0]*s;y=P[:,1]-Y0;side=sst(-.012,.012,x)
            v=h[2]-P[:,2]+.42*(x-HX)-.22*np.clip(y,-.08,.12);up=sst(-.055-.02*sst(0,-.06,y),.075+.045*sst(0,-.06,y),v)*side
            lo=sst(-.042,.042,k[2]-P[:,2]+.10*y);w*=(1-up)[:,None];w[:,ID['hip'+n]]+=up*(1-lo);w[:,ID['knee'+n]]+=up*lo
    if arms:
        for n,s in SIDE:
            S,E,R=J['shoulder'+n],J['elbow'+n],J['wrist'+n];t=(P-S)@UD[n];d=np.minimum(seg(P,S,E),seg(P,E,R));up=sst(-.050,.085,t)*(1-sst(.064,.106,d));up=np.maximum(up,((P-E)@FD[n]>.12)&(d<.32))
            lo=sst(-.036,.036,(P-E)@un(UD[n]+FD[n]));hnd=sst(-.018,.018,(P-R)@FD[n]);w*=(1-up)[:,None]
            for j,v in(('shoulder',1-lo),('elbow',lo*(1-hnd)),('wrist',lo*hnd)):w[:,ID[j+n]]+=up*v
    return w
def armw(n):
    """forearm and hand: only elbow and wrist, the hand wholly with the wrist"""
    def f(P):w=np.zeros((len(P),NJ));h=sst(-.022,.012,(P-J['wrist'+n])@FD[n]);w[:,ID['elbow'+n]],w[:,ID['wrist'+n]]=1-h,h;return w
    return f
def headw(P):
    w=np.zeros((len(P),NJ));k=sst(1.625,1.700,P[:,2]-.35*(P[:,1]-Y0));c=1-sst(1.515,1.575,P[:,2]);w[:,ID['chest']],w[:,ID['neck']],w[:,ID['head']]=c,(1-c)*(1-k),(1-c)*k;return w
def rigid(n):
    def f(P):w=np.zeros((len(P),NJ));w[:,ID[n]]=1;return w
    return f
# ------------------------------------------------------------------ parts
PARTS=[];ONLYP=None
def grad(f,P,e=.0009):
    P=P.astype('f4');g=np.stack([f(P+A(*d)*e)-f(P-A(*d)*e) for d in((1,0,0),(0,1,0),(0,0,1))],1).astype(float);return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def smooth_w(w,F,n,k=None):
    if not n:return w
    e=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0);d=np.bincount(e.ravel(),minlength=len(w))[:,None]
    for _ in range(n):q=np.zeros_like(w);np.add.at(q,e[:,0],w[e[:,1]]);np.add.at(q,e[:,1],w[e[:,0]]);k_=.5 if k is None else .5*k[:,None];w=(1-k_)*w+k_*q/np.maximum(d,1)
    return w
def sdf(part,f,lo,hi,vox,n,c,wf,paint=(),ao=1.,keep=None,eps=.0009,sm=0,tone=None,smk=None):
    """field -> mesh of about n triangles; paint: (region field, colour, refine) cut exactly; ao: share of baked cavity shading; keep: drop hidden triangles"""
    P,F=mesh_sdf(f,np.minimum(lo,hi),np.maximum(lo,hi),vox)
    if keep is not None:F=F[keep(P[F].mean(1).astype('f4'))]
    P,F=reduce_(P,F,n);u,i=np.unique(F,return_inverse=True);P,F=P[u],i.reshape(-1,3);M=np.full(len(F),c,object)
    for g,m,h in paint:P,F,M=cut(P,F,M,g,m,h,n*3)
    P,F,M=tidy(P,F,M)
    for _ in range(2):N=grad(f,P,eps);P=P-N*np.clip(f(P.astype('f4')).astype(float),-.0012,.0012)[:,None]
    N=grad(f,P,eps);a=np.ones(len(P))
    if ao:
        for h,k in((.006,.22),(.018,.28),(.045,.30)):a*=1-k*ao*np.clip(1-f((P+N*h).astype('f4'))/h,0,1)
    a=np.repeat(a[:,None],3,1)
    if tone is not None:a=a*tone(P.astype('f4'))
    PARTS.append((part,P,F,M,N,smooth_w(wf(P.astype('f4')),F,sm,None if smk is None else smk(P.astype('f4'))),a));print('  ',part,c,len(F),round(time.time()-t0,1),flush=True)
def tidy(P,F,M):
    """weld what the cuts left closer than .15 mm, drop slivers without area"""
    _,i,inv=np.unique(np.round(P/.00015).astype(int),axis=0,return_index=True,return_inverse=True);F=inv.ravel()[F];P=P[i];k=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);return P,F[k],M[k]
def hard(part,P,F,M,wf,ang=35):
    """polygons with split normals: edges sharper than ang stay sharp"""
    P=np.asarray(P,float);F=np.asarray(F,int);x=P[F];n=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);l=np.linalg.norm(n,axis=1);k=l>1e-12;F,n=F[k],n[k];M=np.asarray(M,object)[k] if not isinstance(M,str) else np.full(k.sum(),M,object)
    un_=n/np.linalg.norm(n,axis=1,keepdims=True);_,w=np.unique(np.round(P/1e-5).astype(int),axis=0,return_inverse=True);w=w.ravel()[F];adj={}
    for i,t in enumerate(w):
        for v in t:adj.setdefault(int(v),[]).append(i)
    co=math.cos(math.radians(ang));N=np.empty((len(F),3,3))
    for i,t in enumerate(w):
        for j,v in enumerate(t):a=np.array(adj[int(v)]);a=a[un_[a]@un_[i]>co];q=n[a].sum(0);N[i,j]=q/max(np.linalg.norm(q),1e-12)
    Q=P[F].reshape(-1,3);PARTS.append((part,Q,np.arange(len(Q)).reshape(-1,3),M,N.reshape(-1,3),wf(Q.astype('f4')),np.ones((len(Q),3))))
# ------------------------------------------------------------------ write
def write():
    B=[];off=0;js=[]
    def blob(a):
        nonlocal off
        b=a.tobytes();o=off;B.append(b);off+=len(b);p=-off%4;B.append(b'\0'*p);off+=p;return o
    tot=0
    for part in('body','head','helmet','skates'):
        q=[p for p in PARTS if p[0]==part]
        if not q:continue
        PP,NN,CC,II,WW,FF=[],[],[],[],[],[];n=0
        for _,P,F,M,N,w,a in q:
            ms=sorted(set(M.tolist()));mi=np.array([ms.index(m) for m in M]);K=np.stack([F.ravel(),np.repeat(mi,3)],1);u,i=np.unique(K,axis=0,return_inverse=True);i=i.ravel().reshape(-1,3);v,m=u[:,0],u[:,1]
            col=np.array([[*C[k][0],C[k][1]] for k in ms])[m];col[:,:3]*=a[v];ix=np.argsort(-w[v],1,kind='stable')[:,:4];g=np.take_along_axis(w[v],ix,1);g/=g.sum(1,keepdims=True);b=np.floor(g*255+.5).astype(int);b[:,0]+=255-b.sum(1);ix=np.where(b>0,ix,0)
            PP.append(P[v]);NN.append(N[v]);CC.append(col);II.append(ix);WW.append(b);FF.append(i+n);n+=len(v)
        P,N,c,ix,b,F=[np.concatenate(z) for z in(PP,NN,CC,II,WW,FF)];V3=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1).astype('<f4')
        K=np.c_[np.round(P*2e5),np.round(N*200),np.round(c*255),ix,b].astype('i4');_,i,inv=np.unique(K,axis=0,return_index=True,return_inverse=True);F=inv.ravel()[F];P,N,c,ix,b=P[i],N[i],c[i],ix[i],b[i];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
        assert (b.sum(1)==255).all() and b.min()>=0 and np.isfinite(P).all() and np.isfinite(N).all() and F.max()<len(P);tot+=len(F)
        js.append(dict(part=part,nv=len(P),ni=int(F.size),pos=blob(V3(P)),nor=blob(V3(N)),col=blob(np.round(np.clip(c,0,1)*255).astype('u1')),sid=blob(ix.astype('u1')),swt=blob(b.astype('u1')),idx=blob(F.astype('<u4'))));print('PART',part,'tris',len(F),'verts',len(P))
    jo=[dict(name=n,parent=-1 if PAR[n] is None else ID[PAR[n]],p=[round(float(v),5) for v in(J[n][0],J[n][2],-J[n][1])]) for n in NAMES];b=b''.join(B)
    open(OUT+'.bin.tmp','wb').write(b);open(OUT+'.json.tmp','w').write(json.dumps(dict(joints=jo,parts=js,norType='f32',bytes=len(b)),separators=(',',':')));os.replace(OUT+'.bin.tmp',OUT+'.bin');os.replace(OUT+'.json.tmp',OUT+'.json');print('SKATER tris',tot,'bytes',len(b),round(time.time()-t0,1),'s')
# ------------------------------------------------------------------ cloth and body fields
yy=lambda z:z+.098    # height over the bare soles -> height on skates
TOR=Loft([(yy(z*H),w*H,d*H,Y0+y*H) for z,w,d,y in [(.44,.078,.056,.004),(.47,.088,.062,.008),(.50,.0920,.066,.010),(.54,.0860,.062,.005),(.60,.0790,.056,-.002),(.66,.0855,.061,-.005),(.72,.0935,.065,-.001),(.765,.0905,.059,.006),(.80,.070,.046,.011),(.825,.048,.037,.013),(.85,.034,.035,.011)]])
LEG=Loft([(z,a,b,Y0+c) for z,a,b,c in [(1.08,.070,.088,.004),(1.02,.074,.092,.004),(.94,.0755,.089,.002),(.80,.0700,.080,-.003),(.68,.0615,.070,-.005),(.60,.0575,.065,-.006),(.52,.056,.064,.008),(.45,.053,.060,.011),(.40,.0495,.055,.006),(.35,.0475,.052,.003)]])
NC=Noise(5,(.10,.10,.16));HEM=.352
def fold(ph):return .64-np.abs(np.sin(ph*.5))
def trsm(P):
    """trousers without folds and without ends"""
    x=np.abs(P[:,0]);q=P.copy();q[:,0]=x-HX;d=smax(LEG(q),.0035-x,.010);t=smin(TOR(P)-.004,ell(np.stack([x,P[:,1],P[:,2]],1),(.066,Y0+.052,1.000),(.070,.062,.080)),.03)
    return smin(d+.8*np.maximum(P[:,2]-1.04,0),smax(t,.955-P[:,2]+.35*x,.03),.045)
def trousers(P):
    x=np.abs(P[:,0]);n=NC(P);z=P[:,2];an=np.arctan2(x-HX,-(P[:,1]-Y0));d0=trsm(P)
    k=np.exp(-((z-.600)/.055)**2);b=np.clip((P[:,1]-Y0)/.05,-1,1)
    rd=np.arctan2(z-.955,x-.045);rl=np.hypot(z-.955,x-.045);fr=(P[:,1]<Y0);d=d0-.0036*np.exp(-((rl-.085)/.05)**2)*fr*fold(rd*11+1.6*n)-.0058*k*(.35+.65*np.clip(b+.4,0,1))*fold(z*170+2.2*np.sin(an*1.5+n)+n)-.0048*np.exp(-((z-.425)/.036)**2)*fold(z*165+2.5*np.sin(an+1.7*n))-.0034*np.exp(-((z-.93)/.05)**2)*fold(z*95-55*x+1.5*n)-.0030*sst(1.0,.8,z)*fold(an*3+3*n+z*26)-.0030*np.exp(-((z-.72)/.06)**2)*fold(z*70+2*np.sin(an+1)+3*n)
    d=smin(smax(d,.396-z,.003),d0-.0005,.004)                                       # smooth ribbed end
    d=smax(smax(d,HEM-z,.004),z-1.10,.003);return smax(d,-np.maximum(d0+.0065,z-.392),.002)
def sleeve(P,n,s):
    S,E,R=J['shoulder'+n],J['elbow'+n],J['wrist'+n];d=limb(P,S-UD[n]*.01,E,[0,.4,1],[.0555,.0520,.0440]);e=limb(P,E,R,[0,.45,1],[.0440,.0400,.0330]);d=smin(d,e,.02);t=(P-E)@FD[n];g=np.exp(-(length(P-E)/.07)**2);N=NC(P)
    d=d-.0046*fold(t*120+3*np.sin(P@A(13,17,5))+N)*g-.0034*np.exp(-((t-.150)/.03)**2)*fold(t*180+2*N)-.0026*(1-g)*fold(t*50+2.5*N+P[:,1]*30);return d,t
def hoodie(P):
    z=P[:,2];n=NC(P);an=np.arctan2(P[:,0],-(P[:,1]-Y0));lo=sst(1.42,1.16,z);y=P[:,1]-Y0
    bl=.003+.009*sst(1.09,1.13,z)*sst(1.36,1.16,z);d=TOR(P)-.006-bl
    for m,s in SIDE:d=smin(d,limb(P,A(0,Y0+.018,1.508),J['shoulder'+m]+A(-s*.006,0,-.014),[0,.45,1],[.052,.048,.047]),.03)
    d=d-.0050*lo*fold(an*8+2.2*n+14*z)-.0026*np.exp(-((z-1.128)/.026)**2)*fold(z*120+2.0*np.sin(an*2)+.7*n)-.0016*n
    for m,s in SIDE:
        r=np.stack([P[:,0]-s*.150,z-1.425],1);t=np.arctan2(r[:,1],-s*r[:,0]);l=np.hypot(r[:,0],r[:,1]);d=d-.0045*np.exp(-((l-.10)/.06)**2)*fold(t*13+1.5*n)
    x=np.abs(P[:,0]);pk=np.maximum(np.maximum(z-1.285,1.118-z),np.maximum(x-.118,(x-.078)*.911+(z-1.285)*.412));d=d-.0046*sst(.002,-.004,pk)*(y<0)          # pouch pocket
    d=smin(d,trsm(P)-.0060+1.2*np.maximum(z-1.085,0),.012)
    for m,s in SIDE:a,t=sleeve(P,m,s);a=smax(a,t-(FA-.075),.003);d=smin(d,a,.030)
    d=smax(d,1.052-z,.004);nk=1.552-.42*np.clip(-y,-.05,.12);return smax(d,-np.maximum(np.hypot(P[:,0],y-.012)-.078,nk-z),.003)
HR=[(0,-.094,1.498,.0125),(.034,-.086,1.522,.0150),(.066,-.055,1.548,.0165),(.083,-.008,1.570,.0170),(.078,.042,1.582,.0175),(.046,.080,1.580,.019),(0,.094,1.576,.020)]
def hood(P):
    """the hood lying on back and shoulders: a cowl round the neck, crossing in front, with a pouch behind"""
    q=P-A(0,Y0,0);q[:,0]=np.abs(q[:,0]);d=None
    for a,b in zip(HR,HR[1:]):e=limb(q,A(*a[:3]),A(*b[:3]),[0,1],[a[3],b[3]]);d=e if d is None else smin(d,e,.012)
    for a,b in zip(HR[1:],HR[2:]):d=smin(d,limb(q,A(*a[:3])+A(.010,.004,-.026),A(*b[:3])+A(.012,.008,-.030),[0,1],[a[3],b[3]]),.018)
    p=smin(ell(q,(0,.098,1.520),(.128,.034,.070),Rx(16)),ell(q,(0,.116,1.462),(.092,.028,.072),Rx(8)),.04);n=NC(P);d=smin(d,p,.040);an=np.arctan2(P[:,0],1.60-P[:,2]);bk=sst(.05,.10,q[:,1])
    return d-.0048*bk*fold(an*5+2.0*n)-.0022*fold(P[:,2]*60+an*4+2*n)
# ------------------------------------------------------------------ hands and wrist guards
class HandPose:pass
hb=HandPose();hb.hand=.180;hb.kid=0
FIG=W.Figure(hb,2);HF={}
for n,s in SIDE:a=HandPose();a.W=J['wrist'+n];a.f=FD[n].astype('f4');a.n=PN[n];a.t=TH[n];a.grip='relax';HF[n]=FIG.hand_f(a)
def fore(P,n):R=J['wrist'+n];return smin(limb(P,R-FD[n]*.11,R,[0,1],[.0330,.0262],flat=(PN[n],1.12)),HF[n][0](P),.016)
def handf(n):
    R=J['wrist'+n];return lambda P:smax(fore(P,n),-((P-R)@FD[n])-.030,.002)
def guard(n):
    R=J['wrist'+n]
    def f(P):
        q=P-R;t=q@FD[n];v=q@TH[n];d=smax(limb(P,R-FD[n]*.11,R,[0,.6,1],[.0322,.0322,.0285],flat=(PN[n],1.10)),t-.02,.006);d=smin(d,smax(rbox(P,R+FD[n]*.045,np.stack([TH[n],FD[n],PN[n]],1),(.0425,.050,.0190),.017),t-.068,.004),.014)
        d=smax(d,-limb(P,R+FD[n]*.030+TH[n]*.040,R+FD[n]*.085+TH[n]*.075,[0,1],[.017,.022]),.005)
        for c in(-.078,-.040):d=smin(d,np.maximum(d-.0026,np.abs(t-c+.12*v)-.0105),.0015)
        for sg in(1,-1):d=smin(d,rbox(P,R-FD[n]*.004+PN[n]*sg*(.0245 if sg>0 else .0225),np.stack([TH[n],FD[n],PN[n]],1),(.0125,.064,.0044),.004),.007)   # splints
        return smax(d,-t-.098,.003)
    return f
# ------------------------------------------------------------------ head: coordinates h from the middle of a 223 mm head, face towards -y
HC=A(0,Y0-.012,1.7265);EY=(.0315,-.0725,.0055);ER=.0125;CRC=A(0,.012,.030);CR=A(.0735,.093,.0815)
def almond(a):
    """>0 outside the opening of the lids"""
    u=(a[:,0]-EY[0])/.0148;z=a[:,2]-EY[2]-.0010*u;up=.0053*(1-np.clip(np.abs(u+.10),0,1.2)**2.4);dn=-.0043*(1-np.clip(np.abs(u-.08),0,1.2)**2.2);return np.maximum(np.maximum(z-up,dn-z),(np.abs(u)-1)*.010).astype('f4')
def headf(P):
    h=P-HC;a=h.copy();a[:,0]=np.abs(a[:,0])
    d=ell(h,CRC,CR);d=smin(d,ell(h,(0,-.028,-.024),(.0590,.0590,.070)),.035);d=smin(d,ell(a,(.0245,-.022,-.057),(.0250,.040,.028)),.03)
    d=smin(d,ell(h,(0,-.0625,-.0875),(.0195,.0205,.0180)),.032)
    d=smin(d,ell(a,(.0375,-.054,-.018),(.0225,.026,.024)),.024);d=smin(d,ell(a,(.026,-.0735,.0290),(.025,.0145,.0100)),.020)
    d=smin(d,limb(h,A(0,-.0800,.013),A(0,-.0965,-.0210),[0,1],[.0050,.0078]),.014);d=smin(d,ell(a,(.0095,-.0885,-.0248),(.0070,.0085,.0060)),.006)
    d=smax(d,-ell(a,(.0315,-.1000,.0070),(.0180,.0165,.0110)),.014)
    d=smin(d,ell(h,(0,-.0775,-.0540),(.021,.0110,.0110)),.012);d=smin(d,ell(a,(.0052,-.0850,-.0502),(.0105,.0055,.0036)),.005);d=smin(d,ell(h,(0,-.0835,-.0595),(.0135,.0060,.0043)),.005);
    e=length(a-A(*EY));d=smin(d,e-(ER+.0019),.006);d=smax(d,-np.maximum(np.maximum(almond(a),(h[:,1]+.060)),-(e-(ER-.0010))),.0012)
    R=Rz(-24);r=(a-A(.0785,.012,-.006))@R;ear=ell(r,(0,0,0),(.0065,.0170,.0305));ear=smax(ear,-ell(r,(.0068,-.0015,.003),(.0066,.0112,.0210)),.003);ear=smin(ear,ell(r,(.0020,-.0085,-.0075),(.0048,.0050,.0065)),.003);d=smin(d,ear,.006)
    return smax(smin(d,limb(P,A(0,Y0+.022,1.505),HC+A(0,.020,-.030),[0,.4,1],[.058,.0500,.0510]),.030),1.515-P[:,2],.003)
hp=lambda g:lambda P:g((lambda h:np.stack([np.abs(h[:,0]),h[:,1],h[:,2]],1))(P-HC)).astype('f4')
FACE=[(hp(lambda a:np.where(a[:,1]<-.045,np.maximum(np.maximum(np.abs(almond(a))-.0011,EY[2]+.0003-a[:,2]),length(a-A(*EY))-.0185),.05)),'lid',.0030),
  (hp(lambda a:np.where(a[:,1]<-.03,np.maximum(np.abs(a[:,2]-(.0262-9*(a[:,0]-.040)**2-.10*np.maximum(a[:,0]-.042,0)))-np.interp(a[:,0],[.017,.024,.040,.053],[.0022,.0030,.0026,.0013]),np.abs(a[:,0]-.0350)-.0175),.05)),'brow',.0036),
  (hp(lambda a:np.where(a[:,1]<-.055,np.maximum(LIPS(a),a[:,2]+.0552-4.4*a[:,0]**2),.05)),'lip',.0032),
  (hp(lambda a:np.where(a[:,1]<-.055,np.maximum(LIPS(a),-(a[:,2]+.0552-4.4*a[:,0]**2)),.05)),'lipd',.0032)]
LIPS=lambda a:(lambda x,z:np.maximum(np.maximum(z-.0062*np.sqrt(np.clip(1-(x/.0226)**2,0,1))*(1-.16*np.exp(-(x/.0035)**2)),-z-.0085*np.clip(1-(x/.0212)**2,0,1)),x-.0222))(a[:,0],a[:,2]+.0550-3.4*a[:,0]**2)
def flush(P):
    """blood under the skin: cheeks, nose, ears warmer"""
    a=P-HC;a=np.stack([np.abs(a[:,0]),a[:,1],a[:,2]],1);g=lambda c,r:np.exp(-(((a-A(*c))/r)**2).sum(1));k=np.clip(.55*g((.044,-.062,-.020),.020)+.55*g((0,-.098,-.022),.013)+.7*g((.080,.012,-.006),.022)+.25*g((0,-.08,-.09),.02),0,1)[:,None];q=(a-A(.0785,.012,-.006))@Rz(-24);b=np.exp(-((q[:,1]/.0095)**2+((q[:,2]-.003)/.0185)**2)**2)*(q[:,0]>-.004);return (1+k*np.array([.05,-.17,-.16]))*(1-.38*b)[:,None]
# ---- hair: layers of flat pointed locks that run from the crown over a close cap; each lock carries strands in its normals and shades
def cap_at(u):return CRC+u*(1/np.linalg.norm(u/CR))
def hairline(h):
    x=np.abs(h[:,0]);f=.066-.10*x+.9*np.maximum(x-.048,0);s=np.interp(h[:,1],[-.070,-.052,-.040,-.030,-.018,-.006,.010,.030,.045,.070,.110],[.063,.055,.034,.004,-.012,-.008,.026,.018,-.026,-.060,-.066]);return np.where(h[:,1]<-.055,f,s)
def capf(P):h=P-HC;return smax(ell(h,CRC,CR+A(.0035,.0045,.0080)),hairline(h).astype('f4')-h[:,2],.004)
def locks():
    r=np.random.default_rng(4);cr=un([.016,.40,1.]);e1=un(np.cross(cr,[1,0,0]));e1=-e1 if e1[1]>0 else e1;e2=np.cross(cr,e1);PP,FF,NN,TT=[],[],[],[];n0=0   # e1 points forward
    def u(al,ph):return math.cos(al)*cr+math.sin(al)*(math.cos(ph)*e1+math.sin(ph)*e2)
    # start angle from the crown, length, count, height over the scalp at root and tip, half width
    for li,(a0,da,n,h0,h1,w) in enumerate([(1.62,.50,27,.0030,.0030,.0095),(1.30,.50,26,.0050,.0042,.0100),(1.02,.55,27,.0085,.0058,.0105),(.74,.60,27,.0120,.0080,.0110),(.46,.66,21,.0145,.0110,.0115),(.18,.66,14,.0165,.0135,.0115),(.0,.50,7,.0172,.0155,.0105),(.62,.72,13,.0135,.0105,.0100)]):
        for i in range(n):
            ph=2*math.pi*(i+.5*(li%2)+r.uniform(-.28,.28))/n if li<7 else -.95+1.9*(i+r.uniform(-.2,.2))/(n-1);fr=max(math.cos(ph),0)**2;L_=da*r.uniform(.82,1.22)*(1+.25*fr*(li>1));sw=r.uniform(.05,.42)*(1 if li>2 else .45);w_=w*r.uniform(.8,1.2);lift=r.uniform(0,.0030)+.0035*fr*(li>2);K=5
            low=lambda e:(.039+.008*math.sin(ph*9+li)+(.003*li if li<7 else -.003)+1.0*max(abs(e[0])-.046,0)*-1 if e[1]<-.056 else float(np.interp(e[1],[-.056,-.040,-.028,-.018,-.004,.010,.030,.045,.070],[.030,.012,-.010,-.016,-.006,.018,.012,-.032,-.070])))
            for _ in range(14):
                v=u(a0+L_,ph+sw);e=cap_at(v)
                if e[2]<low(e):L_*=.9
                else:break
            if L_<.16:continue
            c=[]
            for k in range(K+1):t=k/K;v=u(a0+L_*t,ph+sw*t*t);c.append(cap_at(v)+v*(h0+(h1-h0)*t+.0030*math.sin(math.pi*min(t*1.15,1))+lift*t))
            c=np.array(c);tg=np.gradient(c,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);nr=(c-CRC)/(CR**2);nr/=np.linalg.norm(nr,axis=1,keepdims=True);lt=np.cross(tg,nr);lt/=np.linalg.norm(lt,axis=1,keepdims=True)
            V=np.array([-1,-.52,0,.52,1.]);prof=np.array([-1.,.25,.62,.25,-1.])+r.uniform(-.16,.16,5);jit=r.uniform(-.34,.34,5);sh=np.array([.62,1.12,.92,1.18,.62])*r.uniform(.86,1.14,5)*r.uniform(.82,1.16);tk=.0042
            P,N,T=[],[],[]
            for k in range(K+1):
                t=k/K;wd=w_*(.62+.38*math.sin(math.pi*min(t*1.3+.18,1)*.5+.0))*max(1-t**2.6,.03);kt=tk*(1-.55*t)
                for j in range(5):P.append(c[k]+lt[k]*V[j]*wd+nr[k]*(prof[j]*kt if t<.99 else 0)+tg[k]*(.004*(j%2)*t));N.append(un(nr[k]+lt[k]*(V[j]*.55+jit[j]*(1 if t<.95 else .3))+tg[k]*(.25*(t-.4))));T.append(sh[j]*(.72+.42*math.sin(math.pi*min(t*.95+.05,1)))*(1.0+.10*li/6))
            F=[];
            for k in range(K):
                for j in range(4):a,b,c1,d=n0+k*5+j,n0+k*5+j+1,n0+(k+1)*5+j+1,n0+(k+1)*5+j;F+=[(a,b,c1),(a,c1,d)]
            x=np.array(P);q=F[8];fn=np.cross(x[q[1]-n0]-x[q[0]-n0],x[q[2]-n0]-x[q[0]-n0]);F=[(a,c1,b) for a,b,c1 in F] if fn@nr[1]<0 else F
            PP+=P;NN+=N;TT+=T;FF+=F;n0+=len(P)
    P=np.array(PP)+HC;PARTS.append(('head',P,np.array(FF),np.full(len(FF),'hair',object),np.array(NN),rigid('head')(P),np.repeat(np.array(TT)[:,None],3,1)));print('   locks',len(FF),flush=True)
# ---- helmet: a plain round town helmet
HO,HI=CR+A(.031,.031,.031),CR+A(.022,.022,.0225)
def helmf(P):
    h=P-HC;x=np.abs(h[:,0]);c=CRC+A(0,.002,0);o=ell(h,c,HO);d=smax(o,-ell(h,c,HI),.003);rim=np.interp(h[:,1],[-.12,-.075,-.045,-.015,.015,.045,.080,.13],[.054,.052,.046,.040,.034,.006,-.020,-.026]).astype('f4');d=smax(d,rim-h[:,2],.005)
    for y in(-.045,.012,.066):
        for xx in(.0,.036):d=smax(d,-np.maximum(np.sqrt(((x-xx-.10*abs(y))/.0085)**2+((h[:,1]-y)/.0215)**2)*.0085-.0085,.07-h[:,2]),.003)
    return d
def tube(part,pts,r,c,wf,n=6,ends=True):
    p=np.array(pts,float);t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);u=np.cross(t[0],[0,0,1.]);u=np.cross(t[0],[1.,0,0]) if np.linalg.norm(u)<.2 else u;P,F=[],[]
    for i in range(len(p)):
        u=un(u-t[i]*(u@t[i]));v=np.cross(t[i],u);P+=[p[i]+(u*math.cos(a)+v*math.sin(a))*r for a in np.arange(n)*2*math.pi/n]
    for i in range(len(p)-1):
        for j in range(n):a,b,c1,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j;F+=[(a,b,c1),(a,c1,d)]
    if ends:F+=[(0,j+1,j) for j in range(1,n-1)];o=(len(p)-1)*n;F+=[(o,o+j,o+j+1) for j in range(1,n-1)]
    hard(part,P,F,c,wf,60)
def onto(f,p,d,n=60):
    """march from p along d to the surface of f"""
    p=np.array(p,float)
    for _ in range(n):
        v=float(f(p[None].astype('f4'))[0]);p=p+np.asarray(d,float)*np.clip(v,-.02,.02)*.7
        if abs(v)<2e-4:break
    return p
# ------------------------------------------------------------------ skates; local frame: x outwards, f forward from the ankle, z height
def loc(P,n,s):return np.stack([(P[:,0]-s*HX)*s,-(P[:,1]-Y0),P[:,2]],1)
def shell(q):
    x=np.abs(q[:,0]-.003);d=smin(ell(q,(.003,.128,.128),(.0490,.090,.0405)),ell(np.stack([x,q[:,1],q[:,2]],1),(.016,.142,.126),(.0320,.071,.0375)),.02);d=smin(d,ell(q,(.001,.060,.140),(.0440,.105,.050)),.03);d=smin(d,ell(q,(0,-.016,.135),(.0405,.061,.062)),.03);return smin(d,ell(q,(0,.002,ZA),(.0465,.0495,.050)),.03)
def shaft(q,o=0.):return limb(q,A(0,.002,.165),A(0,-.004,.42),[0,.25,.55,.75,1],[.0500,.0485,.0480,.0500,.050],flat=(A(0,1,0),.94))-o
TRAY=lambda q:.1125+.010*sst(.13,.20,q[:,1])+.012*sst(-.02,-.06,q[:,1])
def bootf(q):
    f,z=q[:,1],q[:,2];d0=shell(q);bt=.0905-.03*np.clip(f,-.05,.02)-.012*np.clip((f-.165)/.05,0,1);d=smax(d0,z-(.212-.10*np.clip(f,-.02,.06)),.004)
    d=smin(d,smax(d0-.0030,z-TRAY(q),.002),.002);d=smin(d,smax(d0-.0016,.158-f+.25*(z-.13),.002),.0015);return smax(d,bt-z,.006)
def tongue(q):f,z=q[:,1],q[:,2];return smax(smax(shell(q)-.0030,np.abs(q[:,0])-.0185,.004),np.maximum(.030-f,np.maximum(f-.128,.15-z)),.004)
def cufff(q):
    f,z,x=q[:,1],q[:,2],np.abs(q[:,0]);d=shaft(q,.0060);d=smax(d,z-(.326-.42*np.clip(f,-.02,.06)),.005);d=smax(d,.176+.70*np.clip(f+.004,0,.06)+.35*np.clip(-f-.02,0,.05)-z,.005)
    d=smax(d,-np.maximum(x-.0215,-f),.005);d=smin(d,np.maximum(d-.0030,np.abs(z-.305+.42*np.clip(f,-.02,.06))-.0030),.003);return smax(d,-shaft(q,.0008),.002)
def linerf(q):
    f,z=q[:,1],q[:,2];d=smax(shaft(q,-.0010),z-.346,.006);d=smin(d,np.sqrt((np.sqrt(q[:,0]**2+((f+.003)*.95)**2)-.0425)**2+((z-.341-.10*f)*.85)**2)-.0082,.004);d=smin(d,limb(q,A(0,0,.33),A(0,0,.40),[0,1],[.040,.039]),.002);return smax(d,.19-z,.003)
def strap45(q):f,z=q[:,1],q[:,2];v=(z-.197-.78*(f-.050))/1.27;return smax(smax(np.minimum(shell(q),tongue(q))-.0052,np.abs(v)-.0100,.0015),np.maximum(-.004-f,.13-z),.002)
def straptop(q):f,z=q[:,1],q[:,2];return smax(smax(shaft(q,.0098),np.abs(z-.291+.16*f)-.0112,.0015),-.012-f,.002)
def buckles(q,k):
    if k==0:
        R=np.stack([un([.72,.69,0]),un(np.cross([0,-.10,1.],[.72,.69,0])),[0,-.1,1.]],1).astype('f4');c=A(.0445,.0400,.2850);d=rbox(q,c,R,(.0055,.0205,.0128),.003);return smin(d,rbox(q,c+R[:,0]*.005-R[:,1]*.006,R,(.0040,.0110,.0090),.002),.001)
    n=un([.86,.30,.42]);t=un(np.array([-.35,.72,.60])-n*(np.array([-.35,.72,.60])@n));R=np.stack([n,t,np.cross(n,t)],1).astype('f4');c=A(.0445,.0310,.1850);d=rbox(q,c,R,(.0055,.0185,.0115),.003);return smin(d,limb(q,c+R[:,0]*.004,c+R[:,0]*.0085,[0,1],[.0085,.0080]),.001)
def lathe(c,prof,n,cols,ph=0.):
    """profile (x along the axle, radius) turned round x at c"""
    k=len(prof);t=np.arange(n)*2*math.pi/n+ph;P=np.array([[c[0]+x,c[1]+r*math.cos(a),c[2]+r*math.sin(a)] for a in t for x,r in prof]);F,M=[],[]
    for i in range(n):
        for j in range(k-1):a,b,c_,d=i*k+j,i*k+j+1,((i+1)%n)*k+j+1,((i+1)%n)*k+j;F+=[(a,c_,b),(a,d,c_)];M+=[cols(j,i)]*2
    return P,F,M
def frame2d(f,z):
    d=np.full(len(f),9.,'f4');p=np.stack([0*z,f,z],1)
    for y in WY:d=np.minimum(d,np.hypot(f+y-Y0,z-WR)-.0125)
    a,b=Y0-WY[0],Y0-WY[3];r=np.minimum(np.minimum(seg(p,A(0,a,WR),A(0,a-.034,.076))-.0085,seg(p,A(0,b,WR),A(0,b+.034,.076))-.0085),seg(p,A(0,b+.034,.076),A(0,a-.034,.076))-.0095)
    for y in WY[1:3]:r=np.minimum(r,seg(p,A(0,Y0-y,WR),A(0,Y0-y,.074))-.0082)
    d=smin(d,r,.014)
    for y in(-.0275-.081,-.0275,-.0275+.081):d=smax(d,-(np.hypot((f+y-Y0)/1.25,z-.0745)-.0052),.002)
    return d
def skates():
    for n,s in SIDE:
        L=lambda P,n=n,s=s:loc(P,n,s);an,kn=rigid('ankle'+n),rigid('knee'+n);lo,hi=A(s*HX-.075,Y0-.24,.07),A(s*HX+.075,Y0+.10,.24);cl,ch=A(s*HX-.075,Y0-.085,.15),A(s*HX+.075,Y0+.085,.42);inw=lambda p:np.array([s*HX+s*p[0],Y0-p[1],p[2]])
        sdf('skates',lambda P:bootf(L(P)),lo,hi,.0024,1300,'shell',an,[(lambda P:(lambda q:q[:,2]-TRAY(q))(L(P)),'black',None),(lambda P:(lambda q:np.maximum(.1585-q[:,1]+.25*(q[:,2]-.13),TRAY(q)-q[:,2]))(L(P)),'plate',None)])
        sdf('skates',lambda P:tongue(L(P)),lo,hi,.0024,240,'liner',an)
        sdf('skates',lambda P:strap45(L(P)),lo,hi,.0020,320,'strap',an)
        sdf('skates',lambda P:buckles(L(P),1),lo,hi,.0015,190,'steel',an)
        sdf('skates',lambda P:cufff(L(P)),cl,ch,.0024,950,'black',kn)
        sdf('skates',lambda P:linerf(L(P)),cl,ch,.0032,460,'liner',kn,[(lambda P:np.abs(L(P)[:,2]-.341-.1*L(P)[:,1])-.0060,'accent',None)])
        sdf('skates',lambda P:straptop(L(P)),cl,ch,.0020,320,'strap',kn)
        sdf('skates',lambda P:buckles(L(P),0),cl,ch,.0015,190,'steel',kn)
        flip=lambda F,b:[(a,c_,b_) for a,b_,c_ in F] if b else F
        for sg in(1,-1):   # cuff pivots
            P,F,M=lathe(inw((sg*.0480,.0,.193)),[(sg*s*x,r) for x,r in((.0,.0125),(.0085,.0120),(.0095,.0105),(.0082,.0085),(.0082,.0002))],14,lambda j,i:'plate' if j<2 else 'steel');hard('skates',P,flip(F,sg*s>0),M,kn,40)
        sh=lambda P:np.minimum(bootf(L(P)),tongue(L(P)));top=lambda x,f:onto(sh,inw((x,f,.26)),(0,0,-1))+np.array([0,0,.0012])
        for i,f in enumerate((.076,.092,.108,.124)):   # laces
            for a in(1,-1):
                if i<3:tube('skates',[top(a*x*.0235,f+.016*(x+1)/2) for x in(-1,-.5,0,.5,1)],.0021,'lace',an,5,False)
                q=top(a*.0245,f);tube('skates',[q-[0,0,.003],q+[0,0,.0016]],.0042,'steel',an,7)
        for i,y in enumerate(WY):
            c=J[f'wheel{n}{i+1}'];pr=[(-.0120,.0135),(-.0085,.0145),(-.0085,.0225),(-.0117,.0240),(-.0106,.0310),(-.0068,.0376),(0,.0400),(.0068,.0376),(.0106,.0310),(.0117,.0240),(.0085,.0225),(.0085,.0145),(.0120,.0135)]
            P,F,M=lathe(c,pr,20,lambda j,i:('ink' if j in(3,8) and i in(1,3,5,7,9) else 'tyre') if 3<=j<=8 else ('tyred' if (i%5)<3 else 'hub') if j in(1,10) else 'hub',i*.7);hard('skates',P,F,M,rigid(f'wheel{n}{i+1}'),50)
            for sg in(1,-1):P,F,M=lathe(A(c[0]+sg*.0165,c[1],c[2]),[(sg*x,r) for x,r in((0,.0068),(.0054,.0064),(.0046,.0034),(.0046,.0002))],7,lambda j,i:'steel');hard('skates',P,flip(F,sg>0),M,an,40)
        def fr(P):
            q=L(P);x=np.abs(q[:,0]);pl=smax(frame2d(q[:,1],q[:,2]),np.abs(x-.0170)-.0023,.0016);m=Y0-sum(WY)/4;return smin(pl,np.maximum(np.maximum(np.abs(q[:,1]-m)-.094,np.abs(q[:,2]-.0868)-.0030),x-.0245),.004)
        sdf('skates',fr,A(s*HX-.03,WY[0]-.02,.02),A(s*HX+.03,WY[3]+.02,.095),.0016,1250,'alu',an,ao=.5)
def build():
    bw=lambda P:bodyw(P);chest=rigid('chest')
    sdf('body',trousers,A(-.20,Y0-.13,.34),A(.20,Y0+.15,1.11),.0040,5700,'trou',lambda P:bodyw(P,arms=False),[(lambda P:P[:,2]-.394,'trou2',None)],sm=10)
    sm=lambda P:.25+.75*np.max([np.exp(-(length(P-J['shoulder'+n]-A(0,0,-.03))/.13)**2) for n,_ in SIDE],axis=0)
    neckin=lambda P:np.maximum(1.5455-.42*np.clip(-(P[:,1]-Y0),-.05,.12)-P[:,2],np.hypot(P[:,0],P[:,1]-Y0-.012)-.084)
    cuffp=lambda P:np.min([np.where(length(P-J['wrist'+n])<.16,(FA-.078-.035)-(P-J['elbow'+n])@FD[n],.05) for n,_ in SIDE],axis=0).astype('f4')
    sdf('body',hoodie,A(-.62,Y0-.17,.98),A(.62,Y0+.17,1.60),.0044,7150,'hood',bw,[(lambda P:np.maximum(P[:,2]-1.1005,np.abs(P[:,0])-.24),'hood2',None),(cuffp,'hood2',None),(neckin,'tee',None)],sm=24,smk=sm)
    sdf('body',hood,A(-.16,Y0-.14,1.38),A(.16,Y0+.18,1.64),.0036,2000,'hood',chest)
    for s in(1,-1):   # draw cords
        pts=[onto(lambda P:np.minimum(hoodie(P),hood(P)),(s*x,Y0-.22,z),(0,1,0))+np.array([0,-.0022,0]) for x,z in((.022,1.508),(.026,1.488),(.030,1.462),(.031,1.434),(.030,1.404),(.031,1.374+.012*s))];tube('body',pts,.0026,'lace',bw);tube('body',[pts[-1]+[0,0,.004],pts[-1]-[0,.0005,.018]],.0036,'steel',bw)
    for n,s in SIDE:
        R=J['wrist'+n];p=np.array([R-FD[n]*.04]+HF[n][1]);kn=lambda P,R=R,n=n:1+(sst(.055,.10,(P-R)@FD[n])*.5)[:,None]*np.array([.03,-.10,-.10])
        sdf('body',handf(n),p.min(0)-.045,p.max(0)+.045,.0024,1500,'skin',armw(n),tone=kn);p=np.array([R-FD[n]*.10,R+FD[n]*.09]);acc=lambda P,R=R,n=n:np.min([np.abs((P-R)@FD[n]-c+.12*((P-R)@TH[n]))-.0095 for c in(-.078,-.040)],axis=0).astype('f4')
        sdf('body',guard(n),p.min(0)-.06,p.max(0)+.06,.0028,800,'guard',armw(n),[(acc,'strap',None)])
    sdf('head',headf,A(-.11,Y0-.14,1.49),A(.11,Y0+.13,1.86),.0017,3600,'skin',headw,FACE,tone=flush,eps=.0006)
    for s in(1,-1):
        c=HC+A(s*EY[0],EY[1],EY[2]);nr=[0,.0027,.0030,.0061,.0066,.0090,.0112];ns=20;P=[c+[0,-ER-.0002,0]]+[c+[q*math.cos(t),-math.sqrt(ER**2-q*q)-(.0002 if q<.007 else 0),q*math.sin(t)+.0003] for q in nr[1:] for t in np.arange(ns)*2*math.pi/ns];F=[(0,1+j,1+(j+1)%ns) for j in range(ns)];M=['pupil']*ns
        for k in range(len(nr)-2):
            for j in range(ns):a,b,c1,d=1+k*ns+j,1+k*ns+(j+1)%ns,1+(k+1)*ns+(j+1)%ns,1+(k+1)*ns+j;F+=[(a,c1,b),(a,d,c1)];M+=[('iris2','iris','iris2','eyew','eyew')[k]]*2
        hard('head',P,F,M,rigid('head'),80)
    sdf('head',capf,HC-.13,HC+.14,.0026,560,'hair',rigid('head'),ao=0,tone=lambda P:np.full((len(P),3),.80));locks()
    sdf('helmet',helmf,HC-.15,HC+.16,.0024,1350,'helm',rigid('head'),[(lambda P:ell(P-HC,CRC+A(0,.002,0),CR+A(.027,.027,.027)),'foam',None)])
    for s in(1,-1):tube('helmet',[HC+A(s*x,y,z) for x,y,z in((.088,-.012,.046),(.086,-.012,.010),(.081,-.020,-.030),(.066,-.034,-.070),(.036,-.048,-.098),(0,-.052,-.107))],.0045,'strap',rigid('head'),6)
    skates()
# ------------------------------------------------------------------ test pictures from the written files (three.js axes, plain linear blend skinning)
def load():
    d=json.load(open(OUT+'.json'));b=open(OUT+'.bin','rb').read();R=[]
    for p in d['parts']:
        g=lambda k,t,w:np.frombuffer(b,t,p['nv']*w,p[k]).reshape(-1,w);R.append((p['part'],g('pos','<f4',3).astype(float),g('nor','<f4',3).astype(float),g('col','u1',4)/255.,g('sid','u1',4).astype(int),g('swt','u1',4)/255.,np.frombuffer(b,'<u4',p['ni'],p['idx']).reshape(-1,3).astype(int)))
    return d['joints'],R
def rot(ax,a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));i,j=[(1,2),(2,0),(0,1)][ax];M=np.eye(3);M[i,i]=M[j,j]=c;M[i,j]=-s;M[j,i]=s;return M
def pose_mats(js,po):
    """po: joint -> list of (axis, degrees), applied right to left in the parent's frame"""
    G=[]
    for j in js:
        R=np.eye(3)
        for ax,a in po.get(j['name'],[]):R=R@rot(ax,a)
        p=np.array(j['p']);k=j['parent']
        if k<0:G.append((R,p+np.array(po.get('move',(0,0,0)),float)))
        else:Q,o=G[k];G.append((Q@R,o+Q@(p-np.array(js[k]['p']))))
    return G
def posed(js,R,po,hide=()):
    G=pose_mats(js,po);A_=np.array([g[0] for g in G]);t=np.array([g[1]-g[0]@np.array(j['p']) for g,j in zip(G,js)]);O=[]
    for part,P,N,c,ix,w,F in R:
        if part in hide:continue
        M=np.einsum('nk,nkij->nij',w,A_[ix]);T=np.einsum('nk,nkj->nj',w,t[ix]);O.append((part,np.einsum('nij,nj->ni',M,P)+T,np.einsum('nij,nj->ni',M,N),c,F))
    return O
def sym(**k):
    """hip/knee/ankle/shoulder/elbow for both sides, mirrored in y and z turns"""
    o={}
    for n,l in k.items():
        for q,s in SIDE:o[n+q]=[(ax,a if ax==0 else a*s) for ax,a in l]
    return o
POSES=dict(rest={},
  crouch=dict(**sym(hip=[(0,-62)],knee=[(0,85)],ankle=[(0,-23)],shoulder=[(0,-35)],elbow=[(0,-50)]),spine=[(0,22)],chest=[(0,14)],neck=[(0,-14)],head=[(0,-12)]),
  deep=dict(**sym(hip=[(2,12),(0,-122)],knee=[(0,135)],ankle=[(0,-22)],shoulder=[(0,-70),(2,-20)],elbow=[(0,-20)]),spine=[(0,28)],chest=[(0,20)],neck=[(0,-20)],head=[(0,-15)]),
  duck=dict(hipL=[(0,-125)],kneeL=[(0,135)],ankleL=[(0,-22)],hipR=[(0,-100)],kneeR=[(0,3)],spine=[(0,28)],chest=[(0,22)],neck=[(0,-20)],head=[(0,-15)],**sym(shoulder=[(0,-85),(2,-30)],elbow=[(0,-10)])),
  eagle=dict(**sym(hip=[(2,65),(1,85)],knee=[(0,12)],shoulder=[(2,50)],elbow=[(0,-10)]),chest=[(0,8)]),
  heel=dict(**sym(hip=[(2,20),(1,85)],knee=[(0,30)],shoulder=[(2,35)])),
  bend=dict(spine=[(0,42)],chest=[(0,38)],neck=[(0,-25)],head=[(0,-25)],**sym(hip=[(0,-15)],knee=[(0,25)],shoulder=[(0,-60)])),
  up=dict(**sym(shoulder=[(2,133)],elbow=[(0,-4)])),
  elbow=dict(**sym(shoulder=[(2,-25),(0,-25)],elbow=[(0,-140)],wrist=[(0,-20)])),
  stride=dict(hipL=[(0,-55)],kneeL=[(0,70)],ankleL=[(0,-15)],hipR=[(2,-28),(0,30)],kneeR=[(0,8)],spine=[(0,20)],chest=[(1,14),(0,14)],neck=[(0,-15)],head=[(0,-12)],shoulderL=[(0,45)],elbowL=[(0,-20)],shoulderR=[(0,-60),(2,20)],elbowR=[(0,-60)]),
  spiral=dict(spine=[(0,40)],chest=[(0,22)],neck=[(0,-28)],head=[(0,-26)],hipL=[(0,-8)],kneeL=[(0,10)],hipR=[(0,30)],kneeR=[(0,4)],pelvis=[(0,55)],**sym(shoulder=[(2,50)])),
  lift=dict(hipL=[(0,-125)],kneeL=[(0,120)],hipR=[(0,30)],kneeR=[(0,90)],shoulderL=[(0,-90)],shoulderR=[(0,60)]))
SHEETS=dict(groin=[('eagle',0,'hip'),('eagle',180,'hip'),('deep',60,'hip'),('deep',200,'hip'),('stride',0,'hip')],shoulder=[('up',0,'torso'),('up',150,'torso'),('deep',90,'torso'),('elbow',60,'torso')],spiral=[('spiral',90,'full'),('spiral',30,'full'),('spiral',150,'full')],hair=[('rest',a,'face','helmet') for a in(0,40,90,180)],bare=[('rest',a,'full','helmet') for a in(0,45,90,180,225)],turn=[('rest',a,'full') for a in(0,45,90,180,225)],face=[('rest',a,'face') for a in(0,35,90,180)],skate=[('rest',a,'skate') for a in(35,90,150,270)],legs=[('crouch',40,'full'),('crouch',150,'full'),('stride',60,'full'),('stride',200,'full'),('lift',90,'full')],
  squat=[('deep',30,'full'),('deep',90,'full'),('deep',180,'full'),('duck',50,'full'),('duck',200,'full')],eagle=[('eagle',0,'full'),('eagle',180,'full'),('heel',20,'full'),('heel',180,'full'),('bend',90,'full')],arms=[('up',0,'full'),('up',180,'full'),('elbow',30,'full'),('elbow',200,'full'),('bend',140,'full')],
  hand=[('rest',90,'hand'),('rest',0,'hand'),('elbow',60,'hand')],torso=[('rest',20,'torso'),('rest',180,'torso'),('rest',120,'torso'),('bend',180,'torso')])
def test(names):
    js,R=load();sc=bpy.context.scene;[bpy.data.objects.remove(o) for o in list(bpy.data.objects)];sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.view_settings.view_transform='AgX';sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=88
    try:
        pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices();[setattr(d,'use',d.type=='METAL') for d in pr.devices];sc.cycles.device='GPU'
    except Exception as e:print('no gpu',e)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.62,.74,.92,1);bg.inputs[1].default_value=.75
    su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));su.data.energy=3.2;su.data.angle=.02;su.data.color=(1,.95,.86);bpy.context.collection.objects.link(su);su.rotation_euler=(math.radians(48),0,math.radians(-38))
    mt=bpy.data.materials.new('v');mt.use_nodes=True;nt=mt.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name='col';nt.links.new(at.outputs['Color'],bs.inputs['Base Color']);nt.links.new(at.outputs['Alpha'],bs.inputs['Roughness'])
    gm=bpy.data.materials.new('g');gm.use_nodes=True;next(n for n in gm.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.33,.32,.30,1)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));bpy.context.collection.objects.link(cam);sc.camera=cam
    for nm in names:
        im=[]
        for i,(po,ang,view,*hd) in enumerate(SHEETS[nm]):
            ob=[];a=math.radians(ang);Q=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]).T;lo=9.;G=pose_mats(js,POSES[po]);allp=posed(js,R,POSES[po],hd);lo=min(p[1][:,1].min() for p in allp)
            pts=np.concatenate([p[1] for p in allp])@Q.T;pts[:,1]-=lo
            for part,P,N,c,F in allp:
                P=P@Q.T-np.array([0,lo,0]);N=N@Q.T;me=bpy.data.meshes.new('m');me.from_pydata(np.stack([P[:,0],-P[:,2],P[:,1]],1).tolist(),[],F.tolist());at_=me.color_attributes.new('col','FLOAT_COLOR','POINT');at_.data.foreach_set('color',c.astype('f4').ravel());me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);me.normals_split_custom_set_from_vertices(np.stack([N[:,0],-N[:,2],N[:,1]],1).tolist());me.materials.append(mt);o=bpy.data.objects.new('m',me);bpy.context.collection.objects.link(o);ob.append(o)
            me=bpy.data.meshes.new('g');me.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]);me.materials.append(gm);o=bpy.data.objects.new('g',me);bpy.context.collection.objects.link(o);ob.append(o)
            jp=lambda n:Q@G[ID[n]][1]-np.array([0,lo,0])
            if view=='full':t=(pts.min(0)+pts.max(0))/2;r=max(np.ptp(pts[:,1]),np.ptp(pts[:,0])*1.35,1.2)*.56;rx,ry,di,el=440,600,4.2,.10
            elif view=='face':t=jp('head')+Q@np.array([0,.045,.03]);r=.19;rx,ry,di,el=560,600,1.6,.03
            elif view=='skate':t=np.array([0,.19,0])+Q@np.array([.0,0,.03]);r=.235;rx,ry,di,el=620,560,1.5,.16
            elif view=='hand':t=jp('wristL')+0*Q@np.array([0,0,0]);r=.20;rx,ry,di,el=560,560,1.5,.05
            elif view=='hip':t=jp('pelvis')-np.array([0,.06,0]);r=.34;rx,ry,di,el=460,520,3.,.0
            else:t=np.array([0,jp('chest')[1]+.02,jp('chest')[2]]);r=.42;rx,ry,di,el=560,600,3.,.08
            T=np.array([t[0],-t[2],t[1]]);C_=T+np.array([0,-di,di*el]);cam.location=C_;from mathutils import Vector as V;cam.rotation_euler=(V(T)-V(C_)).to_track_quat('-Z','Y').to_euler();cam.data.sensor_fit='VERTICAL';cam.data.angle=2*math.atan(r/di);sc.render.resolution_x,sc.render.resolution_y=rx,ry;f=f'{ROOT}/out/_sk_{nm}_{i}.jpg';sc.render.filepath=f;bpy.ops.render.render(write_still=True);im.append(f);[bpy.data.objects.remove(o) for o in ob]
        os.system('magick '+' '.join(im)+f' +append -quality 88 {ROOT}/out/sk_{nm}.jpg');[os.remove(f) for f in im];print('SHEET',nm,round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    av=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if av and av[0]=='test':test(av[1:] or list(SHEETS))
    else:build();write()
