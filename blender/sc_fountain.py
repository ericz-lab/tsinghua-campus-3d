"""Fountain given by the class of 1919 (mon_fountain1919): regular pentagon basin with five urn bowls, square pedestal, column with a ring of 16 jets.
All sizes solved from five photographs of the same day (front 養源, left 己未級立, back I SERVE, right CLASS 1919), see research/sc_ren_fountain.md. FRONT = -y (養源). Origin = axis of the column, the pentagon's middle lies .26 m in front of it.
Run: blender -b -P blender/sc_fountain.py"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sc_ren import *
import sc_ren as R_,a_monuments as MO
MO.FONT['li']=MO._font(MO._AS+'Libian.ttc',MO._SUP+'Songti.ttc')
CY=-.264;AI=1.745;T36=math.tan(math.pi/5);CH=.26;Z=.495   # pentagon middle, inner apothem, chamfer cut along each side, top of the rim
WALL=[(2.098,-.05),(2.098,.030),(2.066,.040),(2.066,.322),(2.082,.338),(2.112,.362),(2.116,.368),(2.116,.483),(2.1135,.4905),(2.106,.495)]   # outer apothem, z
JO=1.245   # half length of the long slabs = place of the joints
MARB='#7c8589';DIE='#7b8082';COL='#c8cac0'
def side(k):return math.radians(-90+72*k)
def loc(k,x,o):
    """point of side k: x along the side (left to right seen from outside), o distance from the middle"""
    a=side(k);n=nr((math.cos(a),math.sin(a)));t=nr((-n[1],n[0]));return nr((0,CY))+n*o+t*x
def stone(P,s,base=MARB,seed=1,fine=None,**k):
    if fine:P,N=remesh(P,fine,s,s,.30 if len(P)>150 else -9.)
    else:P,N=flat(P,s)
    return P,N,paint(P,N,base,.08,.075,seed,**k)
def chips(edges,seed,n,r=(.012,.030)):
    """small ellipsoids along given arrises, taken away from the stone: broken edges"""
    g=np.random.default_rng(seed);out=[]
    for i in range(n):
        a,b=edges[g.integers(len(edges))];c=nr(a)+(nr(b)-nr(a))*g.uniform(.04,.96);m=bmesh.new();bmesh.ops.create_icosphere(m,subdivisions=1,radius=1);P=bm_tris(m);out.append(P*(nr((g.uniform(*r),g.uniform(*r),g.uniform(*r)*.7)))@Rz(g.uniform(0,360)).T.astype(float)+c)
    return out
def fbm(p,seed,w=(.42,.16,.06)):return .62*(.52*Noise(seed,w[0])(p)+.36*Noise(seed+1,w[1])(p)+.45*Noise(seed+2,w[2])(p))
def spk(p):return (np.round(p*500).astype(np.int64)@nr([73856093,19349663,83492791]))%997/997.-.5
def fine(P,seed=1):
    """the ren stone's speckle for any soup: every corner unlike its neighbours, no blotches"""
    _,iv=np.unique(np.round(P.reshape(-1,3)*2000).astype(np.int64),axis=0,return_inverse=True);iv=iv.ravel();return grain(iv.max()+1,iv.reshape(-1,3),seed)[iv]
def mix(c,h,w):w=np.clip(w,0,1)[:,None];return c*(1-w)+(lin(h) if isinstance(h,str) else h)*w
def worn(q,seed,a=.4,v=1.):
    """colour only: cloudy grey patches, thin rain runs on upright faces, dirt in the grain"""
    P,N,C=q;p=P.reshape(-1,3);n=N.reshape(-1,3);c=C.reshape(-1,3);up=np.clip(1-np.abs(n[:,2])*1.3,0,1);G=fine(P,seed);f=.55*fbm(p,seed+300,(.30,.11,.05))+.30*G;r=Noise(seed+310,(.055,.055,.8),14)(p)*.7+Noise(seed+311,(.16,.16,.35))(p)*.5
    c=c*(1+v*(.06*f+.08*G))[:,None];c=mix(c,'#c3c6c4',sst(.0,.7,f)*.16*v);c=mix(c,'#55564f',sst(.45,1.5,r*.8+.8*f)*up*a*.5);c=mix(c,'#5f5e57',sst(.0,.7,-f)*a*.40*v);return P,N,np.clip(c,0,1).reshape(P.shape)
def pecked(P,N,seed):
    """surface left by the point chisel on the bowls: 1.5 mm up and down, normals leaning with it"""
    p=P.reshape(-1,3);n=N.reshape(-1,3);k=np.round(p*2000).astype(np.int64);r=lambda i:((k@nr([73856093+i*7919,19349663,83492791]))%1009)/1009.-.5;h=(p[:,2]>.70)&(np.abs(n).max(1)<.9999);d=np.stack([r(1),r(2),r(3)],1);m=n+d*(.09*h)[:,None];m/=np.linalg.norm(m,axis=1)[:,None];return (p+n*(r(4)*.0020*h)[:,None]).reshape(P.shape),m.reshape(N.shape)
def lichen(q,k,a):
    """stains by colour only, the planes stay plane. Upright: grey clouds, runs, a dark band under the coping, black growth along its upper edge, wet band with a ragged top at the foot of the inner wall. Top: lichen patches; between the two right-hand bowls (side 2) nearly black over more than half"""
    P,N,C=q;p=P.reshape(-1,3);n=N.reshape(-1,3);C=worn(q,k+90,.40)[2].reshape(-1,3);G=fine(P,k);f=.85*fbm(p,k+95,(.55,.20,.10))+.30*G;g=Noise(k+97,(.07,.07,.6),14)(p);s=spk(p);z=p[:,2];rad_o=np.max([(p[:,:2]-(0,CY))@nr((math.cos(side(i)),math.sin(side(i)))) for i in range(5)],0);up=np.abs(n[:,2])<.6;out=up&(rad_o>2.0);inn=up&~out;tp=n[:,2]>.6
    w=np.zeros(len(p));w[out]=(sst(.37,.485,z+.045*g+.03*f)*(.95*a)+np.exp(-((z-.315)/.028)**2)*(.26+.12*g+.2*f)*(z<.335)+.22*a*sst(.30,.05,z+.1*g))[out]
    w[inn]=(sst(.17,.05,z+.02*g+.05*f)*.92+sst(.38,.495,z+.02*g+.05*f)*(.25+.45*a))[inn]
    xl=(p[:,:2]-(0,CY))@nr((-math.sin(side(k)),math.cos(side(k))));t=(-.40,.12,1.0,.06,-.36)[k]-(k==2)*.9*sst(-.75,-1.3,xl)+(k==1)*.25*sst(.2,1.1,xl);edge=.40*np.exp(-((rad_o-2.10)/.035)**2)+.30*np.exp(-((rad_o-1.76)/.03)**2);T_=sst(-.28,.66,f+.15*s+t+edge*(k!=0)+.35*edge*(k==0));T_=np.maximum(T_,.72*(k==2)*sst(-1.1,-.6,xl));w[tp]=(T_*(.52,.76,.93,.70,.52)[k])[tp]
    C=mix(C,'#1f2020',np.clip(w,0,.93));C=mix(C,'#c9ccca',(tp*(1-T_)*.30+out*sst(.045,.02,z)*.55));low=out*sst(.10,.0,z+.03*f)*.25;C=mix(C,'#6f695c',low);return P,N,np.clip(C,0,1).reshape(P.shape)
def basin(near):
    S=[];s=.11 if near else 9
    for k in range(5):
        g=.009 if near else 0
        ring=[[(*loc(k,-JO+g,o),z),(*loc(k,JO-g,o),z),(*loc(k,min(JO-g-.03,AI*T36),AI),z),(*loc(k,-min(JO-g-.03,AI*T36),AI),z)] for o,z in (WALL if near else [(2.066,-.05),(2.066,.33),(2.116,.365),(2.116,.495)])]
        def fan(r):   # the corner stone between side k and k+1
            out=[]
            for o,z in r:
                x=o*T36-CH*(o/2.116);out.append([(*loc(k,JO+g,o),z),(*loc(k,x,o),z),(*loc(k+1,-x,o),z),(*loc(k+1,-JO-g,o),z),(*loc(k+1,-min(JO+g-.03,AI*T36),AI),z),(*loc(k,AI*T36,AI),z),(*loc(k,min(JO+g-.03,AI*T36),AI),z)])
            return [[p for i,p in enumerate(q) if i!=4] for q in out]
        for j,rg in enumerate((ring,fan(WALL if near else [(2.066,-.05),(2.066,.33),(2.116,.365),(2.116,.495)]))):
            b=bm_solid(rg);P=bm_tris(b)
            if near:
                t=[(rg[-2][i],rg[-2][i+1]) for i in range(1 if j==0 else 3)]+[(rg[-1][i],rg[-1][i+1]) for i in range(1 if j==0 else 3)];P=cut(P,chips(t,k*7+j,4 if j==0 else 2)+chips([(rg[-2][i],(*rg[-1][i][:2],.375)) for i in((0,1) if j==0 else (0,3))],k*7+j+50,3,(.014,.026)))
            q=stone(P,s,MARB if near else '#7d8180',k*3+j,fine=(.049,.046,.044,.049,.051)[k] if near else None);
            if near:   # nobody sees the bed and the inside of the joints
                m=q[0].mean(1);h=q[0][:,:,2].max(1)<.002
                for i in range(5):o=(m[:,:2]-(0,CY))@nr((math.cos(side(i)),math.sin(side(i))));x=(m[:,:2]-(0,CY))@nr((-math.sin(side(i)),math.cos(side(i))));h|=(np.abs(np.abs(x)-JO)<.0115)&(np.abs(q[1][:,0,:2]@nr((-math.sin(side(i)),math.cos(side(i)))))>.97)&(o>AI+.03)&(o<2.045)&(m[:,2]<.45)
                q=tuple(e[~h] for e in q)
            S.append(lichen(q,k,(.45,.75,.95,.8,.5)[k]) if near else (q if k!=2 else (q[0],q[1],np.where((q[1][:,:,2]>.9)[:,:,None],lin('#4c4c4a'),q[2]))))
        if near:   # dark mortar set back in the joints
            for x in(-JO,JO):
                q=[loc(k,x-.012,2.054),loc(k,x+.012,2.054),loc(k,x+.012,AI+.01),loc(k,x-.012,AI+.01)];P=bm_tris(bm_solid([[(*p,z) for p in q] for z in(-.05,.33)]));S.append(stone(P,.3,'#3a3833'));q=[loc(k,x-.012,2.102),loc(k,x+.012,2.102),loc(k,x+.012,AI+.01),loc(k,x-.012,AI+.01)];P=bm_tris(bm_solid([[(*p,z) for p in q] for z in(.33,.483)]));S.append(stone(P,.3,'#3a3833'))
    return S
BR=2.282;LIFT=.04   # feet of the bowls: visible height .20 = .40 of the bowl's width, as in the front and the left photo
def bowl(k,near):
    """urn bowl on its five-sided foot; corner k lies between side k and k+1"""
    a=side(k)+math.pi/5;c=nr((BR*math.cos(a),BR*math.sin(a)+CY));S=[];q=[(c[0]+.193*math.cos(-math.pi/2+math.pi/5+2*math.pi*i/5),c[1]+.193*math.sin(-math.pi/2+math.pi/5+2*math.pi*i/5)) for i in range(5)]
    P=bm_tris((lambda b:bevel(b,.005) if near else b)(bm_solid([[(*p,z) for p in q] for z in(Z-.004,.652+LIFT)])));S.append(worn(stone(P,.075,MARB,30+k,fine=.06),30+k,.25) if near else stone(P,9,MARB))
    if near:
        n0=[(.172,.648),(.188,.651),(.214,.664),(.234,.688),(.2455,.722),(.2475,.758),(.243,.795),(.234,.828),(.219,.855),(.201,.869),(.178,.884),(.166,.878),(.160,.862),(.157,.835),(.150,.805)]
        full=k in(0,2);z0=.835 if full else .79;n0=n0[:10]+[(.187,.874),(.180,.873),None,(.174,.869),(.171,.858),(.168,.840)];pr=n0+([None,(.12,z0),(0,z0+.012)] if full else [(.162,.80),(.142,.765),(.10,.745),(0,.738)]);pr=[p and (p[0],p[1]+LIFT) for p in pr];P,N=pecked(*lathe_(pr,38,c,.1*k),40+k);S.append(worn((P,N,paint(P,N,MARB,.06,.05,40+k)),40+k,.24))
        m=(np.hypot(*(P.reshape(-1,3)[:,:2]-c).T)<.1755).reshape(P.shape[:2])&(P[:,:,2]>.70+LIFT);m=m.all(1)[:,None]&(m|True);S[-1][2][m]=S[-1][2][m]*.25+lin('#4a4031' if full else '#4e4b43')*.75
        if full:S+=tuft(c,.845+LIFT,60 if k==0 else 70,(.18,.52) if k==0 else (.12,.26),.12,50+k)
    else:P,N=lathe_([(.17,.68),(.2475,.79),(.19,.92),(0,.90)],6,c);S.append((P,N,paint(P,N,MARB,0,0)))
    return S
def tuft(c,z,n,h,r,seed,col=('#5f7a35','#7d9446','#8d9150')):
    """grass: bent blades, seen from both sides"""
    g=np.random.default_rng(seed);T=[];C=[]
    for i in range(n):
        a=g.uniform(0,6.283);d=nr((math.cos(a),math.sin(a),0));t=nr((-d[1],d[0],0));p=nr((*c,z))+d*r*g.uniform(0,1)**.5-(0,0,.01);H=g.uniform(*h);b=g.uniform(.35,1.05)*H;w=g.uniform(.0022,.0042);m=p+d*b*.38+t*g.normal(0,.12)*H+(0,0,H*.70);e=p+d*b+t*g.normal(0,.2)*H+(0,0,H*g.uniform(.55,.95));tr=[(p-t*w,p+t*w,m+t*w*.8),(p-t*w,m+t*w*.8,m-t*w*.8),(m-t*w*.8,m+t*w*.8,e)];T+=tr+[(x,z_,y) for x,y,z_ in tr];C+=[lin(col[g.integers(len(col))])*g.uniform(.75,1.15)]*6
    P=nr(T,float);N=tn(P)[0];N=np.repeat(N[:,None],3,1)*.5+nr((0,0,.8));N[np.arange(len(N))%6>2]+=nr((.05,.05,0));N/=np.linalg.norm(N,axis=2,keepdims=True);return [(P,N,np.repeat(nr(C)[:,None],3,1))]
def square(prof,bev=.004):
    """square mouldings: list of (half width, z)"""
    return bevel(bm_solid([[(-w,-w,z),(w,-w,z),(w,w,z),(-w,w,z)] for w,z in prof]),bev) if bev else bm_solid([[(-w,-w,z),(w,-w,z),(w,w,z),(-w,w,z)] for w,z in prof])
UP=.045   # the soil in the basin really lies about 14 cm under the paving; the web ground is closed there, so pedestal and column stand 4.5 cm higher
def pedestal(near):
    """drawn 7 cm up, then set to UP"""
    return [(P-(0,0,.07-UP),N,C) for P,N,C in pedestal_(near)]
def pedestal_(near):
    S=[]
    if not near:
        for p in([(.3175,0),(.3175,.05),(.25,.115)],[(.25,.11),(.25,.72)],[(.27,.72),(.327,.80),(.327,.834),(.248,.84),(.248,.926)]):S.append(stone(bm_tris(square(p,0)),9,DIE if p[0][0]==.25 else MARB))
        return S
    S.append(stone(bm_tris(square([(.3175,-.02),(.3175,.060),(.311,.064),(.300,.072),(.272,.098),(.262,.104),(.262,.113),(.2505,.115)],.0025)),.12,'#989b9a',61,streak=.2,foot=('#6f6450',.10)))
    d=bm_tris(square([(.2495,.112),(.2475,.722)],.003));tools=[]
    def on_side(k,G):R=Rz(90*k).astype(float);return (G+(0,-.2485,0))@R.T
    def frame():   # incised line round the field
        x0,z0,z1,w=.200,.112+.0,.668,.0032;z0=.112+.030;o=[]
        for (a,b,c,e) in((-x0-w,x0+w,z0-w,z0+w),(-x0-w,x0+w,z1-w,z1+w),(-x0-w,-x0+w,z0+w,z1-w),(x0-w,x0+w,z0+w,z1-w)):o.append(bm_tris(bm_solid([[(a,-.004,z),(b,-.004,z),(b,.004,z),(a,.004,z)] for z in(c,e)])))
        return np.concatenate(o)
    E=.0035;spaced=lambda t,h,w,z:[np.concatenate([glyphs(ch,'tim',h,(i-(len(t)-1)/2)*w,z,E) for i,ch in enumerate(t) if ch!=' '])]
    txt={0:[glyphs('養源','li',.200,0,.425,E,1.05,True)],1:[glyphs('己未','li',.158,.095,.428,E,1.45,True),glyphs('級立','li',.158,-.095,.428,E,1.45,True)],2:spaced('I SERVE',.106,.0535,.433),3:spaced('CLASS',.112,.072,.480)+spaced('1919',.094,.046,.368)}
    for k in range(4):
        for G in txt[k]:d=cut(d,[on_side(k,G)])
        d=cut(d,[on_side(k,frame())])
    P,N,C=stone(d,.30,DIE,62,streak=.12,dark='#5c6062');dep=.2485-np.abs(P).max(2)[:,:]   # floor of the cuts: fresh pale marble
    q=P.mean(1);sd=np.maximum(np.abs(q[:,0]),np.abs(q[:,1]));lim=.2495-.002*(q[:,2]-.112)/.61;fl=(sd<lim-.0012)&(q[:,2]>.125)&(q[:,2]<.71);print('  letter faces',fl.sum(),'of',len(P));C[fl]=lin('#dfe3e3')*1.05;S.append((P,N,C))
    for k,x,zs,seed in((0,-.045,(.112,.66),4),(2,.0,(-.01,.72),5)):   # the two dark cracks
        g=np.random.default_rng(seed);z=np.linspace(*zs,12);X=x+np.cumsum(g.normal(0,.006,12));w=.0022;T=[]
        for i in range(11):y=-.2502 if z[i]>.11 else -.319;a,b,c_,e=(X[i]-w,y,z[i]),(X[i]+w,y,z[i]),(X[i+1]+w,y,z[i+1]),(X[i+1]-w,y,z[i+1]);T+=[(a,b,c_),(a,c_,e)]
        P=nr(T)@Rz(90*k).T.astype(float);P,N=flat(P);S.append((P,N,np.full(P.shape,.035)))
    S.append(stone(cut(bm_tris(square([(.268,.715),(.268,.752),(.274,.757),(.284,.776),(.302,.790),(.314,.795),(.314,.803),(.3275,.804),(.3275,.833),(.322,.838),(.246,.845)],.002)),chips([((-.3275,-.3275,.835),(.3275,-.3275,.835)),((.3275,-.3275,.835),(.3275,.3275,.835)),((-.3275,.3275,.804),(-.3275,-.3275,.804))],3,6,(.008,.02))),.12,'#9fa19e',63,streak=.3,dark='#57554d',top=('#66645c',.35,.2)))
    S.append(stone(bm_tris(square([(.248,.838),(.248,.927)],.004)),.12,'#a5a5a0',64,streak=.3,dark='#5b5952'));return S
def column(near):
    U=UP;t=np.linspace(0,1,9);sh=[(.1955-.0405*x-.006*(x*2-1)**2*0+.0035*math.sin(math.pi*x),1.035+2.045*x) for x in t]
    if not near:
        P,N=lathe_([(.241,.856+U),(.241,.92+U),(.198,1.0+U),(.156,3.10+U),(.176,3.22+U),(.235,3.335+U),(0,3.355+U)],8);return [(P,N,paint(P,N,COL,.03,0))]
    up=lambda p:[None if q is None else (q[0],q[1]+U) for q in p]
    base=[(.222,.856),(.234,.866),(.2405,.884),(.2415,.905),(.2375,.928),(.226,.946),(.216,.953),None,(.216,.955),(.2175,.966),(.215,.977),(.210,.982),None,(.2045,.985),(.1995,1.004)]
    top=[(.1555,3.090),(.163,3.106),(.166,3.112),None,(.176,3.115),(.184,3.124),(.1855,3.136),(.182,3.147),None,(.179,3.150),(.1815,3.157),(.1785,3.166),(.1725,3.171),(.1715,3.180)]
    neck=[(.1715,3.180),(.1725,3.186),(.1735,3.196),(.1745,3.206),(.1755,3.216)];cap=[(.1755,3.216),(.180,3.222),None,(.188,3.230),(.203,3.244),(.2135,3.262),(.2185,3.280),(.2195,3.292),None,(.2165,3.294),(.2165,3.299),None,(.2205,3.300),(.225,3.314),(.2315,3.330),None,(.2355,3.331),(.2365,3.341),(.234,3.351),None,(.170,3.356),(0,3.358)]
    S=[]
    for i,(p,seg) in enumerate(((base+sh+[(.1555,3.0915)],40),(top,40),(neck,80),(cap,64))):
        P,N=lathe_(up(p),seg,a0=math.pi/64);C=paint(P,N,(COL,'#a8a59b','#a59b8b','#9c988e')[i],.05,.04,71);q=P.reshape(-1,3);n=N.reshape(-1,3);c=C.reshape(-1,3);z=q[:,2]-UP;an=np.arctan2(q[:,1],q[:,0]);u=np.stack([np.cos(an),np.sin(an),z],1);g=Noise(75,(.18,.18,2.2),14)(u);f=fbm(q,76,(.3,.12,.05))
        if i==0:c=mix(c,'#8d877b',np.clip(sst(.7,1.5,g)*.30+sst(.25,.8,f)*.14,0,1));c=mix(c,'#75706a',np.exp(-((z-3.092)/.010)**2)*.55+np.exp(-((z-3.03)/.06)**2)*.16+np.exp(-((z-.956)/.008)**2)*.35);c=mix(c,'#6b6860',sst(.4,1.,n[:,2])*sst(-.2,.8,f)*.45)
        else:c=mix(c,'#4d4a43',np.clip(sst(.0,1.3,g)*(.45 if i==3 else .25)+(i==3)*(sst(3.29,3.335,z)*(.52+.2*f)+np.exp(-((z-3.297)/.006)**2)*.55+np.exp(-((z-3.224)/.007)**2)*.4)+(i==1)*(np.exp(-((z-3.092)/.008)**2)*.35+np.exp(-((z-3.149)/.005)**2)*.45),0,.85))
        if i in(1,2):   # rust round the nozzles, running down over the ring
            t=an/(math.pi/8);e=t-np.round(t);k_=.55+.45*np.sin(np.round(t)*2.4+1);r=np.exp(-(e/.15)**2)*np.exp(-((z-3.196)/.016)**2)*.85+np.exp(-((e+.05)/.11)**2)*sst(3.10,3.19,z)*(z<3.196)*.65*k_;c=mix(c,'#6f4429',r*.9)
        C=np.clip(c,0,1).reshape(P.shape);S.append((P,N,C))
    for i in range(16):   # the jets: dark openings with a rusty rim that hardly projects
        a=math.pi*i/8+math.pi/2;d=nr((math.cos(a),math.sin(a),0));t_=nr((-d[1],d[0],0));o=d*.1735+(0,0,3.198+U);n=8;an=np.arange(n+1)*2*math.pi/n;c=lambda r,e:o+d*e+r*(np.cos(an)[:,None]*t_+np.sin(an)[:,None]*nr((0,0,1.)))
        for (r0,e0),(r1,e1),col in(((.0135,-.004),(.0122,.0030),'#5b3d28'),((.0122,.0030),(.0098,.0032),'#6e4a30'),((.0098,.0032),(0,-.001),'#0d0b09')):
            A_,B_=c(r0,e0),c(r1,e1);T=[]
            for j in range(n):T+=[(A_[j],A_[j+1],B_[j+1]),(A_[j],B_[j+1],B_[j])]
            P,N=flat(nr(T));S.append((P,N,np.tile(lin(col),(len(P),3,1))))
    return S
def soil(near):
    q=[(*loc(k,-AI*T36,AI+.01),.012) for k in range(5)]
    if not near:P,N=flat([(q[0],q[i],q[i+1]) for i in range(1,4)]);return [(P,N,paint(P,N,'#6d6048',0,0))]
    h=Noise(9,.5);h2=Noise(10,.12);P,N=patch(q,(0,0,1),.15,.012,5,.1,0,lambda P:.5*h(P)+.5*h2(P));C=paint(P,N,'#625c48',.20,.10,5);g=np.random.default_rng(4);T=[];D=[]
    for i in range(230):   # curled flakes of dried mud and dead leaves
        while True:
            x,y=g.uniform(-2,2,2)
            if poly2(nr([x]),nr([y]),[p[:2] for p in q])[0]<-.06 and max(abs(x),abs(y))>.36:break
        r=g.uniform(.012,.032);a=g.uniform(0,6.28);z=.022+g.uniform(0,.006);p=[(x+r*math.cos(a+b),y+r*math.sin(a+b)*.8,z+g.uniform(0,.006)) for b in(0,1.6,3.1,4.7)];T+=[(p[0],p[1],p[2]),(p[0],p[2],p[3])];D+=[lin(('#7f7762','#8c846c','#6d6552','#5f4630')[g.choice(4,p=(.4,.3,.25,.05))])]*2
    F_,G_=flat(nr(T));S=[(P,N,C),(F_,G_,np.repeat(nr(D)[:,None],3,1))];S+=tuft((.98,-.75),.01,46,(.18,.42),.11,81,('#6f8440','#94934f','#a89c62'))
    pp=[(.040,-.01),(.040,.13),None,(.033,.13),None,(.033,.03),(0,.03)];P,N=lathe_(pp,12,(.95,-.02));S.append((P,N,paint(P,N,'#8b8d8b',.03,0)));return S
def build(near=True):
    S=basin(near)+pedestal(near)+column(near)+soil(near)
    for k in range(5):S+=bowl(k,near)
    if near:
        for x,y,n,h,s in((-1.62,-2.36,34,(.08,.26),91),(.15,-2.42,16,(.05,.13),92),(1.72,-2.22,14,(.1,.3),93),(2.42,.62,16,(.05,.16),94)):S+=tuft((x,y),0,n,h,.10,s)
    return S
if __name__=='__main__':publish('mon_fountain1919',build(),build(False),ao=.45)
