"""Carved ornament of the old buildings, resculpted from photos: mon_orn_xt_spandrel_l/_r, mon_orn_xt_lintel, mon_orn_xt_rings, mon_orn_xt_console (清华学堂), mon_orn_gate_volute_e/_w (二校门),
mon_orn_aud_capital (大礼堂), mon_orn_gz_queti_l/_r (工字厅).   Run: blender -b -P blender/sc_orn.py -- spandrel lintel rings console volute capital queti [draft]
FRONT = -y; the origin of every piece is a point of its building (see PUT in sc_orn_fit.py and research/sc_orn.md).
Reliefs are height maps (class Rel): strands, gouged leaves, scrolls and beads are laid over each other like clay on a slab, a chisel groove round every later one."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import sckit as _sk;_red=_sk.reduce_
def _reduce(P,F,n,keep=None):
    """far level: where the collapse stops too early (loose halves, seams) merge the points in growing cells first"""
    if n<1000:_,i,j=np.unique(np.round(P/.0005).astype(int),axis=0,return_index=True,return_inverse=True);P=P[i];F=j.ravel()[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];keep=None
    if len(F)<=n:return P,F
    if 1:   # drop loose crumbs and closed hollows
        c=np.arange(len(P))
        while 1:
            m=c[F].min(1);d=c.copy();[np.minimum.at(d,F[:,a],m) for a in range(3)];d=d[d]
            if (d==c).all():break
            c=d
        k=np.bincount(c[F[:,0]],minlength=len(P));q=k[c[F[:,0]]]>=(.03 if n<1000 else .002)*len(F);F=F[q]
    p,f=_red(P,F,n,keep);p,f=_red(p,f,n) if n<len(f)<n*1.5 else (p,f);best=(p,f)
    for g in(.012,.018,.025,.035,.045):
        if n>1000 or len(f)<=n*1.02:break
        _,j=np.unique(np.round(P/g).astype(int),axis=0,return_inverse=True);j=j.ravel();k=np.bincount(j);q=np.stack([np.bincount(j,P[:,a])/k for a in range(3)],1);t=j[F];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];t=t[np.unique(np.sort(t,1),axis=0,return_index=True)[1]];p,f=_red(q,t,n);best=min(best,(p,f),key=lambda v:len(v[1]))
    return best
_sk.reduce_=_reduce
WHAT=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='draft'] if '--' in sys.argv else []
STUCCO='d3ccbd';MARBLE='cbc1ad'
class Rel:
    """height map on the plane y=0: u = x, z; H metres towards the viewer; below 0 = nothing there"""
    def __init__(s,u0,u1,z0,z1,h=.002):
        s.h=h=h*(1.8 if DRAFT else 1);s.u=np.arange(u0,u1+h,h);s.z=np.arange(z0,z1+h,h);s.H=np.full((len(s.z),len(s.u)),-.02);s.U,s.Z=np.meshgrid(s.u,s.z);s.K=np.ones(s.H.shape+(3,));s.col=None;s.rim=None
    def win(s,p,r):
        a=np.searchsorted(s.u,[p[:,0].min()-r,p[:,0].max()+r]);b=np.searchsorted(s.z,[p[:,1].min()-r,p[:,1].max()+r]);return slice(b[0],b[1]),slice(a[0],a[1])
    def put(s,w,E,d,cut=.0,g=.006,mode='over'):
        """lay element heights E (d = distance outside its edge, <0 inside) into window w; over: replaces what is below, with a groove 'cut' deep and g wide around it; max: grows together"""
        H=s.H[w]
        if s.col:   # painted wood: colour of the element, with a light outline s.rim=(hex, width)
            m=(d<0)&(E>H-.004);s.K[w][m]=lin(s.col)
            if s.rim:q=m&(d>-s.rim[1]);s.K[w][q]=lin(s.rim[0])
        if mode=='max':s.H[w]=np.maximum(H,E);return
        if cut:H=H-cut*np.exp(-(np.maximum(d,0)/g)**2)*(H>0)
        s.H[w]=np.where(d<0,np.maximum(E,H*0+np.where(E>H-.012,E,H)),np.maximum(H,np.where(d<s.h*4,E,-.02)))
    def path(s,pts,n=None):
        p=np.asarray(pts,float);L=np.linalg.norm(np.diff(p,axis=0),axis=1).sum();return spline(p,n or int(np.clip(L/.005,10,220))) if len(p)>2 else np.linspace(p[0],p[-1],n or 14)
    def dist(s,p,w):
        """distance to a polyline, position along it 0..1, signed side (+ = left)"""
        X=s.U[w].ravel();Y=s.Z[w].ravel();b=np.full(len(X),1e9);T=np.zeros(len(X));S=np.zeros(len(X));m=len(p)-1
        for j in range(m):
            a,e=p[j],p[j+1]-p[j];t=np.clip(((X-a[0])*e[0]+(Y-a[1])*e[1])/max(e@e,1e-12),0,1);vx,vy=X-a[0]-t*e[0],Y-a[1]-t*e[1];l=vx*vx+vy*vy;k=l<b;b[k]=l[k];T[k]=(j+t[k])/m;S[k]=np.sign(e[0]*vy-e[1]*vx)[k]
        sh=s.U[w].shape;return np.sqrt(b).reshape(sh),T.reshape(sh),S.reshape(sh)
    def strand(s,pts,wd,top,base=0.,prof='round',cut=.0,mode='over',taper=(0,0),side=1):
        """half width wd, height top over base (numbers or lists along the line). prof: round | keel (sharp crest) | gouge (hollow with two raised rims) | lean (crest near the 'side' edge) | flat (bevelled)"""
        p=s.path(pts);f=lambda v,T:np.interp(T,np.linspace(0,1,np.size(v)),np.atleast_1d(v));w=s.win(p,np.max(wd)+.02);d,T,S=s.dist(p,w);W=f(wd,T)
        if taper[0]:W=W*np.sqrt(np.clip(T/taper[0],0,1)*.96+.04)
        if taper[1]:W=W*np.sqrt(np.clip((1-T)/taper[1],0,1)*.96+.04)
        x=d/W;c=np.clip(x,0,1);r=np.sqrt(np.maximum(1-c*c,0))
        g=dict(round=lambda:r,keel=lambda:.62*r+.38*(1-c),gouge=lambda:np.minimum(r*1.25,1)*(.62+.38*sst(.05,.72,c)),flat=lambda:np.minimum(1,(1-c)/.18),line=lambda:r-.20*np.exp(-((S*side*c-.42)/.10)**2),
               lean=lambda:np.where(S*side>0,np.sqrt(np.maximum(1-c**4,0)),np.sqrt(np.maximum(1-c*c,0))*(1-.45*c)))[prof]()
        H=f(top,T);E=np.where(x<1,f(base,T)*np.minimum(1,(1-c)/.10)+H*g,-(d-W)*3);s.put(w,E,d-W,cut,mode=mode);return s
    def leaf(s,pts,wd,top,base=0.,n=6,dep=.32,side=0,cut=.006,taper=(0,.25),slant=1.1,vein=.24):
        """acanthus leaf: one broad low body whose edge is notched into n blunt teeth, with a shallow vein running from the rib into every notch. side: 0 = both edges notched, 1 = left only, -1 = right only"""
        p=s.path(pts);L=np.linalg.norm(np.diff(p,axis=0),axis=1).sum();w=s.win(p,np.max(wd)+.02);d,T,S=s.dist(p,w);W=np.interp(T,np.linspace(0,1,np.size(wd)),np.atleast_1d(wd))
        if taper[0]:W=W*np.sqrt(np.clip(T/taper[0],0,1)*.96+.04)
        if taper[1]:W=W*np.sqrt(np.clip((1-T)/taper[1],0,1)*.94+.06)
        x=d/W;on=1. if side==0 else sst(-.1,.3,S*side*x);ph=np.mod((T-slant*np.max(wd)/L*np.minimum(x,1.2))*n+.5*(S>0),1);e=1-dep*(1-np.sqrt(np.maximum(1-(2*ph-1)**2,0)))*on;c=np.clip(x/e,0,1)
        E=base*np.minimum(1,(1-c)/.10)+top*(np.maximum(1-c**2.6,0)**.5-vein*np.exp(-(np.minimum(ph,1-ph)/.12)**2)*sst(.12,.5,c)*on+.07*np.exp(-(c/.14)**2));q=d-W*e;s.put(w,np.where(q<0,E,-q*3),q,cut);return s
    def vein(s,pts,wd,depth):
        """shallow chisel line in what is already there"""
        p=s.path(pts);w=s.win(p,wd*3);d,T,S=s.dist(p,w);s.H[w]-=depth*np.exp(-(d/wd)**2)*np.minimum(1,np.minimum(T,1-T)/.12)*(s.H[w]>.008);return s
    def ball(s,c,r,top,base=0.,ang=0,cut=.0,mode='over',p=2.):
        """bead / pod: r = radius or (long, short) turned by ang degrees"""
        rx,rz=(r,r) if np.isscalar(r) else r;q=np.array([c],float);w=s.win(q,max(rx,rz)+.02);a=rad(ang);X=s.U[w]-c[0];Y=s.Z[w]-c[1];x,y=X*math.cos(a)+Y*math.sin(a),-X*math.sin(a)+Y*math.cos(a)
        k=np.sqrt((x/rx)**2+(y/rz)**2);d=(k-1)*min(rx,rz);E=np.where(k<1,base*np.minimum(1,(1-k)/.1)+top*np.maximum(1-np.clip(k,0,1)**p,0)**(1/2.),-d*3);s.put(w,E,d,cut,mode=mode);return s
    def poly(s,pts,top,bev=.006,cut=0.,dome=0.,mode='over'):
        """flat field with a bevelled edge, optionally domed; pts closed outline"""
        p=np.asarray(pts,float);w=s.win(p,.02);d=poly2(s.U[w].ravel(),s.Z[w].ravel(),p.tolist()).reshape(s.U[w].shape);E=np.where(d<0,top*np.minimum(1,.25-d/bev)+dome*(1-np.exp(d/.05)),-d*3);s.put(w,E,d,cut,mode=mode);return d,w
    def scroll(s,c,R,turns,a0,top,base=0.,dirn=1,wd=None,eye=None,cut=.006,tail=None):
        """volute: a rounded ribbon that winds inwards from angle a0 (degrees) and rises to the eye; tail = points that lead into it"""
        n=int(turns*26);t=np.linspace(0,1,n);th=np.radians(a0)+dirn*2*np.pi*turns*t;r=R*(1-t)**.85*.80+R*.16;q=np.stack([c[0]+r*np.cos(th),c[1]+r*np.sin(th)],1);wd=wd or R*.24
        s.ball(c,R*.92,.001,base+top*.12,cut=0,mode='max')
        if tail is not None:q=np.concatenate([s.path(tail),q]);k=len(q)-n
        else:k=0
        W=np.r_[np.full(k,wd),np.linspace(wd,wd*.55,n)];s.strand(q,W,np.r_[np.linspace(top*.8,top,k) if k else [],np.linspace(top,top*1.15,n)],base,'round',cut);s.ball(c,eye or R*.27,top*.9,base+top*.45,cut=cut*.6);return s
    def fan(s,S,wd,top,base=0.,prof='lean',cut=.010,side=1,taper=(0,.30)):
        """gouged leaf: strands S laid one over the other"""
        for i,p in enumerate(S):s.strand(p,wd if np.isscalar(wd) or not isinstance(wd,list) else wd[i%len(wd)],top,base,prof,cut,taper=taper,side=side)
        return s
    def sink(s,pts,level,col=None,bev=.006):
        """cut a field with sloping sides down to 'level'"""
        p=np.asarray(pts,float);w=s.win(p,.01);d=poly2(s.U[w].ravel(),s.Z[w].ravel(),p.tolist()).reshape(s.U[w].shape);q=np.clip(-d/bev,0,1);s.H[w]=np.where(d<0,s.H[w]*(1-q)+level*q,s.H[w])
        if col:s.K[w][d<-bev*.35]=lin(col)
        return s
    def web(s,r,drop,k=1.):
        """fill the narrow gaps between lobes (width < 2r) up to 'drop' below them: leaves become one carved body instead of loose strands"""
        H=s.H;n=max(1,int(round(r/s.h)))
        def f(H,op,pad):
            for i in range(n):
                K=np.pad(H,1,constant_values=pad);L=[K[1:-1,1:-1],K[:-2,1:-1],K[2:,1:-1],K[1:-1,:-2],K[1:-1,2:]]+([K[:-2,:-2],K[2:,2:],K[:-2,2:],K[2:,:-2]] if i%2 else []);H=op.reduce(L)
            return H
        C=f(f(H,np.maximum,-.02),np.minimum,.2);C=np.where(C>.012,C*k-drop,-.02);s.H=np.maximum(H,C);return s
    def soften(s,n=1):
        for _ in range(n):K=np.pad(s.H,1,mode='edge');s.H=np.where(s.H>-.019,.5*s.H+.125*(K[:-2,1:-1]+K[2:,1:-1]+K[1:-1,:-2]+K[1:-1,2:]),s.H)
        return s
    def mesh(s,back=.012,y0=0.,both=None,flip=False,chisel=.0004,seed=1):
        """triangles where the relief stands above the plane; the rim goes 'back' metres into the wall. both=t: closed plate of thickness t (pierced work), its back a mirror image; flip: mirrored in x"""
        H=s.H;m=H>0
        if chisel:H=H+Noise(seed,.05)(np.stack([s.U.ravel(),s.Z.ravel(),s.U.ravel()*0],1)).reshape(H.shape)*chisel*m
        c=m[:-1,:-1]|m[1:,:-1]|m[:-1,1:]|m[1:,1:];us=np.zeros(H.shape,bool)
        for a in(0,1):
            for b in(0,1):us[a:H.shape[0]-1+a,b:H.shape[1]-1+b]|=c
        idx=np.full(H.shape,-1);idx[us]=np.arange(us.sum());U=s.U[us]*(-1 if flip else 1);Z=s.Z[us];Y=np.where(H[us]>0,-H[us],back if both is None else 0)
        j,i=np.nonzero(c);q=np.stack([idx[j,i],idx[j,i+1],idx[j+1,i+1],idx[j+1,i]],1);F=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]);P=np.stack([U,Y+y0,Z],1)
        s.VC=s.K[us]
        if both is not None:s.VC=np.concatenate([s.VC,s.VC]);n=len(P);P2=P.copy();P2[:,1]=2*y0+both-P[:,1];P=np.concatenate([P,P2]);F=np.concatenate([F,F[:,::-1]+n])
        if flip:F=F[:,::-1]
        k=np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1)>1e-13;return Mesh(P,F[k])
def setfar(name,P,F,C=None):
    """replace the far level by a mesh made for it (flat faces, mean colour of the near level around every point)"""
    if DRAFT:return
    f=DIR+name+'.npz';z=dict(np.load(f));P=np.asarray(P,float)[np.asarray(F).ravel()];F=np.arange(len(P)).reshape(-1,3);C=np.asarray(C)[np.repeat(np.arange(len(C)),3)] if C is not None else np.array([z['C1'][((z['P1']-p)**2).sum(1)<.05**2].mean(0) if (((z['P1']-p)**2).sum(1)<.05**2).any() else z['C1'].mean(0) for p in P]);z.update(P0=P.astype('f4'),N0=_sk._normals(P,F).astype('f4'),C0=C.astype('f4'),F0=F.astype('i4'));np.savez_compressed(f,**z);print('  FAR',name,len(F))
def homog(src,dst):
    A_=[];b=[]
    for (x,y),(u,v) in zip(src,dst):A_+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];b+=[u,v]
    h=np.append(np.linalg.solve(np.array(A_,float),np.array(b,float)),1).reshape(3,3)
    def f(p):
        q=np.atleast_2d(np.asarray(p,float));r=np.c_[q,np.ones(len(q))]@h.T;return r[:,:2]/r[:,2:]
    return f
# ================================================================= 清华学堂: garland beside the keystone, traced in ref/sculpt/orn_xt2006.jpg (crop, 1180 x 573 px)
def spandrel(side):
    """origin: middle of the door, wall plane, height 0. side -1 = left of the door as seen, +1 = right (mirror image)."""
    f=homog([(47,40),(1145,112),(10,573),(1140,645)],[(-1.60,5.06),(-.24,5.06),(-1.60,4.394),(-.24,4.394)]);k=.00125
    R=Rel(-1.62,-.20,4.36,5.05,.002);P=lambda *a:f(a);c=lambda x,y:tuple(f([(x,y)])[0]);Q=lambda L:[P(*p) for p in L]
    # thin ground of leaf under the shield so that no wall shows between the parts
    R.poly(P((185,240),(215,195),(290,160),(345,210),(388,290),(396,345),(345,372),(275,350),(222,300)),.022,.01)
    # wing to the right of the shield: one smooth body with a notched lower edge and a few shallow veins, two smooth ribs along its top
    R.poly(P((262,92),(300,86),(350,104),(400,148),(445,184),(500,212),(548,236),(570,262),(552,270),(540,256),(528,274),(508,262),(498,286),(480,276),(468,304),(450,295),(438,324),(422,314),(412,342),(392,338),(384,292),(352,232),(312,176),(292,136)),.024,.008,.006,dome=.030)
    for L in([(318,128),(372,196),(404,268),(414,322)],[(336,122),(404,190),(442,250),(456,300)],[(352,124),(432,196),(478,244),(490,280)],[(372,138),(456,206),(508,240),(526,266)]):R.vein(P(*L),5.5*k,.011)
    R.strand(P((262,88),(302,80),(350,96),(400,140),(445,178),(500,203),(556,216),(604,214)),[9*k,12*k,12*k,11*k,10*k,6*k],.030,.012,'round',.005,taper=(0,.2));R.strand(P((400,158),(444,196),(500,224),(550,240),(592,243)),[5*k,8*k,10*k,10*k,5*k],.026,.010,'round',.005,taper=(0,.2))
    R.ball(c(382,222),(15*k,11*k),.016,.030,30,.005);[R.ball(c(x,y),6*k,-.014,.040) for x,y in((366,172),(432,181),(376,243),(392,268))]
    # leaf that falls to the left foot: broad notched leaves laid like shingles
    R.poly(P((95,230),(88,330),(98,480),(146,512),(184,506),(198,486),(213,488),(224,466),(242,467),(256,446),(274,450),(290,428),(306,424),(320,400),(280,365),(200,325),(140,255)),.020,.008,.004,dome=.012)
    R.leaf(P((94,232),(96,340),(122,436),(184,494)),[13*k,25*k,32*k,18*k],.030,.006,7,.17,1,.005,slant=1.8,vein=.17)
    R.leaf(P((97,224),(112,336),(168,412),(286,436)),[13*k,27*k,33*k,15*k],.033,.009,8,.18,0,.007,slant=1.8,vein=.18)
    R.leaf(P((104,214),(126,308),(190,366),(326,394)),[13*k,24*k,29*k,13*k],.036,.012,9,.20,0,.008,slant=1.8,vein=.20)
    R.leaf(P((112,206),(134,268),(180,306),(258,314)),[12*k,21*k,23*k,12*k],.036,.014,6,.20,0,.008,slant=1.8,vein=.20)
    R.strand(P((106,190),(90,270),(92,370),(104,440),(108,480)),[11*k,13*k,14*k,12*k],[.030,.034,.034,.030],.006,'round',.006)
    R.ball(c(168,506),(24*k,18*k),.036,.004,30,.008);R.ball(c(126,490),(24*k,21*k),.040,.004,70,.008);R.ball(c(84,506),(28*k,24*k),.046,.004,60,.010)
    # shield: low domed field, one narrow fillet along the edge with a chisel line inside it
    sh=spline(P((188,240),(206,206),(246,190),(290,163),(318,190),(352,234),(382,280),(396,326),(384,352),(336,360),(284,342),(234,310),(202,276)),110,True);R.poly(sh,.032,.006,.010,dome=.016);R.strand(sh,4.5*k,.006,.036,'round',.0);R.vein((sh-sh.mean(0))*.88+sh.mean(0),2.6*k,.004)
    R.strand(P((252,262),(276,264),(302,288),(344,324)),[4*k,6*k,5*k],.004,.041,'round',0);R.strand(P((266,236),(275,248),(276,262)),4*k,.004,.041,'round',0)
    # scrolls on its shoulders
    R.strand(P((205,130),(190,140),(178,155)),12*k,.040,.006,'round',.008);R.ball(c(190,143),16*k,.044,.006,cut=.008)
    R.scroll(c(240,120),38*k,1.55,75,.030,.018,1,9.5*k,eye=13*k,cut=.009,tail=P((330,100),(290,80),(258,78)));R.scroll(c(152,190),35*k,1.5,195,.030,.018,-1,9*k,eye=14*k,cut=.009,tail=P((112,300),(100,250),(112,205)))
    if side<0:   # the corner leaf is broken off on this side
        d,w=R.poly(P((118,150),(112,105),(145,68),(204,88),(196,122),(160,140)),.016,.01);g=Noise(5,.03)(np.stack([R.U[w].ravel(),R.Z[w].ravel(),R.U[w].ravel()*0],1)).reshape(d.shape)*.004+Noise(6,.012)(np.stack([R.U[w].ravel(),R.Z[w].ravel(),R.U[w].ravel()*0],1)).reshape(d.shape)*.002;R.H[w]+=np.where((d<-.002)&(R.H[w]<.019),g,0)
    else:R.fan(Q([[(170,140),(150,125),(118,128)],[(178,135),(160,105),(132,95)],[(190,130),(180,95),(158,72)],[(200,120),(200,95),(196,74)]]),9*k,.026,.004,cut=.008)
    # pods under the shield
    for x,y,a,b_,g,t in((385,380,34,16,35,.036),(344,376,15,13,0,.030),(438,357,22,14,50,.032),(466,326,21,17,60,.036),(502,352,24,17,70,.036),(506,312,30,21,75,.040)):R.ball(c(x,y),(a*k,b_*k),t,.004,g,.010)
    # stems
    R.strand(P((525,292),(580,318),(612,326),(596,350),(552,346),(530,326)),[14*k,15*k,14*k,12*k],.030,.004,'round',.008)
    R.strand(P((610,306),(700,326),(785,326),(862,300),(912,254),(934,236)),[20*k,23*k,23*k,20*k,17*k],[.026,.034,.034,.030],.006,'line',.006)
    R.fan(Q([[(690,294),(728,292),(766,290)],[(690,290),(735,280),(778,262)],[(694,284),(728,262),(752,236)]]),[[7*k,12*k,8*k]],[.024,.034,.022],.004,'keel',.007)
    R.strand(P((512,284),(572,294),(640,284),(698,242),(724,185),(716,142),(692,122)),[17*k,25*k,26*k,24*k,21*k,18*k,15*k],[.032,.040,.042,.042,.040,.038],.008,'line',.008)
    R.ball(c(604,150),(46*k,27*k),.026,.004,-25,.008);R.ball(c(608,148),(30*k,13*k),-.010,.036,-25,0);R.ball(c(570,142),(15*k,24*k),.034,.004,-10,.008);R.strand(P((560,122),(600,120),(634,138)),9*k,.032,.004,'round',.006)
    R.ball(c(652,168),(25*k,21*k),.040,.006,30,.010);R.ball(c(680,130),(24*k,19*k),.046,.008,20,.010)
    R.strand(P((786,172),(806,150),(852,146),(902,176),(944,214)),[9*k,10*k,11*k,10*k],.030,.004,'round',.008)
    R.strand(P((768,204),(800,186),(852,187),(902,208),(954,246)),[22*k,23*k,24*k,24*k,20*k],[.040,.042,.042,.038],.008,'round',.010);R.ball(c(803,233),(28*k,20*k),.040,.006,15,.010);R.ball(c(775,186),(25*k,20*k),.044,.008,40,.010)
    # husk at the keystone
    R.fan(Q([[(966,190),(1010,225),(1046,262)],[(966,185),(1020,182),(1076,196)]]),[[22*k,40*k,24*k]],[.020,.028,.016],.004,'round',cut=.0)
    R.poly(P((968,196),(1000,182),(1036,206),(1054,250),(1062,296),(1048,312),(1030,302),(1018,328),(1000,332),(986,314),(972,340),(952,334),(944,300),(948,248)),.030,.009,.010,dome=.034)
    for L in([(984,196),(976,250),(985,322)],[(992,194),(1002,250),(1024,308)],[(1000,192),(1030,240),(1052,300)],[(978,200),(962,240),(958,290)]):R.vein(P(*L),5.5*k,.011)
    R.poly(P((958,176),(978,160),(1020,154),(1066,164),(1100,186),(1122,216),(1112,236),(1092,226),(1078,240),(1056,226),(1040,200),(1010,184),(976,186)),.034,.009,.010,dome=.026)
    for L in([(974,176),(1030,172),(1066,200),(1084,232)],[(976,170),(1036,162),(1082,186),(1108,226)]):R.vein(P(*L),5.5*k,.010)
    for x,y in((966,326),(1003,322),(1045,304)):R.ball(c(x,y),(17*k,14*k),.040,.006,90,.008)
    R.ball(c(918,148),17*k,.036,.004,cut=.008);R.ball(c(954,150),20*k,.040,.004,cut=.008)
    R.web(.012,.010);R.soften(1);M=R.mesh(flip=side>0,seed=3+side);M.paint(STUCCO,cav=.55,edge=.08,var=.05,streak=.22,dark='6a6252',seed=4+side,cs=(.004,.012))
    save('mon_orn_xt_spandrel_'+('l' if side<0 else 'r'),[M],12000,300,ao=.45,ao_r=.10)
def lintel():
    """leafy frame head over the two side windows. origin: middle of the opening's head (z 3.65 of the building), wall plane. Traced in the same photo (crop 1000 x 375 px)"""
    k=.00117;m=507.;top=790.
    f=lambda L:[((x-m)*k,(top-y)*k) for x,y in L]
    R=Rel(-.62,.62,-.12,.32,.0017)
    # plate with its little shelf and four discs
    R.poly(f([(300,705),(322,640),(692,640),(714,705),(664,764),(352,764)]),.030,.005);R.poly(f([(296,640),(318,616),(400,609),(507,606),(614,609),(696,616),(718,640)]),.050,.007,cut=.0)
    for x in(350,450,562,662):x=m+(x-m)*1.;c=f([(x,684)])[0];R.ball(c,29*k,.016,.030,cut=.004,p=14.)
    for sg in(1,-1):
        F=(lambda L:[((m-x)*k*(-1),(top-y)*k) for x,y in L]) if sg>0 else (lambda L:[((m-x)*k,(top-y)*k) for x,y in L]);c=lambda x,y:F([(x,y)])[0]
        # little leaves that creep onto the shelf
        for x,y,a in((316,603,20),(342,606,0)):R.ball(c(x,y),(20*k,12*k),.044,.006,a*sg,.006)
        # cup leaf under the scroll
        R.fan([F(L) for L in([(262,640),(244,690),(262,728),(300,722),(336,704)],[(268,632),(262,680),(282,708),(318,700)],[(272,628),(276,664),(296,684)])],[[13*k,17*k,14*k,8*k]],[.036,.046,.030],.004,'lean',.010,side=sg)
        # crossing stem that ends in the scroll
        R.strand(F([(300,588),(262,590),(236,622),(222,668),(192,712),(160,728)]),[8*k,12*k,14*k,15*k,14*k,10*k],[.034,.042,.044,.040,.030],.010,'round',.010)
        R.scroll(c(282,606),27*k,1.35,100,.032,.018,1 if sg<0 else -1,8*k,cut=.008) if sg<0 else R.scroll(c(282,606),27*k,1.35,80,.032,.018,-1,8*k,cut=.008)
        # palm leaf that turns outwards, tips curled over
        T=[[(172,706),(190,650),(196,612),(168,582),(140,582)],[(168,700),(166,640),(130,596),(90,582),(54,562)],[(166,704),(150,652),(110,622),(64,622),(44,640)],[(164,708),(134,672),(96,656),(56,664),(38,690)],[(162,712),(130,692),(92,686),(56,700),(34,724)],[(160,718),(130,708),(98,708),(66,724),(52,746)]]
        R.fan([F(L) for L in T],[[9*k,16*k,18*k,16*k,9*k]],[.024,.040,.046,.044,.030],[.010,.016,.012,.006],'lean',.012,side=-sg)
        for x,y in((46,640),(40,692),(36,724),(54,744)):R.ball(c(x,y),12*k,.040,.006,cut=.006)
        # hanging drop with three rolled ends
        R.strand(F([(112,722),(108,752),(96,790),(82,812)]),[16*k,20*k,22*k,20*k],[.040,.046,.046,.040],.006,'round',.010);R.strand(F([(114,728),(112,756),(100,796)]),4*k,-.006,.050,'round',0,mode='over')
        R.ball(c(98,804),(25*k,15*k),.042,.006,-65*sg,.006);R.ball(c(46,806),(25*k,17*k),.042,.006,-115*sg,.006);R.ball(c(72,812),(30*k,21*k),.046,.010,-90*sg,.008)
    R.web(.014,.011);R.soften(1);M=R.mesh();M.paint(STUCCO,cav=.6,edge=.08,var=.05,streak=.30,dark='6a6252',seed=11,cs=(.004,.012));save('mon_orn_xt_lintel',[M],10000,300,ao=.45,ao_r=.10)
def rings():
    """pierced field of the balcony front: five interlaced oval rings, three S leaves, half flowers at the ends. Every ring's full outer edge crosses its neighbour, so an opening is cut by the outer edges of the rings beside it (sides bow inward) and only at top and bottom by its own inner edge. Outlines traced in the levelled photo (1 px = 1 mm). origin: middle of the opening (1.39 x .54 m), front of the parapet"""
    k=.001293;W2,H2=.695,.27;sp=.2935;rx,rz=.2175,.273;hx,hz=.1425,.201;R=Rel(-.70,.70,-.275,.275,.0016);U,Z=R.U,R.Z
    # five flat ribbons with true planes: every ring lies over its right neighbour above the middle and under it below
    pw=lambda v,n:np.sign(v)*np.abs(v)**(2/n);G=[];PR=[(0,.0),(.0,.006),(.006,.0)]
    for i in range(-2,3):
        th=np.linspace(0,2*np.pi,57) if abs(i)<2 else np.linspace(np.pi/2,3*np.pi/2,31)-(np.pi if i<0 else 0)
        lv=.0030*np.sin(2*th)+.0005*np.cos(th);o=np.stack([rx*pw(np.cos(th),2.4),rz*pw(np.sin(th),2.4)],1);q=np.stack([hx*pw(np.cos(th),2.7),hz*pw(np.sin(th),2.7)],1)
        if abs(i)==2:   # the end rings run straight into the frame
            e=np.sign(i)*(W2+.004-2*sp)*np.ones(3)*[1,.66,.33];e=e[:,None];f=lambda A:np.concatenate([np.c_[e,np.full(3,A[0,1])],A,np.c_[e[::-1],np.full(3,A[-1,1])]]);o,q=f(o),f(q);lv=np.r_[0,0,0,lv,0,0,0]
        o=o+[sp*i,0];q=q+[sp*i,0];m=o-q;w=np.linalg.norm(m,axis=1,keepdims=True);m=m/w;y=.004-lv;c=.005;yb=.120-y
        r=lambda A,Y:np.c_[A[:,0],Y,A[:,1]];a1,a2,b1,b2=q+m*c,o-m*c,q,o
        for S in([r(b1,yb-c),r(b1,y+c)],[r(b1,y+c),r(a1,y)],[r(a1,y),r(a1*.67+a2*.33,y),r(a1*.33+a2*.67,y),r(a2,y)],[r(a2,y),r(b2,y+c)],[r(b2,y+c),r(b2,yb-c)],[r(b2,yb-c),r(a2,yb)],[r(a2,yb),r(a1,yb)],[r(a1,yb),r(b1,yb-c)]):S=np.stack(S);G.append(S+(S.mean(0)-S)*3e-4)   # strips a hair apart: every one keeps its own normals
    GP=[];GF=[];n0=0
    for g in G:
        a,b=g.shape[:2];I=np.arange(a*b).reshape(a,b)+n0;u,v,w,x=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(),I[:-1,1:].ravel();f=np.concatenate([np.stack([u,v,w],1),np.stack([u,w,x],1)]);GP.append(g.reshape(-1,3));GF.append(f);n0+=a*b
    A_=Mesh(np.concatenate(GP),np.concatenate(GF));f0=np.concatenate([np.full(len(f),i%8) for i,f in enumerate(GF)]);print('  ring front normal',A_.N[A_.F[f0==2]].reshape(-1,3).mean(0).round(2))
    if A_.N[A_.F[f0==2]].reshape(-1,3).mean(0)[1]>0:A_=Mesh(A_.P,A_.F[:,::-1])
    late=[]
    def button(c,r):R.ball(c,r,.018,.014,p=5.);late.append((c,r))
    def knob(c,r):R.ball(c,r,.020,.018,cut=.008,p=8.);R.ball(c,r*.74,-.007,.038,p=8.);R.ball(c,r*.42,.016,.030,cut=.0)   # disc with a rim, a sunk ring and a boss
    mm=.001
    for i,sg in((-1,-1),(0,1),(1,1)):   # the first S is turned the other way round
        for t in(1,-1):   # lower half, then the same turned by 180 degrees; millimetres in the levelled photo
            F=lambda L:[(sp*i+sg*t*x*mm,t*z*mm) for x,z in L]
            R.strand(F([(48,-80),(68,-122),(58,-162),(18,-192),(-42,-202),(-100,-184)]),[.013,.022,.024,.019,.012,.006],[.030,.036,.036,.032,.024,.018],.004,'lean',.006,side=-sg)
            R.strand(F([(-28,-84),(-44,-124),(-92,-176)]),[.010,.013,.005],[.028,.032,.020],.004,'round',.005)
            R.strand(F([(4,-66),(-13,-116),(-42,-154),(-96,-180)]),[.012,.017,.013,.005],[.032,.037,.034,.020],.004,'round',.006)
            R.strand(F([(-44,-64),(-20,-62),(4,-58)]),[.012,.014,.014],.026,.004,'round',.0)
        F=lambda L:[(sp*i+sg*x*mm,z*mm) for x,z in L];q=[(0,0),(17,-40),(23,-82),(14,-128),(-14,-166),(-54,-188),(-100,-184)];w=[.0255,.0250,.023,.019,.015,.011,.005];h=[.040,.041,.041,.040,.036,.030,.020]
        R.strand(F([(-x,-z) for x,z in q[:0:-1]]+q),w[:0:-1]+w,h[:0:-1]+h,.004,'round',.006)
        for t in(1,-1):button(F([(-56*t,-68*t)])[0],.0275)
    for s in(-1,1):   # half flowers and the C scrolls at the frame
        F=lambda L:[(s*x*mm,z*mm) for x,z in L];c=lambda x,z:F([(x,z)])[0]
        R.strand(F([(484,158),(530,171),(580,173),(630,155),(668,118),(684,78)]),[.014,.018,.019,.022,.025,.022],[.030,.034,.036,.038,.038,.034],.002,'keel',.004)
        R.strand(F([(484,-166),(530,-181),(582,-185),(632,-165),(668,-122),(680,-74)]),[.014,.018,.019,.022,.025,.022],[.030,.034,.036,.038,.038,.034],.002,'keel',.004)
        # leaf of three broad lobes with shoulders and blunt tips, each a domed field with a low ridge
        for O,L in(([(645,34),(612,22),(582,32),(561,50),(557,72),(573,86),(588,113),(602,99),(618,100),(634,84)],[(622,40),(598,70),(589,104)]),([(645,-34),(612,-22),(580,-32),(558,-54),(560,-78),(575,-94),(585,-122),(600,-107),(619,-119),(634,-92)],[(622,-40),(596,-74),(587,-112)]),
                   ([(655,-24),(655,24),(610,28),(584,38),(562,34),(548,17),(516,-3),(545,-22),(557,-38),(580,-44),(608,-32)],[(645,0),(590,-2),(526,-3)])):
            R.poly(spline(F(O),70,True),.024,.009,.004,dome=.034);R.strand(F(L),[.012,.013,.006],[.006,.007,.004],[.033,.034,.022],'round',0,mode='max',taper=(.2,.2))
        R.ball(c(626,0),(.030,.050),.034,.0,mode='max')
        for z in(12,-10):R.strand(F([(700,z*1.6),(676,z*1.3),(654,z*.5)]),[.011,.012,.009],[.028,.034,.036],.002,'round',.005)
        button(c(654,74),.037);button(c(654,-64),.033)
    R.web(.010,.009);R.soften(1);[knob(*q) for q in late];R.soften(1);B_=R.mesh(y0=.052,back=.008,chisel=.0003);P=B_.P.copy();P[:,1]=.120-P[:,1];D_=Mesh(P,B_.F[:,::-1]);A_.share=99.
    for q,sd in((A_,21),(B_,22),(D_,22)):q.paint(STUCCO,cav=.6 if q is not A_ else 0.,edge=.08,var=.05,streak=.25,dark='6a6252',seed=sd,cs=(.004,.012))
    a=lambda m:np.linalg.norm(np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]),axis=1).sum();n=len(A_.F);A_.share=1.;B_.share=(12000-n-1000)/(n+60)*a(A_)/a(B_);D_.share=940/(n+60)*a(A_)/a(D_);print('  ring triangles',n)
    save('mon_orn_xt_rings',[A_,B_,D_],12000,300,ao=.5,ao_r=.12)
    P=[];F=[]     # far: the ribbons in 12 steps, front and back, and a plain S in every opening
    def quad(a,b,c,d,e=0.):   # e: every second ring lies a little deeper, so that crossing ribbons do not share a plane
        for y,o in((e,(0,1,2,0,2,3)),(.12-e,(0,2,1,0,3,2))):k=len(P);P.extend([(p[0],y,p[1]) for p in(a,b,c,d)]);F.extend([[k+i for i in o[:3]],[k+i for i in o[3:]]])
    for i in range(-2,3):
        th=np.linspace(0,2*np.pi,13) if abs(i)<2 else np.linspace(np.pi/2,3*np.pi/2,7)-(np.pi if i<0 else 0);o=np.stack([rx*pw(np.cos(th),2.4),rz*pw(np.sin(th),2.4)],1);q=np.stack([(hx-.012)*pw(np.cos(th),2.7),hz*pw(np.sin(th),2.7)],1)
        if abs(i)==2:e=np.sign(i)*(W2-2*sp);o,q=[np.concatenate([[[e,A[0,1]]],A,[[e,A[-1,1]]]]) for A in(o,q)]
        for a,b,c,d in zip(o,o[1:],q[1:],q):quad(*[(p[0]+sp*i,p[1]) for p in(a,b,c,d)],e=.004*(i%2))
    for i,sg in((-1,-1),(0,1),(1,1)):
        L=[(.005,.185,.075),(-.018,.08,.038),(.018,-.08,.038),(-.005,-.185,.075)]
        for (x,z,w),(x2,z2,w2) in zip(L,L[1:]):quad(*[(sp*i+sg*u,v) for u,v in((x-w,z),(x+w,z),(x2+w2,z2),(x2-w2,z2))][::sg],e=.03)
    for s in(-1,1):
        quad(*[(s*u,v) for u,v in((.52,0),(.61,.10),(.70,0),(.61,-.10))][::s],e=.03)
        for t in(1,-1):quad(*[(s*u,v*t) for u,v in((.50,.18),(.60,.19),(.62,.15),(.50,.145))][::s],e=.03);quad(*[(s*u,v*t) for u,v in((.60,.19),(.70,.12),(.70,.03),(.62,.15))][::s],e=.03)
    F=np.array(F);P_=np.array(P);n=np.cross(P_[F[:,1]]-P_[F[:,0]],P_[F[:,2]]-P_[F[:,0]])[:,1];w=np.where(P_[F[:,0]][:,1]<.06,-1,1);k=n*w<0;F[k]=F[k][:,::-1];setfar('mon_orn_xt_rings',P,F)
if 'spandrel' in WHAT:spandrel(-1);spandrel(1)
if 'lintel' in WHAT:lintel()
if 'rings' in WHAT:rings()
# ================================================================= 清华学堂: tapered consoles under the main cornice, two pairs
def console():
    """origin: axis of the console, wall plane, underside of its foot (10.07 m). Two rolls whose ends face the viewer, a pair of bell flowers and a single one, small foot (ref/sculpt/orn_xt2006.jpg)"""
    zt=1.105;FL=[(s*.038,.888,s*8) for s in(-1,1)]+[(0,.675,0)]
    def f(P):
        x,y,z=P.T;ax=np.abs(x);hw=np.interp(z,[.17,1.02],[.078,.098]);dp=np.interp(z,[.17,1.0,1.16],[.130,.150,.160])
        d=smax(smax(ax-hw,-y-dp,.006),np.abs(z-.60)-.47,.006);d=smax(d,y-.02,.004)
        d=np.minimum(d,rbox(P,(0,-.045,.135),(.090,.108,.013),.004));d=np.minimum(d,rbox(P,(0,-.045,.160),(.097,.116,.010),.006))        # cap mouldings of the foot
        ft=smax(ax-np.interp(z,[0,.12],[.058,.064]),np.abs(z-.065)-.065,.004);ft=smax(smax(ft,-y-.118,.004),y-.02,.004);d=np.minimum(d,ft)
        q=np.hypot(ax-.062,z-zt);yy=-y;bod=smax(q-.082+.0045*np.cos(np.arctan2(z-zt,ax-.062)*9)*sst(.0,.05,ax-.06),np.abs(y+.075)-.098,.012);d=smin(d,bod,.01)                                # the roll, leaf-fluted on its outside
        d=np.maximum(d,-smax(np.abs(q-.066)-.0045,-(yy-.158),.003));d=np.minimum(d,smax(q-.060,np.abs(y+.10)-.090,.007))                       # disc end in front
        d=np.maximum(d,-(ell(P,(0,-.19,zt+.075),(.014,.05,.04))))
        d=smin(d,smax(np.maximum(ax-.128,np.abs(z-1.168)-.014),np.maximum(-y-.165,y-.02),.006),.004)
        if not far(P,(0,-.15,.85),.32):
            fr=-np.interp(z,[.17,1.0,1.16],[.130,.150,.160]);Q=np.stack([x,y-fr,z],1)
            for a,b in(((-.004,0,1.045),(-.027,-.002,.955)),((.004,0,1.045),(.027,-.002,.955)),((0,0,1.05),(0,-.002,.80))):d=smin(d,limb(Q,a,b,(.0050,.0042)),.004)
            for c,cz,an in FL:
                q=(Q-A(c,-.010,cz))@Ry(an)/1.7;u,v,w=q.T;b=ell(q,(0,-.004,.010),(.0175,.020,.046));b=smin(b,ell(q,(0,-.002,.054),(.010,.011,.012)),.005)
                b=b+.0022*np.cos(np.arctan2(v,u)*6)*sst(.05,.0,w)
                for t in(-1,0,1):b=smin(b,limb(q,(t*.008,-.008,-.016),(t*.019,-.012-.004*(t==0),-.040-.008*(t==0)),(.0100,.0050)),.007)
                d=smin(d,b*1.7,.002)
        # small worn leaf on the foot
        d=np.minimum(d,un([limb(P,(0,-.119,.045),(s*.020,-.119,.085),(.005,.003)) for s in(-1,0,1)],.004));return np.maximum(d,y-.02)
    M=sculpt(f,(-.16,-.21,-.01),(.16,.03,1.20),.0032);M.smooth(2);M.paint(STUCCO,cav=.6,edge=.08,var=.05,streak=.30,dark='6a6252',seed=31,cs=(.004,.012));save('mon_orn_xt_console',[M],6000,300,ao=.45,ao_r=.12)
# ================================================================= 二校门: snail scroll on the end of each wing
def volute(side):
    """origin: centre of the drum's face (6.08, -.30, 4.432). A flat band that winds inwards three and a half turns, each about .55 of the one before (radii read off gate12.jpg and gate09.jpg), and steps up .019 m at every turn; a small blunt cone stands on the last step; no grooves (ref/gate12.jpg, gate09.jpg, gate02.jpg).
    Oval .41 x .305 as the drum; the band starts flush with the drum's face at the top. side +1 = east end seen from the front"""
    a,c=.41,.305;up=.019;h=.05;S=np.arange(-.29,3.7+h/2,h/2);RO=lambda s:np.interp(s,[.7,.78,.88,1,1.25,1.5,1.75,2,2.25,2.5,2.75,3,3.25,3.5,3.75,9],[1,.90,.775,.69,.595,.56,.50,.395,.325,.29,.25,.195,.16,.137,.12,.0])   # the step leaves the rim beside the wall
    ro=np.maximum(RO(S),.0);ri=np.where(S>2.7,.0,RO(S+1));L=up*np.minimum(S+.3,3.4)+.001;Lp=np.where(S<.7,-.012,L-up);th=np.pi/2-2*np.pi*S
    X=lambda r,y:np.stack([r*a*np.cos(th),-y,r*c*np.sin(th)],1);w=np.maximum(ro-ri,0);e1=np.minimum(.016,w*.3);e2=np.minimum(.045,w*.5);v=lambda q:ro-w*q
    G=[[X(ro,Lp),X(ro-e1,np.maximum(L-.006,Lp))],[X(ro-e1,np.maximum(L-.006,Lp)),X(ro-e2,L),X(np.minimum(v(.45),ro-e2),L-.001),X(np.minimum(v(.75),ro-e2),L-.003),X(ri,L-.004)]]
    P=[];F=[];n=0
    def add(g):
        nonlocal n
        g=np.stack(g);g=g+(g.mean(0)-g)*3e-4;k,m=g.shape[:2];I=np.arange(k*m).reshape(k,m)+n;p,q,r,t=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(),I[:-1,1:].ravel();P.append(g.reshape(-1,3));F.append(np.concatenate([np.stack([p,t,r],1),np.stack([p,r,q],1)]));n+=k*m
    for g in G:add(g)
    t=np.linspace(0,-2*np.pi,29);R_=.034;y0=up*3.4-.006      # small cone with a blunt tip
    add([np.stack([r*np.cos(t),np.full(29,-y),r*np.sin(t)*.92],1) for r,y in((R_,y0),(R_*.93,y0+.010),(R_*.66,y0+.024),(R_*.36,y0+.033),(.0004,y0+.036))])
    M=Mesh(np.concatenate(P),np.concatenate(F));f=M.F;x=M.P[f];k=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);print('  volute',len(f),'facing',np.sign(-k[:,1]).mean().round(2))
    if k[:,1].sum()>0:M=Mesh(M.P,f[:,::-1])
    x=M.P[M.F];M.F=M.F[np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)>1e-9]
    if side<0:M=Mesh(M.P*[-1,1,1],M.F[:,::-1])
    M.dirty();M.paint('dcd8cd',cav=.0,edge=.0,var=.05,streak=.22,dark='8a7f66',top=('b3a98f',.30),seed=42);save('mon_orn_gate_volute_'+('e' if side>0 else 'w'),[M],9000,300,ao=.45,ao_r=.10)
# ================================================================= 大礼堂: capitals of the portico, Ionic with corner scrolls and hollow-sided abacus
class Strips:
    """light mesh made of ruled strips with their own normals (crisp arrises, no reduction). add(g,out): g = rows of points (k,n,3); out = direction, or function of the face centres, that the faces look to"""
    def __init__(s):s.P=[];s.F=[];s.n=0
    def add(s,g,out,Q=None):
        g=np.stack([np.asarray(r,float) for r in g]);g=g+(g.mean(0)-g)*3e-4;k,m=g.shape[:2];I=np.arange(k*m).reshape(k,m);p,q,r,t=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(),I[:-1,1:].ravel();P=g.reshape(-1,3);F=np.concatenate([np.stack([p,t,r],1),np.stack([p,r,q],1)])
        x=P[F];N=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);k=np.linalg.norm(N,axis=1)>1e-9;F=F[k];N=N[k];c=x[k].mean(1);o=out(c) if callable(out) else np.asarray(out,float)
        if (N*o).sum()<0:F=F[:,::-1]
        for T in(Q or [np.eye(4)]):
            f=F if np.linalg.det(T[:3,:3])>0 else F[:,::-1];s.P.append(P@T[:3,:3].T+T[:3,3]);s.F.append(f+s.n);s.n+=len(P)
    def mesh(s):return Mesh(np.concatenate(s.P),np.concatenate(s.F))
class Paintwork:
    """painted relief as clean pieces instead of a height map: same calls as Rel (poly, strand, ball, sink, col, rim), but every colour has its own faces, so the outlines stay sharp. y0 = plane the heights count from"""
    def __init__(s,y0):s.S=Strips();s.C=[];s.y0=y0;s.col=None;s.rim=None;s.pl=[];s.up=0.
    def add(s,g,out,col):k=len(s.S.P);s.S.add(g,out);s.C+=[np.tile(lin(col),(len(p),1)) for p in s.S.P[k:]]
    def xyz(s,p,h):p=np.asarray(p,float);return np.c_[p[:,0],s.y0-np.broadcast_to(h,len(p)),p[:,1]]
    FR=np.array([0,-1.,0])
    def strand(s,pts,wd,top,base=0.,prof='round',cut=0.,taper=(0,0),**k):
        p=np.asarray(pts,float);L=np.linalg.norm(np.diff(p,axis=0),axis=1).sum();n=int(np.clip(L/.0135,5,24));p=spline(p,n) if len(p)>2 else np.linspace(p[0],p[-1],5);n=len(p);W=np.interp(np.linspace(0,1,n),np.linspace(0,1,np.size(wd)),np.atleast_1d(wd));s.up+=.00025
        t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);m=np.c_[-t[:,1],t[:,0]];p=np.concatenate([[p[0]-t[0]*W[0]*.7],p,[p[-1]+t[-1]*W[-1]*.7]]);m=np.concatenate([m[:1],m,m[-1:]]);W=np.r_[W[0]*.08,W,W[-1]*.08];lo=s.y0 if base==0 else base-.002;hi=base+top+s.up
        w=np.maximum(W-(s.rim[1] if s.rim else 0),W*.30);r=lambda q,h:s.xyz(p+m*np.asarray(q)[:,None],h);e=base+top*.62+s.up;c=s.rim[0] if s.rim else s.col
        for a in(1,-1):s.add([r(W*a,lo),r(W*a*.97,e-.003),r(w*a,e)],s.FR,c)
        s.add([r(w,e),r(w*.45,hi),r(-w*.45,hi),r(-w,e)],s.FR,s.col)
    def ball(s,c,r,top,base=0.,ang=0,cut=0.,**k):
        rx,rz=(r,r) if np.isscalar(r) else r;a=rad(ang);t=np.linspace(0,2*np.pi,12);s.up+=.00025;f=s.rim[1] if s.rim else 0;R_=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
        r=lambda d,h,k=1.:s.xyz(np.c_[max(rx-d,rx*.4)*k*np.cos(t),max(rz-d,rz*.4)*k*np.sin(t)]@R_.T+np.asarray(c),h+s.up)
        s.add([r(0,base-.002),r(0,base+top*.45),r(f,base+top*.66)],s.FR,s.rim[0] if f else s.col);s.add([r(f,base+top*.66),r(f,base+top*.92,.6),r(f,base+top,.01)],s.FR,s.col)
    @staticmethod
    def inset(p,d):
        q=p-np.roll(p,1,0);r=np.roll(p,-1,0)-p;q=q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9);r=r/np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-9);n=np.c_[-q[:,1]-r[:,1],q[:,0]+r[:,0]];n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);k=np.clip(n[:,0]*-r[:,1]+n[:,1]*r[:,0],.5,1);return p+n*(d/k)[:,None]
    @staticmethod
    def ccw(p):
        p=np.asarray(p,float);p=p[np.linalg.norm(p-np.roll(p,1,0),axis=1)>1e-5];x,y=p.T;return p if (x*np.roll(y,-1)-np.roll(x,-1)*y).sum()>0 else p[::-1]
    def poly(s,pts,top,bev=.006,cut=0.,dome=0.,**k):s.pl.append(dict(p=s.ccw(pts),top=top,bev=bev,col=s.col,rim=s.rim,h=[]))
    def sink(s,pts,level,col=None,bev=.006):
        p=s.ccw(pts);c=p.mean(0)[None];q=[l for l in s.pl if poly2(c[:,0],c[:,1],l['p'].tolist())[0]<0][-1];q['h'].append((p,level,col or q['col'],bev))
    def flat(s,loops,h,col):
        from mathutils.geometry import tessellate_polygon
        V_=[[V((x,z,0)) for x,z in l] for l in loops];F=np.array(tessellate_polygon(V_));P=s.xyz(np.concatenate(loops),h);x=P[F];N_=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);k=np.abs(N_[:,1])>1e-9;F=F[k];N_=N_[k];F=np.where((N_[:,1]>0)[:,None],F[:,::-1],F);s.S.P.append(P);s.S.F.append(F+s.S.n);s.S.n+=len(P);s.C.append(np.tile(lin(col),(len(P),1)))
    def mesh(s,flip=False):
        cl=lambda p:np.concatenate([p,p[:1]])
        for l in s.pl:
            p=l['p'];wall=lambda c:(lambda i:np.stack([mm[i][:,1],np.zeros(len(i)),-mm[i][:,0]],1))(np.argmin(((c[:,None,[0,2]]-md[None])**2).sum(2),1));md=(p+np.roll(p,-1,0))/2;mm=np.roll(p,-1,0)-p;b=min(l['bev'],.006);i1=s.inset(p,b);out=l['rim'][0] if l['rim'] else l['col']
            s.add([s.xyz(cl(p),s.y0),s.xyz(cl(p),l['top']-b*.8),s.xyz(cl(i1),l['top'])],wall,out)
            if l['rim']:i2=s.inset(p,b+l['rim'][1]);s.add([s.xyz(cl(i1),l['top']),s.xyz(cl(i2),l['top'])],s.FR,out)
            else:i2=i1
            s.flat([i2]+[h[0][::-1] for h in l['h']],l['top'],l['col'])
            for q,lv,c,bv in l['h']:q2=s.inset(q,min(bv,.004));s.add([s.xyz(cl(q),l['top']),s.xyz(cl(q2),lv)],s.FR,l['col']);s.flat([q2],lv,c)
        M=s.S.mesh();M.VC=np.concatenate(s.C)
        if flip:M2=Mesh(M.P*[-1,1,1],M.F[:,::-1]);M2.VC=M.VC;M=M2
        return M
def capital():
    """origin: column axis, height of the shaft's top ring (7.34 m); four sides alike: corner scrolls (the rear ones show below the front ones in ref/sculpt/orn_aud13f.jpg) with a small eye after two and three quarter turns, a knob under every scroll, eggs with shells and darts over a roll, hollow-sided abacus with a square flower block"""
    z0=7.34;Rv=.205;cz=7.90-.095-Rv-z0;an=22.;t1=A(math.cos(rad(an)),-math.sin(rad(an)),0).astype(float);n1=A(-math.sin(rad(an)),-math.cos(rad(an)),0).astype(float);cc=A(.560,-.560,cz)-t1*Rv*.985;S_=Strips();up=np.array([0,0,1.])
    def rot(k,mir=0):T=np.eye(4);c,q=[(1,0),(0,1),(-1,0),(0,-1)][k];T[:2,:2]=[[c,-q],[q,c]];return T@np.diag([-1. if mir else 1.,1,1,1])
    R4=[rot(k) for k in range(4)];R8=[rot(k,m) for k in range(4) for m in(0,1)]
    # scrolls: a rim that winds in two and three quarter turns to a small eye, shallow channel beside it
    RO=lambda v:Rv*np.interp(v,[0,.25,.5,.75,1,1.25,1.5,1.75,2,2.25,2.5,2.75,3,9],[1,.99,.965,.89,.775,.705,.64,.575,.51,.445,.385,.33,.27,.27]);v=np.r_[np.arange(0,1,1/20),np.arange(1,2,1/17),np.linspace(2,2.75,11)];th=2*np.pi*v
    D=lambda r,n,a=None:np.stack([cc+t1*x+up*z+n1*y for x,z,y in zip(r*np.sin(th),r*np.cos(th),n)]) if a is None else np.stack([cc+t1*a+up*r+n1*n])
    def row(f,n):   # f(v)=radius; the first points run level into the channel
        r=f(v);L=[cc+t1*a+up*r[0]+n1*n[0] for a in(-.20,)];return np.concatenate([np.stack(L),D(r,n)])
    h=.030+.026*(1-RO(v)/Rv);w=lambda v:np.interp(v,[0,1,2,2.75],[.033,.029,.023,.015]);ri=lambda v:np.maximum(RO(v+1),.0)
    b=np.where(v<1,-.115,h-.020);S_.add([row(lambda v:RO(v)*np.where(v<1,.76,1),b),row(lambda v:RO(v)-.001,h-.003)],lambda c:(lambda q:q-(q@n1)[:,None]*n1)(c-cc),R8)
    S_.add([row(lambda v:RO(v)-.001,h-.003),row(lambda v:RO(v)-w(v),h-.002)],n1,R8)
    S_.add([row(lambda v:RO(v)-w(v),h-.002),row(lambda v:RO(v)-w(v)*1.22,h-.014),row(lambda v:np.minimum(ri(v)+.002,RO(v)-w(v)*1.3),h-.013)],n1,R8)
    t=np.linspace(0,2*np.pi,13);S_.add([np.stack([cc+t1*r*math.sin(q)+up*r*math.cos(q)+n1*y for q in t]) for r,y in((.060,.030),(.045,.036),(.038,.056),(.021,.066),(.0005,.069))],n1,R8)
    # neck ring, bell under the abacus
    t=np.linspace(0,2*np.pi,31);lat=lambda L:[np.stack([r*np.cos(t),r*np.sin(t),np.full(len(t),z)],1) for r,z in L];ra=lambda c:c*[1,1,0]
    S_.add(lat([(.380,.0),(.436,.004)]),-up);S_.add(lat([(.436,.004),(.452,.018),(.452,.046),(.436,.062)]),ra);S_.add(lat([(.436,.062),(.402,.074)]),up);S_.add(lat([(.402,.074),(.424,.160),(.452,.262),(.425,.300),(.405,.47)]),ra)
    # roll under the eggs, a knob where it meets each scroll
    S_.add(lat([(.424,.100),(.446,.104),(.455,.120),(.449,.136),(.424,.142)]),ra)
    u=np.linspace(0,2*np.pi,9);S_.add([np.stack([A(-.262,-.400,.112).astype(float)+A(.036*k*math.cos(a),-y,.036*k*math.sin(a)) for a in u]) for k,y in((1.,.02),(.92,.074),(.01,.096))],lambda c:c-A(-.262,-.41,.112),R8)
    # eggs: narrow upright tongues in their shells with a dart between them; three show between the scrolls, the photo gives their pitch (.15 m)
    def tongue(q,wx,wz,rows,z=.225,n=9,a0=0.,a1=2*math.pi):
        d=np.array([math.cos(q),math.sin(q),0]);e=np.array([-d[1],d[0],0]);tl=up*1.+d*.22;c=d*.437+up*z;u=np.linspace(a0,a1,n);S_.add([np.stack([c+e*(wx+o)*k*np.sign(math.cos(a))*abs(math.cos(a))**.8+tl*(wz+o)*k*math.sin(a)+d*y for a in u]) for k,o,y in rows],d,R4)
    for i in(-1,0,1):
        q=math.radians(-90+19.*i);tongue(q,.031,.066,((1.,0,-.006),(.72,0,.024),(.01,0,.036)))
        tongue(q,.031,.066,((1,.008,-.004),(1,.011,.016),(1,.018,.016),(1,.020,-.006)),n=7,a0=math.pi*.93,a1=math.pi*2.07)
    for i in(-.5,.5):tongue(math.radians(-90+19.*i),.010,.060,((1.,0,-.004),(.45,0,.018),(.01,0,.020)),z=.222,n=5)
    # channel between the scrolls, hollow in plan, sagging below, a fillet above and below
    x=np.linspace(-.385,.385,9);s=np.clip(np.abs(x)/.36,0,1);yf=-(.425+.055*s*s);sg=.030*(1-s*s);zt=cz+Rv-.004-sg*.5;zb=cz+Rv-.105-sg;r=lambda z,dy:np.stack([x,yf+dy,z],1);f=np.array([0,-1.,0])
    S_.add([r(zt,0),r(zt-.017,0)],f,R4);S_.add([r(zt-.017,0),r(zt-.021,.014),r(zb+.024,.014),r(zb+.020,0)],f,R4);S_.add([r(zb+.020,0),r(zb,0)],f,R4);S_.add([r(zb,0),r(zb,.16)],-up,R4)
    # abacus: hollow sides, cut corners
    m=np.linspace(-.50,.50,9);side=[np.array([v_,-(.430+.140*(min(abs(v_),.60)/.565)**2)]) for v_ in m];O=[]
    for k in range(4):O+=[rot(k)[:2,:2]@q for q in side]
    O=np.array(O+[O[0]]);M_=(O/np.linalg.norm(O,axis=1)[:,None]);ab=lambda p,z:np.c_[O+M_*p,np.full(len(O),z)]   # O, M_ also serve the far level
    S_.add([ab(-.10,.452),ab(-.045,.455)],-up);S_.add([ab(-.045,.455),ab(-.012,.492),ab(.006,.510)],ra);S_.add([ab(.006,.510),ab(.024,.516)],-up);S_.add([ab(.024,.516),ab(.024,.560)],ra);S_.add([ab(.024,.560),ab(-.16,.560)],up)
    # flower: a flat, nearly square block from the top of the abacus down over the rim, notched into eight leaves, low heart
    t=np.linspace(0,2*np.pi,25)+math.pi/8;sq=.090/np.maximum(np.abs(np.cos(t)),np.abs(np.sin(t)))**.97*np.tile([.91,1.,1.],9)[:25]
    fl=lambda k,y:np.stack([sq*k*np.cos(t)*(1+.10*np.sin(t)),-.452-y*np.ones(25),.464+sq*k*np.sin(t)],1);nt=np.tile([.75,1,1],9)[:25]
    S_.add([fl(1,-.05),fl(1,.034*nt),fl(.93,.044*nt)],lambda c:(c-np.array([0,0,.464]))*[1,0,1],R4);S_.add([fl(.93,.044*nt),fl(.62,.042*nt),fl(.34,.022)],f,R4)
    u=np.linspace(0,2*np.pi,9);S_.add([np.stack([.030*k*np.cos(u),np.full(9,-.452-y),.464+.030*k*np.sin(u)],1) for k,y in((1,.016),(.80,.044),(.01,.052))],f,R4)
    M=S_.mesh();print('  capital',len(M.F));M.paint('d8d3c8',cav=.0,edge=.0,var=.13,streak=.38,dark='8a7c64',seed=51);M.keep=None;save('mon_orn_aud_capital',[M],7500,300,ao=.62,ao_r=.16)
    # far: bell, eight discs with their eyes, channel band, abacus plate
    S_=Strips();t=np.linspace(0,2*np.pi,11);S_.add(lat([(.400,.0),(.452,.03),(.415,.09),(.445,.26),(.405,.47)]),ra)
    u=np.linspace(0,2*np.pi,9);dc=lambda r,y,q:np.stack([cc+t1*r*math.sin(a)+up*r*math.cos(a)+n1*y for a in q]);S_.add([dc(Rv,.03,u),dc(0,.03,u)],n1,R8);S_.add([dc(Rv*.76,-.115,u[::2]),dc(Rv,.03,u[::2])],lambda c:c-cc,R8);S_.add([dc(.075,.035,u[::2]),dc(0,.085,u[::2])],n1,R8)
    S_.add([[(-.36,-.44,zb[0]),(.36,-.44,zb[0])],[(-.36,-.44,zt[0]),(.36,-.44,zt[0])]],f,R4);O=O[[0,4,8,9,13,17,18,22,26,27,31,35,0]];M_=M_[[0,4,8,9,13,17,18,22,26,27,31,35,0]];S_.add([ab(-.03,.455),ab(.024,.515),ab(.024,.560)],ra)
    m=S_.mesh();x=m.P[m.F];setfar('mon_orn_aud_capital',m.P,m.F[np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)>2e-5])
if 'console' in WHAT:console()
if 'volute' in WHAT:volute(1);volute(-1)
if 'capital' in WHAT:capital()
# ================================================================= 工字厅 gate hall: carved and painted corner brackets (雀替) under the eave beam
def queti(side):
    """origin: column face, front plane of the columns, underside of the beam. side +1 = reaches to +x from its column, -1 = mirror image. Traced from the centre bay in ref/sculpt/gongzi_full.jpg (crop 1190 x 636 px)"""
    f=homog([(30,55),(1165,42),(42,602),(1165,590)],[(0,0),(.79,0),(0,-.39),(.79,-.39)]);k=.0007;Q=lambda *a:f(a);c=lambda x,y:tuple(f([(x,y)])[0]);R=Paintwork(-.024)
    GOLD,BLUE,GRN,RED,WHT='b5a364','42568f','587d74','7a4f4a','b3bdb9'   # sampled in the photo, lifted to its white; WHT = the soft outline, not a hard white
    R.col=GRN;R.rim=(WHT,.005);R.poly(Q((1150,42),(1187,56),(1006,394),(980,386)),.013,.003)
    R.col=GOLD;R.rim=None
    lo=spline(f([(985,386),(930,346),(870,320),(800,306),(720,316),(650,346),(604,384)]),24);up=[c(30,55),c(1165,42)];L=[(30,55),(1165,42)]
    R.poly(np.concatenate([Q((1165,42),(990,388)),lo,Q((560,392),(480,402),(400,418),(376,424),(372,462),(352,474),(348,520),(318,568),(268,598),(42,602),(30,55))])[::-1],.021,.004)
    R.col=BLUE;R.rim=(WHT,.0022);R.strand(f([(606,388),(650,354),(720,326),(800,314),(870,328),(930,354),(976,388)]),14*k,.016,0,'flat')
    R.col=GOLD;R.rim=None;[R.strand(f([(x,y),(x+34,y-10),(x+62,y-2)]),8*k,.022,0,'round') for x,y in((388,432),(440,424),(492,414),(544,406))]
    # red grounds, cut below the gold frame
    R.sink(spline(f([(62,125),(66,98),(92,88),(160,86),(228,86),(254,98),(258,130),(262,250),(262,352),(160,360),(62,364),(60,250)]),80,True),.004,RED)
    R.sink(Q((318,352),(316,110),(324,92),(346,80),(700,76),(1096,72),(1030,184),(966,290),(930,272),(880,258),(800,250),(720,258),(660,278),(600,312),(540,334),(470,340),(430,338),(385,360)),.004,RED)
    R.rim=(WHT,.0024);g=.004;fl=lambda L,w,t=.016,cut=.004,pf='round',tp=(.0,.0):R.strand(f(L),[v*k for v in w],t,g,pf,cut,taper=tp)
    # left field: branch with two beans
    R.col=GRN;fl([(92,215),(92,130),(130,108),(182,112)],[9,11,11,8],.012);fl([(100,152),(150,160),(178,205),(200,262),(228,298)],[11,14,15,14,11]);fl([(176,236),(205,246),(236,244)],[10,11,9],.013);fl([(66,240),(108,238),(132,290),(152,330),(182,350)],[9,13,14,13,9]);fl([(70,318),(112,328),(160,346)],[9,12,10],.013)
    R.col=BLUE;R.rim=(WHT,.0055);R.ball(c(114,246),(52*k,25*k),.020,g,95,.005);R.ball(c(210,140),(58*k,29*k),.022,g,-50,.005)
    # blue leaves at the foot of the post
    R.rim=(WHT,.0024);R.poly(Q((226,268),(258,250),(258,354),(188,354),(196,326),(226,318)),.016,.004);R.poly(Q((318,250),(350,268),(352,308),(380,322),(376,352),(318,354)),.016,.004);R.poly(Q((356,280),(400,238),(428,286),(396,288),(372,304)),.015,.004)
    # right field: three rolled leaves on a running stem
    R.col=GRN;fl([(344,262),(366,212),(392,162)],[20,24,18]);R.col=WHT;fl([(346,136),(388,134),(436,112)],[7,15,6],.015)
    R.col=BLUE;fl([(402,172),(450,124),(520,100),(588,110),(634,146)],[12,18,19,18,12],.018);R.ball(c(622,128),(40*k,20*k),.020,g,15,.004)
    R.col=GRN;R.rim=(WHT,.0026);fl([(642,150),(644,212),(604,262),(540,280),(484,256),(464,204),(490,160),(540,150),(578,176),(570,212),(544,216)],[14,24,26,26,25,23,21,18,15,13,11],.020,.006);R.ball(c(546,212),17*k,.022,g,cut=.003);fl([(434,284),(452,262),(486,262)],[6,16,10],.014);fl([(414,190),(446,178),(468,146)],[6,16,6],.016)
    R.col=BLUE;fl([(652,196),(690,226),(740,240),(794,226),(824,196)],[10,16,17,16,10],.018);R.col=GRN;fl([(836,220),(850,160),(822,108),(766,90),(712,114),(700,158),(732,188),(772,176),(778,150)],[13,23,24,23,22,20,17,14,11],.020,.006);R.ball(c(768,158),14*k,.022,g,cut=.003);fl([(656,172),(690,160),(716,180)],[5,13,6],.016);R.col=BLUE;R.ball(c(818,200),(36*k,17*k),.021,g,-35,.004)
    fl([(860,134),(910,108),(968,98),(1018,112)],[10,16,16,10],.018);R.col=GRN;fl([(1016,140),(1010,200),(968,242),(918,240),(872,214)],[12,20,20,18,9],.019,.005);R.col=BLUE;fl([(888,212),(892,166),(934,148),(970,164),(962,192),(944,190)],[13,16,16,14,11,10],.019,.005);R.ball(c(1012,108),(34*k,17*k),.021,g,-75,.004);R.ball(c(968,132),(24*k,13*k),.020,g,-40,.003)
    # block, cartouche and tongue at the column
    R.rim=(WHT,.0065);R.col=BLUE;R.poly(Q((228,378),(356,378),(354,436),(334,460),(252,460),(230,438)),.030,.005);R.sink(Q((250,396),(338,396),(336,430),(324,444),(262,444),(250,430)),.026,BLUE,.003)
    R.rim=(WHT,.005);R.col='7d6a62';R.poly(Q((82,430),(214,430),(242,470),(228,486),(76,486),(64,458)),.026,.004);R.sink(Q((98,446),(204,446),(214,470),(92,470)),.016,'54403c',.004)
    R.rim=('bcc4be',.011);R.col='a5b0a8';R.poly(Q((66,508),(248,508),(284,482),(336,482),(332,526),(292,570),(240,588),(66,588)),.030,.012)   # lowest cell: pale grey-green, a darker brush stroke along its middle
    R.sink(Q((86,534),(170,534),(250,520),(262,524),(236,546),(180,558),(86,558)),.0285,'93a19a',.004)
    M=R.mesh(flip=side<0);n=len(M.F);P=M.P.copy();P[:,1]*=-1;B_=Mesh(P,M.F[:,::-1]);print('  queti',n)
    c=M.VC*(1+.07*Noise(62,.05)(M.P)+.05*Noise(63,.012)(M.P))[:,None];M.C=np.clip(c,0,1);B_.C=M.C.copy();name='mon_orn_gz_queti_'+('r' if side>0 else 'l');save(name,[M,B_],12000,300,ao=.5,ao_r=.06)
    # far: plate with its red ground and one scroll line
    ol=Paintwork.ccw(np.concatenate([Q((1165,42),(990,388),(870,320),(720,316),(604,384),(376,424),(352,474),(318,568),(268,598),(42,602),(30,55))]));gr=[Q((62,100),(258,100),(258,352),(62,360)),Q((318,110),(1096,76),(966,290),(800,250),(540,334),(330,352))]
    P=[];F=[];C=[]
    def pl(p,y,col):
        from mathutils.geometry import tessellate_polygon
        for t in tessellate_polygon([[V((a,b,0)) for a,b in p]]):
            x=np.array([(p[i][0]*side,y,p[i][1]) for i in t]);no=np.cross(x[1]-x[0],x[2]-x[0])[1];x=x if no*y>0 else x[::-1];k=len(P);P.extend(x);F.append([k,k+1,k+2]);C.append(lin(col)*.8)
    for y in(-1,1):
        pl(ol,.044*y,GOLD);[pl(q,.046*y,RED) for q in gr];pl(Q((66,508),(248,508),(330,482),(310,555),(240,588),(66,588)),.046*y,'a5b0a8');pl(Q((234,384),(350,384),(338,452),(250,452)),.046*y,BLUE)
        for a,b,e in(((100,130),(200,330),GRN),((370,190),(620,170),BLUE),((600,230),(840,130),GRN),((840,190),(1010,150),BLUE)):A_,B2=np.array(a,float),np.array(b,float);m=(B2-A_)[::-1]*[-1,1];m=m/np.linalg.norm(m)*28;pl(Q(A_-m,B2-m,B2+m,A_+m),.048*y,e)
    for a,b in zip(ol,np.roll(ol,-1,0)):
        k=len(P);P.extend([(a[0]*side,-.044,a[1]),(b[0]*side,-.044,b[1]),(b[0]*side,.044,b[1]),(a[0]*side,-.044,a[1]),(b[0]*side,.044,b[1]),(a[0]*side,.044,a[1])]);f=[[k,k+1,k+2],[k+3,k+4,k+5]];F.extend(f if side>0 else [q[::-1] for q in f]);C.extend([lin(GOLD)*.7]*2)
    setfar(name,P,F,C)
if 'queti' in WHAT:queti(1);queti(-1)
