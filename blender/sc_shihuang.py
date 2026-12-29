"""mon_shihuang: 施滉 (1900-1934), bronze relief portrait on a white marble panel on the outside wall of 三教.   blender -b -P blender/sc_shihuang.py [-- draft]
IDEA  the camera of the photo ref/street/web_shihuang_relief.jpg is solved from the 22 corners and joints of its slabs (residual 0.5 px), the relief is then modelled as a height d(u,v) above the marble IN PHOTO PIXELS:
      every contour is drawn where the photo has it, the depth is set by hand.  relief() needs numpy only (python3 blender/sc_shihuang.py OUT.jpg = quick shaded look beside the photo); build() makes mesh, glasses, panel and saves.  See research/sc_shihuang.md"""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YF=-.055;Z0=1.6;SC=4.0/3.216;F=586.559                                  # face of the marble, bottom edge, scale (panel 4.00 m wide), focal length in px of the 482 px photo
CAM=np.array([.881*SC,YF+(-3.839+.055)*SC,Z0+(1.296-1.6)*SC])
def _rot(r):
    t=np.linalg.norm(r);k=r/t;C=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+math.sin(t)*C+(1-math.cos(t))*C@C
RC=_rot(np.array([-16.27,10.133,-1.606]))@np.array([[1,0,0],[0,0,-1],[0,1,0.]])
def un(u,v,d=0.):
    """photo pixel + height above the marble (m) -> world"""
    u,v,d=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float),np.asarray(d,float));r=np.stack([(u-241)/F,(v-156)/F,np.ones(u.shape)],-1)@RC;return CAM+r*((YF-d-CAM[1])/r[...,1])[...,None]
def pro(P):c=(np.asarray(P,float)-CAM)@RC.T;return np.stack([241+F*c[...,0]/c[...,2],156+F*c[...,1]/c[...,2]],-1)
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k):return -smin(-a,-b,k)
def cr(pts,n=40,closed=False):
    p=np.array(pts,float);q=np.concatenate([p[-1:],p,p[:2]]) if closed else np.concatenate([[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]]);o=[]
    for i in range(len(q)-3):
        a,b,c,d=q[i:i+4]
        for t in np.linspace(0,1,12,endpoint=False):o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(p[0] if closed else p[-1]);o=np.array(o);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))];s=np.linspace(0,l[-1],n);return np.stack([np.interp(s,l,o[:,k]) for k in range(o.shape[1])],1)
def near(U,V,pl):
    """distance to a polyline, place along it 0..1, signed side (>0 = right of travel on the picture)"""
    best=np.full(U.shape,1e9);T=np.zeros(U.shape);S=np.zeros(U.shape);m=len(pl)-1;L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pl,axis=0),axis=1))]
    for i in range(m):
        a,b=pl[i],pl[i+1];e=b-a;l2=max(e@e,1e-12);t=np.clip(((U-a[0])*e[0]+(V-a[1])*e[1])/l2,0,1);x=U-a[0]-e[0]*t;y=V-a[1]-e[1]*t;d=x*x+y*y;k=d<best;best=np.where(k,d,best);T=np.where(k,(L[i]+t*(L[i+1]-L[i]))/L[-1],T);S=np.where(k,np.sign(e[0]*y-e[1]*x),S)
    return np.sqrt(best),T,S
def inside(U,V,pl):
    s=np.zeros(U.shape,bool);n=len(pl)
    for i in range(n):
        (ax,ay),(bx,by)=pl[i],pl[(i+1)%n]
        if ay!=by:s^=((ay>V)!=(by>V))&(U<(bx-ax)*(V-ay)/(by-ay)+ax)
    return s
def sd(U,V,pl):
    """signed distance to a closed polygon, negative inside"""
    p=np.array(pl,float);d,_,_=near(U,V,np.r_[p,p[:1]]);return np.where(inside(U,V,p),-d,d)
def tps(pts,U,V,lam=3.):
    p=np.array(pts,float);n=len(p);k=lambda r2:.5*r2*np.log(np.maximum(r2,1e-9));K=k(((p[:,None,:2]-p[None,:,:2])**2).sum(-1))+np.eye(n)*lam;Q=np.c_[np.ones(n),p[:,:2]];W=np.linalg.solve(np.block([[K,Q],[Q.T,np.zeros((3,3))]]),np.r_[p[:,2],np.zeros(3)]);o=W[n]+W[n+1]*U+W[n+2]*V
    for i in range(n):o=o+W[i]*k((U-p[i,0])**2+(V-p[i,1])**2)
    return o
G=lambda x:np.exp(-x*x)
# ---------------------------------------------------------------- the drawing, photo pixels
OUT=[(101,189),(97,189.2),(92,186),(87.3,181),(85.6,174),(84.7,166),(85.6,160),(88.6,156),(89.3,150),(88.4,142),(88.1,136),(89,128),(91,120),(93.8,112.5),(97,107),(101,102),(106,97.6),(112,94),(119,91.4),(127,89.2),(135,88),(143,87.3),(150,87.6),(157,88.8),(163,90.4),(168,92.6),(172.5,95.8),(175.6,100),(177,105),(176.8,111),(175.3,117),(173.4,121.5),(174.2,127),(175.8,133),(177.6,139),(179,146),(179.8,154),(179.6,163),(178.6,170),(176.8,178),(174.4,185),(171.8,192),(170.2,199),(168.7,206),(166.5,212.5),(164,217.5),(164.4,222),(166.4,229),(167.6,237),(168.6,243.6),(166,247),(161,249),(150,250.6),(138,250.4),(125,248.8),(112,245.6),(100,241.8),(92,238.6),(89.6,235.6),(91.3,228),(93.6,219.5),(96,212.4),(98.6,209),(99.8,200),(100.6,192)]
JAW=[(101.5,150),(102,170),(102.4,184),(103,189),(105.4,195),(108.4,200),(113,204.3),(119,208),(127,211.6),(135,214.6),(143,217),(150,218.2),(156.5,218.2),(161.5,217),(166,213.5)]
HAIRL=[(109,152),(110,142),(113.5,132),(116.5,124),(119,117),(122.5,112.3),(128,109.9),(134,108.3),(141,106.2),(148,104.8),(154,104.6),(160,106.8),(165,110.6),(169,115.6),(172.4,121.8)]
COLT=[(95.5,211.4),(104,213.2),(112,215.2),(122,218.2),(132,220.4),(140,222.2),(146,225),(150.2,229),(153.6,234),(157.6,241.5),(159.5,250)]
RIMN=[(126.6,152.5),(127.8,146.8),(131.3,142),(136,139.5),(141,139),(146,140.8),(150,144.6),(152,150),(151.6,156),(149,161.5),(144.6,165.4),(139.2,166.8),(133.8,165),(129.4,160.4)]
RIMF=[(165,152.5),(165.8,146.5),(168.8,142),(173.2,139.9),(178,140.8),(182,143.8),(184.9,148),(186,152),(184.8,157),(182,161.4),(178,164.7),(174.2,165),(169.6,162.6),(166.2,158.2)]
def relief(st=.25):
    """-> U,V,d (m above the marble), sd (px, <0 inside), masks for the colours"""
    us=np.arange(82,190.01,st);vs=np.arange(84,253.01,st);U,V=np.meshgrid(us,vs);X=dict(st=st);out=cr(OUT,260,True)[:-1];so=sd(U,V,out);e=np.maximum(-so,0)
    # ---- the head without nose, eyes, lips
    face=tps([(125,118,.180),(140,112,.202),(155,110,.204),(167,116,.182),(128,130,.206),(142,127,.228),(157,125,.232),(168,127,.207),(174,131,.170),(95,130,.092),(100,115,.095),(110,104,.105),(104,135,.130),(112,125,.155),(118,140,.188),(106,155,.146),(112,165,.166),(128,142,.212),(140,138,.234),(152,140,.243),(158,140,.247),(166,139,.236),(175,140,.190),
        (120,158,.192),(128,168,.214),(138,171,.226),(118,178,.190),(130,185,.212),(145,178,.230),(172,170,.212),(176,165,.187),(178.5,156,.168),(175,178,.186),(172,186,.188),(158,150,.236),(160,160,.236),(160,170,.238),(160,180,.241),(157,189,.243),(145,189,.230),(168,189,.213),
        (157,200,.236),(157,208,.247),(150,214,.234),(163,212,.222),(140,206,.224),(128,200,.206),(118,195,.184),(109,190,.160),(105,180,.148),(168,200,.192),(167,208,.186),(113,202,.165),(127,210,.190),(143,215.5,.212),(156,217,.216)],U,V)
    f=face.copy()
    bump=lambda c,r,h,a=0.:(lambda x,y:h*np.exp(-((x*math.cos(a)+y*math.sin(a))/r[0])**2-((-x*math.sin(a)+y*math.cos(a))/r[1])**2))(U-c[0],V-c[1])
    def line(pts,w,h,kind='ridge',tp=(.2,.2),side=1,n=0):
        """brush line: ridge | groove | step (the side right of travel is raised and fades over w)"""
        p=cr(pts,n or 24);lo,hi=p.min(0)-3*w,p.max(0)+3*w;i0,i1=np.searchsorted(us,(lo[0],hi[0]));j0,j1=np.searchsorted(vs,(lo[1],hi[1]));o=np.zeros(U.shape);k=(slice(j0,j1),slice(i0,i1));q,t,s=near(U[k],V[k],p);a=sst(0,max(tp[0],1e-6),t)*sst(0,max(tp[1],1e-6),1-t) if max(tp)>0 else 1
        x=q/w;g=G(x) if kind=='ridge' else -G(x) if kind=='groove' else (lambda y:sst(-.12,.12,y)*np.clip(1-y,0,1))(x*s*side);o[k]=h*g*a;return o
    # eye sockets, brow ridge, cheek planes
    f+=bump((139,150),(11,6.6),-.026)+bump((171.5,150),(6.6,6.2),-.026)
    f+=line([(126,146),(130,140.4),(136,137.2),(143,136.3),(149,136.9),(155,138.8)],2.6,.021,tp=(.35,.2))+line([(159.4,139.4),(164.6,137.8),(170.4,136.7),(175.8,138.2)],2.3,.019,tp=(.2,.2))+line([(150.6,138.2),(157.4,139.4),(163.4,138.4)],2.4,.012,tp=(.3,.3))
    f+=bump((126,170),(12,8),.006,.4)+bump((149,196),(6,8),-.003)+line([(149.5,176),(145,181),(142,187)],2.6,-.0035,tp=(.3,.4))
    # eyes: ball, lids with a clear edge, iris a clean disc
    for (lid,low,ball,iris,ri,hb) in(([(128.6,152.6),(132.4,150.4),(138,148.8),(144,148.6),(148.4,150.2),(151,152.4)],[(128.6,152.6),(134,153.9),(140.5,154.2),(146.6,153.7),(151,152.4)],((140,151.4),(10.5,6.4)),(144.0,150.6),3.2,.021),([(164.6,151.6),(167.2,149.0),(171,147.5),(174.6,148),(177.6,150)],[(164.6,151.6),(168.4,153.5),(173,153.6),(177.6,150)],((171,151),(6.6,6)),(172.4,150.4),2.6,.021)):
        f+=bump(*ball,hb);L_=cr(lid,30);W_=cr(low,30);open_=sd(U,V,np.r_[L_,W_[::-1][1:-1]]);f+=-.0105*sst(.6,-.9,open_)                        # the opening lies back behind both lids
        dl,tl,sl=near(U,V,L_);f+=.0056*G((dl-.8)/1.0)*(sl<0)*sst(0,.12,tl)*sst(0,.12,1-tl);c=L_+np.array([0,-1])*(1.2+1.7*np.sin(np.linspace(0,math.pi,30)))[:,None];f+=line(c,.85,-.0048,tp=(.2,.2))
        f+=line([(p[0],p[1]+.6) for p in low],1.1,.0055,tp=(.2,.2))+line([(p[0],p[1]+3.2) for p in low],1.6,-.0022,tp=(.3,.3))
        ir=np.hypot(U-iris[0],V-iris[1]);k=open_<.1;f+=sst(.3,-.6,open_)*(.0052*sst(ri+.4,ri-.4,ir)-.0036*G(np.hypot(U-iris[0]-.1,V-iris[1]-.35)/.95))
    # nose: long, straight, narrow, crisp bridge; h(t) above the face, planes fall to both sides
    R_=cr([(157.6,142),(159.0,149),(160.6,156.5),(162.0,163.5),(162.8,169.2)],60);dn,tn,sn=near(U,V,R_);v_=(V-142)/27.2;hh=np.interp(v_,(-.12,0,.12,.35,.7,.93,1.02,1.10,1.19,1.27),(0,.003,.012,.032,.055,.068,.062,.040,.010,0));wn=np.interp(v_,(0,.3,.7,1.,1.2),(5.4,6.0,7.8,9.4,9.0));wf=np.interp(v_,(0,.3,.7,1.,1.2),(4.4,4.6,5.2,6.0,6.0))
    uu=U-np.interp(V,R_[:,1],R_[:,0]);x=np.where(uu<0,-uu/wn,uu/wf);pr=np.clip(1-(np.sqrt(np.maximum(x-.13,0)**2+.004)-.063)/.87,0,1);pr=pr**1.55;f+=hh*pr
    f+=bump((162.4,168.6),(3.1,3.4),.008)
    al=lambda c,r,h:(lambda q:np.where(q>0,h*np.clip(q,0,1)**.6,np.maximum(q*.05,-.3)))(1-((U-c[0])/r[0])**2-((V-c[1])/r[1])**2)
    f=smax(f,face+al((155.0,171.0),(4.6,4.7),.027),.018);f=smax(f,face+al((167.6,170.0),(2.8,4.0),.026),.014)
    f+=line([(152.4,166.6),(150.6,169.6),(150.5,173),(152.2,175.6)],.8,-.007,tp=(.35,.2))+line([(153.2,174.8),(155.6,174.0),(158.4,174.2),(160,175.0)],1.0,-.009,tp=(.2,.2))+line([(164.4,174.8),(166.4,173.6),(168.4,173.4)],.9,-.007,tp=(.2,.2))+line([(151.8,175.4),(155.6,174.9),(159.4,176),(163.4,176),(167,174.6),(169.4,173)],1.1,-.0075,tp=(.12,.12))
    f+=line([(160.4,176.5),(160.6,180.5),(160.4,184.4)],1.3,-.0028,tp=(.5,.4))
    # mouth: closed, full, clean-cut, cupid's bow, shadow under the lower lip
    mo=cr([(142.6,190.4),(147,189.9),(152,189.5),(156.6,189.4),(159.6,190.1),(162.6,189.4),(166,189.2),(168.8,189.0)],60);up=cr([(142.6,190.4),(147.5,187.6),(152.6,185.6),(157.2,184.5),(160,185.4),(162.8,184.5),(166,186.2),(168.8,189.0)],60);lo_=cr([(142.6,190.4),(148,193.0),(153.6,194.5),(159.6,195.1),(164.6,193.5),(168.8,189.0)],60)
    f+=bump((157,190),(13,9),.010)
    zt=np.interp(U,up[:,0],up[:,1]);zm=np.interp(U,mo[:,0],mo[:,1]);zl=np.interp(U,lo_[:,0],lo_[:,1]);on=sst(142.4,147,U)*sst(169.2,165.5,U);a=np.clip((zm-V)/np.maximum(zm-zt,.3),-1,2);b=np.clip((V-zm)/np.maximum(zl-zm,.3),-1,2)
    pu=np.where((a>=0)&(a<=1),.0135*np.clip(a,0,1)**.8-.0035,0);pu=np.where((a>1),.0100*np.clip(1-(zt-V)/1.5,0,1)**2,pu);pl_=np.where((b>=0)&(b<=1),.0165*np.sin(np.pi*np.clip(b*.80+.17,0,1))**.75,0);f+=on*np.where(V<zm,pu,pl_)
    f+=line(mo,.75,-.0085,tp=(.06,.06))+line([(141.6,190.2),(143,191)],1.5,-.005,tp=(0,0))+line([(149,196.0),(154,197.8),(159.6,198.4),(165,196.6)],2.0,-.010,tp=(.3,.3))
    f+=bump((158,208),(7.5,6),.007)
    # jaw: steep below the ear lobe, rounded corner, low and nearly flat to a broad chin; round it off, neck well below it
    j_=cr(JAW,120);dj,tj,sj=near(U,V,j_);un_=(sj>0)&(V>182)|(V>219)|((U<102.5)&(V>182));sj_=np.where(un_,dj,-dj);sj_=np.where((U>166)&(V<213)|(V<182),-9,sj_)
    f-=.034*np.clip(1+sj_/6.5,0,1)**2.2*sst(181,189,V)*sst(-9,-6.5,sj_)
    neck=tps([(100,195,.070),(100,205,.070),(108,207,.085),(120,214,.108),(135,219,.128),(150,223,.140),(160,225,.132),(166,232,.10),(110,225,.09),(150,240,.14)],U,V)
    jn=sst(182.5,190.5,V);d=np.where(sj_>0,f*(1-jn)+smin(f,neck+.10*np.clip(1-sj_/2.2,0,1)**1.5,.006)*jn,f);d=smax(d,neck,.004)
    X['sj']=sj_
    # hair: skull + thickness; the quiff is a soft roll over the hairline
    hl=cr(HAIRL,160);dh,th,sh=near(U,V,hl);up_=(sh<0);hs=np.where(up_,dh,-dh);hs=np.where((V>152)&(U>=109),-9,hs)
    skull=tps([(90,150,.082),(100,150,.120),(89,136,.072),(98,135,.108),(108,145,.150),(92,120,.072),(102,118,.110),(112,120,.156),(98,106,.075),(106,108,.112),(116,110,.165),(108,97,.080),(116,100,.135),(125,103,.187),(122,91,.085),(130,95,.160),(136,101,.208),(143,88,.092),(145,94,.182),(148,100,.216),(157,89.5,.096),(157,95,.192),(158,101,.218),(168,93,.098),(167,99,.190),(167,106,.202),(175.5,103,.10),(172,108,.170),(173.5,117,.13)],U,V,2.)
    qf=sst(.33,.52,th);roll=.0020+.0035*qf;hair=skull+.003*sst(0,3,hs);hair=smax(hair,face+roll*sst(0,3.5,hs),.020);wt=sst(-.2-4.2*(1-qf),.9+2.0*(1-qf),hs)
    # strands follow keyed curves from the hairline back over the head
    KEY=[[(109,150),(104,150),(98,152),(91,155)],[(111,139),(105,138),(98,140),(90,144)],[(115,128),(107,125),(99,127),(90,134)],[(119,117),(110,113),(102,115),(93,122)],[(124,111.6),(115,108),(107,107),(98,112)],[(132,108.8),(124,103),(115,99),(104,102)],[(140,106.4),(134,98.5),(126,94),(113,95)],[(149,104.8),(145,96.5),(138,91.5),(124,91)],[(157,105.4),(156,97),(150,91),(137,88.6)],[(165,110.6),(167,101),(161,93),(149,88.4)],[(170.5,118),(174,107),(170,97),(159,89.8)]]
    KC=np.array([cr(k,24) for k in KEY]);r=np.random.default_rng(5);hd=np.zeros(U.shape)
    def lock(s,t0,t1,w,h,kd='ridge',wob=.5,tp=(.25,.45)):
        y=np.clip(s,0,1)*(len(KC)-1);i=min(int(y),len(KC)-2);c=KC[i]*(1-y+i)+KC[i+1]*(y-i);k=np.linspace(t0,t1,7)*23;p=np.stack([np.interp(k,np.arange(24),c[:,j]) for j in(0,1)],1);b=r.normal(0,wob,2);p=p+np.sin(np.linspace(0,math.pi*r.uniform(.6,1.4),7))[:,None]*b;return line(p,w,h,kd,tp,n=14)
    for i in range(16):s=.36+.63*(i+.5)/16+r.normal(0,.012);hd+=lock(s,.0,r.uniform(.55,.95),r.uniform(1.5,2.2),r.uniform(.0030,.0065),wob=.9,tp=(.12,.5));hd+=lock(s+.02,.02,r.uniform(.4,.85),r.uniform(.55,.8),-r.uniform(.003,.0065),wob=.9,tp=(.10,.5))
    for i in range(105):s=r.uniform(.33,1);t=max(0,r.uniform(-.1,.45));hd+=lock(s,t,min(1,t+r.uniform(.35,.6)),r.uniform(.50,.85),r.choice((-1,-1,1))*r.uniform(.0018,.0042),wob=.7,tp=(.3,.4))
    for i in range(170):s=r.uniform(0,.42);t=r.uniform(-.1,.7);t=max(t,0);hd+=lock(s,t,min(1,t+r.uniform(.18,.38)),r.uniform(.45,.75),r.choice((-1,1))*r.uniform(.0010,.0021),wob=.5,tp=(.35,.4))
    wt=wt*sst(163,155,V);hd=hd*(.25+.75*sst(0,3,hs));hair=(face+roll*sst(0,3.5,hs))*(1-sst(.5,9,hs))+hair*sst(.5,9,hs)
    for p_,w_,h_ in(([(120.5,112.6),(126,111),(131,109.6),(136,108.6)],1.3,-.005),([(116,111),(124,108.8),(130,106.6),(134,103.4)],1.3,-.005),([(111,113),(118,109.6),(125,106)],1.1,-.004),([(141,104.4),(137.4,98),(138,92)],1.2,-.006),([(147.4,103.2),(143.6,96.6),(139.6,91)],1.3,-.0065),([(144.4,104),(140.6,98),(138.6,91.4)],1.6,.005)):hd+=line(p_,w_,h_,tp=(.35,.5))
    d=d*(1-wt)+(hair+hd)*wt;X['hair']=wt;X['qf']=qf
    # ear
    ea=[(102.2,160),(99.6,156.8),(95.5,154.6),(91,154.8),(87,157.6),(84.6,162),(84,168),(85,175),(87,181.4),(92,186.6),(97,189.8),(101.2,189.4),(102.6,184),(102.4,174)];se=sd(U,V,cr(ea,90,True)[:-1]);er=.098+.0016*(U-92)+0*V;er=er+line([(101.6,162),(99,158),(95,156.4),(91,157),(87.6,160.6),(86.6,167),(87.6,175),(90,181),(94,185.6),(98.5,187)],1.7,.020,tp=(.08,.12),n=50)
    er+=line([(97.6,162),(94,165),(92.4,170),(93,176),(95.6,180.4)],1.5,.013,tp=(.2,.2))+bump((97.6,172),(3.0,5.2),-.030)+line([(92,160.5),(89.9,165),(89.8,172),(91.6,178.4)],.9,-.010,tp=(.2,.2))+bump((101.2,171),(1.4,2.6),.018)+bump((97.6,184.6),(3.6,3.4),.012)
    w=sst(.7,-.7,se);d=d*(1-w)+np.where(se<0,er,d)*w;d-=.004*G(np.maximum(se,0)/1.0)*(se>=0)*(U>99);X['ear']=se
    # collar
    ct=cr(COLT,90);dc,tc,sc=near(U,V,ct);ins=np.where(sc>0,dc,-dc);col=tps([(94,215,.080),(90,234,.076),(104,216,.112),(104,238,.112),(120,220,.142),(120,243,.140),(136,223,.160),(138,246,.156),(150,235,.170),(152,246,.160),(160,246,.140),(167,240,.10)],U,V)
    d=np.where(ins>-1.,smax(d-.006*sst(-1.4,.2,ins),(col+.004*G((ins-1.5)/1.2))-.06*(1-sst(-1.2,1.1,ins)),.008),d)
    rt=cr([(163.2,218.5),(160.6,226),(158,234),(156.6,241.5)],40);dr,tr,sr=near(U,V,rt);rr=np.where((sr<0)&(V>217),dr,-dr);cr_=tps([(163,222,.130),(160,234,.146),(166,232,.112),(167.5,242,.104),(159,246,.146)],U,V);d=np.where((ins<0)&(rr>-.6),smax(d,cr_-.05*(1-sst(-.6,.9,rr)),.005),d)
    f_=line([(124,231.6),(133,235.6),(142,239),(150,241.4),(157,242.6)],.9,-.008,tp=(.45,.05))+line([(125,230.4),(134,234),(143,237.3),(151,239.6),(156.4,240.8)],1.1,.006,tp=(.45,.05))+line([(157,241),(158.6,245),(159.6,250)],.8,-.008,tp=(.1,0))+line([(100,221),(112,226),(122,231)],3,.003,tp=(.4,.4));d+=f_*(ins>-.5);X['ins']=ins
    # contour: rounded edge; where the photo looks onto the side walls (right, below) the wall runs straight back to the marble
    p=np.r_[out,out[:1]];q,t,_=near(U,V,p);tg=np.gradient(cr(OUT,260,True),axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];tg=np.stack([np.interp(t*259,np.arange(260),np.convolve(np.r_[tg[-8:-1,j],tg[:,j],tg[1:8,j]],np.ones(15)/15,'valid')) for j in(0,1)],-1);n=np.stack([tg[...,1],-tg[...,0]],-1);w0=pro(un(U,V,0.))-pro(un(U,V,.1)+np.array([0,0,0]))
    A=un(U,V,.1);B=A.copy();B[...,1]=YF;wv=(pro(B)-pro(A))/.1;s=np.maximum((wv*n).sum(-1),0)                              # px of side wall seen per metre of depth
    X['s']=s;WH=.066+.030*sst(236,244,V);X['WH']=WH;s1=np.maximum(s,2);e0=WH*s1;lim=np.where(e<e0,e/s1,WH+.20*(1-np.exp(-(e-e0)/2.5)))+.085*sst(13,1,s);d-=.030*np.clip(1-e/4.,0,1)**2*sst(13,1,s);d=smin(d,lim,.022);d=np.maximum(d,np.where(s>3,0,.03));X['e']=e
    return U,V,np.maximum(d,0),so,X
def rims(U,V,d):
    """glasses: centre lines (u,v,height) and radius in m: rims rest on brow and cheek, bridge on the root of the nose, one thin temple bar to the ear"""
    st=U[0,1]-U[0,0]
    def h(p,r=3):
        i=np.clip(((p[:,0]-U[0,0])/st).round().astype(int),0,U.shape[1]-1);j=np.clip(((p[:,1]-V[0,0])/st).round().astype(int),0,U.shape[0]-1);return np.max([d[np.clip(j+a,0,U.shape[0]-1),np.clip(i+b,0,U.shape[1]-1)] for a in(-r,0,r) for b in(-r,0,r)],0)
    r=.0068;L=[];rn=cr(RIMN,73,True);z=h(rn);A=np.c_[rn-rn.mean(0),np.ones(73)];w=np.linalg.lstsq(A,z,rcond=None)[0];pn=A@w;zn=np.maximum(pn,z+r*.35)*.6+(z+r*.35)*.4;zn=np.maximum(zn,z+r*.3);zn=cr(np.c_[np.arange(73),zn][::4],73)[:,1];zn[-1]=zn[0];L.append((np.c_[rn,zn],r,True))
    rf=cr(RIMF,73,True);z=h(rf);k=(rf[:,0]<175)&(z>.15);A=np.c_[rf-(175,152),np.ones(73)];w=np.linalg.lstsq(np.r_[A[k],[[0,0,3]]],np.r_[z[k],3*np.median(z[k])-.0],rcond=None)[0];w[0]=np.clip(w[0],-.0030,-.0012);pf=A@w;pf+=np.percentile((z+r*.4-pf)[k],80);L.append((np.c_[rf,np.maximum(pf,np.where(rf[:,0]<177,z+r*.3,0))],r,True))
    b=cr([(151.9,149.6),(154.8,148.6),(158.6,148.2),(162.2,148.8),(165.1,150.6)],20);z=h(b,2)+r*.4;z[0]=max(z[0],np.interp(149,rn[18:36,1],zn[18:36]));L.append((np.c_[b,z],r*.6,False))
    t=cr([(126.8,154.0),(118,153.6),(110,153.5),(102.4,153.9)],30);L.append((np.c_[t,h(t,1)+r*.15],r*.62,False));t=cr([(127.0,154.0),(122.6,154.1)],6);L.append((np.c_[t,h(t,1)+r*.5],r*1.0,False))
    e=L[1][0];e=e[np.argmax(e[:,0])];L.append((np.array([(186.2,151.6,e[2]),(182,152.0,e[2]*.86),(177.6,152.3,.165)]),r*.7,False));L.append((np.array([(186.4,150.4,e[2]),(186.4,152.8,e[2])]),r*1.35,False));return L
def shade(o,view=None,K=8,photo=True,L=(.15,-.62,.77),box=(82,84,190,253)):
    """quick look: photo beside the relief from the photo's camera (numpy only)"""
    from PIL import Image
    U,V,d,so,X=relief(1/K*1.);g=d.copy();m=so<0
    for c,r,cl in rims(U,V,d):
        p=c[:,:2];lo,hi=p.min(0)-2,p.max(0)+2;k=(slice(*np.searchsorted(V[:,0],(lo[1],hi[1]))),slice(*np.searchsorted(U[0],(lo[0],hi[0]))));q,t,_=near(U[k],V[k],p);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];z=np.interp(t,l/l[-1],c[:,2]);rp=r/.0079;w=q<rp;g[k]=np.where(w,np.maximum(g[k],z+np.sqrt(np.maximum(r*r-(q*.0079)**2,0))),g[k]);m[k]|=w
    def blur(a,n):
        c=np.cumsum(np.pad(a,((n+1,n),(0,0)),mode='edge'),0);a=(c[2*n+1:]-c[:-2*n-1])/(2*n+1);c=np.cumsum(np.pad(a,((0,0),(n+1,n)),mode='edge'),1);return (c[:,2*n+1:]-c[:,:-2*n-1])/(2*n+1)
    P=un(U,V,g);a=np.gradient(P,axis=1);b=np.gradient(P,axis=0);N=np.cross(b,a);N/=np.linalg.norm(N,axis=2,keepdims=True);N*=np.sign(-N[...,1:2]+1e-9)*1.;L=np.array(L)/np.linalg.norm(L);s=.75*np.clip(N@L,0,1)+.28*(.5+.5*N[...,2])+.12*np.clip(-N[...,1],0,1)
    ao=sum(np.clip((blur(blur(g,n),n)-g)/k,0,1)*w for n,k,w in((int(1.*K),.012,.5),(int(3*K),.035,.45)));s=s*(1-.75*np.clip(ao,0,1));c=np.array([.30,.235,.165])[None,None]*s[...,None]*1.35;c=np.where(m[...,None],c,np.array([.78,.80,.80]));im=Image.fromarray((np.clip(c,0,1)**(1/1.6)*255).astype('u1'))
    ph=Image.open(ROOT+'/ref/street/web_shihuang_relief.jpg').convert('RGB').crop((82,84,190,253)).resize(im.size,Image.LANCZOS);x0,y0,x1,y1=box;kk=(int((x0-82)*K),int((y0-84)*K),int((x1-82)*K),int((y1-84)*K));ph,im=ph.crop(kk),im.crop(kk);W=Image.new('RGB',(im.width*2,im.height));W.paste(ph,(0,0));W.paste(im,(im.width,0));k=1090/max(W.size);W=W.resize((int(W.width*k),int(W.height*k)),Image.LANCZOS);W.save(o,quality=80);print(o,W.size)
STAINS=[(281,191,8,8,.62,1),(316,187,12,9,.60,1),(341,176,17,7,.50,1),(385,180,10,6,.50,1),(355,186,16,8,.42,1),(213,194,10,9,.52,0),(240,205,18,10,.24,0),(255,238,14,7,.26,0),(300,205,55,16,.26,0),(370,200,45,20,.26,0),(103,256,20,10,.60,0),(88,196,9,12,.55,0),(68,204,13,7,.32,0),(181,205,8,14,.30,0),(404,284,13,8,.42,0),(400,255,7,24,.26,0),(182,240,6,8,.22,0),(330,150,40,10,.10,0),(215,150,20,12,.07,0),(35,190,7,10,.12,0)]          # photo px: centre, radii, strength, 0 ochre 1 brown
def build(name='mon_shihuang'):
    import bpy,sckit as SK;from sckit import B,Mesh,Hard,Noise,lin,text,save,DRAFT,DIR,BVHTree,V as Vec
    red=SK.reduce_;FAR={}                                                    # own far-level meshes, by the size of the near one
    def even(P,F,n,keep=None):   # keeps the light mesh even on calm surfaces, welds first for the far level (from sc_memorial)
        if n<=1500 and len(P) in FAR:return FAR[len(P)]
        if len(F)<=n:return P,F
        if n<=1500:
            A_=np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1).sum()/2;L=math.sqrt(A_/n)*.8;_,i,c=np.unique(np.floor(P/L).astype(int),axis=0,return_inverse=True,return_counts=True);i=i.ravel();q=np.stack([np.bincount(i,P[:,k])/c for k in range(3)],1);f=i[F];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];_,k=np.unique(np.sort(f,1),axis=0,return_index=True);return red(q,f[k],n)
        N=SK._normals(P,F);h=.004;p,f=red(P+N*(np.random.default_rng(1).normal(size=len(P))*h*.06*(1 if keep is None else 1-np.clip(keep*1.6,0,1)))[:,None],F,n,keep);t=BVHTree.FromPolygons(P.tolist(),F.tolist());return np.array([tuple(t.find_nearest(Vec(q))[0]) for q in p]),f
    SK.reduce_=even
    # ---- bronze: grid in photo pixels, border drawn onto the contour, side walls straight back to the marble
    U,Vv,d,so,X=relief(.5 if DRAFT else .24);st=X['st'];out=cr(OUT,900,True);inn=so<-st*.35;c=inn[:-1,:-1].astype(int)+inn[1:,:-1]+inn[:-1,1:]+inn[1:,1:];cell=c>=2;use=np.zeros(U.shape,bool)
    for a,b in((0,0),(0,1),(1,0),(1,1)):use[a:a+cell.shape[0],b:b+cell.shape[1]]|=cell
    brd=use&~inn;pu=np.stack([U,Vv],-1)
    for j,i in zip(*np.where(brd)):q=out-pu[j,i];pu[j,i]=out[np.argmin((q*q).sum(1))]
    P=un(pu[...,0],pu[...,1],d);ix=-np.ones(U.shape,int);ix[use]=np.arange(use.sum());J,I=np.where(cell);a,b,c_,e_=ix[J,I],ix[J,I+1],ix[J+1,I+1],ix[J+1,I];Fc=np.r_[np.c_[a,e_,c_],np.c_[a,c_,b]];Pt=P[use]
    ed=np.r_[Fc[:,[0,1]],Fc[:,[1,2]],Fc[:,[2,0]]];key=ed[:,0]*10**7+ed[:,1];rev=ed[:,1]*10**7+ed[:,0];be=ed[~np.isin(key,rev)];bv=np.unique(be);n0=len(Pt);lay=[bv];m={v:i for i,v in enumerate(bv)};K=4;allP=[Pt]
    for k in range(1,K+1):q=Pt[bv].copy();q[:,1]+=(YF+.004-q[:,1])*k/K;allP.append(q);lay.append(n0+(k-1)*len(bv)+np.arange(len(bv)))
    ia=np.array([m[v] for v in be[:,0]]);ib=np.array([m[v] for v in be[:,1]]);Fs=[Fc]
    for k in range(K):A0,A1,B0,B1=lay[k][ia],lay[k][ib],lay[k+1][ia],lay[k+1][ib];Fs+=[np.c_[A1,A0,B0],np.c_[A1,B0,B1]]
    M=Mesh(np.concatenate(allP),np.concatenate(Fs))
    if M.N[:n0,1].mean()>0:M.F=M.F[:,::-1].copy();M.dirty()
    M.smooth(4);wall=np.zeros(len(M.P));wall[n0:]=1;ext=lambda g:np.r_[g[use],np.tile(g[use][bv],K)]
    u,v=ext(U),ext(Vv);hw=ext(X['hair']);so_=ext(X['e'])
    M.paint('2c2413',cav=.90,edge=.55,var=.05,dark='100c07',streak=.10,cs=(.007,.022),seed=3)
    n1=Noise(21,(.10,.10,.30))(M.P);n2=Noise(22,(.035,.035,.12))(M.P);gr=np.clip(.85+.22*n1+.14*n2,0,1.3)
    pl=lambda p,w:G(near(u,v,cr(p,30))[0]/w)
    rust=np.maximum.reduce([.62*pl([(100,196),(90,160),(90,135),(97,112),(110,98)],8.5),.55*pl([(112,112),(124,109),(134,106)],5),.50*pl([(107,125),(109,150),(108,175),(112,198)],6.5),.20*pl([(118,176),(121,196)],8),.30*pl([(166,104),(172,112)],4),.40*pl([(152,138),(166,137.6)],2.2)])
    M.tone('4c360c',np.clip(rust*gr,0,.62));M.tone('2c2a20',np.clip(.42*sst(.0,1.,G((u-150)/20)*G((v-168)/40))*(.8+.3*n1)+.35*(v>212)*(.7+.4*n1)*sst(.35,0,rust),0,.55))
    for (x,y),(rx,ry),a in(((139.8,151.0),(10.5,2.5),.74),((171,150.0),(6.6,2.3),.70),((144,150.9),(3.0,2.6),.45),((172.2,150.5),(2.4,2.4),.40),((139,143.6),(11,2.6),.28),((171,143),(6,2.4),.28),((156,197.8),(9,2.0),.40),((160,175),(9,1.5),.55),((155.5,190),(14,.7),.55),((140,144.8),(10,1.5),.25)):M.tone('0f0b07',a*np.exp(-((u-x)/rx)**2-((v-y)/ry)**2))
    M.tone('14100a',.80*sst(1.35,.85,so_/np.maximum(ext(X['WH'])*ext(X['s']),.3))*sst(6,14,ext(X['s']))+.5*wall*(ext(X['s'])<=12))
    ey=np.maximum(np.exp(-((u-140)/14)**2-((v-150)/8)**2),np.exp(-((u-171)/9)**2-((v-150)/8)**2));mn=np.maximum(np.exp(-((u-160)/11)**2-((v-171)/7)**2),np.exp(-((u-156)/15)**2-((v-190)/7)**2));
    # ---- light mesh: points strewn in photo pixels, dense where the form turns (eyes, mouth, nose, edges, hair), joined by Delaunay; positions, normals and colours are read off the dense mesh
    def grid(q):
        g=np.zeros(U.shape+q.shape[1:]);w=np.zeros(U.shape);g[use]=q[:n0];w[use]=1
        for _ in range(4):
            a=np.zeros_like(g);c=np.zeros(U.shape)
            for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):r_=np.roll(np.roll(w,dy,0),dx,1);c+=r_;a+=np.roll(np.roll(g,dy,0),dx,1)*(r_[...,None] if g.ndim==3 else r_)
            k=(w==0)&(c>0);g[k]=a[k]/(c[k][:,None] if g.ndim==3 else c[k]);w[k]=1
        return g
    cv=np.linalg.norm(M.lap(M.P,1,1.)-M.P,axis=1);cv[bv]=0;cv=M.lap(np.clip(cv/np.percentile(cv,96),0,1),4);cg=np.clip(grid(cv)*1.5,0,1);bl=lambda g,u,v:(lambda i,j,a,b:(g[j,i].T*(1-a)*(1-b)+g[j,i+1].T*a*(1-b)+g[j+1,i].T*(1-a)*b+g[j+1,i+1].T*a*b).T)(*(lambda x,y:(np.floor(x).astype(int),np.floor(y).astype(int),x-np.floor(x),y-np.floor(y)))((u-U[0,0])/st,(v-Vv[0,0])/st))
    ell_=lambda c,r:sst(1.25,.9,np.hypot((U-c[0])/r[0],(Vv-c[1])/r[1]));hg=1.9-1.15*cg;hg=np.minimum(hg,1.9-1.05*X['hair']);hg=np.minimum(hg,1.9-1.42*np.maximum(ell_((140,151),(13,7)),ell_((171,150.5),(7.5,6.5))));hg=np.minimum(hg,1.9-1.30*np.maximum(ell_((156.5,190),(15,7)),ell_((160,172.5),(10.5,5.5))));tgt=35500 if not DRAFT else 12000
    hg*=math.sqrt((2.3/hg[inn]**2).sum()*st*st/tgt);print('spacing px',np.percentile(hg[inn],(1,25,50,99)).round(2))
    r0=np.random.default_rng(2);op=cr(OUT,2000,True)[:-1];hb=bl(hg,op[:,0],op[:,1]);s_=np.cumsum(np.hypot(*(np.roll(op,-1,0)-op).T)/np.clip(hb,.5,1.3));op=op[np.unique(np.searchsorted(s_,np.linspace(0,s_[-1],int(s_[-1]),endpoint=False)))]
    fs=.1;W_=int((U[0,-1]-U[0,0])/fs);H_=int((Vv[-1,0]-Vv[0,0])/fs);occ=np.ones((H_+40,W_+40),bool);yy,xx=np.mgrid[0:H_,0:W_];uu=U[0,0]+xx*fs;vv=Vv[0,0]+yy*fs;hh=bl(hg,uu.ravel(),vv.ravel()).reshape(H_,W_);sg=bl(so,uu.ravel(),vv.ravel()).reshape(H_,W_);occ[20:20+H_,20:20+W_]=sg>-hh*.62;disc={}
    cd=np.flatnonzero(~occ[20:20+H_,20:20+W_].ravel());cd=cd[np.argsort(r0.random(len(cd))+.9*hh.ravel()[cd])];pt=[]
    jl=cr(JAW,300);jl=jl[jl[:,1]>189];md=cr([(143.4,190.3),(147,189.9),(152,189.5),(156.6,189.4),(159.6,190.1),(162.6,189.4),(166,189.2),(168.4,189.0)],60)
    for ln,offs in((jl,(-1.0,-.2,.6,1.5,2.4)),(cr(COLT,200),(-1.6,-.9,-.2,.5,1.3)),(cr([(163.2,218.5),(160.6,226),(158,234),(156.6,241.5)],60),(-.7,0,.7)),(cr([(126,232.6),(133,235.6),(142,239),(150,241.4),(157,242.6)],60),(-1.9,-1.1,-.4,.3,1.0)),(md,(-1.1,-.5,0,.5,1.1))):   # rails: rows of points along the sharp edges, so that no edge is sawn
        tn=np.gradient(ln,axis=0);tn/=np.linalg.norm(tn,axis=1)[:,None];L_=np.linalg.norm(np.diff(ln,axis=0),axis=1).sum();n_=int(L_/(1.15 if len(offs)>3 and ln is not md else .7));k_=np.linspace(0,len(ln)-1,n_)
        for a,of in enumerate(offs):
            kk=np.clip(k_+(a%2)*.5*len(ln)/n_,0,len(ln)-1);q=np.stack([np.interp(kk,np.arange(len(ln)),ln[:,m]+of*(-tn[:,1],tn[:,0])[m]) for m in(0,1)],1)
            for p_ in q:
                x,y=((p_-(U[0,0],Vv[0,0]))/fs).round().astype(int)
                if 0<=x<W_ and 0<=y<H_ and not occ[y+20,x+20]:pt.append((x,y));z_=np.mgrid[-4:5,-4:5];occ[y+16:y+25,x+16:x+25]|=(z_**2).sum(0)<17
    sW=ext(X['WH'])[bv]*ext(X['s'])[bv];q0=pu[use][bv];oo=cr(OUT,2000,True)[:-1];tn=np.roll(oo,-1,0)-np.roll(oo,1,0);tn/=np.linalg.norm(tn,axis=1)[:,None];wd=np.array([sW[np.argmin(((q0-p)**2).sum(1))] for p in oo[::10]]);wd=np.interp(np.arange(len(oo)),np.arange(0,len(oo),10),np.convolve(np.r_[wd[-4:],wd,wd[:4]],np.ones(9)/9,'valid'))
    for f_ in(.5,1.,1.35):   # the edge between front and side wall
        lp=None
        for i in range(len(oo)):
            if wd[i]<1.0:continue
            p_=oo[i]+f_*wd[i]*np.array([-tn[i,1],tn[i,0]]);x,y=((p_-(U[0,0],Vv[0,0]))/fs).round().astype(int)
            if lp is not None and np.hypot(*(p_-lp))<.85:continue
            if 0<=x<W_ and 0<=y<H_ and not occ[y+20,x+20]:pt.append((x,y));lp=p_;z_=np.mgrid[-4:5,-4:5];occ[y+16:y+25,x+16:x+25]|=(z_**2).sum(0)<17
    nr=len(pt)
    for y,x in zip((cd//W_).tolist(),(cd%W_).tolist()):
        if occ[y+20,x+20]:continue
        r_=int(round(hh[y,x]*.86/fs));pt.append((x,y))
        if r_ not in disc:z_=np.mgrid[-r_:r_+1,-r_:r_+1];disc[r_]=(z_**2).sum(0)<r_*r_
        occ[y+20-r_:y+21+r_,x+20-r_:x+21+r_]|=disc[r_]
    pt=np.array(pt)*fs+(U[0,0],Vv[0,0]);nb=len(op);from mathutils.geometry import delaunay_2d_cdt
    def tri(q):
        R=delaunay_2d_cdt([Vec(p) for p in q],[(i,(i+1)%nb) for i in range(nb)],[],1,1e-6);F_=np.array(R[2]);assert len(R[0])==len(q),(len(R[0]),len(q));return F_
    Q=np.r_[op,pt]
    for _ in range(3):   # relax, spacing-weighted
        F_=tri(Q);e_=np.r_[F_[:,[0,1]],F_[:,[1,2]],F_[:,[2,0]]];w=1/bl(hg,*Q.T)**0;c=np.stack([np.bincount(e_[:,0],Q[e_[:,1],k],len(Q))+np.bincount(e_[:,1],Q[e_[:,0],k],len(Q)) for k in(0,1)],1)/np.bincount(e_.ravel(),minlength=len(Q))[:,None];Q[nb+nr:]+=.55*(c-Q)[nb+nr:]
    F_=tri(Q);Pg,Ng,Cg=grid(M.P[:n0]),grid(M.N[:n0]),grid(M.C[:n0]);p3,n3,c3=(bl(g,*Q.T) for g in(Pg,Ng,Cg));j=np.array([np.argmin(((pu[use][bv]-q)**2).sum(1)) for q in op]);p3[:nb]=un(op[:,0],op[:,1],YF-M.P[bv][j][:,1]);n3/=np.linalg.norm(n3,axis=1)[:,None];x=p3[F_];
    if np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])[:,1].mean()>0:F_=F_[:,::-1]
    # side walls: own vertices, normals square to the contour
    t=np.roll(p3[:nb],-1,0)-np.roll(p3[:nb],1,0);nw=np.stack([t[:,2],0*t[:,0],-t[:,0]],1);nw/=np.linalg.norm(nw,axis=1)[:,None];cc=p3[:nb].mean(0);nw*=np.sign(((p3[:nb]-cc)*nw).sum(1).mean());Lp=[p3[:nb]]+[p3[:nb]+np.array([0,1,0])*((YF+.004-p3[:nb,1])*k)[:,None] for k in(.5,1.)];o0=len(p3);sk=[];deep=YF-p3[:nb,1]
    for k in(0,1):
        for i in range(nb):
            j_=(i+1)%nb
            if max(deep[i],deep[j_])<.004:continue
            a_,b_,c_,d_=(o0+k*nb+i,o0+k*nb+j_,o0+(k+1)*nb+j_,o0+(k+1)*nb+i);v0=np.cross(Lp[k][j_]-Lp[k][i],Lp[k+1][i]-Lp[k][i])@nw[i];sk+=[(a_,b_,c_),(a_,c_,d_)] if v0>0 else [(a_,c_,b_),(a_,d_,c_)]
    dk=lin('17110a')*.6+.4*c3[:nb];Lm=Mesh(np.concatenate([p3]+Lp),np.r_[F_,np.array(sk)]);Lm._n=np.concatenate([n3,nw,nw,nw]);Lm.C=np.concatenate([c3,c3[:nb],dk,dk]);Lm.lap=lambda w,n=1,k=.6:np.asarray(w,float);print('bronze',len(Lm.F));M=Lm
    # far level: the same strewing with coarse steps (feature points first), one row of side walls
    of=cr(OUT,80,True)[:-1];hf=6.3-2.9*np.maximum(ell_((151,150),(24,8)),ell_((158,180),(13,18)));hh=bl(hf,uu.ravel(),vv.ravel()).reshape(H_,W_);occ[:]=True;occ[20:20+H_,20:20+W_]=sg>-hh*.55;pf=[];K0=[((x-U[0,0])/fs,(y-Vv[0,0])/fs) for x,y in((160.5,156),(162.8,168.5),(155,174.6),(168,174),(157,185),(157,189.5),(157,194),(144,190),(140,138),(170,137),(140,151),(171,150),(157,208),(143,216),(127,210.6),(113,203),(122,113),(134,108.5),(148,105),(160,107),(146,226),(154,235),(120,218.5),(104,214))];cd=[(int(y),int(x)) for x,y in K0]+[(i//W_,i%W_) for i in r0.permutation(np.flatnonzero(~occ[20:20+H_,20:20+W_].ravel())).tolist()]
    for y,x in cd:
        if occ[y+20,x+20]:continue
        R2=(hh[y,x]*.80/fs)**2;pf.append((x,y));a_=int(R2**.5)+1;y0,y1,x0_,x1_=max(y+20-a_,0),y+21+a_,max(x+20-a_,0),x+21+a_;q=occ[y0:y1,x0_:x1_];zz,zx=np.mgrid[y0:y0+q.shape[0],x0_:x0_+q.shape[1]];q|=(zz-y-20)**2+(zx-x-20)**2<R2
    Q=np.r_[of,np.array(pf)*fs+(U[0,0],Vv[0,0])];nf=len(of);R=delaunay_2d_cdt([Vec(p) for p in Q],[(i,(i+1)%nf) for i in range(nf)],[],1,1e-6);Fq=np.array(R[2]);pq=bl(Pg,*Q.T);j=np.array([np.argmin(((op-q)**2).sum(1)) for q in of]);pq[:nf]=p3[j];x=pq[Fq]
    if np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])[:,1].mean()>0:Fq=Fq[:,::-1]
    bq=pq[:nf].copy();bq[:,1]=YF+.004;sf=[]
    for i in range(nf):
        j_=(i+1)%nf;a_,b_,c_,d_=i,j_,len(pq)+j_,len(pq)+i;t_=[(a_,b_,c_),(a_,c_,d_)];X_=np.r_[pq,bq]
        if np.cross(X_[b_]-X_[a_],X_[c_]-X_[a_])@nw[np.argmin(((op-of[i])**2).sum(1))]<0:t_=[(p,r_,q_) for p,q_,r_ in t_]
        sf+=t_
    FAR[len(Lm.P)]=(np.r_[pq,bq],np.r_[Fq,np.array(sf)]);print('bronze far',len(Fq)+len(sf))
    # ---- glasses: swept tubes
    def tubes(k,step):
      TP=[];TF=[];o=0
      for c,rad_,clo in rims(U,Vv,d):
        if step>1:
            if len(c)<4 or rad_<.0043 and len(c)<25:continue
            c=np.r_[c[:-1][::step],c[-1:]] if clo else c[[0,-1]];rad_*=1.15
        q=un(c[:,0],c[:,1],c[:,2]);q=q[:-1] if clo else q;n=len(q);tg=(np.roll(q,-1,0)-np.roll(q,1,0)) if clo else np.gradient(q,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];s1=np.cross(tg,[0,1.,0]);s1/=np.linalg.norm(s1,axis=1)[:,None];s2=np.cross(tg,s1);an=np.arange(k)*2*math.pi/k;ring=q[:,None]+rad_*(np.cos(an)[None,:,None]*s1[:,None]+np.sin(an)[None,:,None]*s2[:,None]);TP.append(ring.reshape(-1,3));m_=n if clo else n-1
        for i in range(m_):
            j=(i+1)%n
            for t in range(k):w=(t+1)%k;TF+=[(o+i*k+t,o+j*k+t,o+j*k+w),(o+i*k+t,o+j*k+w,o+i*k+w)]
        o+=n*k
        if not clo:
            TP.append(q[[0,-1]]);
            for t in range(k):w=(t+1)%k;TF+=[(o,o-n*k+w,o-n*k+t),(o+1,o-k+t,o-k+w)][::1]
            o+=2
      return np.concatenate(TP),np.array(TF)
    pt_,ft_=tubes(9,1);Gm=Mesh(pt_,ft_);pt_,ft_=tubes(3,5);FAR[len(Gm.P)]=(pt_,ft_);x=Gm.P[Gm.F];vol=np.einsum('ij,ij->i',x[:,0],np.cross(x[:,1],x[:,2])).sum()
    if vol<0:Gm.F=Gm.F[:,::-1].copy();FAR[len(Gm.P)]=(pt_,ft_[:,::-1]);Gm.dirty()
    Gm.C=np.tile(lin('241e11'),(len(Gm.P),1))*(1+.35*np.clip(Gm.N[:,2],0,1)-.35*np.clip(-Gm.N[:,2],0,1))[:,None]
    ST=STAINS
    def fine(P,n,C):
        """cut the slabs small only where a stain fades"""
        s=np.array(ST);oc=cr(OUT,90,True);thr=lambda P:(lambda p:np.where((lambda q:(q>-3)&(q<9))(sd(p[:,0]-2.5,p[:,1]-2.5,oc)),.095,np.where((np.exp(-((p[:,None,0]-s[:,0])/s[:,2]/1.9)**2-((p[:,None,1]-s[:,1])/s[:,3]/1.9)**2)*s[:,4]).max(1)>.05,.105,.28)))(pro(P.mean(1)))
        for _ in range(12):
            L=np.linalg.norm(P-np.roll(P,-1,1),axis=2);j=L.argmax(1);m=(L.max(1)>thr(P))&(np.sort(L,1)[:,0]>.02)
            if not m.any():break
            i=np.where(m)[0];a,b_,c=P[i,j[i]],P[i,(j[i]+1)%3],P[i,(j[i]+2)%3];h=(a+b_)/2;P=np.r_[P[~m],np.stack([a,h,c],1),np.stack([h,b_,c],1)];C=np.r_[C[~m],C[m],C[m]];n=np.r_[n[~m],n[m],n[m]]
        return P,n,C
    # ---- marble panel: 5 x 3 slabs, columns and rows as solved from the photo
    xs=np.cumsum([-2.0,.693,.961,.692,.961,.693]);zs=Z0+np.cumsum([0,.703,.806,.703]);b=B('p');b.box(xs[0]+.002,xs[-1]-.002,-.035,0,zs[0]+.002,zs[-1]-.002,'m_joint','n')
    def slab(x0,x1,z0,z1,y0=YF,y1=-.03,c=.0035):
        a=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)];i=[(x0+c,z0+c),(x1-c,z0+c),(x1-c,z1-c),(x0+c,z1-c)];b.face([(x,y0,z) for x,z in i],'m_mar')
        for k in range(4):j=(k+1)%4;p,q=i[k],i[j];b.face([(a[k][0],y0+c,a[k][1]),(a[j][0],y0+c,a[j][1]),(q[0],y0,q[1]),(p[0],y0,p[1])],'m_mar');b.face([(a[k][0],y1,a[k][1]),(a[j][0],y1,a[j][1]),(a[j][0],y0+c,a[j][1]),(a[k][0],y0+c,a[k][1])],'m_mar')
    for i in range(5):
        for j in range(3):slab(xs[i]+.0018,xs[i+1]-.0018,zs[j]+.0018,zs[j+1]-.0018)
    bm=B('t')
    for ch,(u_,v_) in zip('施滉',((311,175.6),(328,174.8))):q=un(u_,v_,0);text(bm,ch,q[0],q[2]+.002,.080,'m_ink','kai',YF-.0012)
    rg=np.random.default_rng(9);PAT=[]
    for k in range(6):   # six generic blocks of short dents (level, upright, slanting; none touch), no characters
        S=[];cells=[(x,y) for y in(-.33,0,.33) for x in(-.27,.27)];drop=rg.permutation(6)[:k%2]
        for c,(x,y) in enumerate(cells):
            if c in drop:continue
            S.append((x+rg.uniform(-.07,.07),y+rg.uniform(-.05,.05),rg.uniform(.13,.24),rg.choice((0,0,math.pi/2,.75,-.75))+rg.uniform(-.15,.15)))
        PAT.append(S)
        S=[(rg.uniform(-.08,.08),y+rg.uniform(-.04,.04),rg.uniform(.24,.44),rg.uniform(-.06,.16)) for y in np.linspace(-.36,.36,3)]+[(x+rg.uniform(-.06,.06),rg.uniform(-.1,.1),rg.uniform(.22,.42),math.pi/2+rg.uniform(-.2,.2)) for x in((-.24,.2),(-.3,.05,.32),(0,.3))[k%3]];PAT.append(S)
    def marks(p,q,n,h):
        p,q=un(*p,0.),un(*q,0.)
        for i in range(n):
            c=p+(q-p)*(i+.5)/n;last=k0[0];k=int(rg.integers(6));k=(k+1)%6 if k==last else k;k0[0]=k
            for dx,dz,l,an in PAT[k]:
                e=np.array([math.cos(an),math.sin(an)])*l*h;o_=np.array([-math.sin(an),math.cos(an)])*h*.072;m_=np.array([c[0]+dx*h,c[2]+dz*h]);bm.face([(w[0],YF-.0010,w[1]) for w in(m_-e-o_*.5,m_+e-o_,m_+e*1.04+o_*.4,m_-e+o_)],'m_ink')
    VN=[[(188,150),(204,143),(222,137),(233,140)],[(186,166),(210,172),(232,162),(252,168),(262,167)],[(154,268),(156,285),(160,294)],[(124,276),(135,274),(144,280)],[(320,296),(345,290),(372,283),(388,279)],[(128,298),(127,286),(124,276)],[(45,160),(58,170),(55,184),(62,196)],[(395,160),(420,150),(450,144)],[(280,85),(300,105),(330,118)]]
    for w in VN:   # fine grey veins, thin strips laid on the slabs
        q=cr(w,max(6,int(len(w)*4)));q=un(q[:,0]+rg.normal(0,.35,len(q)),q[:,1]+rg.normal(0,.35,len(q)),0.);t=np.gradient(q[:,[0,2]],axis=0);t/=np.linalg.norm(t,axis=1)[:,None];o_=np.stack([-t[:,1],t[:,0]],1)*(.0024*np.sin(np.linspace(.15,math.pi-.1,len(q))))[:,None]
        for i in range(len(q)-1):bm.face([(q[i,0]+o_[i,0],YF-.0006,q[i,2]+o_[i,1]),(q[i,0]-o_[i,0],YF-.0006,q[i,2]-o_[i,1]),(q[i+1,0]-o_[i+1,0],YF-.0006,q[i+1,2]-o_[i+1,1]),(q[i+1,0]+o_[i+1,0],YF-.0006,q[i+1,2]+o_[i+1,1])][::-1],'m_vein')
    k0=[0];dv=lambda *a:[(x/2.25,y/2.25) for x,y in a]
    for a,c,n,h in(((572,436),(918,419),23,.047),((543,453),(921,437),25,.047),((543,470),(921,455),25,.047),((543,486),(923,470),25,.047),((543,501),(923,486),25,.047),((543,517),(640,514),6,.047),((572,534),(798,526),15,.047),((706,556),(806,551),7,.047),((760,571),(832,568),6,.034),((694,414),(766,411),6,.030)):marks(*dv(a,c),n,h)
    for i in range(4):q=dv((75-2*i-6,574+16*i),(75-2*i+8,573.4+16*i));marks(*q,1,.050)
    Jh=Hard(b,{'m_joint':'8b8378','m_mar':'c9d4d3'},9);Jh.tris=lambda t0=Jh.tris:fine(*t0());Jt=Hard(bm,{'m_ink':'4f4330','m_vein':'a9b1ae'},9)
    for m_,n in((M,len(M.F)+900),(Gm,3300)):m_.share=n/np.linalg.norm(np.cross(m_.P[m_.F[:,1]]-m_.P[m_.F[:,0]],m_.P[m_.F[:,2]]-m_.P[m_.F[:,0]]),axis=1).sum()
    save(name,[M,Gm,Jh,Jt],len(M.F)+4200,900,ao=.5,ao_r=.20)
    # stains, veins and slab tints, per vertex on the marble only
    f=DIR+name+('_draft' if DRAFT else '')+'.npz';z=dict(np.load(f))
    for l in '10':
        P,Nn,C=z['P'+l].astype(float),z['N'+l],z['C'+l].astype(float);mar=(P[:,1]>YF-.0004)&(P[:,1]<-.028)&(C[:,2]>C[:,0]*.98)&(C.max(1)>.1);p=pro(np.c_[P[:,0],np.full(len(P),YF),P[:,2]]);u,v=p.T;n1,n2=Noise(5,.45)(P),Noise(6,(.14,.2,.26))(P);i=np.searchsorted(xs,P[:,0]-.0001*np.sign(P[:,0]));j=np.searchsorted(zs,P[:,2]);sm=np.zeros(len(P))
        for a_,b_,p_,q_,s_,t_ in ST:sm=np.maximum(sm,s_*np.exp(-((u-a_)/p_/1.3)**2-((v-b_)/q_/1.3)**2))
        c=C*(1+.028*np.sin(i*2.3+j*4.1)+.03*np.clip(sm*5,0,1)*n2)[:,None]
        for k,col in((0,'a67f3c'),(1,'5e3f26')):
            m=np.zeros(len(P))
            for a_,b_,p_,q_,s_,t_ in ST:
                if t_==k:m=np.maximum(m,s_*np.exp(-((u-a_)/p_)**2-((v-b_)/q_)**2)*np.clip((1.45,1.9)[k]+.85*n2+.3*n1,.1,2.6))
            m=np.clip(m,0,.85)[:,None];lum=(C.mean(1)/lin('c9d4d3').mean())[:,None];c=c*(1-m)+lin(col)*lum*m
        z['C'+l]=np.where(mar[:,None],np.clip(c,0,1),C).astype('f4')
    np.savez_compressed(f,**z);print('TRIS near',len(z['F1']),'far',len(z['F0']))
if __name__=='__main__':
    if not os.path.basename(sys.argv[0]).lower().startswith('blender'):
        a=sys.argv[1:];shade(a[0],K=int(a[1]) if len(a)>1 else 5,box=tuple(map(float,a[2].split(','))) if len(a)>2 else (82,84,190,253))
    else:build()
