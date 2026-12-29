"""What stands on or above the flat ground of z_ground: the rubble wall and grass bank of 清华路 west, the planted bed before the main gate, the kerbs of the lane between the ball courts.
Plan and heights come from patch_ground2.py (evidence there). World coordinates. LV 2 stills, 1 web near, 0 middle, -1 far."""
import math,os,random,runpy
import numpy as np
import kit
from kit import PLAIN,ROOT
import z_ground as ZG
from mathutils import noise
LV=int(os.environ.get('LV',2));D=runpy.run_path(ROOT+'/blender/patch_ground2.py');q_=lambda a,b,c,d:{2:a,1:b,0:c}.get(LV,d)
PLAIN.update(g2_fence=((.62,.62,.59),.5,0),g2_leaf=((.125,.22,.030),.6,0),g2_leaf3=((.135,.205,.040),.65,0),g2_leaf4=((.175,.255,.055),.65,0),g2_leaf2=((.23,.31,.055),.6,0),g2_joint=((.20,.18,.15),.9,0))
def F(b,m,P,U=None):b.quads(m,np.asarray(P,float),U)
def boxq(b,m,a,c,w,z0,z1,ends=True,bottom=False):
    """bar from a to c (x,y), w wide, between z0 and z1"""
    L=math.dist(a,c)
    if L<1e-6:return
    nx,ny=-(c[1]-a[1])/L*w/2,(c[0]-a[0])/L*w/2;p=[(a[0]-nx,a[1]-ny),(c[0]-nx,c[1]-ny),(c[0]+nx,c[1]+ny),(a[0]+nx,a[1]+ny)]
    f=lambda i,j:[(*p[i],z0),(*p[j],z0),(*p[j],z1),(*p[i],z1)];Q=[f(0,1),f(2,3),[(*q,z1) for q in p]]
    if ends:Q+=[f(1,2),f(3,0)]
    if bottom:Q.append([(*q,z0) for q in p[::-1]])
    F(b,m,Q)
# ------------------------------------------------------------------ 清华路 west
def bank():
    qw,qz=D['qw'],D['q_z'];(s0,s1),ow,ob=D['Q_S'],D['Q_WALL'],D['Q_BACK'];b=ZG.M('g2_bank_qh')      # not 'ground_*': z_ground.blades() lays flat patches, which step on a slope
    S=np.linspace(s0,s1,q_(152,76,30,12)+1);O=[ow+.30,*np.linspace(ow+.8,ob,q_(30,16,8,4))];V=np.zeros((len(S),len(O),3))
    for i,s in enumerate(S):
        for j,o in enumerate(O):
            z=qz(s,o);n=noise.noise((s*.35,o*.35,3.1))*.10+noise.noise((s*1.3,o*1.3,7.7))*.03 if LV>=0 else 0;k=min(1,(o-ow-.3)/1.5,(ob-o)/2,(s-s0)/2,(s1-s)/2);z+=n*max(k,0)
            if o==ob or i in(0,len(S)-1):z=.035
            V[i,j]=(*qw(s,o),z)
    A,B,C,E=V[:-1,:-1],V[1:,:-1],V[1:,1:],V[:-1,1:];T=np.concatenate([np.stack([A,B,C],2).reshape(-1,3,3),np.stack([A,C,E],2).reshape(-1,3,3)])
    b.tris('g_lawn',T,smooth=True,r=4.)
    # dense low leafy cover on the slope [P]: small leaves that stand up from the ground, thinner towards the crest
    r=np.random.default_rng(31);dn,nl,wl,near=q_((62,4,.026,1.),(3,3,.075,.55),(0,0,0,0),(0,0,0,0));n=int(dn*(s1-s0)*(ob-ow-.4))
    if n:
        s,o=r.uniform(s0+.3,s1-.3,n),r.uniform(ow+.36,ob-.6,n);k=r.random(n)<np.clip(1.25-(o-ow)/(15*near),.12,1);s,o=s[k],o[k];fi,fj=(s-s0)/(s1-s0)*(len(S)-1),np.interp(o,O,np.arange(len(O)));i,j=np.minimum(fi.astype(int),len(S)-2),np.minimum(fj.astype(int),len(O)-2);u,v=fi-i,fj-j
        z=np.where(u>v,V[i,j,2]*(1-u)+V[i+1,j,2]*(u-v)+V[i+1,j+1,2]*v,V[i,j,2]*(1-v)+V[i,j+1,2]*(v-u)+V[i+1,j+1,2]*u);x,y=qw(s,o);m=len(s)
        for l in range(nl):
            a=r.uniform(0,6.283,m);e=r.uniform(.35,1.1,m);L=r.uniform(.045,.10,m)*(1 if LV>1 else 1.5);w=wl*r.uniform(.7,1.2,m);d=np.c_[np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)];sd=np.c_[-np.sin(a),np.cos(a),0*a];p=np.c_[x,y,z-.01]+r.normal(0,.03,(m,3))*[1,1,0];tip=p+d*L[:,None];mid=p+d*(L*.5)[:,None]
            Q=np.stack([p,mid+sd*w[:,None]/2,tip,mid-sd*w[:,None]/2],1);c=r.random(m)<.5
            for mt,kk in(('g2_leaf4',c),('g2_leaf3',~c)):b.quads(mt,Q[kk]);b.quads(mt,Q[kk][:,::-1])
    return b.build()
def wall():
    qw=D['qw'];ow=D['Q_WALL'];b=ZG.M('g2_wall_qh');T=D['Q_TOP'];w,ch,cp=.35,.07,.04;k=kit.SIZE['w_rubble_buff']
    seg=[(T[0][0],T[1][0],T[0][1]),(T[1][0],T[3][0],T[2][1]),(T[3][0],T[5][0],T[4][1])]
    for n,(a,c,h) in enumerate(seg):
        t=h-ch;q=lambda s,o,z:(*qw(s,o),z);uv=lambda x0,x1,z0,z1:[[(x0/k,z0/k),(x1/k,z0/k),(x1/k,z1/k),(x0/k,z1/k)]]
        F(b,'w_rubble_buff',[[q(a,ow,-.03),q(c,ow,-.03),q(c,ow,t),q(a,ow,t)]],uv(a,c,-.03,t))
        F(b,'w_rubble_buff',[[q(c,ow+w,-.03),q(a,ow+w,-.03),q(a,ow+w,t),q(c,ow+w,t)]],uv(-c,-a,-.03,t))
        F(b,'w_rubble_buff',[[q(c,ow,-.03),q(c,ow+w,-.03),q(c,ow+w,t),q(c,ow,t)],[q(a,ow+w,-.03),q(a,ow,-.03),q(a,ow,t),q(a,ow+w,t)]],uv(0,w,-.03,t)*2)
        N=max(1,round((c-a)/1.0)) if LV>1 else 1
        for i in range(N):                                     # flat coping stones
            g=.006 if LV>1 else 0;a_,c_=a+(c-a)*i/N+g,a+(c-a)*(i+1)/N-g;boxq(b,'g_granite',qw(a_,ow+w/2),qw(c_,ow+w/2),w+2*cp,t,h,bottom=LV>0)
        if LV>1:boxq(b,'g2_joint',qw(a,ow+w/2),qw(c,ow+w/2),w+2*cp-.02,t+.004,h-.008)
    return b.build()
# ------------------------------------------------------------------ lane between the ball courts
def lane():
    b=ZG.M('g2_kerb_lane')
    for a,c,sd in D['LANE_KERB']:
        L=math.dist(a,c);u=((c[0]-a[0])/L,(c[1]-a[1])/L);n=(-u[1]*sd*.075,u[0]*sd*.075);N=round(L) if LV>1 else 1
        if LV<0:continue
        for i in range(N):p,r=[(a[0]+u[0]*t+n[0],a[1]+u[1]*t+n[1]) for t in(L*i/N+(.004 if LV>1 else 0),L*(i+1)/N-(.004 if LV>1 else 0))];boxq(b,'g_granite',p,r,.15,-.03,.095)
        if LV>1:boxq(b,'g2_joint',(a[0]+n[0],a[1]+n[1]),(c[0]+n[0],c[1]+n[1]),.14,-.03,.088)
    return b.build()
# ------------------------------------------------------------------ bed on the island before the main gate
RB,PW=6.62,1.15                                                # radius of the fence, width of the brick path [P]; radius [S]
def island():
    x0,y0=D['GATE'];b=ZG.M('g2_gate_bed');rnd=random.Random(12)
    ze=lambda r:.055+(.215*min(1,max(0,(6.60-r)/.12)) if r>4 else .215+(.32-.27)*(1-r/4)) if r>6.0 else .27+.055*(1-r/6.0)      # soil: climbs over the kerb of the older island, then a flat dome
    n=q_(96,60,28,14);R=[6.60,6.48,6.16,5.0,3.4,1.7,0] if LV>=0 else [6.6,6.1,0];T=[]
    P=lambda r,i:(x0+r*math.cos(2*math.pi*i/n),y0+r*math.sin(2*math.pi*i/n),ze(r))
    for r0,r1 in zip(R,R[1:]):
        for i in range(n):
            T.append((P(r0,i),P(r0,i+1),P(r1,i+1)))
            if r1:T.append((P(r0,i),P(r1,i+1),P(r1,i)))
    b.tris('g_soil',T,smooth=True)
    ys=[-6.60,-6.48,-6.16,-5.0,-3.4,-1.7,-.6];hw=PW/2                                          # red brick path from the south edge to the wall
    for a,c in zip(ys,ys[1:]):F(b,'g_brick_red',[[(x0-hw,y0+a,ze(-a)+.02),(x0+hw,y0+a,ze(-a)+.02),(x0+hw,y0+c,ze(-c)+.02),(x0-hw,y0+c,ze(-c)+.02)]],[[(-hw/4,a/4),(hw/4,a/4),(hw/4,c/4),(-hw/4,c/4)]])
    for sx in(-1,1):
        for a,c in zip(ys,ys[1:]):
            p=[(x0+sx*hw,y0+a),(x0+sx*hw,y0+c)];p=p if sx>0 else p[::-1];z=[ze(-(v[1]-y0))+.02 for v in p];F(b,'g_brick_red',[[(*p[0],z[0]-.06),(*p[1],z[1]-.06),(*p[1],z[1]),(*p[0],z[0])]])
    O=[b.build()]
    if LV<0:return O
    # ---- low cast fence: posts with balls, two rails, tulips between them
    b=ZG.M('g2_gate_fence');m='g2_fence';H=.46
    def rib(a,c,pts,w):
        """flat bars in the plane of the panel a-c; pts (t 0..1, z) polyline"""
        d=(c[0]-a[0],c[1]-a[1]);L=math.hypot(*d);u=(d[0]/L,d[1]/L);o=(-u[1]*.007,u[0]*.007);Q=[]
        for (t0,z0),(t1,z1) in zip(pts,pts[1:]):
            dx,dz=(t1-t0)*L,z1-z0;l=math.hypot(dx,dz)
            if l<1e-5:continue
            nx,nz=-dz/l*w/2,dx/l*w/2;g=lambda t,z,s,e:(a[0]+u[0]*(t*L+nx*s)+o[0]*e,a[1]+u[1]*(t*L+nx*s)+o[1]*e,zb+z+nz*s)
            Q+=[[g(t0,z0,-1,-1),g(t1,z1,-1,-1),g(t1,z1,1,-1),g(t0,z0,1,-1)],[g(t1,z1,-1,1),g(t0,z0,-1,1),g(t0,z0,1,1),g(t1,z1,1,1)]]
            if LV>1:Q+=[[g(t0,z0,1,-1),g(t1,z1,1,-1),g(t1,z1,1,1),g(t0,z0,1,1)],[g(t0,z0,-1,1),g(t1,z1,-1,1),g(t1,z1,-1,-1),g(t0,z0,-1,-1)]]
        F(b,m,Q)
    def post(p,z):
        boxq(b,m,(p[0]-.021,p[1]),(p[0]+.021,p[1]),.042,z-.03,z+H+.03,bottom=False);r=.034;n=q_(10,6,4,0);J=q_(6,4,2,0);c=(p[0],p[1],z+H+.055);T=[]
        v=lambda i,j:(c[0]+r*math.sin(math.pi*j/J)*math.cos(2*math.pi*i/n),c[1]+r*math.sin(math.pi*j/J)*math.sin(2*math.pi*i/n),c[2]-r*math.cos(math.pi*j/J))
        for j in range(J):
            for i in range(n):T+=[(v(i,j),v(i+1,j),v(i+1,j+1)),(v(i,j),v(i+1,j+1),v(i,j+1))]
        b.tris(m,T,smooth=True)
    def panel(a,c,k):
        nonlocal zb
        L=math.dist(a,c)
        for z,w in((.075,.022),(H-.17,.016)) if LV<1 else ((.075,.022),):rib(a,c,[(0,z),(1,z)],w)
        N=k;A=q_(9,5,3,0)
        for i in range(N):
            t0,t1=i/N,(i+1)/N;tm=(t0+t1)/2;h=(t1-t0)/2
            if LV<1:rib(a,c,[(tm,.08),(tm,H)],.03);continue
            W=lambda f:tm+h*f
            for sg in(-1,1):
                rib(a,c,[(W(sg*(.42*math.sin(math.pi*.5*j/A)**.8)),.20+.20*(1-math.cos(math.pi*.5*j/A))) for j in range(A+1)],.017)                       # cup of the tulip
                rib(a,c,[(W(sg*.42*1.0),.40),(W(sg*.30),H-.015)],.015)
                rib(a,c,[(W(sg*(.44+.56*j/A)),.375-.13*math.sin(math.pi*.5*j/A)) for j in range(A+1)],.016)                                                       # wave to the next flower
                rib(a,c,[(W(sg*.52*math.sin(math.pi*j/A)),.085+.115*j/A) for j in range(A+1)],.013)                                                             # leaves at the foot
            rib(a,c,[(tm,.20),(W(-.13),.33),(tm,H),(W(.13),.33),(tm,.20)],.014)
    zb=0
    def line(P,zs,closed=False,k=3):
        nonlocal zb
        for i,(p,z) in enumerate(zip(P,zs)):
            post(p,z)
            if i+1<len(P):zb=(z+zs[i+1])/2;panel(p,P[i+1],k)
    a0=math.asin((hw+.09)/RB);n=30;A=[-math.pi/2+a0+(2*math.pi-2*a0)*i/n for i in range(n+1)];line([(x0+RB*math.cos(a),y0+RB*math.sin(a)) for a in A],[.05]*(n+1))          # posts about 1.35 m apart [P]
    for sx in(-1,1):
        Y=[-RB*math.cos(a0),-5.35,-4.1,-2.85,-1.6];line([(x0+sx*(hw+.09),y0+y) for y in Y][1:],[ze(-y) for y in Y][1:]);zb=(.05+ze(5.35))/2;panel((x0+sx*(hw+.09),y0+Y[0]),(x0+sx*(hw+.09),y0+Y[1]),3)     # both sides of the path [P]
        X=[hw+.09,1.95,3.2,4.45];line([(x0+sx*x,y0-1.6) for x in X][1:],[ze(math.hypot(x,1.6)) for x in X][1:]);zb=ze(1.8);panel((x0+sx*X[0],y0-1.6),(x0+sx*X[1],y0-1.6),3)                                  # line before the wall [P]
    O.append(b.build())
    # ---- strap-leaved clumps (day lily or iris) along the fence, the path and the wall; bare soil between them [P]
    b=ZG.M('g2_gate_plants');K=[];n=0
    def clump(x,y,s):
        z=ze(math.hypot(x,y))-.01;nl,ns=q_(20,9,5,0),q_(4,2,2,0)
        for i in range(nl):
            a=rnd.uniform(0,6.283);L=s*rnd.uniform(.38,.62);el=rnd.uniform(.85,1.35);w=rnd.uniform(.010,.016)*(1 if LV>1 else 1.7 if LV>0 else 2.6);u=(math.cos(a),math.sin(a));p=np.array([x0+x+u[0]*.05,y0+y+u[1]*.05,z]);c=[p];e=el
            for j in range(ns):p=p+L/ns*np.array([u[0]*math.cos(e),u[1]*math.cos(e),math.sin(e)]);c.append(p);e-=1.75/ns*rnd.uniform(.8,1.2)*(.6+.8*j/ns)
            side=np.array([-u[1],u[0],0]);m='g2_leaf' if rnd.random()<.55 else 'g2_leaf2';W=[w*(1-.12*j) if j<ns else .001 for j in range(ns+1)]
            Q=[[c[j]-side*W[j],c[j]+side*W[j],c[j+1]+side*W[j+1],c[j+1]-side*W[j+1]] for j in range(ns)];F(b,m,Q[::1]);F(b,m,[q[::-1] for q in Q])
    st=q_(.27,.36,.62,0);G=np.arange(-6.6,6.6,st)
    for gx in G:
        for gy in G:
            x,y=gx+rnd.uniform(-.4,.4)*st,gy+rnd.uniform(-.4,.4)*st;r=math.hypot(x,y)
            if r>6.36 or abs(x)<hw+.25 and y<0 or abs(x)<4.3 and abs(y)<.85:continue
            front=y<-1.2;d=6.4-r;near=abs(x)<hw+.65 and y<0;side=abs(x)>3.7 and y<.6
            p=.9 if side and d<2.4 else .85 if near else .75 if d<.55 and front else .8 if not front and d<1.6 else .7 if -1.55<y<-.9 else .04
            if rnd.random()<p:clump(x,y,rnd.uniform(.8,1.15))
    O.append(b.build());return O
def seams():
    """backing 4 cm under two hairline cracks between ground surfaces (seen as dots of sky from above)"""
    b=ZG.M('g2_seams')
    for a,c in(((613.9,-736.8),(617.3,-744.)),((686.2,-607.),(686.6,-617.))):boxq(b,'g_concrete_smooth',a,c,.5,-.09,-.05,ends=False)
    return b.build()
def build():return [o for o in(bank(),wall(),lane(),seams()) if o]   # island() showed the flower bed of 2015; since 2019 a turf disc, laid by patch_gates.py
