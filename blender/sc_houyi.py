"""后羿射日, green bronze archer before the art museum. Joints, bow curve and rock corners were fitted to three photos (mp047, mp048, Commons 后羿射日.jpg) with a small bundle adjustment;
FRONT (-y) = the photographer's side in mp047 (the chest side); he aims to +x -y."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sc_anatomy import *
K=1.40;X=lambda *p:tuple(np.array(p,float)*K);S=1.68
J=dict(nk=X(-.022,.235,1.655),sl=X(.120,.045,1.760),sr=X(-.100,.380,1.538),el=X(.265,-.258,1.921),wl=X(.402,-.545,2.043),er=X(-.262,.720,1.380),wr=X(-.330,.425,1.496),
 pl=X(.092,-.165,1.165),pr=X(-.036,.010,1.130),kl=(.235,-.800,1.470),al=X(.262,-.205,.875),kr=X(-.258,.070,.762),ar=X(-.598,.165,.392),
 tf=(-.70,-.71,.0),pf=(-.62,-.78,.18),ts=(-.030,-.05,-.085),kfr=(-.25,-.90,.25),pall=(-.8,-.5,-.35),palr=(.75,-.2,.65))
hl=X(.463,-.645,2.070)
# ---- bow: curve in its plane (a along the chord, b towards the target), both photos agree within 2 cm
BW=np.array([(.251,-.383,.441),(.366,-.564,.819),(.476,-.749,1.326),(.558,-.862,1.82),(.600,-.910,2.392),(.623,-.905,2.955),(.625,-.836,3.484),(.608,-.752,3.882),(.558,-.656,4.248),(.475,-.545,4.628),(.375,-.440,4.964),(.271,-.342,5.221)])   # triangulated from mp047 + mp048
_bc=BW.mean(0);_n=np.linalg.svd(BW-_bc)[2][2];BW=BW-((BW-_bc)@_n)[:,None]*_n
b0=np.array(X(.164,-.266,.314));e1=np.array([.0694,.1031,.9922]);e2=np.array([.3054,-.9491,.0772]);e2=unit(e2-e1*(e2@e1));AB=[(-.06,-.05),(0,-.01),(.34,.20),(.78,.40),(1.08,.505),(1.36,.56),(1.72,.59),(1.92,.575),(2.4,.45),(2.9,.29),(3.32,.09),(3.63,-.06)]
BOW=spline(np.r_[[BW[0]+(BW[0]-BW[1])*.18],BW],260)
def rod(C,r,n=9,rib=.0017,turn=.036):
    """tube with the wound ribs of the cast bow"""
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];m=int(L[-1]/(turn/2));s=np.linspace(0,L[-1],m+1);c=np.stack([np.interp(s,L,C[:,k]) for k in range(3)],1);t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];u=np.cross(t,np.cross(e1,e2));u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(t,u);P=[];F=[]
    for i in range(m+1):
        R=r*np.interp(i/m,(0,.45,.55,1),(1.0,1.05,1.05,.80))+(rib if i%2 else -rib)
        for j in range(n):a=2*math.pi*(j+.5*(i%2))/n;P.append(c[i]+R*(math.cos(a)*u[i]+math.sin(a)*v[i]))
    for i in range(m):
        for j in range(n):
            a,b_,d,e=i*n+j,i*n+(j+1)%n,(i+1)*n+j,(i+1)*n+(j+1)%n
            F+=[(a,b_,d),(b_,e,d)] if not i%2 else [(a,b_,e),(a,e,d)]
    for i,rev in((0,1),(m,0)):
        P.append(c[i]);o=len(P)-1
        for j in range(n):q=(i*n+j,i*n+(j+1)%n);F.append((o,q[1],q[0]) if rev else (o,q[0],q[1]))
    M=Mesh(P,F);M.h=.02;return M
# ---- rock: convex blocks
def hull(pts):
    p=np.array(pts,float);c=p.mean(0);o=[]
    for i in range(len(p)):
        for j in range(i+1,len(p)):
            for k in range(j+1,len(p)):
                n=np.cross(p[j]-p[i],p[k]-p[i]);l=np.linalg.norm(n)
                if l<1e-7:continue
                n/=l;e=(p-p[i])@n
                if e.max()>1e-6 and e.min()<-1e-6:continue
                if (c-p[i])@n>0:n=-n
                if not any(abs(n@m-1)<1e-5 for m,_ in o):o.append((n,n@p[i]))
    N=np.array([a for a,_ in o],np.float32);D=np.array([b for _,b in o],np.float32);return lambda P:(P@N.T-D).max(1)
Z0=-.008
RK=[[(.37,-.14,.92),(.428,.016,.907),(.33,.12,.90),(.20,.09,.92),(.18,-.04,.935),(.43,-.24,Z0),(.60,.05,Z0),(.50,.25,Z0),(-.05,.27,Z0),(0,-.15,Z0)],
 [(.298,-.346,.334),(.593,.057,.421),(.45,.16,.43),(.05,.05,.40),(-.28,-.06,.17),(.257,-.478,Z0),(.672,.062,Z0),(.45,.27,Z0),(-.60,.20,Z0),(-.675,.140,Z0)],
 [(.14,.0,.74),(.12,.20,.70),(-.12,.23,.62),(-.155,.0,.625),(-.02,-.18,.40),(.35,-.30,.33),(.35,.27,Z0),(-.42,.30,Z0),(-.52,.02,Z0),(.2,-.42,Z0)],
 [(-.10,.12,.52),(-.12,.32,.50),(-.255,.33,.47),(-.455,.36,.42),(-.52,.32,.33),(-.47,.10,.23),(-.1,-.1,Z0),(-.1,.40,Z0),(-.62,.44,Z0),(-.62,.12,Z0)],
 [(-.42,.12,.27),(-.46,.36,.30),(-.735,.39,.285),(-.70,.20,.17),(-.3,.05,Z0),(-.3,.43,Z0),(-.86,.44,Z0),(-.72,.125,Z0)]]
RH=[hull([X(*p) for p in q]) for q in RK]
def rock(P):
    d=RH[0](P)
    for h in RH[1:]:d=smin(d,h(P),.004)
    return d
class VC(np.ndarray):
    """colours per triangle that hand out their per-corner colours when sckit.save repeats them"""
    def repeat(s,*a,**k):return np.asarray(s.v).reshape(-1,3)
class Rock(Hard):
    """true planes with small bevels; every facet has its own shade, patina mottled in the vertex colours"""
    def __init__(s,cut=.066):
        import bmesh;b=B('hyr');s.nb=[]
        for q in RK:
            bm=bmesh.new();[bm.verts.new(X(*p)) for p in q];r=bmesh.ops.convex_hull(bm,input=bm.verts[:]);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bmesh.ops.dissolve_limit(bm,angle_limit=rad(5),verts=bm.verts[:],edges=bm.edges[:]);bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.009,segments=1,affect='EDGES',profile=.5);bm.normal_update()
            for f in bm.faces:
                if f.normal.z>-.9:b.face([tuple(v.co) for v in f.verts],'m_verd')
            bm.free()
        super().__init__(b,{'m_verd':'1f5058'},cut)
    def tris(s):
        p,n,c=super().tris();m=p.mean(1);k=np.array([rock(p[:,i].astype(np.float32)) for i in range(3)]).max(0)>-.02;p,n,m=p[k],n[k],m[k]
        def col(q,nn):
            c=np.tile(lin('1c4d56'),(len(q),1))*(1+.10*Noise(3,.55)(q)+.07*Noise(4,.09)(q)+.05*Noise(9,(.5,.5,.05))(q))[:,None]
            for sd,h,a in((41,'153234',.45),(43,'6fa9a8',.22)):t=np.clip(Noise(sd,(.4,.4,.7))(q)*.6+Noise(sd+1,.07)(q)*.5-.35,0,1)[:,None]*a;c=c*(1-t)+lin(h)*t
            t=np.clip(nn[:,2:3],0,1)*.16;c=c*(1-t)+lin('6a9a9b')*t;t=np.clip(1-q[:,2:3]/.14,0,1)*.4;return np.clip(c*(1-t)+lin('24382f')*t,0,1)
        s.v=np.stack([col(p[:,i],n) for i in range(3)],1);c=s.v.mean(1).view(VC);c.v=s.v;return p,n,c
# ---- figure
# the photographers' cameras (solved together with the joints); ray(u,v) = line of sight through a pixel of mp047 (465 x 800)
CAM0=(3.907629469386561e-06,6.994965454955642,.9015663020806627,-.02672749282183187,.12911913970102484,7.220212381305899)
def ray(u,v):
    az,ds,h,px,py,lf=CAM0;a=rad(az);o=np.array([ds*math.sin(a),-ds*math.cos(a),h])*K;f=np.array([-math.sin(a+px)*math.cos(py),math.cos(a+px)*math.cos(py),math.sin(py)]);r=unit(np.cross(f,(0,0,1)));u_=np.cross(r,f);F=math.exp(lf);return o,unit(f+r*(u-232.5)/F-u_*(v-400)/F)
def at(u,v,p):
    """point on the line of sight at the depth of p"""
    o,d=ray(u,v);return o+d*((np.asarray(p,float)-o)@d)
B1=Body(J,S,m=.35,k=.034,waist=.80,arm=1.18,leg=1.06,gx=.77,gy=.95,arm_f=dict(l=(-.55,-.35,.75)))
hc=np.array(X(.007,.177,1.796));HR=Rz(-14)@Rx(-14)@Ry(3);HS=1.47
def warp(q):
    q=q.copy();x,w,z=q.T;z=np.where(z<20,(z-20)/1.09+20,z);x=x/(.89+.07*np.exp(-((z+34)/22)**2)+.05*np.exp(-((z+88)/16)**2)+.090*np.exp(-((z+86)/15)**2)-.05*np.exp(-((z+50)/18)**2))          # square jaw, cheeks drawn in
    f=(w>45);mo=np.exp(-((z+66)/13)**2)*f;x=x-np.sign(x)*np.abs(x)*(1-1/(1+.45*mo))*np.exp(-(x/34)**4);x=x/(1+.30*np.exp(-((z+30)/12)**2)*np.exp(-((w-100)/22)**2));w=w-3*mo*np.exp(-(x/24)**2)   # wide full mouth, broad nose
    w=w+5*np.exp(-((z+50)/16)**2)*np.exp(-((np.abs(x)-44)/14)**2)*f-8*np.exp(-((z-16)/8)**2)*np.exp(-((x-26)/24)**2)*f+2.5*np.exp(-((z+2)/8)**2)*np.exp(-((x-30)/13)**2)*f                         # heavy brow, deep eyes
    q[:,0]=x;q[:,1]=w;q[:,2]=z;return q
hd=head(hc,HR,HS,warp)
g_=np.random.default_rng(4);sc=[]
for i in range(300):   # tight curls on the skull cap
    z=1-1.62*(i+.5)/300;a=i*2.39996;r=math.sqrt(max(0,1-z*z));sc.append((r*math.cos(a),r*math.sin(a),z))
sc=np.array(sc)
HO=np.array([0,-10,32.])   # curls sit on the real skull: walk out from its middle until the head field turns positive
def hw_(q):return (hc+(np.asarray(q)*[1,-1,1]/1000*HS)@HR.T).astype(np.float32)
_t=np.linspace(40,135,96);_P=HO+sc[:,None]*_t[None,:,None];_d=hd(hw_(_P.reshape(-1,3))).reshape(len(sc),-1);SK=HO+sc*np.array([_t[np.where(q<0)[0].max()] if (q<0).any() else 90 for q in _d])[:,None]
def hline(x,w):return np.where(w>40,47-9*(np.abs(x)/62)**2,np.interp(w,(-100,-62,-24,2,40),(-34,-24,8,36,42)))
CU=hw_(SK[SK[:,2]>hline(SK[:,0],SK[:,1])])
ar_=np.array(J['wl'])-np.array(J['el'])
hs=1.85;hf=unit(unit(ar_)+(.10,-.10,.02));hp=np.cross(hf,e1);hp=unit(hp-e1*(hp@e1));gp=BOW[np.linalg.norm(BOW-np.array(hl),axis=1).argmin()];wL=gp-hf*.088*hs-hp*.030*hs
hL=hand(wL,hf,hp,'L',hs,curl=(78,92,60),spread=.2,thumb=66)
fr_=np.array(J['wr'])-np.array(J['er']);hRd=unit(np.array([-.22,.02,.97]));hR_=hand(J['wr'],hRd,(.22,-.95,.1),'R',1.55,curl=((66,84,48),(60,82,50),(58,80,50),(60,78,45)),spread=1.5,thumb=62)
_hf=unit(hRd);_hi=np.array([.22,-.95,.1]);_hi=unit(_hi-_hf*(_hi@_hf));_hR=np.stack([np.cross(_hf,_hi),_hf,_hi],1).astype(np.float32)
def hR(P):
    d=hR_(P)-.0065
    if far(P,np.array(J['wr'])+hRd*.15,.2):return d
    q=((P-A(*J['wr']))@_hR)/1.55;o=np.minimum(.092-q[:,1],.034-q[:,2])*1.55   # slits keep the fingers apart
    for t in(.0195,-.0003,-.0195):d=smax(d,-np.maximum(np.abs(q[:,0]-t*(1+np.clip(q[:,1]-.09,0,.05)*4))*1.55-.0030,o),.006)
    d=smin(d,un([limb(P,TH[0],TH[1],(.028,.021)),limb(P,TH[1],TH[2],(.021,.016))],.008),.010);return d
#   # compact thick claw
fL=foot(J['al'],(-.08,-.10,-1),(.30,-1,.1),(1,.2,0),1.60,bend=4);fR=foot(J['ar'],(-.05,-.42,-.90),(-.15,-.86,.45),(-1,.3,0),1.72,bend=16)
def fig(P):
    d=B1.field(P)
    n0=B1.tw(0,-.028,.03)+(.030,0,0);n1=hc+HR@np.array([.006,.012,-.055])*HS
    if not far(P,(n0+n1)/2,.34*K):
        d=smin(d,limb(P,n0,n1,(.062*S,.058*HS),flat=(HR[:,0],1.36)),.02);
        d=smax(d,-(ln((P-A(*UC))*A(1,1,1.25))-.062),.03);d=smin(d,hd(P),.010)
        if not far(P,hc,.16*HS):
            q=hframe(P,hc,HR,HS);h=hd(P);d=smin(d,h-.0045*HS*sst(-4,4,q[:,2]-hline(q[:,0],q[:,1])),.004);d=smin(d,balls(P,CU,.0108*HS,.002),.003)
            d=smax(d,-ell(q,(0,98,-73),(25,15,4.6))*.001*HS,.004)   # open mouth
    for sg,c in((1,'l'),(-1,'r')):   # breast and trapezius run on into the shoulder without a gap
        a0=np.array(J['s'+c]);d=smin(d,un([limb(P,B1.tw(sg*.055,.044,-.055),a0+B1.T[:,1]*.010*S-B1.T[:,2]*.01*S,(.052*S,.048*S)),limb(P,B1.tw(sg*.040,-.040,.005),a0-B1.T[:,2]*.004*S,(.034*S,.036*S)),limb(P,B1.tw(sg*.070,.020,.0),a0,(.050*S,.045*S))],.04*S),.045*S)
    d=smin(d,un([limb(P,TC[0],TC[1],(.165,.178)),limb(P,TC[1],TC[2],(.178,.172))],.04),.05)          # barrel of the trunk: one plain slab from the breast to the hips, no waist
    d=smin(d,ln(P-A(*SB))-.054,.012)                                  # round lump of the bow shoulder beside the jaw
    a,b_=np.array(J['pl']),np.array(J['kl']);d=smin(d,limb(P,a*.80+b_*.20,a*.06+b_*.94,(.128,.150,.142,.112),flat=((.98,.17,0),1.32)),.05);d=smin(d,ln(P-A(*VB))-.112,.03);d=smin(d,ln(P-A(*KB))-.088,.022)   # heavy thigh, deeper than wide; knee bulb and the calf that shows beside it
    d=smin(d,limb(P,np.array(J['wr'])*.45+np.array(J['er'])*.55,np.array(J['wr'])+hRd*.04,(.082,.070,.066)),.04)   # thick wrist of the raised hand
    d=smin(d,hL(P),.012);d=smin(d,hR(P),.012);d=smin(d,fL(P),.016);d=smin(d,fR(P),.016)
    if not far(P,B1.pw(0,.08,-.07),.2):   # genitals, small as in the photo
        for a,r,k in((B1.pw(0,.078,-.050),.015,.018),(B1.pw(.009,.068,-.072),.015,.016),(B1.pw(-.009,.068,-.070),.015,.016)):d=smin(d,ln(P-A(*a))-r*S,k)
        d=smin(d,limb(P,B1.pw(0,.084,-.050),B1.pw(.002,.088,-.076),(.0095*S,.0085*S)),.012)
    return d
_m=(np.array(J['nk'])+(np.array(J['pl'])+J['pr'])/2)/2+(0,-.05,0);TC=[at(199,450,_m+(0,.0,0)),at(198,480,_m+(0,-.045,0)),at(197,512,_m+(0,-.085,0))]
VB=at(225.5,543,np.array(J['kl']));KB=at(247.5,553,np.array(J['kl'])*.74+np.array(J['al'])*.26)   # knee and calf, as mp047 shows them
UC=at(193,428,hc+HR@np.array([0,-.075,-.110])*HS)   # free space under the chin
SB=at(216.5,408.5,np.array(J['sl'])+(0,-.15,0))
hR_c=np.array(J['wr'])+hRd*.17;_t=np.array(J['wr'])+hRd*.11+(0,-.045,0);TH=[at(138.5,453,_t),at(145,451,_t+(0,-.02,0)),at(149.5,448.5,_t+(0,-.03,0))]   # thumb, straight out to the right as in mp047
def pix(M,uv,off=0):
    """drop points drawn on mp047 (pixels of the 110 x 130 crop at 130,415 enlarged 8.4545 times) through the solved camera onto the figure"""
    o_=[]
    for x,y in uv:
        o,d=ray(130+x/8.4545,415+y/8.4545);h=M.tree().ray_cast(V(o),V(d))
        if h[0] is not None:o_.append(tuple(h[0]))
    return np.array(o_).reshape(-1,3)
# torn edges and holes of the breast and belly, read off mp047 one by one: (line, half width, depth)
LIP=[([(338,475),(400,442),(470,392),(530,362),(600,326),(680,292),(760,282),(805,325)],.020,.014),([(330,440),(372,420),(430,402),(482,386)],.015,.009),([(400,752),(480,704),(560,690),(640,684)],.016,.005),([(455,330),(505,352),(560,322)],.014,.009),([(365,520),(352,600),(376,735)],.016,.009),([(610,250),(690,262),(760,300)],.016,.008),([(420,250),(380,300),(335,345)],.018,.010),([(640,830),(610,900),(622,960)],.018,.011)]
TEAR=[([(495,358),(540,331),(590,314)],.0105,.016),([(572,294),(605,300),(645,309)],.010,.015),([(512,250),(537,263)],.012,.014),([(405,292),(452,264)],.010,.012),([(368,332),(398,314)],.010,.012),([(692,155),(678,188)],.012,.014),([(698,166),(735,176)],.010,.012),([(640,214),(652,217)],.009,.010),([(684,248),(728,257)],.010,.012),([(640,359),(680,366)],.009,.011),([(690,410),(704,406)],.009,.010),([(438,381),(474,377)],.010,.012),([(616,489),(654,493)],.009,.010),
 ([(472,714),(502,704)],.010,.013),([(536,696),(566,691)],.010,.012),([(420,749),(440,744)],.009,.012),([(398,832),(412,828)],.009,.010),([(596,895),(622,945)],.012,.013),([(545,480),(575,470)],.009,.009),([(470,560),(500,552)],.009,.008),([(520,800),(560,790)],.009,.008)]
def relief(M,seed,free):
    """the hand of the modeller: overlapping pats of clay with one torn lip each, dark holes under the lips, creased lumps between. free = 0..1 where it may act. Returns the depth of the holes (0..1) for the colour"""
    g=np.random.default_rng(seed);P0=M.P.copy();N0=M.lap(M.N,8);z=P0[:,2]
    seg=[(np.array(J[a]),np.array(J[b]),w,l) for a,b,w,l in(('sl','el',.95,1),('el','wl',.80,1),('sr','er',.95,1),('er','wr',.65,1),('pl','kl',.72,1),('kl','al',.50,1),('pr','kr',.75,1),('kr','ar',.55,1))]+[(np.array(J['nk']),(np.array(J['pl'])+J['pr'])/2,1.,0)]
    best=np.full(len(P0),9.);T=np.zeros((len(P0),3));DN=np.zeros(len(P0))
    for a,b,w,l in seg:
        e=b-a;h=np.clip((P0-a)@e/(e@e),0,1);d=np.linalg.norm(P0-a-h[:,None]*e,axis=1)*(1. if l else .62);k=d<best;best[k]=d[k];T[k]=unit(e) if l else unit(np.array([.80,.25,.45]));DN[k]=w   # lips follow the limb, on the trunk they run on the slant
    DN*=np.clip(.72+.55*Noise(seed+90,.42)(P0),.12,1.3)*free                       # crowded here, bare there
    n1=Noise(seed+1,.19)(P0);n2=Noise(seed+2,.085)(P0);m_=np.clip(DN/.9,0,1)*(1-np.abs(T@unit(np.array([.80,.25,.45])))<.02);Rr=np.stack([unit((.8,.25,.45)),unit(np.cross((.8,.25,.45),(0,1,0))),unit(np.cross((.8,.25,.45),np.cross((.8,.25,.45),(0,1,0))))],1);n3=Noise(seed+5,(.20,.062,.062))(P0@Rr);n4=Noise(seed+6,(.09,.036,.036))(P0@Rr);lump=(.0075*np.maximum(.42-np.abs(n3),-.35)+.0040*np.maximum(.4-np.abs(n4),-.3))*m_*(.15+.85*sst(-.3,.3,N0@B1.T[:,1]))*np.clip(.55+.7*Noise(seed+7,.25)(P0),0,1.3)+(.0060+.0035*(DN>.0)*(m_<.01))*n1+.0032*(np.minimum(np.abs(n2),1.1)-.5);D=lump*np.clip(DN,0,1.15);H=np.zeros(len(P0));edge=Noise(seed+3,.030)(P0)*.17+Noise(seed+4,.014)(P0)*.07
    pr=DN/DN.sum()
    for c in g.choice(len(P0),300,p=pr):   # pats
        n=N0[c];t=T[c]+g.normal(size=3)*.38;t=unit(t-n*(t@n));b=np.cross(n,t)*(1 if g.random()<.5 else -1);la=g.uniform(.035,.095);lb=la*g.uniform(.45,.85);i=np.where((np.abs(P0-P0[c])<la*1.5).all(1))[0];q=P0[i]-P0[c];u,v=q@t/la,q@b/lb;ok=(N0[i]@n>.3);rr=np.sqrt(u*u+v*v)+edge[i];D[i]+=g.uniform(.0025,.0062)*sst(1.,.78,rr)*sst(-.9,.75,v)*ok
        if g.random()<.30:   # hole torn open at the foot of the lip
            u2=u-g.uniform(-.4,.4);w=lb;x=np.hypot(u2*la/g.uniform(.014,.034),(v-1.05)*w/g.uniform(.0065,.0105))+edge[i]*1.6;m=sst(1.15,.45,x)*ok;D[i]-=g.uniform(.006,.011)*m;H[i]=np.maximum(H[i],m*g.uniform(.25,1.))
    for c in g.choice(len(P0),80,p=pr):   # single holes
        a,dd=g.uniform(.007,.013),g.uniform(.005,.010);n=N0[c];t=T[c]+g.normal(size=3)*.35;t=unit(t-n*(t@n));b=np.cross(n,t);i=np.where((np.abs(P0-P0[c])<a*3.4).all(1))[0];q=P0[i]-P0[c];x=np.hypot(q@t/(a*2.2),q@b/a)+edge[i]*1.5;m=sst(1.1,.3,x);D[i]-=dd*m;H[i]=np.maximum(H[i],m*g.uniform(.15,.8))
    M.P=P0+N0*np.clip(D,-.018,.015)[:,None];M.dirty();return H
def mark(M,H):
    """the tears that can be seen one by one in the photo"""
    c=[]
    for L_,k in((LIP,1),(TEAR,0)):
        for l,w,d in L_:
            if not k:m=np.mean(l,0);l=[tuple(m+(np.array(p_)-m)*1.5) for p_ in l];w=w*.8
            p=pix(M,spline(l,26));j=np.where(np.linalg.norm(np.diff(p,axis=0),axis=1)>.05)[0]+1;c+=[(q,w,d,k) for q in np.split(p,j) if len(q)>5]   # cut where a line jumps over a contour
    for p,w,d,k in c:
        n=max(4,int(np.linalg.norm(np.diff(p,axis=0),axis=1).sum()/.012));p=M.onto(spline(p[::3] if k else p[[0,len(p)//2,-1]],n));g=np.random.default_rng(int(d*1e6)+n);j=1+.85*np.interp(np.arange(n),np.linspace(0,n-1,max(3,n//3)),g.uniform(-1,1,max(3,n//3)))
        if k:
            up=np.array([0,0,1.]);M.stroke(p-up*w*.65,w,(d*j).tolist(),'ridge',(.1,.1));M.stroke(p+up*w*.45+g.normal(size=p.shape)*.004,w*.62,(d*.75*j[::-1]).tolist(),'groove',(.1,.1))
        else:
            M.stroke(p,w*1.35,(d*.8*j).tolist(),'groove',(.12,.12));q=spline(p,max(n,6))
            for x in q:H[:]=np.maximum(H,sst(w*1.5,w*.5,np.linalg.norm(M.P-x,axis=1)))
    return H
def back(M):
    """the few big forms of the back in mp048: spine furrow, inner edge and foot of the shoulder blades, edge of the buttocks"""
    T_,Q=B1.tw,B1.pw;f=-B1.T[:,1]
    def st(pts,w,d,k='groove'):
        c=M.cast(spline(np.array(pts),30),f)
        if len(c)<5:return
        c=c[np.r_[True,np.linalg.norm(np.diff(c,axis=0),axis=1)<.10]];M.stroke(c,w,d,k,(.25,.25))
    st([T_(0,-.2,.0),T_(.004,-.2,-.10),T_(-.004,-.2,-.24),Q(0,-.2,.10)],.034,.028)
    for g in(-1,1):
        st([T_(g*.042,-.2,.0),T_(g*.050,-.2,-.07),T_(g*.066,-.2,-.135)],.026,.019);st([T_(g*.066,-.2,-.135),T_(g*.105,-.2,-.150),T_(g*.150,-.2,-.110)],.030,.013);st([T_(g*.085,-.2,-.015),T_(g*.100,-.2,-.085),T_(g*.110,-.2,-.120)],.046,.020,'ridge')
        st([T_(g*.030,-.2,-.16),T_(g*.034,-.2,-.26)],.034,.015,'ridge');st([Q(g*.020,-.2,.045),Q(g*.070,-.2,.070),Q(g*.120,-.2,.030)],.022,.010)
def lines(M):
    fc=lambda x,z:hc+HR@np.array([x,-.12,z])*HS;nf=HR@np.array([0,-1,0]);H=lambda *p:[fc(x/1000,z/1000) for x,z in p]
    def st(pts,w,d,k='groove'):
        c=M.cast(spline(pts,24),nf)
        if len(c)>4:M.stroke(c,w*1.25,d,k)
    for g in(-1,1):
        st(H((g*14,-2),(g*22,5),(g*33,6),(g*45,-2)),.0055,.0035);st(H((g*10,17),(g*28,23),(g*50,17)),.011,.0075,'ridge');st(H((g*15,-8),(g*28,-13),(g*42,-8)),.006,.003,'ridge');st(H((g*17,-36),(g*30,-52),(g*36,-70)),.009,.006)
    st(H((-24,-57),(-8,-53),(0,-58),(8,-53),(24,-57)),.008,.0065,'ridge');st(H((-21,-85),(0,-88),(21,-85)),.008,.0055,'ridge');st(H((-15,-97),(0,-99),(15,-97)),.009,.004)
if __name__=='__main__':
    print('fit joints',{k:np.round(v,2).tolist() for k,v in J.items() if len(v)==3},flush=True)
    M=sculpt(fig,(-1.35,-1.25,.05),(1.0,1.40,3.10),.006);print('fig',len(M.F))
    dH=np.linalg.norm(M.P-hc,axis=1);nh=np.minimum.reduce([dH/(.16*HS)]+[np.linalg.norm(M.P-np.array(c),axis=1)/r_ for c,r_ in((hl,.20),(hR_c,.17),(J['al'],.17),(J['ar'],.17),(B1.pw(0,.09,-.06),.07))]);fr_=sst(.95,1.35,nh)
    M.smooth(7,fr_,keep=False);H=relief(M,11,fr_);H=mark(M,H);M.smooth(1,keep=False)
    back(M);lines(M);clay(M,8,.0007,.032);M.disp(.0004*Noise(77,.040)(M.P)*fr_)
    R=Rock()
    W=rod(BOW,.0245,7)
    G=dict(cav=.85,edge=.55,dark='0b1e20',cs=(.010,.030))
    M.paint('165459',top=('86b4b2',.50),seed=3,var=.12,streak=.25,**G);W.paint('33463c',cav=.5,var=.12,dark='1c2a20',cs=(.02,))
    M.tone('0b1e20',np.clip(H,0,1)*.62);n=Noise(51,.040)(M.P)*.6+Noise(52,.026)(M.P)*.6;pt=sst(-.5,.9,Noise(53,.30)(M.P));M.tone('103031',np.clip(n-.45,0,1)*.62*pt)                       # holes and fine dark speckle
    q=hframe(M.P,hc,HR,HS);fr=q[:,1]>40                                                                    # mouth, nostrils, eye sockets, roots of the hair stay dark
    M.tone('081719',np.clip(sst(1.35,.8,np.hypot(q[:,0]/27,(q[:,2]+73)/5.5))+.8*sst(1.3,.6,np.hypot((np.abs(q[:,0])-11)/7,(q[:,2]+42)/4)),0,1)*fr*.85);M.tone('0b1e20',.5*fr*sst(1.25,.6,np.hypot((np.abs(q[:,0])-31)/21,(q[:,2]-7)/5)))
    M.tone('0d2426',.70*sst(1.25,.75,np.minimum(np.linalg.norm(M.P-hR_c,axis=1)/.20,np.linalg.norm(M.P-(np.array(J['wr'])*.6+np.array(J['er'])*.4),axis=1)/.26)))   # the raised hand and forearm are nearly black
    M.tone('4f8683',.70*fr*sst(1.1,.6,np.hypot((np.abs(q[:,0])-31)/11,(q[:,2]+1)/5.5)));M.tone('081719',.8*fr*sst(1.1,.5,np.hypot((np.abs(q[:,0])-30)/3.6,(q[:,2]+1)/3.6)))   # eyeballs stand light in the dark sockets\n    n=Noise(33,(.11,.11,.4))(M.P);M.tone('6fa9a8',np.clip(n-.35,0,1)*.40*np.clip(M.N[:,2]+.8,0,1))                                                     # pale runs
    M.keep=np.clip(1.7-dH/(.15*HS),0,1)*.95;
    M.keep=np.maximum(M.keep,.75*np.clip(M.lap(H,6)*2.5,0,1))
    for w in(J['wl'],J['wr'],J['al'],J['ar']):M.keep=np.maximum(M.keep,.45*np.clip(1.7-np.linalg.norm(M.P-np.array(w),axis=1)/.24,0,1))
    b=B('hy');b.box(-.30,.30,-1.98,-1.60,0,.05,'m_granp','b')
    a=[np.linalg.norm(np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]),axis=1).sum() for m in(M,W)];nr=len(R.tris()[0]);tot=51600-nr;t=(tot-len(W.F)-8,len(W.F)+8)
    for m,x,y in zip((M,W),a,t):m.share=y/x
    print('rock',nr);save('mon_houyi',[M,W,R],tot,1400,ao=.5,ao_r=.35)
