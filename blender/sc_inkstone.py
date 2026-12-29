"""荷香砚韵 (centenary gift, 2011): a natural slab carved as an ink stone, lotus leaves standing at its left end, two pebbled ripple patches on the water, on rough boulders. Everything is one stone.
Shape from a two-camera solve on mp032 (from the front) and mp033 (from the front right of the leaves): 29 hand-picked points, mean error 2.3 and 1.1 px of 2000; the leaf outlines traced in one photo fall on the other. Coordinates below are in that solve's frame, the whole piece is then x K.
The veins are traced in the photos and thrown through the solved cameras onto the model. Front = the raw brown flank, title on the left end (mp035), a verse on the back (mp034; shown as generic marks only).
blender -b -P blender/sc_inkstone.py [-- draft]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import a_monuments as MO
MO.L=1;K=.92;SH=np.array([.05,-.21,0])
N1=Noise(3,.05);N2=Noise(4,.18);N3=Noise(5,.5);N5=Noise(7,.022);N6=Noise(8,(.30,.30,.09));N7=Noise(9,(.12,.12,.030))
CA=[-.59704,-3.68223,1.63578,.165903,-.227757,.008488,1519.01,1000.,447.78];CB=[.394200,-1.827688,1.364855,-.566428,-.323078,-.018707,1519.01,1000.,563.]   # x,y,z,yaw,pitch,roll,f,cx,cy in px of the 2000 px wide photos
# outline (x,y,z of the rim there) and basin
OUT=[(-1.62,-1.12,.665),(-1.70,-1.02,.67),(-1.95,-.50,.735),(-2.18,.05,.785),(-2.27,.42,.80),(-2.18,.60,.86),(-2.20,.95,.92),(-2.17,1.50,.955),(-2.02,1.95,.965),(-1.6,2.13,.96),(-1.0,2.16,.955),(0,2.12,.945),(.8,2.0,.93),(1.5,1.74,.89),(2.0,1.36,.835),(2.3,.86,.78),(2.44,.30,.73),(2.42,-.30,.69),(2.30,-.62,.665),(2.1,-.74,.662),(1.7,-.80,.660),(.9,-.96,.660),(.2,-1.05,.662),(-.3,-1.08,.662),(-.8,-1.10,.662),(-1.25,-1.12,.663)]
BAS=[(-1.62,-.85),(-1.80,-.62),(-1.85,-.33),(-1.95,.02),(-1.885,.25),(-1.95,.42),(-1.945,.66),(-1.78,.86),(-1.585,.955),(-1.60,1.15),(-1.435,1.25),(-1.45,1.52),(-1.20,1.72),(-.90,1.83),(-.40,1.88),(.25,1.88),(.85,1.84),(1.10,1.78),(1.24,1.42),(1.40,1.20),(1.56,1.24),(1.70,.99),(1.92,.84),(2.15,.62),(2.24,.25),(2.12,-.10),(1.75,-.28),(1.30,-.46),(.85,-.58),(.45,-.74),(.2,-.90),(-.05,-.93),(-.3,-.955),(-.6,-.95),(-.82,-.92),(-1.0,-.80),(-1.13,-.83),(-1.36,-.775),(-1.5,-.79)]
O2=[p[:2] for p in OUT];FLOOR=.635;LIP=.662
_g=np.linspace(-2.8,2.8,141).astype(np.float32);_X,_Y=np.meshgrid(_g,_g,indexing='ij');_q=np.array(OUT);_d=1/((_X[...,None]-_q[:,0])**2+(_Y[...,None]-_q[:,1])**2+.004)**2;RZ=((_d*_q[:,2]).sum(-1)/_d.sum(-1)).astype(np.float32)
def bil(G,x,y,x0,y0,h):
    u=np.clip((x-x0)/h,0,G.shape[0]-1.001);v=np.clip((y-y0)/h,0,G.shape[1]-1.001);i=u.astype(int);j=v.astype(int);u=u-i;v=v-j;return (G[i,j]*(1-u)+G[i+1,j]*u)*(1-v)+(G[i,j+1]*(1-u)+G[i+1,j+1]*u)*v
def rim(x,y):return bil(RZ,x,y,-2.8,-2.8,.04)+.006*np.sin(3.7*x+1)*(y>1)+.007*N3(np.stack([x,y,0*x],1))
yfr=lambda x:np.interp(x,[-1.62,-.8,.2,.9,1.7,2.1,2.3],[-1.12,-1.10,-1.05,-.96,-.80,-.74,-.62])
BOT=lambda x:np.interp(x,[-2.2,-1.2,0,1,2,2.4],[.325,.29,.27,.24,.18,.17])
# ------------------------------------------------------------ the flat leaf: one carved band all round. crest line (x,y, height of the crest, width of the flap folded outward)
C4=[(-0.875,-0.815,0.722,0.084),(-0.82,-0.868,0.736,0.095),(-0.772,-0.875,0.715,0.084),(-0.75,-0.895,0.664,0.084),(-0.722,-0.892,0.7,0.084),(-0.685,-0.882,0.712,0.095),(-0.648,-0.885,0.7,0.084),(-0.622,-0.92,0.662,0.084),(-0.592,-0.92,0.698,0.084),(-0.545,-0.91,0.722,0.123),(-0.492,-0.905,0.729,0.134),(-0.44,-0.91,0.718,0.112),(-0.405,-0.92,0.695,0.084),(-0.385,-0.94,0.662,0.084),(-0.362,-0.925,0.69,0.084),(-0.325,-0.912,0.703,0.095),(-0.29,-0.905,0.692,0.084),(-0.266,-0.925,0.662,0.084),(-0.24,-0.905,0.698,0.084),(-0.198,-0.872,0.715,0.123),(-0.15,-0.87,0.712,0.112),(-0.11,-0.895,0.692,0.084),(-0.082,-0.92,0.664,0.084),(-0.05,-0.91,0.692,0.084),(0,-.915,.690,.045),(.035,-.92,.674,.02),(.075,-.945,.682,.016),(.108,-.925,.684,.016),(.108,-.885,.684,.016),(.075,-.845,.686,.02),(.040,-.800,.690,.03),(.075,-.755,.690,.03),(.125,-.738,.690,.02),(.155,-.710,.694,.016),(.145,-.672,.697,.016),(.095,-.655,.698,.025),(.045,-.665,.698,.03),(.015,-.640,.700,.03),(.035,-.575,.708,.04),(.030,-.525,.706,.03),(-.03,-.560,.700,.03),(-.09,-.590,.704,.03),(-.135,-.575,.716,.03),(-.160,-.520,.730,.02),(-.205,-.500,.722,.02),(-.265,-.545,.722,.03),(-.33,-.515,.700,.03),(-.40,-.505,.700,.03),(-.46,-.545,.690,.02),(-.54,-.560,.702,.03),(-.60,-.520,.716,.03),(-.655,-.540,.716,.03),(-.70,-.600,.690,.02),(-.765,-.635,.706,.03),(-.82,-.665,.716,.03),(-.825,-.735,.690,.02),(-.865,-.765,.700,.04)]
H4=(-.345,-.715)
def flat_leaf():
    h=.005;x=np.arange(-1.02,.30,h);y=np.arange(-1.06,-.38,h);X,Y=np.meshgrid(x,y,indexing='ij');q=np.array(C4);p=spline(q,901,True)[:-1];a=p;b=np.roll(p,-1,0);ed=b-a;x_,y_=X.ravel(),Y.ravel();nt=np.where((p[:,2]<=np.roll(p[:,2],1))&(p[:,2]<np.roll(p[:,2],-1))&(p[:,2]<.668)&(p[:,1]<-.85))[0];al=np.full(len(p),9.)   # al: -1..1 across each folded tongue between two notches
    for i,j in zip(nt[:-1],nt[1:]):al[i:j]=np.linspace(-1,1,j-i)
    al[:nt[0]]=np.linspace(-1.,1,nt[0]);best=np.full(len(x_),9.);AL=np.zeros(len(x_));hc=np.zeros(len(x_));wf=np.zeros(len(x_))
    for i in range(len(a)):
        e=ed[i,:2];t=np.clip(((x_-a[i,0])*e[0]+(y_-a[i,1])*e[1])/max(e@e,1e-12),0,1);d=np.hypot(x_-a[i,0]-e[0]*t,y_-a[i,1]-e[1]*t);k=d<best;best[k]=d[k];hc[k]=a[i,2]+ed[i,2]*t[k];wf[k]=a[i,3]+ed[i,3]*t[k];AL[k]=al[i]
    s=poly2(x_.astype(np.float32),y_.astype(np.float32),[tuple(v) for v in p[::3,:2]]);s=np.sign(s)*best
    r=np.hypot(x_-H4[0],(y_-H4[1])*1.5);dish=.650-.016*np.exp(-((s+.045)/.045)**2)*sst(.674,.70,hc)+.010*np.clip(r/.4,0,1.3)**2+.004*np.cos(7*np.arctan2(y_-H4[1],x_-H4[0]))*np.clip(r/.3,0,1)
    hc=hc+.008*sst(.69,.71,hc)*sst(-.78,-.84,y_);up=np.maximum(hc-dish,0);inner=dish+up*(.92*np.exp(-(np.minimum(s,0)/.011)**2)+.08*np.exp(np.minimum(s,0)/.04))                      # wall rising from the dish to the crest
    t=np.clip(s/wf,0,1);base=np.where((y_<-.80)&(x_<.0),LIP-.006,.60);outer=np.where((wf>.045)|(AL<5),base+(hc-base)*(1-t)**1.45+.0035*np.clip(1-np.abs(np.abs(AL)-.42*(1-t))/.16,0,1)*np.sin(np.pi*np.clip(t*1.15+.05,0,1))*(hc>.69),hc-(hc-base)*sst(0,1,t))                                  # the flap falls over to the lip
    Z=np.where(s<=0,inner,np.where(t<1,outer,0.));Z=Z.reshape(X.shape)
    for _ in range(1):Z2=Z.copy();Z2[1:-1,1:-1]=(Z[1:-1,1:-1]*2+Z[:-2,1:-1]+Z[2:,1:-1]+Z[1:-1,:-2]+Z[1:-1,2:])/6;Z=np.where(Z>.6,np.where(Z2>.6,Z*.5+Z2*.5,Z),0)
    return Z.astype(np.float32),x[0],y[0],h
FL=flat_leaf()
# ------------------------------------------------------------ standing leaves as closed solids -> one level set
VX=.005;LO=np.array([-1.98,-1.02,.56]);HI=np.array([.20,1.30,1.02]);SOL=[]
def solid(P,F):SOL.append((np.array(P,np.float32),np.array(F,np.uint32)))
def loops(R):
    """closed skin through a stack of closed rings (last axis xyz), capped"""
    R=np.array(R);n,m=R.shape[:2];P=R.reshape(-1,3);F=[]
    for i in range(n-1):
        for j in range(m):a,b=i*m+j,i*m+(j+1)%m;F+=[(a,b,b+m),(a,b+m,a+m)]
    P=np.concatenate([P,R[:1].mean(1),R[-1:].mean(1)]);k=n*m
    for j in range(m):F+=[(k,(j+1)%m,j),(k+1,(n-1)*m+j,(n-1)*m+(j+1)%m)]
    solid(P,F)
def fan(node,B,nrm,curl,cv=.03,th=.030,core=.56,n=220,low=.58):
    """leaf spread from its node: B outline (x,y,z), curl = where (0..n share) the edge rolls up, thick stone core below"""
    B=spline(np.array(B,float),n+1,True)[:-1];nd=np.array(node,float);nr=unit(nrm);s=np.arange(n)/n;up=np.zeros(n)
    for c,w,a in curl:up+=a*np.exp(-((((s-c+.5)%1)-.5)/w)**2)
    S=lambda r:nd+(B-nd)*r+nr*((cv*4*r*(1-r)*np.clip(r*3,0,1)+up*max(0,(r-.62)/.38)**2-.014*math.exp(-(r/.10)**2)))[:,None] if np.ndim(up)==1 else 0
    T=[S(r) for r in(.04,.1,.2,.32,.45,.58,.70,.80,.88,.95,1.)];e=T[-1];o=[]
    for r in(1.,.93,.84):q=S(r).copy();q-=nr*th*(.75+.8*(1-r)/.16)*(1 if r<1 else .85);o.append(q)
    c=S(core).copy();c[:,2]=low;d=S(core*.4).copy();d[:,2]=low;loops(T+o+[c,d])
def ridge(ST,th=.034,nv=15,bulge=.022,n=150):
    """the leaf that stands on edge along the front: stations: crest, foot, bulge, depth of the cup where the front edge rolls up"""
    q=spline(np.array([list(a)+list(b)+[c,e] for a,b,c,e in ST],float),n);R=[]
    for k in range(n):
        a,b,w=q[k,:3],q[k,3:6],q[k,6];t=unit(q[min(k+1,n-1),:3]+q[min(k+1,n-1),3:6]-q[max(k-1,0),:3]-q[max(k-1,0),3:6]);d=unit(b-a);o=unit(np.cross(t,d));o=o if o[1]-o[2]*.0<0 or o[2]>.6 else -o;v=np.linspace(0,1,nv)
        e=min(1,min(k,n-1-k)/5+.15);f=[a+(b-a)*x+o*(w*4*x*(1-x)-.012*math.exp(-(x/.12)**2)-q[k,7]*math.exp(-((x-.70)/.15)**2)) for x in v];g=[p-o*th*e*(.7+.6*x) for p,x in zip(f[::-1],v[::-1])];R.append(f+g)
    loops(R)
pick=lambda *i:i
L2=[(-.905,.164,.657),(-1.056,.032,.645),(-1.192,-.014,.674),(-1.235,-.010,.715),(-1.235,.08,.765),(-1.209,.150,.800),(-1.185,.215,.835),(-1.145,.281,.842),(-1.131,.323,.874),(-1.068,.387,.892),(-1.005,.459,.905),(-.985,.500,.918),(-.966,.545,.948),(-.906,.592,.948),(-.847,.607,.930),(-.800,.575,.885),(-.748,.566,.858),(-.66,.605,.848),(-.60,.59,.818),(-.50,.55,.755),(-.405,.47,.705),(-.33,.425,.690),(-.24,.40,.690),(-.232,.33,.682),(-.285,.26,.675),(-.39,.25,.665),(-.52,.27,.655),(-.70,.17,.65)]
fan((-.881,.20,.688),L2,(.42,-.58,.75),[(.269, .013, .05), (.373, .013, .05), (.491, .015, .05), (.213, .03, -.022), (.321, .02, -.02), (.421, .02, -.018), (.596, .03, .026), (.709, .03, .022), (.125, .03, -.02)],cv=.040,th=.034)
L3=[(-.478,-.262,.618),(-.60,-.215,.625),(-.735,-.145,.650),(-.803,-.075,.700),(-.745,-.072,.742),(-.675,-.080,.756),(-.627,-.063,.797),(-.561,-.082,.795),(-.499,-.097,.808),(-.455,-.113,.804),(-.424,-.140,.780),(-.400,-.170,.752),(-.36,-.178,.757),(-.318,-.195,.752),(-.271,-.238,.722),(-.235,-.276,.694),(-.188,-.298,.688),(-.132,-.325,.678),(-.128,-.352,.655),(-.181,-.362,.630),(-.252,-.340,.622),(-.364,-.315,.605)]
fan((-.478,-.248,.640),L3,(-.12,-.72,.68),[(.27,.016,.034),(.40,.03,-.014),(.545,.014,.044),(.72,.03,.024),(.62,.03,-.020)],cv=.030,th=.030)
L1=[((-1.850,-.600,.780),(-1.835,-.645,.765),.0,0),((-1.845,-.520,.800),(-1.775,-.700,.744),.006,.018),((-1.815,-.460,.808),(-1.715,-.725,.740),.010,.036),((-1.775,-.435,.818),(-1.680,-.712,.722),.012,.006),((-1.735,-.385,.815),(-1.632,-.715,.735),.012,.040),((-1.700,-.335,.836),(-1.592,-.675,.700),.014,.018),((-1.640,-.375,.822),(-1.560,-.610,.590),.022,0),((-1.590,-.420,.800),(-1.520,-.590,.590),.028,0),((-1.50,-.450,.812),(-1.44,-.575,.590),.034,0),((-1.40,-.475,.812),(-1.37,-.560,.590),.030,0),((-1.31,-.485,.818),(-1.30,-.560,.590),.032,0),((-1.215,-.495,.822),(-1.21,-.590,.590),.036,0),((-1.135,-.490,.800),(-1.13,-.600,.590),.030,0),((-1.085,-.530,.756),(-1.09,-.605,.590),.018,0),((-1.045,-.565,.752),(-1.05,-.610,.590),.018,0),((-.98,-.560,.768),(-1.00,-.625,.590),.026,0),((-.905,-.545,.770),(-.93,-.635,.590),.030,0),((-.855,-.500,.742),(-.87,-.605,.590),.024,0),((-.82,-.450,.705),(-.82,-.530,.600),.012,0),((-.775,-.385,.672),(-.78,-.425,.600),.0,0)]
ridge(L1)
def level():
    G=None;n=np.ceil((HI-LO)/VX).astype(int)
    for P,F in SOL:
        T=openvdb.createLinearTransform(VX);g=openvdb.FloatGrid.createLevelSetFromPolygons((P-LO).astype(np.float32),triangles=F,transform=T,exBandWidth=5.,inBandWidth=5.);A_=np.empty(n,np.float32);g.copyToArray(A_);G=A_ if G is None else smin(G,A_,.010)
    return G
LV=level();print('leaves',len(SOL),round(time.time()-t0,1),'s',flush=True)
def tril(P):
    q=(P-LO.astype(np.float32))/VX;o=np.maximum(np.maximum(-q,q-(np.array(LV.shape)-1.01)),0).max(1);q=np.clip(q,0,np.array(LV.shape)-1.01);i=q.astype(int);f_=q-i;r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):r=r+LV[i[:,0]+a,i[:,1]+b,i[:,2]+c]*(f_[:,0] if a else 1-f_[:,0])*(f_[:,1] if b else 1-f_[:,1])*(f_[:,2] if c else 1-f_[:,2])
    return r+o*VX
SW=[(.29,1.17,.205,.185,3),(.75,1.24,.19,.15,4)]
def pebbles():
    C=[];r=np.random.default_rng(4)
    for cx,cy,a,c,sd in SW:
        for v in(-.42,-.14,.14,.42):
            for u in np.arange(-.55,.6,.27):
                u2=u+(.13 if v in(-.14,.42) else 0)+r.normal(0,.03)
                if (u2*1.35)**2+(v*1.5)**2<.72:C.append((cx+u2*a,cy+v*c+r.normal(0,.003),a*r.uniform(.17,.215),c*r.uniform(.15,.19),r.uniform(-25,10)))
    return C
PB_=pebbles()
def ripples(x,y):
    w=np.zeros(len(x),np.float32)
    for cx,cy,a,c,sd in SW:
        q=np.hypot((x-cx)/a,(y-cy)/c)*(1+.05*np.sin(3*np.arctan2(y-cy,x-cx)+sd));w+=.017*np.exp(-((q-1.0)/.075)**2)+.015*np.exp(-((q-.80)/.065)**2)-.010*sst(.74,.62,q)-.006*np.exp(-((q-.90)/.04)**2)
    for cx,cy,a,c,t in PB_:
        ca,sa=math.cos(rad(t)),math.sin(rad(t));u=((x-cx)*ca+(y-cy)*sa)/a;v=(-(x-cx)*sa+(y-cy)*ca)/c;w=np.maximum(w,.040*np.sqrt(np.clip(1-u*u-v*v,0,1))-.010)
    return w
def slab(P):
    x,y,z=P.T;o=poly2(x,y,O2);rm=rim(x,y);front=sst(.34,.16,y-yfr(x))*sst(-1.74,-1.62,x);bot=BOT(x)+.008*N3(P)*(1-.4*front)+.005*N2(P)*(1-.5*front)+.03*sst(.8,1.8,y)
    # the split front: one nearly flat plane with a crisp edge under the smooth lip; low ledges and chisel bites
    under=sst(.002,-.004,z-(rm-.050-.006*N3(P*A(1,1,0)+2.)))
    rag=front*under*(.014+.003*N3(P)+.0016*N6(P)+.0008*N2(P*A(1,1,1.8))+.0009*N1(P)+.0013*N7(P)+.005*sst(-.003,.003,z-(.47+.05*N3(P*A(.7,1,0)))))
    o2=o+rag+(1-front)*.0010*N6(P)+(.040-.020*front)*sst(.09,0,z-bot)*np.clip(.5+.35*N2(P)+.4*N3(P),0,1)
    d=smax(o2,z-rm,.013-.004*front);d=smax(d,(bot-z)*.9,.025)
    b=poly2(x,y,BAS)-.03*sst(.16,.02,np.hypot(x+1.93,y-.42)*.4)*sst(.78,.68,z);fl=FLOOR+.022*sst(1.7,2.35,x)-.012*sst(-.5,-.62,y)*sst(-.95,-1.05,x);d=smax(d,-smax(b,fl-z,.012+.05*sst(.3,1.0,x)*sst(.3,-.2,y)),.016)
    if P[:,2].max()>.56:
        d=np.minimum(d,np.where(b<-.02,(z-fl-ripples(x,y))*.8,9))
        m=(x>FL[1]+.01)&(x<.28)&(y<-.40)&(y>-1.05)
        if m.any():h=bil(FL[0],x[m],y[m],FL[1],FL[2],FL[3]);h=np.where(h>.6,h,.4);e=(z[m]-h);d[m]=np.minimum(d[m],e*np.where(np.abs(e)<.02,.62,.8))
    return d+.00025*N5(P)
def lotus(P):
    d=slab(P);l=tril(P)
    pods=un([limb(P,(-.728,.965,.832),(-.775,.850,.715),(.076,.082)),limb(P,(-.590,.960,.795),(-.665,.835,.705),(.074,.066))],.008);l=smin(l,pods,.010)
    l=smin(l,un([ell(P,(-.44,.755,.735),(.125,.075,.030),Rz(-10)@Rx(-22)),limb(P,(-.60,.72,.60),(-.56,.72,.72),(.07,.04))],.02),.012)
    l=smin(l,smin(ell(P,(-1.525,-.080,.720),(.085,.085,.085)),ell(P,(-1.405,-.030,.675),(.130,.072,.066),Rz(-10)),.008),.010)
    st=[chain(P,[(-.865,.140,.650),(-.812,.03,.660),(-.795,-.10,.655),(-.835,-.20,.645),(-.92,-.30,.632)],(.040,.043,.046,.045,.040),.02),limb(P,(-.60,-.20,.655),(-.68,-.41,.632),(.040,.038)),limb(P,(-.46,-.27,.635),(-.53,-.44,.632),(.034,.036))]+[limb(P,a,b,(.034,.028)) for a,b in(((-1.42,-.60,.635),(-1.56,-.77,.622)),((-1.27,-.57,.635),(-1.38,-.77,.622)),((-1.04,-.62,.635),(-1.20,-.76,.620)))]
    l=smin(l,un(st,.01),.012);l=smin(l,ell(P,(*H4,.650),(.036,.029,.013)),.006)
    return smin(d,l,.012)
def drop(m,bad):
    """take away triangles nobody can see"""
    F=m.F[~bad[m.F].all(1)];u=np.unique(F);n=np.zeros(len(m.P),int);n[u]=np.arange(len(u));q=Mesh(m.P[u],n[F]);q.C=None if m.C is None else m.C[u];return q
BX=(-1.93,.20,-1.16,1.08)
M=sculpt(slab,(-2.40,-1.22,.10),(2.55,2.28,1.04),.0110);Q=sculpt(lotus,(BX[0]-.05,BX[2]-.02,.56),(BX[1]+.05,BX[3]+.05,1.03),.0062,biggest=False)
def planes(m,idx,n,k,sc,seed,cap):
    """split faces: pull the skin toward the tangent planes of n seeds"""
    r_=np.random.default_rng(seed);j=r_.choice(idx,n,replace=False);N_=m.lap(m.N,20,.6)[j];N_=N_+r_.normal(0,.05,N_.shape);N_/=np.linalg.norm(N_,axis=1,keepdims=True);kd=KDTree(n);sc=np.array(sc)
    for i,p in enumerate(m.P[j]):kd.insert(V(p*sc),i)
    kd.balance();a=np.array([kd.find(V(p*sc))[1] for p in m.P[idx]]);o=np.einsum('ij,ij->i',m.P[idx]-m.P[j][a],N_[a]);m.P[idx]-=N_[a]*(np.clip(o,-cap,cap)*k)[:,None];m.dirty()
x,y,z=M.P.T;fr_=sst(.30,.18,y-yfr(x))*sst(-1.74,-1.64,x);raw=(fr_>.6)&(z<rim(x,y)-.075)&(M.N[:,2]<.6);low=(z<BOT(x)+.07)&~raw;planes(M,np.where(low)[0],70,.7,(1,1,1),6,.012)
# split lines running down the front face, as in mp032
rg=np.random.default_rng(2)
for x0,z0,dx,dz in((-1.05,.57,.16,-.10),(-.62,.60,.05,-.17),(-.55,.50,.20,-.05),(.18,.58,-.05,-.20),(.62,.55,.26,-.07),(1.15,.54,-.06,-.18),(-1.42,.44,.24,.02),(.95,.42,.30,-.02)):
    t=np.linspace(0,1,7);p=np.c_[x0+dx*t+rg.normal(0,.008,7),0*t-3,z0+dz*t+rg.normal(0,.008,7)];q=M.cast(p,(0,-1,0));M.stroke(q,.009,.009,'cut') if len(q)>2 else 0
# ------------------------------------------------------------ colour
def colour(m,seed):
    m.paint('6a6d6e',cav=.72,edge=.16,var=.07,dark='1d2024',cs=(.010,.030),seed=3);x,y,z=m.P.T;rm=rim(x,y);n2=Noise(21,.30)(m.P);n1=Noise(22,.07)(m.P);nb=Noise(23,(.6,.6,.016))(m.P);nc=Noise(24,(.45,.45,.030))(m.P);top=np.clip(m.N[:,2],0,1);FLc=(np.abs(z-FLOOR)<.03)*(top>.9)*sst(-.03,-.10,poly2(x,y,BAS))   # the water: one even tone
    m.tone('86857f',np.clip(top*(.70+.20*n2)*(1-FLc)+.88*FLc,0,.9));fr=sst(.30,.18,y-yfr(x))*sst(-1.74,-1.66,x)*sst(-.046,-.052,z-rm-.006*Noise(5,.5)(m.P*A(1,1,0)+2.))*(m.N[:,2]<.8)
    side=(np.abs(m.N[:,2])<.6)*(1-fr)*(poly2(x,y,BAS)>.05)*(z<rm-.02);m.tone('4d5760',np.clip(side*.88,0,1));m.tone('6c6d63',side*np.clip(nb*.4-.15,0,.30));m.tone('4b5560',side*np.clip(-nc*.5-.05,0,.40))
    lipm=sst(.32,.20,y-yfr(x))*(1-fr)*(y<-.55);m.tone('4f5861',np.clip(lipm*(.62+.3*n2),0,.85));m.tone('8a8f92',np.clip(lipm*(n1*.7-.35)*top,0,.4))
    m.tone('665d50',np.clip(fr*(.95+.05*n1),0,1));m.tone('7d7262',np.clip(fr*(n2*.5+.15),0,.6));m.tone('4b4136',np.clip(fr*(n1*.6-.38),0,.5));m.tone('55575a',np.clip(fr*(Noise(31,(.5,.5,.10))(m.P)*.8-.55),0,.45))
    lo=sst(.09,.015,z-BOT(x)-.03*(y>1)-.02*n2)*(1-fr);m.tone('6a563c',np.clip(lo*(.55+.6*n1),0,.85))
M.smooth(1);colour(M,3);colour(Q,13)
x,y,z=M.P.T;e=.014;ins=(x>BX[0]+e)&(x<BX[1]-e)&(y>BX[2]+e)&(y<BX[3]-e)&(z>.602);M=drop(M,ins);M=drop(M,(M.N[:,2]<-.6)&(M.P[:,2]<.36))
x,y,z=Q.P.T;wl=((x<BX[0]+.002)|(x>BX[1]-.002)|(y<BX[2]+.002)|(y>BX[3]-.002)|(z<.598));Q=drop(Q,wl);Q=drop(Q,(Q.N[:,2]<-.55))
# ------------------------------------------------------------ boulders
def bl(P):
    q=P+.018*np.stack([N2(P),N2(P+3.),N2(P+7.)],1);d=un([rbox(q,(-1.00,-.86,.08),(.30,.32,.19),.08,Rz(8)),rbox(q,(1.72,-.62,.03),(.50,.32,.17),.11,Rz(10)),rbox(q,(-1.35,1.30,.10),(.46,.40,.24),.09,Rz(-20)),rbox(q,(1.0,1.45,.08),(.50,.34,.22),.09,Rz(-14))],.02);return smax(d+.003*N1(P)+.008*N2(P),-P[:,2]-.02,.01)
B_=sculpt(bl,(-1.95,-1.35,-.03),(2.4,1.95,.42),.014,biggest=False);B_.paint('6a5b49',cav=.5,edge=.12,var=.18,dark='30281f',seed=9,foot=('5b4f38',.10));B_.tone('77746c',np.clip(Noise(33,.3)(B_.P)*.7,0,.7));B_=drop(B_,B_.P[:,2]<-.012)
# ------------------------------------------------------------ veins traced in the photos (px), thrown through the solved cameras
x,y,z=Q.P.T;FLT=(np.abs(z-FLOOR)<.006)&(Q.N[:,2]>.97);Q.keep=np.where(FLT,0,np.where(np.hypot((x-.29)/.2,(y-1.17)/.18)<1.2,.9,.45));Q.keep=np.maximum(Q.keep,.75*sst(.05,.0,poly2(x,y,[c[:2] for c in C4]))*(y<-.80)*(np.abs(Q.N[:,2])<.93))
NQ=25000;_p,_f=reduce_(Q.P,Q.F,NQ,Q.keep);QT=BVHTree.FromPolygons(_p.tolist(),_f.tolist());import sckit as _sk;_r0=_sk.reduce_;_n0=len(Q.F);_sk.reduce_=lambda P,F,n,keep=None:((_p+SH)*K,_f) if len(F)==_n0 and n>9000 else _r0(P,F,n,keep)   # save() must keep exactly the mesh the veins lie on
b=kit.B('t')
def rays(c,q):
    yw,p,r=c[3:6];R=np.array([math.cos(yw),-math.sin(yw),0]);F0=np.array([math.sin(yw),math.cos(yw),0]);U0=np.array([0,0,1.]);F=F0*math.cos(p)+U0*math.sin(p);U=U0*math.cos(p)-F0*math.sin(p);R,U=R*math.cos(r)+U*math.sin(r),U*math.cos(r)-R*math.sin(r)
    return [unit(F+(a-c[7])/c[6]*R-(e_-c[8])/c[6]*U) for a,e_ in q]
def vein(q,w=.0048,off=(120,280),c=CB,h=.62,mat='vn'):
    q=np.array(q,float)+off;L_=np.linalg.norm(np.diff(q,axis=0),axis=1).sum();q=spline(q,max(4,int(L_/16)));H=[QT.ray_cast(V(c[:3]),V(d)) for d in rays(c,q)];H=[(np.array(a),np.array(n_)) if a is not None else None for a,n_,_,_ in H];o=[]
    for k,s in enumerate(H):
        if s is None:o.append(None);continue
        nb=[H[j] for j in(k-1,k+1) if 0<=j<len(H) and H[j] is not None]
        if not nb:o.append(None);continue
        t=unit(H[min(k+1,len(H)-1)][0]-H[max(k-1,0)][0]) if H[min(k+1,len(H)-1)] is not None and H[max(k-1,0)] is not None else unit(nb[0][0]-s[0]);N_=s[1] if s[1]@(np.array(c[:3])-s[0])>0 else -s[1];sd_=unit(np.cross(N_,t));u=w*(1-.45*k/len(H));o.append((s[0]-sd_*u+N_*.0005,s[0]+N_*(u*h+.0008),s[0]+sd_*u+N_*.0005,N_))
    for A0,B0 in zip(o,o[1:]):
        if A0 is None or B0 is None or np.linalg.norm(A0[1]-B0[1])>.09:continue
        for i_ in(0,1):q=[A0[i_],A0[i_+1],B0[i_+1],B0[i_]];nn=np.cross(q[1]-q[0],q[2]-q[0]);q=q if nn@A0[3]>0 else q[::-1];MO.tri(b,q,[(0,1,2),(0,2,3)],mat,False)
for q in([(880,200),(893,195),(918,140),(940,80),(950,24)],[(945,62),(985,45),(1015,32)],[(868,200),(822,160),(818,120),(805,72)],[(826,166),(790,138),(745,118)],[(850,222),(750,222),(712,205),(695,150)],[(900,198),(950,165),(1010,138),(1070,98)],[(748,222),(700,215),(668,206)],
 [(258,214),(276,235),(292,248),(296,275),(312,302)],[(322,206),(308,230),(292,248)],[(390,212),(382,240),(370,262)],[(442,230),(400,245),(370,262),(350,295),(348,320)],[(505,292),(502,320),(495,348)],[(560,312),(525,335),(495,348),(480,380),(466,394)],[(402,306),(388,335),(368,345)],[(180,252),(215,285),(282,322)],[(118,186),(140,215),(168,245)],[(238,166),(243,190),(250,215)],[(102,240),(110,270),(116,300)]):vein(q)
for q in([(188,155),(160,120),(130,75),(110,25)],[(192,155),(228,118),(262,78)],[(196,160),(260,140),(338,122)],[(290,112),(308,98),(326,84)],[(202,165),(280,166),(356,168)],[(143,98),(128,60),(140,12)],[(215,130),(222,60),(206,5)],[(330,168),(380,186),(424,206)]):vein(q,off=(900,500))
for q in([(15,738),(70,650)],[(20,730),(90,676),(190,632)],[(170,745),(260,750),(350,772)],[(70,592),(135,560)]):vein(q,off=(1000,-250))
for q in([(838,518),(770,500),(650,485),(530,462)],[(845,508),(790,470),(745,440),(742,408)],[(850,505),(845,480),(858,452)],[(880,505),(910,490),(940,478)],[(890,515),(980,512),(1080,540)],[(890,538),(1000,580),(1100,640),(1190,678)],[(875,540),(890,580),(912,613)],[(850,543),(815,580),(810,618)],[(838,535),(780,565),(728,612)],[(832,528),(770,535),(715,550)]):vein(q,.0034)
for q in([(545,590),(545,565),(552,545)],[(592,596),(585,562),(598,534)],[(592,596),(618,575),(642,560)],[(752,655),(742,635),(737,620)],[(752,655),(765,635),(780,622)],[(895,668),(888,645),(880,626)],[(895,668),(915,640),(930,620)]):vein(q,.0050)
for q in([(300,487),(306,512),(314,536)],[(314,536),(328,515),(346,500)],[(458,470),(460,448),(465,428)]):vein(q,.0050,off=(900,500))
# ------------------------------------------------------------ title in seal script on the left end, traced from mp035
tr=BVHTree.FromPolygons(M.P.tolist(),M.F.tolist());PA,PB=np.array([-2.27,.42]),np.array([-1.70,-1.02]);tv=unit(PB-PA);nv=np.array([tv[1],-tv[0]]);nv=nv if nv[0]<0 else -nv
miss=[0]
def lay(frm,to,lift):
    h=tr.ray_cast(V(frm),V(to),1.9 if to[1]==-1. else .62);miss[0]+=h[0] is None;return None if h[0] is None else np.array(h[0])-np.array(to)*lift
def ribbon_(pts,w,mat,lift,at,to,off=(0,0),dn=2.2):
    p=spline(np.array(pts,float),max(3,int(len(pts)*dn)) if len(pts)>2 else 2);t=np.gradient(p,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None];n=np.c_[-t[:,1],t[:,0]];L_=[lay(at(*(a+w*k+np.array(off))),to,lift) for a,k in zip(p,n)];R_=[lay(at(*(a-w*k+np.array(off))),to,lift) for a,k in zip(p,n)]
    for i in range(len(p)-1):
        q=[L_[i],R_[i],R_[i+1],L_[i+1]]
        if any(v is None for v in q) or np.ptp(np.array(q),0).max()>.25:continue
        nn=np.cross(q[1]-q[0],q[2]-q[0]);q=q if nn@np.array(to)<0 else q[::-1];MO.tri(b,q,[(0,1,2),(0,2,3)],mat,False)
UT=.00073;atL=lambda u,v:(*(PA+tv*(.17+UT*u)+nv*.5),.700-UT*v);toL=(-nv[0],-nv[1],0.)
TT=[[(35,15),(38,38),(58,47),(80,38),(84,12)],[(60,10),(60,66)],[(100,15),(103,40),(124,48),(148,38),(152,12)],[(125,10),(125,84)],[(40,82),(42,130),(34,190),(32,245)],[(42,82),(66,100),(62,160),(66,230),(80,280)],[(88,94),(160,94)],[(90,120),(88,150),(94,176),(106,184),(118,176),(124,150),(122,122)],[(90,143),(123,143)],[(146,96),(140,190),(108,225),(120,255),(163,297)],
 [(268,78),(285,45),(330,27),(356,42),(352,64),(320,64),(294,42)],[(300,50),(350,74),(400,66),(418,45)],[(357,42),(357,212)],[(272,138),(310,102),(357,92),(400,108),(438,148)],[(276,275),(290,200),(310,145),(356,118),(400,145),(420,220),(438,284)],[(340,142),(306,176)],[(338,178),(303,198)],[(371,144),(400,174)],[(371,178),(408,204)],[(322,212),(325,275),(355,305),(385,285),(392,214),(322,212)],[(335,255),(378,255)],
 [(565,36),(636,36)],[(576,38),(574,110),(566,170),(556,212)],[(595,80),(592,125),(604,152),(622,156),(636,140),(638,82)],[(594,104),(638,104)],[(660,24),(657,100),(672,138),(700,146),(718,120),(724,26)],[(660,34),(724,34)],[(660,68),(722,68)],[(658,104),(720,104)],[(686,146),(676,180),(640,215),(620,272)],[(672,180),(712,184),(716,206),(692,250),(745,325)],
 [(890,38),(962,40)],[(874,70),(968,70)],[(892,72),(895,104),(920,116),(945,104),(948,72)],[(920,116),(922,196)],[(880,130),(890,152),(924,160),(955,148),(964,130)],[(890,186),(888,280),(910,302),(938,298),(950,275),(948,202),(890,202)],[(890,242),(948,242)],[(984,38),(990,76),(1015,90),(1040,78),(1048,40),(984,42)],[(976,110),(975,214),(1000,238),(1030,236),(1046,210),(1048,112)],[(976,122),(1048,122)],[(976,160),(1047,160)],[(976,200),(1046,200)],[(1000,238),(985,290),(964,338)],[(1025,238),(1034,290),(1050,340)]]
def level_row():
    """the four characters on one line and of one height (they are a little uneven in the photo's perspective)"""
    o=[];g=[[s for s in TT if a<=s[0][0]<c] for a,c in((0,230),(230,500),(500,800),(800,1200))]
    for G in g:
        v=np.array([p[1] for s in G for p in s]);k=300/np.ptp(v);o+=[[(p[0],8+(p[1]-v.min())*k) for p in s] for s in G]
    return o
for s in level_row():ribbon_(s,6.6,'cd',.0012,atL,toL,(-2.2,-2.0));ribbon_(s,4.0,'cl',.0022,atL,toL)
rm_=np.random.default_rng(8)
def cur(cx,cy,h,at,to,w,m,k=.42,n=(3,5)):   # a generic brush mark: dots, bars and hooks in one square; not writing
    x0,y0=cx,cy;S_=[]
    for i in range(rm_.integers(*n)):
        kd=rm_.integers(0,4);a=rm_.uniform(-.36,.10);v=-.42+.84*(i+.5)/n[1]+rm_.normal(0,.06)
        S_.append([(a,v),(a+.25,v-.05),(a+rm_.uniform(.4,.6),v-.09)] if kd<2 else [(a+.25,v-.22),(a+.18,v),(a-.02,v+.26)] if kd==2 else [(a+.1,v-.2),(a+.16,v+.12),(a+.36,v+.22),(a+.46,v+.10)])
    S_.append([(rm_.uniform(-.1,.12),-.5),(rm_.uniform(-.08,.08),0),(rm_.uniform(-.2,.2),.5)])
    for s in S_:ribbon_([(x0+p[0]*h*k*2,y0+p[1]*h) for p in s],w*rm_.uniform(.6,1.25),m,.0010,at,to,dn=1.7)
for i in range(12):cur(330+i*48,405,42,atL,toL,1.7,'cl',.40,(2,4))
ribbon_([(935,384),(935,428)],20,'cl',.002,atL,toL)
# back: 14 marks in two groups of seven, signature and seal below; ochre (mp034: band 1/3 of the face high, 87 % of its length)
UB=.0028
def back(u,v):return (1.62-u*UB,2.9,.930-(v-55)*UB)
for i in range(14):cur(92+i*68+(30 if i>6 else 0),131,69,back,(0,-1.,0),2.1,'co',.42,(4,7))
for i in range(6):cur(680+i*37,220,38,back,(0,-1.,0),1.5,'cl',.42,(2,4))
ribbon_([(927,212),(927,234)],11,'se',.0008,back,(0,-1.,0))
for at,to,U0,U1,V0,V1,n,k in((atL,toL,-230,1900,-40,480,240,.8),(back,(0,-1.,0),-90,1250,60,266,250,.27)):   # bedding: dense thin ochre seams
    for _ in range(n):
        u=rm_.uniform(U0,U1);l=rm_.uniform(90,420)*k;v=rm_.uniform(V0,V1);ribbon_([(u,v),(u+l*.5,v+rm_.normal(0,5)*k),(u+l,v+rm_.normal(0,5)*k)],rm_.uniform(.6,2.0)*(.35 if k<.5 else .9),rm_.choice(['se','s2','s3']),.0008,at,to,dn=1.)
HT=Hard(b,dict(se='7d6d43',s2='6f6e60',s3='4e5861',vn='74746f',cd='2b2f33',cl='9c7f4a',co='a37335'),cut=.3)
for m in(M,Q,B_):m.P=(m.P+SH)*K;m.dirty();m.__dict__.pop('_kd',None)
HT.b.v=[tuple((np.array(p)+SH)*K) for p in HT.b.v]
x,y,z=(M.P/K-SH).T;M.keep=np.clip(sum(1.*(np.hypot((x-c[0])/c[2],(y-c[1])/c[3])<1.15) for c in SW),0,1)*.9*(z>.6)
M.keep=np.maximum(M.keep,sst(.30,.18,y-yfr(x))*sst(-1.74,-1.64,x)*(z<rim(x,y)-.03)*(z>BOT(x)+.01)*.55)
M.keep=np.maximum(M.keep,.34*(np.abs(M.N[:,2])<.75)*((y>1.2)|(x<-1.6))*(poly2(x,y,BAS)>.05))
ar=lambda m:np.linalg.norm(np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]),axis=1).sum()
NT=len(HT.tris()[0]);TOTAL=47400;W=[(Q,NQ),(B_,2600),(M,TOTAL-NT-27600)];print('carving',NT,'missed',miss,'body',TOTAL-NT-27600)
for m,n in W:m.share=n/ar(m)
save('mon_inkstone',[M,Q,B_,HT],near=sum(n for _,n in W),far_=1500,ao=.5)
