"""逸夫馆 (library, west wing, Guan Zhaoye 1991): the hall "A 阅览区", 2F to the coffers, entered through the lobby and the middle stair. Evidence: research/in_lib_yifu_hall.md.
Frame: glass wall of the portal y=0, +y = west, +x = north, z=0 = lobby floor (1.2 over the walk outside). Column grid 5.0 m: east column row of the hall y=15, stack wall y=40, side walls x = +-12.5."""
from inkit import *
import random
I='in_lib_yifu_hall_'
SIZE.update({I+'conc':2.,I+'brick':1.92,I+'tile':.96,I+'carpet':1.,I+'oak':1.6,I+'yellow':1.6,I+'red':1.6,I+'books':1.95,I+'terrazzo':2.,I+'stone':1.8})
CO,BR,TI,CA,OA,YE,RE,BK,TZ,ST=[I+q for q in('conc','brick','tile','carpet','oak','yellow','red','books','terrazzo','stone')]
PLAIN.update(lh_steel=((.016,.016,.018),.42,.3),lh_dark=((.006,.0055,.005),.85,0),lh_cap=((.72,.70,.66),.7,0),lh_ceil=((.27,.262,.26),.9,0),lh_ceil2=((.66,.645,.62),.9,0),lh_rib=((.285,.235,.20),.85,0),lh_ribd=((.10,.08,.07),.9,0),lh_cream=((.66,.62,.53),.85,0),lh_wall=((.60,.57,.51),.85,0),
  lh_black=((.012,.012,.013),.35,0),lh_can=((.02,.019,.019),.5,.2),lh_soil=((.035,.028,.02),.95,0),lh_leaf=((.075,.17,.04),.55,0),lh_leaf2=((.16,.27,.07),.55,0),lh_stem=((.10,.12,.045),.7,0),lh_green=((.015,.38,.085),.12,0),lh_brass=((.42,.27,.10),.3,.8),lh_brown=((.10,.055,.035),.6,0),
  lh_white=((.74,.74,.72),.6,0),lh_board=((.70,.76,.80),.5,0),lh_boardb=((.28,.52,.68),.5,0),lh_txt=((.30,.33,.36),.7,0),lh_paper=((.8,.79,.75),.8,0),lh_grey=((.36,.37,.39),.5,0),lh_rail=((.55,.53,.47),.4,0),lh_floor2=((.36,.33,.29),.5,0),lh_door=((.075,.03,.02),.45,0),lh_pot=((.76,.75,.72),.35,0),
  lh_court=((.35,.24,.20),.9,0),lh_fac=((.50,.35,.28),.9,0),lh_facd=((.30,.17,.13),.9,0),lh_cone=((.07,.16,.035),.9,0),lh_archb=((.10,.048,.036),.85,0),lh_rung=((.26,.16,.075),.6,0),lh_card=((.50,.33,.15),.6,0),lh_folder=((.12,.20,.34),.6,0),lh_shelfw=((.55,.55,.52),.5,0))
EMIT.update(lh_tube=((.95,1.,.92),7.),lh_down=((1,.86,.62),9.),lh_glow=((1.,.80,.45),5.),lh_led=((1.,.03,.05),4.),lh_scr=((.12,.42,1.),2.2),lh_strip=((1,.98,.92),6.),lh_gsh=((.03,.62,.16),.8))
A2,A3,A4,A5,RB=2.55,7.65,11.5,15.35,18.45      # floors 2F, 3F, 4F, top tier; underside of the ribs
YE_,YW=15.,40.;GX=10.08;GY=31.7                # east column row, stack wall; face of the side parapets, front of the reading gallery
M=5/3
class BB(B):
    """builder that can write the mirror image (x -> -x) of everything"""
    mir=False
    def face(s,pts,m,uv=None,smooth=False):
        if not s.mir:return B.face(s,pts,m,uv,smooth)
        T=s.M[-1];q=[T@V(p) for p in pts];q=[V((-p.x,p.y,p.z)) for p in q][::-1];keep=s.M;s.M=[Matrix()];B.face(s,q,m,uv[::-1] if uv else None,smooth);s.M=keep
def quad(b,m,*p,uv=None):b.face(p,m,uv)
def slab(b,x0,x1,y0,y1,zt,zb,mt,mb,edge=None,e=''):
    """floor plate: top, underside, open edges e out of s n w e"""
    b.box(x0,x1,y0,y1,zb,zt,mt,''.join(set('bsnwe')));b.box(x0,x1,y0,y1,zb,zt,mb,'tsnwe')
    if e:b.box(x0,x1,y0,y1,zb,zt,edge or CO,'bt'+''.join(set('snwe')-set(e)))
def yz(b,P,x0,x1,m,mt=None):
    """outline P in the y-z plane between x0 and x1; upper faces in mt"""
    a=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))
    if a<0:P=P[::-1]
    b.fill([(x1,y,z) for y,z in P],m);b.fill([(x0,y,z) for y,z in P[::-1]],m)
    for i in range(len(P)):
        (y0,z0),(y1,z1)=P[i],P[(i+1)%len(P)];up=y1<y0-1e-6;b.face([(x1,y0,z0),(x0,y0,z0),(x0,y1,z1),(x1,y1,z1)],mt if mt and up else m)
def prof(zb,zt,zf,w=.33,plant=True):
    """precast parapet, outer face at 0: joint .27 under the top, trough for the ivy"""
    p=[(0,zb),(0,zt-.28),(-.012,zt-.28),(-.012,zt-.262),(0,zt-.262),(0,zt)]
    return p+([(-.07,zt),(-.07,zt-.06),(-w+.07,zt-.06),(-w+.07,zt)] if plant else [])+[(-w,zt),(-w,zf)]
def sweepm(b,path,pr,m,zt,soil=True):
    """sweep; the level faces at the top get the cap or the soil"""
    n0=len(b.f);b.sweep(path,pr,m);ic=None
    for k in range(n0,len(b.f)):
        z=[b.v[i][2] for i in b.f[k]]
        if len(z)==4 and max(z)-min(z)<1e-6:
            q='lh_cap' if abs(z[0]-zt)<1e-4 else 'lh_soil' if abs(z[0]-zt+.06)<1e-4 else None
            if q:
                if q not in b.mats:b.mats.append(q)
                b.m[k]=b.mats.index(q)
IV=[]
def ivy(path,zt,dens=1.,seed=0,mirror=True,short=False,skip=()):
    """remembers hanging strands and tufts along the outer edge of a parapet; a, e = free lengths at the ends"""
    rd=random.Random(seed*7+3)
    for sg in((1,-1) if mirror else (1,)):
        for (x0,y0),(x1,y1) in zip(path,path[1:]):
            L=math.hypot(x1-x0,y1-y0)
            if L<.5:continue
            tx,ty=(x1-x0)/L,(y1-y0)/L;nx,ny=ty,-tx;d=.15+rd.random()*.2
            while d<L-.1:
                x,y=x0+tx*d+nx*.0,y0+ty*d+ny*.0
                if not any(p<=x<=q and r<=y<=t for p,q,r,t in skip):
                    r=math.degrees(math.atan2(ny,nx*sg))+90;IV.append((('a' if rd.random()<.5 else 't') if short else rd.choice('abcd') if rd.random()<.8 or (y>15.5 and y<16.7 and abs(x)<1.5) else 't',x*sg,y,zt,r+rd.uniform(-14,14),rd.uniform(.75,1.3)))
                    if rd.random()<.8 and not (y>15.5 and y<16.7 and abs(x)<1.5):IV.append(('t',(x-nx*.12)*sg,y-ny*.12,zt-.05,r+rd.uniform(-30,30),rd.uniform(.8,1.2)))
                d+=rd.uniform(.12,.42)/dens
def door(b,x0,x1,z0,z1,y,leaf='lh_door',fr='lh_steel',n=2,glass=False,rev=0):
    """closed door in a wall that faces -y locally; stands proud by a few centimetres"""
    f=.07;b.box(x0,x0+f,y-.05,y,z0,z1,fr,'nb');b.box(x1-f,x1,y-.05,y,z0,z1,fr,'nb');b.box(x0+f,x1-f,y-.05,y,z1-f,z1,fr,'nwe')
    w=(x1-x0-2*f)/n
    for i in range(n):
        a,c=x0+f+i*w+.004,x0+f+(i+1)*w-.004
        if glass:
            for q in((a,a+.07,z0,z1-f),(c-.07,c,z0,z1-f),(a+.07,c-.07,z0,z0+.18),(a+.07,c-.07,z1-f-.09,z1-f)):b.box(q[0],q[1],y-.03,y-.005,q[2],q[3],fr,'n')
            b.face([(a+.07,y-.015,z0+.18),(c-.07,y-.015,z0+.18),(c-.07,y-.015,z1-f-.09),(a+.07,y-.015,z1-f-.09)],'in_glass')
        else:b.box(a,c,y-.03,y,z0+.01,z1-f-.004,leaf,'nb')
        h=c-.1 if i%2==0 and n>1 else a+.06;b.box(h,h+.035,y-.075,y-.045,z0+.95,z0+1.2,'steel')
# ------------------------------------------------------------------ furniture
def table():
    b=B('table');L,W=2.3,.82;b.box(-L,L,-W,W,.70,.76,OA,'b');b.box(-L,L,-W,W,.70,.7001,OA,'tsnwe');b.box(-L+.12,L-.12,-W+.10,W-.10,.60,.70,OA,'tb')
    for x in(-L+.22,-.06,L-.34):
        for y in(-.62,.44):b.box(x,x+.12,y,y+.18,.0,.60,OA,'bt')
        b.box(x+.02,x+.10,-.44,.44,.10,.24,OA,'')
    b.box(-L+.3,L-.3,-.055,.055,.76,.785,'lh_brown','b')
    for x in(-1.5,-.5,.5,1.5):b.box(x-.12,x+.12,-.035,.035,.785,.80,'lh_black','b')
    return b.build()
def chair():
    b=B('chair');b.prism([(.23*math.cos(t)*(1.0 if math.sin(t)>0 else 1.05),.22*math.sin(t)) for t in[2*math.pi*i/14 for i in range(14)]],.42,.46,OA,bottom=True)
    for x,y in((-.17,-.16),(.17,-.16),(-.17,.17),(.17,.17)):b.tube((x*1.15,y*1.15,0),(x,y,.42),.017,OA,6)
    for x in(-.18,.18):b.tube((x,-.17,.16),(x,.17,.16),.011,OA,5)
    b.tube((-.18,0,.16),(.18,0,.16),.011,OA,5)
    N=14;R=lambda t,r:(r*math.cos(t),.02+r*math.sin(t)*.92)
    A=[math.radians(-28+236*i/N) for i in range(N+1)]           # arms and back in one sweep, open to the front (-y)
    H=lambda t:.68+.12*max(0,math.sin(t))**1.5
    for t,u in zip(A,A[1:]):
        for z,q in((0,1),):
            p=[(*R(t,.235),H(t)),(*R(u,.235),H(u)),(*R(u,.285),H(u)),(*R(t,.285),H(t))];d=.035+.05*max(0,math.sin((t+u)/2));lo=[(x,y,k-d) for x,y,k in p]
            b.face(p[::-1],OA);b.face(lo,OA);b.face([lo[0],lo[1],p[1],p[0]][::-1],OA,None,True);b.face([lo[3],lo[2],p[2],p[3]],OA,None,True)
    for i,k in((0,1),(N,-1)):
        t=A[i];p=[(*R(t,.235),H(t)),(*R(t,.285),H(t)),(*R(t,.285),H(t)-.035),(*R(t,.235),H(t)-.035)];b.face(p[::k],OA)
    for i in range(1,N,1):
        t=A[i];x,y=R(t,.215);u,v=R(t,.26);c,s=-math.sin(t),math.cos(t);w=.016
        b.face([(x-c*w,y-s*w,.45),(x+c*w,y+s*w,.45),(u+c*w,v+s*w,H(t)-.03),(u-c*w,v-s*w,H(t)-.03)],OA);b.face([(x-c*w,y-s*w,.45),(x+c*w,y+s*w,.45),(u+c*w,v+s*w,H(t)-.03),(u-c*w,v-s*w,H(t)-.03)][::-1],OA)
    return b.build()
def shade(b,sg,m='lh_green'):
    """one green glass shade of the double lamp, on the side sg of the stem: a half barrel, open below"""
    N=8;K=6;L=.235;r=.075;c=lambda i,k:(lambda e,a:((-L/2+L*i/N),sg*(.085+r*e*math.cos(a)*1.0),.405+r*1.05*e*math.sin(a)))((1-abs(2*i/N-1)**4*.55),math.pi*k/K)
    for i in range(N):
        for k in range(K):
            q=[c(i,k),c(i+1,k),c(i+1,k+1),c(i,k+1)];q=q if sg>0 else q[::-1];b.face(q,'lh_gsh' if k in(0,K-1) else m,None,True)
    b.face([(-L/2+.02,sg*.02,.402),(-L/2+.02,sg*.148,.402),(L/2-.02,sg*.148,.402),(L/2-.02,sg*.02,.402)][::sg],'lh_glow')
    for i in(0,N):
        q=[c(i,k) for k in range(K+1)];b.face(q if (i==0)==(sg>0) else q[::-1],m)
def lamp():
    b=B('lamp');b.lathe([(.085,0),(.085,.018),(.05,.035),(.018,.06),(.011,.08),(.011,.45),(.02,.47),(.012,.50),(0,.515)],'lh_brass',12);b.tube((0,-.16,.45),(0,.16,.45),.007,'lh_brass',6)
    for sg in(-1,1):shade(b,sg)
    for y in(-.05,.05):b.tube((.03,y,.30),(.03,y,.40),.0025,'lh_brass',4)
    return b.build()
def opac():
    """dark red catalogue cabinet, screen side to -y, open recess on the other side too (01, 06)"""
    b=B('opac');W,D,H,t=.56,.5,1.95,.045
    b.box(-W,-W+t,-D,D,0,H,RE,'b');b.box(W-t,W,-D,D,0,H,RE,'b');b.box(-W+t,W-t,-D,D,H-t,H,RE,'we');b.box(-W+t,W-t,-D+.03,D-.03,.05,.72,RE,'bwe');b.box(-W+t,W-t,-D,D,.72,.76,RE,'we');b.box(-W+t,W-t,.0,.03,.76,H-t,RE,'btwe');b.box(-W+t,W-t,-D+.02,-D+.05,H-.30,H-t,RE,'we');b.box(-W+t,W-t,D-.05,D-.02,H-.30,H-t,RE,'we')
    b.box(-.25,.25,-.20,-.16,1.13,1.47,'lh_black');b.face([(-.23,-.205,1.15),(.23,-.205,1.15),(.23,-.205,1.45),(-.23,-.205,1.45)],'lh_scr');b.box(-.04,.04,-.17,-.12,.95,1.2,'lh_black','');b.box(-.12,.12,-.24,-.05,.76,.775,'lh_black','b');b.box(-.21,.21,-.42,-.27,.76,.785,'lh_black','b')
    b.box(-.17,.17,D-.44,D-.12,.76,1.02,'lh_paper','b')
    b.box(-.13,.13,-D-.004,-D+.30,H,H+.004,'lh_paper','b');b.face([(-.13,-D-.004,H-.16),(.13,-D-.004,H-.16),(.13,-D-.004,H),(-.13,-D-.004,H)],'lh_paper')
    b.box(-W+.0,-W+.30,-.14,.14,H,H+.004,'lh_paper','b');b.face([(-W-.004,.14,H-.16),(-W-.004,-.14,H-.16),(-W-.004,-.14,H),(-W-.004,.14,H)],'lh_paper');b.face([(W+.004,-.14,H-.16),(W+.004,.14,H-.16),(W+.004,.14,H),(W+.004,-.14,H)],'lh_paper');return b.build()
def carrel():
    """two reading places back to back on both sides of a yellow oak screen along y"""
    b=B('carrel');L=.95;b.box(-.03,.03,-L,L,0,1.18,YE,'b');b.box(-.13,.13,-L,L,1.18,1.21,YE)
    for s in(-1,1):
        x0,x1=(.03,.62) if s>0 else (-.62,-.03);b.box(x0,x1,-L,L,.70,.74,YE,'w' if s>0 else 'e');b.box(x0,x1,-L,-L+.03,0,.70,YE,'bt');b.box(x0,x1,L-.03,L,0,.70,YE,'bt')
        b.box(s*.07-.025,s*.07+.025,-.6,.6,1.08,1.12,'lh_white');b.face([(s*.07-.022,.58,1.078),(s*.07+.022,.58,1.078),(s*.07+.022,-.58,1.078),(s*.07-.022,-.58,1.078)],'lh_glow')
    return b.build()
def shelf():
    """double book stack 3.2 m long along y, oak end panels, 1.95 high"""
    b=B('shelf');L=1.6;H=1.95
    for y in(-L,L):b.box(-.24,.24,y-.02,y+.02,0,H+.03,YE,'b')
    for s in(-1,1):
        for k in range(1):
            p=[(s*.2,-L+.02,0),(s*.2,L-.02,0),(s*.2,L-.02,H),(s*.2,-L+.02,H)];u=(L*2-.04)/1.95;b.face(p if s>0 else p[::-1],BK,[(0,0),(u,0),(u,1),(0,1)] if s>0 else [(0,1),(u,1),(u,0),(0,0)])
    b.box(-.24,.24,-L+.02,L-.02,H,H+.02,'lh_shelfw','bns')
    for s in(-1,1):
        for y in(-.65,.31,):b.box(s*.2,s*.245,y,y+.03,0,H,'lh_shelfw','tb')
        for k in range(1,6):z=k*H/6;b.box(s*.2,s*.243,-L+.02,L-.02,z-.012,z+.006,'lh_shelfw','ns'+('w' if s>0 else 'e'))
    return b.build()
def leaf(b,p,n,up,s,m):
    """pothos leaf: heart of two folded halves, tip down, facing n"""
    n=V(n).normalized();t=V(up).normalized();r=n.cross(t).normalized();P=lambda u,v,w=0:V(p)+r*u*s+t*v*s+n*w*s
    a,c=P(0,0),P(0,-1,.0);b.face([a,P(-.42,-.12,.12),P(-.36,-.55,.10),c],m);b.face([a,c,P(.36,-.55,.10),P(.42,-.12,.12)],m)
def strand(seed,L):
    def f():
        rd=random.Random(seed);b=B('ivy');x=0;y=-.02;z=.03;P=[(0,-.004,-.02),(0,-.03,-.05)]
        while -P[-1][2]<L:x+=rd.uniform(-.02,.02);P.append((x,-.035-rd.uniform(0,.03),P[-1][2]-rd.uniform(.06,.11)))
        for p,q in zip(P,P[1:]):b.face([(p[0]-.004,p[1],p[2]),(q[0]-.004,q[1],q[2]),(q[0]+.004,q[1],q[2]),(p[0]+.004,p[1],p[2])],'lh_stem')
        for i,p in enumerate(P[1:]):
            g=1 if i<5 else .75
            for _ in range(2 if rd.random()<.55*g else 1):
                a=rd.uniform(-1.1,1.1);leaf(b,(p[0]+rd.uniform(-.05,.05),p[1]-rd.uniform(.0,.05),p[2]+rd.uniform(-.02,.03)),(math.sin(a),-math.cos(a),rd.uniform(.1,.9)),(rd.uniform(-.5,.5),-.15,1),rd.uniform(.065,.105)*(1 if i<8 else .8),rd.choice(('lh_leaf','lh_leaf','lh_leaf2')))
        return b.build()
    return f
def tuft():
    rd=random.Random(77);b=B('tuft')
    for i in range(34):
        x,y=rd.uniform(-.27,.27),rd.uniform(-.10,.10);h=rd.uniform(.0,.075);a=rd.uniform(0,6.28);leaf(b,(x,y,h),(math.sin(a)*.7,-abs(math.cos(a))*.6-.1,.8),(rd.uniform(-1,1),rd.uniform(-1,1),.6),rd.uniform(.05,.085),rd.choice(('lh_leaf','lh_leaf','lh_leaf2')))
    return b.build()
def pot():
    rd=random.Random(5);b=B('pot');b.lathe([(.13,0),(.17,.05),(.20,.30),(.215,.32),(.19,.32),(.18,.28)],'lh_pot',16);b.lathe([(.18,.27),(0,.275)],'lh_soil',16)
    for i in range(70):
        a=rd.uniform(0,6.28);r=rd.uniform(.02,.27);z=.36+rd.uniform(0,.34)*(1-r*1.6);leaf(b,(r*math.cos(a),r*math.sin(a),z),(math.cos(a),math.sin(a),.8),(-math.cos(a)*.3,-math.sin(a)*.3,1),rd.uniform(.11,.17),rd.choice(('lh_leaf','lh_leaf2','lh_leaf')))
        if i%3==0:b.tube((0,0,.27),(r*math.cos(a),r*math.sin(a),z),.004,'lh_stem',4)
    return b.build()
def board(kind):
    def f():
        b=B('board');b.box(-.46,-.43,-.02,.02,0,1.75,'lh_steel','b');b.box(.43,.46,-.02,.02,0,1.75,'lh_steel','b');b.box(-.43,.43,-.02,.02,1.71,1.75,'lh_steel','we');b.box(-.43,.43,-.02,.02,.45,.48,'lh_steel','we')
        for x in(-.46,.43):b.box(x,x+.03,-.24,.24,0,.03,'lh_steel','b')
        m={'blue':'lh_board','white':'lh_white','grey':'lh_grey'}[kind];b.box(-.43,.43,-.012,.012,.48,1.71,m,'tbwe');q=lambda x0,x1,z0,z1,m:b.face([(x0,-.016,z0),(x1,-.016,z0),(x1,-.016,z1),(x0,-.016,z1)],m)
        if kind=='blue':q(-.40,.40,.52,.95,'lh_boardb');q(-.30,.12,1.45,1.55,'lh_boardb')
        if kind!='grey':
            for k in range(7 if kind=='white' else 3):q(-.34,.34-(k*37%11)*.03,1.36-k*.11,1.39-k*.11,'lh_txt')
            if kind=='white':q(-.24,.24,1.50,1.58,'lh_txt')
        return b.build()
    return f
def monitor():
    b=B('monitor');b.box(-.27,.27,-.02,.02,.16,.50,'lh_black');b.box(-.03,.03,.0,.04,.02,.2,'lh_black','b');b.box(-.12,.12,-.08,.10,0,.015,'lh_black','b');b.box(-.21,.21,-.30,-.16,0,.02,'lh_black','b');return b.build()
def papers():
    b=B('papers')
    for x,y,w,h,z,t,m in((-.16,.0,.11,.15,0,.03,'lh_boardb'),(-.15,.01,.10,.14,.03,.025,'lh_paper'),(.10,-.02,.105,.148,0,.004,'lh_paper'),(.315,-.01,.105,.148,0,.004,'lh_paper')):b.box(x-w,x+w,y-h,y+h,z,z+t,m,'b')
    b.box(.10,.24,-.10,-.09,.004,.012,'lh_folder','b');return b.build()
def fern():
    rd=random.Random(9);b=B('fern')
    for i in range(16):
        a=6.283*i/16+rd.uniform(-.2,.2);L=rd.uniform(.28,.42);h=rd.uniform(.22,.42);w=.03;c,s=math.cos(a),math.sin(a);P=[(0,0),(L*.35,h*.7),(L*.7,h),(L,h*.75)]
        for k,((p,z),(q,y)) in enumerate(zip(P,P[1:])):
            u,v=w*(.6,1,.9)[k],w*(1,.9,.1)[k];b.face([(p*c+u*s,p*s-u*c,z),(q*c+v*s,q*s-v*c,y),(q*c-v*s,q*s+v*c,y),(p*c-u*s,p*s+u*c,z)],'lh_leaf' if i%3 else 'lh_leaf2')
    return b.build()
def can():
    b=B('can');b.cyl(.075,-.24,0,'lh_can',seg=12,cap=False);b.lathe([(0,-.20),(.066,-.20)][::-1],'lh_down',12);b.lathe([(.075,-.24),(.066,-.24),(.066,-.20)],'lh_can',12);return b.build()
ITEMS=dict(table=table,chair=chair,lamp=lamp,opac=opac,carrel=carrel,shelf=shelf,ivya=strand(1,.45),ivyb=strand(2,.95),ivyc=strand(3,1.5),ivyd=strand(4,.6),ivyt=tuft,pot=pot,boardb=board('blue'),boardw=board('white'),boardg=board('grey'),monitor=monitor,fern=fern,can=can,papers=papers)
# ------------------------------------------------------------------ parts of the shell, written for x>0 and mirrored
XW=12.36          # glass of the side walls
def bay(b,y0,y1,z0,z1,tr=(),mid=False,m='lh_steel',lights=3):
    """steel window between two columns in the plane x=XW, seen from -x"""
    t=.06;f=lambda a,c,p,q,d=.05:b.box(XW-d,XW+d,a,c,p,q,m,'')
    f(y0,y0+t,z0,z1);f(y1-t,y1,z0,z1);f(y0+t,y1-t,z0,z0+t);f(y0+t,y1-t,z1-t,z1);Y=[y0+t+(y1-y0-2*t)*k/lights for k in range(lights+1)]
    for y in Y[1:-1]:f(y-.035,y+.035,z0+t,z1-t)
    for z in tr:
        for a,c in zip(Y,Y[1:]):f(a+(.035 if a>Y[0] else 0),c-(.035 if c<Y[-1] else 0),z-.03,z+.03)
    if mid and tr:
        a,c=Y[1]+.035,Y[2]-.035;p,q=tr[-1]+.03,z1-t;f((a+c)/2-.045,(a+c)/2+.045,p,q)
        for u in((a,a+.045),(c-.045,c)):f(*u,p,q,.07)
    b.face([(XW,y1,z0),(XW,y0,z0),(XW,y0,z1),(XW,y1,z1)],'in_glass')
def flight(b,x0,x1,ya,yb,za,zb,n,s0,s1,ext=0.):
    """steps from (ya,za) up to (yb,zb), n risers; walls s0=(x,x) and s1 on both sides, white inside and out; ext = level piece of the walls at the upper end when it is the floor end"""
    h=(zb-za)/n;t=(yb-ya)/(n-1);d=1 if t>0 else -1;u=.30
    for i in range(n):
        y=ya+t*i;z=za+h*(i+1);f=[(x0,y,z-h),(x1,y,z-h),(x1,y,z),(x0,y,z)];b.face(f if d>0 else f[::-1],CO)
        if i<n-1:q=[(x0,y,z),(x1,y,z),(x1,y+t,z),(x0,y+t,z)];b.face(q if d>0 else q[::-1],'lh_floor2');
    q=[(x0,ya+t*.0,za-u+h),(x1,ya,za-u+h),(x1,yb,zb-u),(x0,yb,zb-u)];b.face(q[::-1] if d>0 else q,CO)
    for (a,c),k in((s0,1),(s1,1)):
        lo=max(za-u+h,za-.0) if za==A2 else za-u+h
        P=[(ya-d*ext,za-u+h),(ya,za-u+h),(yb,zb-u),(yb,zb+1.03),(ya,za+1.03+h),(ya-d*ext,za+1.03+h)] if ext else [(ya,za-u+h),(yb,zb-u),(yb,zb+1.03),(ya,za+1.03+h)]
        if za==A2:       # the lowest flight stands on the floor
            e=ya+(yb-ya)*(u-h)/(zb-za);P=[(ya,za),(e,za),(yb,zb-u),(yb,zb+1.03),(ya,za+1.03+h)]
        yz(b,P,a,c,CO,'lh_cap')
YL0,YL1=19.24,21.2
def stair(b,z0,z1,zl,na,ya,nb,yb,low):
    """scissor stair of one storey: outer flight up to the landing (west), inner flight back to the balcony"""
    flight(b,7.85,9.0,ya,YL0,z0,zl,na,(7.70,7.85),(9.0,9.15));flight(b,5.85,7.10,YL0,yb,zl,z1,nb,(5.70,5.85),(7.10,7.25))
    zb=zl-.55;O=[(9.15,YL0),(9.15,20.42),(8.37,YL1),(6.48,YL1),(5.70,20.42),(5.70,YL0)]
    sweepm(b,O,[(0,zb),(0,zl+.77),(-.01,zl+.77),(-.01,zl+.785),(0,zl+.785),(0,zl+1.05),(-.15,zl+1.05),(-.15,zl)],CO,zl+1.05)
    b.fill([(x,y,zl) for x,y in O],'lh_floor2');b.fill([(x,y,zb) for x,y in O][::-1],CO)
    b.box(5.70,9.15,YL0,YL0+.1,zb,zl-.15,CO,'btnwe');b.box(7.25,7.70,YL0,YL0+.15,zl-.15,zl+1.03,CO,'t');b.box(7.25,7.70,YL0,YL0+.15,zl+1.03,zl+1.04,'lh_cap','b')
    for x,q in((5.70,'e'),(9.15,'w')):b.box(x-.004,x+.004,YL0-.06,YL0,zl+.42,zl+1.05,'lh_brown','ns'+q)
    for y in(20.45,):
        for x in(6.8,8.1):IV.append(('L',x,y,zb))
def sideroom(b,z,zc,lv,R):
    """reading room behind the glass: floor, ceiling, back wall with outside windows, tubes"""
    X1=17.6;y0,y1=15.,40.
    quad(b,'lh_floor2',(12.5,y0,z),(X1,y0,z),(X1,y1,z),(12.5,y1,z));quad(b,'lh_cream',(12.5,y1,zc),(X1,y1,zc),(X1,y0,zc),(12.5,y0,zc))
    quad(b,'lh_cream',(12.5,y0,z),(12.5,y0,zc),(X1,y0,zc),(X1,y0,z));quad(b,'lh_cream',(12.5,y1,z),(X1,y1,z),(X1,y1,zc),(12.5,y1,zc))
    h=zc-z;ho=[];top=min(z+2.75,zc-.25)
    for k in range(10):
        c=16.25+2.5*k;ho.append([(X1,c+.42,z+.75),(X1,c-.42,z+.75),(X1,c-.42,top),(X1,c+.42,top)])
    b.fill([(X1,y1,z),(X1,y0,z),(X1,y0,zc),(X1,y1,zc)],'lh_cream',ho)
    for q in ho:
        yb,ya,_,_=[p[1] for p in q];o=[(X1+.12,p[1],p[2]) for p in q];b.face(o,'in_sky')
        for i in range(4):b.face([q[i],o[i],o[(i+1)%4],q[(i+1)%4]][::-1],'lh_cream')
        b.box(X1+.04,X1+.09,(ya+yb)/2-.02,(ya+yb)/2+.02,z+.75,top,'lh_steel','tb');b.box(X1+.04,X1+.09,ya,yb,z+1.55,z+1.59,'lh_steel','ns')
    if lv!='low':
        for x in((13.5,16.3) if lv=='mezz' else (13.4,14.9,16.4)):
            for k in range(8):y=16.0+3.05*k;b.box(x-.05,x+.05,y,y+2.5,zc-.09,zc-.03,'lh_tube','t');
    else:
        for k in range(8):b.box(14.6,14.7,16+3.05*k,18.5+3.05*k,zc-.06,zc,'lh_tube','t')
    for s in(1,-1):
        R.lamp((s*15.1,27.5,zc-.12),{'low':220,'mezz':220,'3':420,'4':420,'5':200}[lv],(4.2,24),4300,'area')
        W=[(17.5,15.5,z+.75),(17.5,39.5,z+.75),(17.5,39.5,top),(17.5,15.5,top)];R.window([(s*p[0],p[1],p[2]) for p in (W if s>0 else [W[1],W[0],W[3],W[2]])],.28)
def half(b,R):
    # ---- side wall: tiled columns, windows, bands, rooms
    LV_=[(A2,7.0,'2'),(A3,A4-.55,'3'),(A4,A5-.6,'4'),(A5,RB+.02,'5')]
    for k in range(6):
        y=15+5*k
        for z0,z1,_ in LV_:
            if k in(0,):continue
            b.box(12.02,12.62,max(y-.35,0),min(y+.35,YW-.002),z0,z1,TI,'tb'+('n' if k==5 else ''))
    for k in range(5):
        a,c=15+5*k+.35,20+5*k-.35
        if k==0:a=15.
        bay(b,a,c,A2+.10,A2+2.29);bay(b,a,c,A2+2.84,A2+4.45);b.box(XW-.10,12.5,a,c,A2+2.29,A2+2.84,'lh_wall','e');b.box(XW-.1,12.5,a,c,A2,A2+.10,'lh_steel','eb')
        bay(b,a,c,A3+.06,A4-.55,(A3+2.2,),True);b.box(XW-.1,12.5,a,c,A3,A3+.06,'lh_steel','eb')
        bay(b,a,c,A4+.85,A5-.6,(A4+2.27,),True);b.box(XW-.12,12.5,a,c,A4,A4+.85,TI,'eb')
        bay(b,a,c,A5+1.0,RB,(A5+2.25,),True);b.box(XW-.12,12.5,a,c,A5,A5+1.0,TI,'eb')
        for z in(A2+2.84,):       # rails of the mezzanine behind the glass (09)
            for p,q in((a+.25,a+2.05),(a+2.2,c-.25)):
                for u,v in(((12.75,p,z),(12.75,p,z+.86)),((12.75,p,z+.86),(12.75,q,z+.86)),((12.75,q,z+.86),(12.75,q,z))):b.tube(u,v,.022,'lh_rail',6)
    sideroom(b,A2,A2+2.5,'low',R);sideroom(b,A2+2.84,A2+4.86,'mezz',R);sideroom(b,A3,A4-.3,'3',R);sideroom(b,A4,A5-.35,'4',R);sideroom(b,A5,RB+.2,'5',R)
    # ---- galleries
    for z,ye in((A3,YW),(A4,35.2),(A5,30.5)):
        zb=z-.6 if z>A3 else 7.0
        slab(b,GX+.001,12.5,15.,ye if z>A3 else GY+.75,z,zb,CA,'lh_ceil')
    P3=[(0,GY),(7.95,GY),(8.75,GY+.75),(GX,GY+.75),(GX,15.),(9.15,15.)];sweepm(b,P3,prof(7.0,A3+1.05,A3),CO,A3+1.05);ivy(P3[1:],A3+1.05,1.0,1);ivy([(5.3,GY),(7.95,GY)],A3+1.05,1.0,5);ivy(P3[:1]+[(5.2,GY)],A3+1.05,.8,6,short=True)
    P4=[(12.3,35.2),(GX,35.2),(GX,15.),(9.15,15.)];sweepm(b,P4,prof(A4-.6,A4+1.05,A4),CO,A4+1.05);ivy(P4[1:],A4+1.05,.95,2)
    P5=[(12.3,30.5),(GX,30.5),(GX,15.),(9.15,15.)];sweepm(b,P5,prof(A5-.6,A5+1.05,A5),CO,A5+1.05);ivy(P5[1:],A5+1.05,.8,3)
    for zt in(A3+1.05,A4+1.05,A5+1.05):        # half-depth slits on the column lines
        for y in(20,25,30,35):
            if (y>30 and zt>A4+2) or (y>=35):continue
            b.box(GX-.004,GX+.001,y-.03,y+.03,zt-.85,zt,'lh_brown','ebns')
    b.box(2.55-.03,2.55+.03,GY-.004,GY,A3+.20,A3+1.05,'lh_brown','nb')
    # pulpits at the mezzanine
    for y in(22.5,32.5):
        O=[(12.3,y+1.5),(10.95,y+1.5),(10.35,y+.95),(10.35,y-.95),(10.95,y-1.5),(12.3,y-1.5)];sweepm(b,O,[(0,A2+2.25),(0,A2+3.55),(-.01,A2+3.55),(-.01,A2+3.565),(0,A2+3.565),(0,A2+3.85),(-.14,A2+3.85),(-.14,A2+2.84)],CO,A2+3.85);b.fill([(p,q,A2+2.25) for p,q in O][::-1],CO);b.fill([(p,q,A2+2.84) for p,q in O],'lh_floor2')
    # ledge along the foot of the wall and the low corner parapet
    b.box(11.0,11.55,21.6,33.2,A2+.92,A2+1.0,TZ,'');b.box(11.12,11.45,21.7,33.1,A2,A2+.92,OA,'tb')
    for k in range(5):b.box(11.05,11.13,21.6+2.87*k,21.7+2.87*k,A2,A2+.92,'lh_brown','tb')
    O=[(12.0,33.8),(10.9,33.8),(10.2,34.4),(10.2,37.2)];sweepm(b,O[::-1],[(-0,A2),(0,A2+1.0),(-.14,A2+1.0),(-.14,A2)],TZ,A2+1.0)
    # ---- east side: stairs, balconies, column row
    stair(b,A2,A3,A2+3.06,18,15.36,12,15.62,1);stair(b,A3,A4,A3+1.5,9,16.84,14,15.36,0);stair(b,A4,A5,A4+1.5,9,16.84,14,15.36,0)
    for z,e in((A3,15.62),(A4,15.36),(A5,15.36)):
        zb=z-.6 if z>A3 else 7.0
        slab(b,5.70,7.10,15.,e,z,z-.3,CA,CO,CO,'nw');b.box(7.10,7.25,15.,e,z-.3,z,CO,'sw');slab(b,7.70,9.15,15.,16.84 if z<A5 else 15.36,z,z-.3,CA,CO,CO,'n' if z==A5 else '');b.box(5.70,9.15,15.,15.02,zb,z-.3,CO,'tbswe')
        if z<A5:
            for x in(7.70,9.0):b.box(x,x+.15,15.,16.84,z-.3,z+1.2,CO);b.box(x,x+.15,15.,16.84,z+1.2,z+1.205,'lh_cap','b')
        else:b.box(7.85,9.0,15.21,15.36,z,z+1.05,CO,'b')
        b.box(7.25,7.70,15.33,15.45,z-.3,z+1.05,CO,'b')
    # 3F balcony with its three projecting bays, 4F with one long bay (06, plans 14 and 16): floor inside, trough with ivy along the edge
    zt=A3+1.05
    for O in([(5.70,15.),(4.75,15.),(4.75,16.0),(4.2,16.6),(3.4,16.6),(2.85,16.0),(2.85,14.9)],[(2.17,14.9),(2.17,16.0),(1.62,16.6),(0,16.6)]):
        sweepm(b,O,prof(7.05,zt,A3),CO,zt);S=O[1:] if O[-1][0]>1 else O+[(0,15.)];S=[(x,max(y,15.)) for x,y in S];b.fill([(x,y,A3) for x,y in S],CA);b.fill([(x,y,7.05) for x,y in S][::-1],CO);ivy(O,zt,1.5,11+len(O),skip=((-1,.62,16.5,16.7),) if len(O)==4 else ())
    b.box(2.17,2.85,15.335,15.55,7.05,zt,CO,'sew');b.box(2.17,2.85,15.335,15.56,zt,zt+.004,'lh_cap','bsew')
    zt=A4+1.05;O=[(5.70,15.),(4.67,15.),(4.67,16.2),(0,16.2)];sweepm(b,O,prof(A4-.55,zt,A4),CO,zt);S=O[1:]+[(0,15.)];b.fill([(x,y,A4) for x,y in S],CA);b.fill([(x,y,A4-.55) for x,y in S][::-1],CO);ivy(O,zt,1.4,17)
    zt=A5+1.05;P=[(5.70,15.),(0,15.)];sweepm(b,P,prof(A5-.6,zt,A5),CO,zt);ivy(P,zt,.9,19)
    for x,z0,z1 in[(x,z0,z1) for x in(2.5,7.5) for z0,z1 in((A2,A4-.55),(A4,RB))]:b.box(x-.33,x+.33,14.655,15.33,z0,z1,TI,'tb')
    b.box(12.02,12.62,14.67,15.35,A2,7.0,TI,'tb')
    for z0,z1 in((A3,A4-.55),(A4,A5-.6),(A5,RB)):b.box(12.02,12.62,14.67,15.35,z0,z1,TI,'tb')
    # balcony floors and what lies behind them
    slab(b,0,12.5,9.2,15.,A3,7.0,CA,'lh_ceil');slab(b,0,12.5,12.7,15.,A4,A4-.6,CA,'lh_ceil2');slab(b,0,12.5,12.7,15.,A5,A5-.6,CA,'lh_ceil2')
    for z in(7.0,A4-.6):b.box(0,9.0,14.98,15.0,z,z+.06,CO,'tbswe')      # edge of the plate under the balconies
    quad(b,'lh_ceil2',(0,12.7,A4-.6),(12.5,12.7,A4-.6),(12.5,9.2,A4-.6),(0,9.2,A4-.6))
    for y,z0,z1 in((9.2,A3,A4-.6),(12.7,A4,A5-.6),(12.7,A5,RB)):
        quad(b,'lh_wall',(12.5,y,z0),(0,y,z0),(0,y,z1),(12.5,y,z1));quad(b,'lh_wall',(12.5,15.,z0),(12.5,y,z0),(12.5,y,z1),(12.5,15.,z1))
    def dr(x0,x1,z,y,h,m='lh_door',n=2):
        with b.at(0,y,0,180):door(b,-x1,-x0,z,z+h,0,m,n=n)
    dr(4.1,5.9,A3,9.2,2.5);dr(8.4,9.2,A3,9.2,2.5,'lh_steel',1);dr(4.0,5.6,A4,12.7,2.2);dr(9.6,11.2,A4,12.7,2.2)
    with b.at(12.5,0,0,-90):door(b,-14.2,-12.4,A3,A3+2.3,0);door(b,-14.4,-13.0,A4,A4+2.2,0);door(b,-14.4,-13.0,A5,A5+2.2,0)
    quad(b,'lh_ceil2',(0,15.,RB),(12.5,15.,RB),(12.5,12.7,RB),(0,12.7,RB))
    # ---- stack wall
    quad(b,BR,(0,YW,A3),(12.5,YW,A3),(12.5,YW,9.72),(0,YW,9.72));quad(b,BR,(8.0,YW,9.72),(12.5,YW,9.72),(12.5,YW,RB+.6),(8.0,YW,RB+.6));quad(b,'lh_ribd',(0,YW,17.95),(8.0,YW,17.95),(8.0,YW,RB+.6),(0,YW,RB+.6))
    quad(b,BR,(8.3,YW,A2),(12.5,YW,A2),(12.5,YW,7.0),(8.3,YW,7.0))
    door(b,10.55,12.0,A3,A3+2.1,YW,glass=True);door(b,10.05,11.7,A2,A2+2.1,YW,glass=True)
    for x0,x1,z in((10.55,12.0,A3),(10.05,11.7,A2)):quad(b,'lh_cream',(x0+.05,YW-.003,z),(x1-.05,YW-.003,z),(x1-.05,YW-.003,z+2.05),(x0+.05,YW-.003,z+2.05))
    b.box(9.72,10.32,YW-.02,YW,A3+1.35,A3+1.78,'lh_paper','n');b.box(9.80,10.24,YW-.023,YW-.02,A3+1.55,A3+1.7,'lh_txt','n')
    for x in(3.72,6.2):b.box(x-.14,x+.14,YW-.09,YW,A3+1.35,A3+1.82,'lh_black','n')
    door(b,.0,.95,A3,A3+2.3,YW,'lh_door',n=1);b.box(1.05,1.75,YW-.03,YW,A3,A3+2.0,'lh_brown','nb')
    b.box(0,8.0,YW-.55,YW-.50,9.60,9.66,'lh_white','w');b.box(0,8.0,YW-.5,YW,9.60,9.72,'lh_steel','wt')
    # the projecting steel front of the stacks: 3 bays, 3 lights each, two storeys
    yf=YW-.5;b.box(7.8,8.0,yf,YW,9.72,17.95,'lh_dark','b');b.box(0,7.8,yf,YW,17.75,17.95,'lh_dark','w');b.box(0,7.8,yf,yf+.12,9.72,9.92,'lh_dark','wbe');b.box(0,7.8,yf+.01,yf+.13,13.55,13.95,'lh_dark','we')
    b.box(2.2,2.9,yf-.06,yf+.3,9.72,17.95,'lh_dark','b')
    for a,c in((-2.2,2.2),(2.9,7.8)):
        for i in(1,2):x=a+(c-a)*i/3;
        for i in(1,2):
            x=a+(c-a)*i/3
            if x>0:b.box(x-.035,x+.035,yf+.02,yf+.10,9.92,17.75,'lh_dark','tb')
    for z in(10.9,16.4):b.box(0,7.8,yf+.03,yf+.08,z-.02,z+.02,'lh_dark','we')
    yb=YW+3.2
    for z0,z1 in((9.92,13.55),(13.95,17.75)):
        quad(b,'lh_floor2',(0,yf+.13,z0),(7.9,yf+.13,z0),(7.9,yb,z0),(0,yb,z0));quad(b,'lh_ceil',(0,yb,z1),(7.9,yb,z1),(7.9,yf+.13,z1),(0,yf+.13,z1));quad(b,'lh_brown',(0,yb,z0),(7.9,yb,z0),(7.9,yb,z1),(0,yb,z1));quad(b,'lh_brown',(7.9,yb,z0),(7.9,yf+.13,z0),(7.9,yf+.13,z1),(7.9,yb,z1))
        for x in(.0,1.35,3.65,5.2,6.75):
            b.box(max(x-.27,0),x+.27,40.25,42.9,z0,z0+2.75,'lh_door','b'+('w' if x==0 else ''))
            for j in range(7):b.box(max(x-.17,0),x+.17,40.235,40.25,z0+.35+.33*j,z0+.50+.33*j,'lh_rung','n'+('w' if x==0 else ''))
        b.box(0,7.8,yf+.5,yf+.54,z0+.95,z0+1.0,'lh_brown','we');b.box(0,7.8,yf+.5,yf+.54,z0+.5,z0+.53,'lh_brown','we')
    # enclosure on the reading gallery
    for x,y0,y1 in((4.55,35.3,37.4),):b.box(x-.2,x,y0+.2,y1,A3,A3+1.05,CO,'sbt');b.box(0,x,y0,y0+.2,A3,A3+1.05,CO,'btw');b.box(0,x,y0,y0+.2,A3+1.05,A3+1.09,'lh_cap','bw');b.box(x-.2,x,y0+.2,y1,A3+1.05,A3+1.09,'lh_cap','bs')
    # ---- service desk and the glazed band over it
    yb=34.6;b.box(0,8.3,yb,yb+.3,A2+3.45,7.0,'lh_black','tw');b.box(0,8.3,yb,yb+.3,A2+2.10,A2+2.36,'lh_black','w');b.box(8.12,8.3,yb,YW,A2+2.10,7.0,'lh_black','ts')
    for x in(.67,2.02,2.93,4.30,5.67,7.02):b.box(x-.03,x+.03,yb+.02,yb+.10,A2+2.36,A2+3.45,'lh_black','tb')
    quad(b,'in_glass',(0,yb+.06,A2+2.36),(8.2,yb+.06,A2+2.36),(8.2,yb+.06,A2+3.45),(0,yb+.06,A2+3.45))
    quad(b,'lh_cream',(0,yb+.3,A2+2.36),(8.12,yb+.3,A2+2.36),(8.12,YW,A2+2.36),(0,YW,A2+2.36));quad(b,'lh_cream',(0,YW-.01,A2+2.36),(8.12,YW-.01,A2+2.36),(8.12,YW-.01,7.0),(0,YW-.01,7.0));quad(b,'lh_cream',(8.119,YW,A2+2.36),(8.119,yb+.3,A2+2.36),(8.119,yb+.3,7.0),(8.119,YW,7.0));quad(b,'lh_white',(0,YW,A2+2.10),(8.12,YW,A2+2.10),(8.12,yb,A2+2.10),(0,yb,A2+2.10))
    b.box(2.12,2.83,yb+.35,yb+.75,A2+2.36,7.0,'lh_brown','tb')
    b.box(0,8.05,35.15,35.85,A2,A2+1.1,TZ,'bw')
    for x in(2.3,7.45):b.box(x,x+.6,35.35,35.8,A2+1.1,A2+2.10,CO if x<3 else CO,'tb')
    quad(b,'lh_cream',(0,YW-.02,A2),(8.05,YW-.02,A2),(8.05,YW-.02,A2+2.1),(0,YW-.02,A2+2.1));b.box(8.05,8.2,35.15,YW,A2,A2+2.1,BR,'tbn')
    for x,w,h,m in((.3,1.1,1.9,'lh_grey'),(1.8,.9,1.5,YE),(3.1,1.6,2.0,'lh_white'),(5.0,1.2,1.35,YE),(6.6,1.2,1.9,'lh_grey')):b.box(x,x+w,39.5,YW-.02,A2,A2+h,m,'nb')
    for x in(1.2,3.3,5.4,7.0):b.box(x-.6,x+.6,36.6,37.3,A2+.72,A2+.76,YE,'');b.box(x-.55,x+.55,36.65,36.7,A2,A2+.72,YE,'bt')
    for x in(1.3,4.3,6.6):b.box(x-.6,x+.6,37.0,37.12,A2+2.06,A2+2.10,'lh_strip','t')
    # ---- under the reading gallery: dark ceiling
    G=[(0,GY),(7.95,GY),(8.75,GY+.75),(GX,GY+.75),(12.5,GY+.75),(12.5,YW),(0,YW)];b.fill([(x,y,A3) for x,y in G],CA);b.fill([(x,y,7.0) for x,y in G][::-1],'lh_ceil')
    # ---- 2F floor and the lobby below
    quad(b,CA,(0,13.6,A2),(12.5,13.6,A2),(12.5,YW,A2),(0,YW,A2));quad(b,CA,(5.2,9.2,A2),(12.5,9.2,A2),(12.5,13.6,A2),(5.2,13.6,A2));quad(b,CA,(7.4,0,A2),(12.5,0,A2),(12.5,9.2,A2),(7.4,9.2,A2))
    quad(b,ST,(0,0,0),(7.4,0,0),(7.4,13.6,0),(0,13.6,0));quad(b,'lh_ceil2',(5.2,13.6,A2-.35),(7.4,13.6,A2-.35),(7.4,9.2,A2-.35),(5.2,9.2,A2-.35))
    quad(b,BR,(1.95,13.6,0),(7.4,13.6,0),(7.4,13.6,A2),(1.95,13.6,A2));quad(b,BR,(7.4,13.6,0),(7.4,0,0),(7.4,0,A2-.0),(7.4,13.6,A2-.0))
    dr2=lambda x0,x1,z,h,**k:door(b,x0,x1,z,z+h,13.6,**k);dr2(2.9,4.5,0,2.1)
    with b.at(7.4,0,0,-90):door(b,-3.6,-2.7,0,2.1,0,n=1);door(b,-7.6,-5.9,0,2.1,0);door(b,-12.2,-10.6,0,2.1,0)
    # parapets round the lobby well
    zt=A2+1.05;P=[(7.4,9.2),(5.2,9.2),(5.2,13.6),(1.95,13.6)]
    P=P[::-1];pr=prof(A2-.35,zt,A2)
    well=[(1.95,13.6),(5.2,13.6),(5.2,9.2),(7.4,9.2)];sweepm(b,well,pr,CO,zt);ivy(well,zt,.9,23)
    # east wall of the lobby beside the glass, brown tiles; upper rooms L and B behind the arch
    quad(b,TI,(7.4,.01,0),(4.05,.01,0),(4.05,.01,7.0),(7.4,.01,7.0))
    AC=5.25;ri,ro=1.6,2.02;rm=((1.6,7.52),(1.69,7.44),(1.78,7.36));zs=A2+2.25;ar=lambda r,n=20:[(AC-r,A2+.0)]+[(AC-r*math.cos(math.pi*i/n),zs+r*math.sin(math.pi*i/n)) for i in range(n+1)]+[(AC+r,A2+.0)]
    hole=ar(ri);out=ar(ro)
    for x,s in((7.4,1),(7.85,-1)):
        W=[(x,9.2,A2),(x,0,A2),(x,0,7.0),(x,9.2,7.0)];h=[(x,y,z) for y,z in (ar(1.78) if s>0 else hole)];b.fill(W if s>0 else W[::-1],BR,[h])
    for (p,q),(r,t) in zip(hole,hole[1:]):b.face([(7.85,p,q),(7.85,r,t),(7.52,r,t),(7.52,p,q)],BR)
    # radial bricks: the length of a brick (u) runs along the radius, the courses (v) along the arch
    def run(g):
        q=[0.]
        for m,n in zip(g,g[1:]):q.append(q[-1]+math.dist(m,n)/1.92)
        return q
    for (r0,x0),(r1,x1) in zip(rm,rm[1:]):
        g0,g1=ar(r0),ar(r1);a=run(g1);u1=(r1-r0)/1.92
        for k in range(len(g0)-1):
            b.face([(x0,*g0[k+1]),(x0,*g1[k+1]),(x0,*g1[k]),(x0,*g0[k])],BR,[(0,a[k+1]),(u1,a[k+1]),(u1,a[k]),(0,a[k])]);b.face([(x0,*g1[k]),(x0,*g1[k+1]),(x1,*g1[k+1]),(x1,*g1[k])],BR,[(0,a[k]),(0,a[k+1]),(.05,a[k+1]),(.05,a[k])])
    hole=ar(1.78);a=run(hole);u1=.24/1.92
    for k,((p,q),(r,t),(u,v),(w,z)) in enumerate(zip(hole,hole[1:],out[1:],out)):
        b.face([(7.36,r,t),(7.36,u,v),(7.36,w,z),(7.36,p,q)],BR,[(0,a[k+1]),(u1,a[k+1]),(u1,a[k]),(0,a[k])]);b.face([(7.36,u,v),(7.4,u,v),(7.4,w,z),(7.36,w,z)],BR)
    ivy([(7.495,AC+1.5),(7.495,AC-.35)],zt,1.6,29)
    b.box(7.4,7.85,9.2,9.201,A2,7.0,BR,'tbswe')
    b.box(7.5,7.7,AC-ri,AC+ri,A2-.0,zt,CO,'bns');b.box(7.5,7.7,AC-ri,AC+ri,zt,zt+.02,'lh_cap','bns')
    quad(b,'lh_wall',(12.5,9.2,A2),(12.5,0,A2),(12.5,0,7.0),(12.5,9.2,7.0));quad(b,TI,(12.5,15.,A2),(12.5,9.2,A2),(12.5,9.2,7.0),(12.5,15.,7.0));quad(b,TI,(12.5,.01,A2),(7.85,.01,A2),(7.85,.01,7.0),(12.5,.01,7.0))
    with b.at(12.5,0,0,-90):door(b,-13.6,-11.8,A2,A2+2.3,0)
    # low tiled wall with screens between the outer columns and the stair head (06)
    b.box(4.9,7.17,14.82,15.0,A2,A2+1.5,TI,'be');b.box(4.9,7.17,14.82,15.0,A2+1.5,A2+1.53,TI,'e');b.box(4.45,5.35,14.72,15.1,A2+1.25,A2+1.6,CO);b.box(4.6,4.9,14.86,14.96,A2,A2+1.25,'lh_brown','bte')
    b.box(5.0,7.15,15.02,15.62,A2+.72,A2+.76,OA,'');b.box(5.05,5.09,15.05,15.6,A2,A2+.72,OA,'bt');b.box(7.06,7.10,15.05,15.6,A2,A2+.72,OA,'bt')
def coffers(b):
    """15 x 15 coffers of 5/3 m, the inner 11 x 11 with white diffusers"""
    w,h=.10,.62;X0=-12.5
    for i in range(15):
        for j in range(15):
            x0,x1=X0+M*i+w,X0+M*(i+1)-w;y0,y1=15+M*j+w,15+M*(j+1)-w;lit=2<=i<=12 and 2<=j<=12;z=RB+(.24 if lit else h);t=.02 if lit else .05
            p=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];q=[(x0+t,y0+t),(x1-t,y0+t),(x1-t,y1-t),(x0+t,y1-t)]
            for k in range(4):a,c=p[k],p[(k+1)%4];e,f=q[k],q[(k+1)%4];b.face([(*c,RB),(*a,RB),(*e,z),(*f,z)],'lh_rib')
            b.face([(*a,z) for a in q][::-1],'in_sky' if lit else 'lh_ribd')
            b.face([(x0,y1,RB),(x0,y1+2*w if j<14 else y1+w,RB),(x1,y1+2*w if j<14 else y1+w,RB),(x1,y1,RB)][::1],'lh_rib')
            if j==0:b.face([(x0,y0-w,RB),(x0,y0,RB),(x1,y0,RB),(x1,y0-w,RB)],'lh_rib')
    for i in range(16):
        x=X0+M*i;b.face([(max(x-w,-12.5),15,RB),(max(x-w,-12.5),40,RB),(min(x+w,12.5),40,RB),(min(x+w,12.5),15,RB)],'lh_rib')
def middle(b,R):
    # stair of 15 risers from the lobby to the hall
    n=15;h=A2/n;t=.32;y0=13.6-t*(n-1)
    for i in range(n):
        y=y0+t*i;z=h*(i+1);b.face([(-1.75,y,z-h),(1.75,y,z-h),(1.75,y,z),(-1.75,y,z)],ST)
        if i<n-1:b.face([(-1.75,y,z),(1.75,y,z),(1.75,y+t,z),(-1.75,y+t,z)],ST)
    for x0,x1 in((-1.95,-1.75),(1.75,1.95)):yz(b,[(y0-.3,0),(13.6,0),(13.6,A2+1.05),(13.45,A2+1.05),(y0-.05,1.02),(y0-.3,1.02)],x0,x1,CO,'lh_cap')
    for x in(-1.72,1.72):b.tube((x,y0-.1,.86),(x,13.5,A2+.80),.025,'lh_brown',8)
    # columns of the lobby: brown tiles beside the stair, pale lining behind the glass
    for x in(-2.5,2.5):b.box(x-.33,x+.33,9.67,10.33,0,7.0,TI,'tb');b.box(x-.28,x+.28,1.6,2.2,0,7.0,'lh_grey','tb')
    for x in(-2.5,2.5):
        s=1 if x>0 else -1
        for z in(A2+1.75,A2+1.35,A2+1.0)[:2 if x>0 else 3]:b.box(x-.2,x+.2,10.33,10.345,z,z+.12,'lh_white','s')
    # portal: glass wall with dark bars, three doors
    zt=7.0;F='lh_steel';X=[-4.05,-2.94,-1.77,-.6,.6,1.77,2.94,4.05]
    for x in X[1:-1]:b.box(x-.04,x+.04,-.06,.03,2.45,zt,F,'tb')
    for x in(-4.05,3.97):b.box(x,x+.08,-.06,.03,0,zt,F,'b')
    for z in(2.45,2.95,4.03,5.63):b.box(-4.05,4.05,-.055,.025,z-.04,z+.04,F,'we')
    b.box(-4.05,4.05,-.06,.03,zt-.1,zt,F,'twe')
    b.face([(4.05,-.02,2.45),(-4.05,-.02,2.45),(-4.05,-.02,zt),(4.05,-.02,zt)],'in_glass')
    for c in(-1.9,0,1.9):
        with b.at(0,.0,0,180):door(b,-c-.88,-c+.88,0,2.41,0,glass=True)
    for a,c in((-4.0,-2.8),(-1.02,-.9),(.9,1.02),(2.8,4.0)):b.face([(c,-.02,0),(a,-.02,0),(a,-.02,2.45),(c,-.02,2.45)],'in_glass' if c-a>.5 else F)
    # what one sees outside: the free-standing brick arch, the terrace, the gallery of the old library with its cypress cones (as a set)
    N=24;zs=6.82-1.585;P=lambda r:[(-r,0)]+[(-r*math.cos(math.pi*i/N),zs+r*math.sin(math.pi*i/N)) for i in range(N+1)]+[(r,0)];o,i_=P(1.585),P(1.27);ya,yb=-2.12,-.8
    for p,q,r,s in zip(o,o[1:],i_[1:],i_):
        for y,k in((ya,1),(yb,-1)):b.face([(p[0],y,p[1]),(q[0],y,q[1]),(r[0],y,r[1]),(s[0],y,s[1])][::-k],'lh_archb')
        b.face([(p[0],ya,p[1]),(p[0],yb,p[1]),(q[0],yb,q[1]),(q[0],ya,q[1])][::1],'lh_archb');b.face([(s[0],ya,s[1]),(r[0],ya,r[1]),(r[0],yb,r[1]),(s[0],yb,s[1])],'lh_archb')
    for s in(-1,1):b.box(s*4.05,s*8.1,-1.8,-.002,0,8,'lh_archb','bt'+('w' if s<0 else 'e')+'n')
    b.face([(-16,-26,0),(16,-26,0),(16,0,0),(-16,0,0)],'lh_court');yf=-24.
    A_=[arch(-1.0+3.0*k-6,1.0+3.0*k-6,1.6,3.0,10) for k in range(5)]
    b.fill([(16,yf,0),(-16,yf,0),(-16,yf,4.9),(16,yf,4.9)],'lh_fac',[[(x,yf,z) for x,z in o] for o in A_]);b.face([(16,yf-.6,0),(-16,yf-.6,0),(-16,yf-.6,4.9),(16,yf-.6,4.9)],'lh_facd');b.box(-16,16,yf-1,yf+.35,4.9,5.15,'lh_fac','')
    b.face([(16,yf-1.,5.0),(-16,yf-1.,5.0),(-16,yf-1,14),(16,yf-1,14)],'in_sky')
    for s in(-1,1):b.face([(s*16,yf-1,0),(s*16,0,0),(s*16,0,14),(s*16,yf-1,14)][::s],'in_sky')
    b.face([(-16,0,14),(16,0,14),(16,yf-1,14),(-16,yf-1,14)][::-1],'in_sky')
    for k,x in enumerate((-4.6,-1.7,1.2,4.1)):b.lathe([(.9,0),(1.25,.5),(1.15,1.4),(.7,2.4),(.25,3.1),(0,3.3)],'lh_cone',12,x,yf+3.4+.3*(k%2))
    # ceilings over the lobby
    b.face([(-12.5,9.2,7.0),(12.5,9.2,7.0),(12.5,0,7.0),(-12.5,0,7.0)],'lh_ceil')
    # letters on the gallery front, dark board and cabinet at the stair head, lettering niches, shelf notices
    b.face([(-5.2,GY-.006,A3-.12),(5.2,GY-.006,A3-.12),(5.2,GY-.006,A3+.855),(-5.2,GY-.006,A3+.855)],'ins_lib_yifu_hall_motto',[(0,0),(1,0),(1,1),(0,1)])
    b.box(3.1,4.35,13.72,14.2,A2,A2+1.88,'lh_grey','b');b.box(3.25,4.2,14.2,14.206,A2+1.62,A2+1.68,'lh_black','s')
    for k in range(4):b.box(3.24+.25*k,3.42+.25*k,14.2,14.206,A2+.2,A2+.36,'lh_txt','s')
    b.box(-4.4,-3.05,13.8,13.86,A2+.25,A2+1.88,'lh_black','');b.box(-4.36,-4.32,13.75,13.95,A2,A2+.25,'lh_black','bt');b.box(-3.13,-3.09,13.75,13.95,A2,A2+.25,'lh_black','bt')
    for u0,v0,u1,v1 in((-3.95,1.55,-3.5,1.6),(-3.9,1.3,-3.45,1.34),(-3.4,1.2,-3.37,.6),(-3.6,1.6,-3.35,1.45)):b.face([(u1,13.866,A2+v0),(u0,13.866,A2+v0),(u0,13.866,A2+v0+.03),(u1,13.866,A2+v0+.03)],'lh_txt')
    # brick piers with white niches on the far wall of area L (north)
    x=12.3;zb,zt=A2+.95,A2+3.5;Y=[5.25,6.45,7.65,8.85];pan=['pasteur','luxun','marx',None];ho=[]
    for y in Y[:4]:
        if y>8.5:continue
        ho.append([(x,y+.36,zb)]+[(x,y+.36,zt-.2)]+[(x,y+.36*math.cos(a),zt-.2+.2*math.sin(a)) for a in[math.pi*i/8 for i in range(1,8)]]+[(x,y-.36,zt-.2),(x,y-.36,zb)])
    b.fill([(x,9.2,A2),(x,4.6,A2),(x,4.6,7.0),(x,9.2,7.0)],BR,ho);b.box(x,12.5,4.6,9.2,A2,7.0,BR,'tbew')
    for y,p in zip(Y,pan):
        if y>8.5:continue
        b.face([(x+.10,y+.4,zb-.02),(x+.10,y-.4,zb-.02),(x+.10,y-.4,zt+.02),(x+.10,y+.4,zt+.02)],'lh_white')
        b.face([(x+.095,y+.36,zb+.02),(x+.095,y-.36,zb+.02),(x+.095,y-.36,zt-.03),(x+.095,y+.36,zt-.03)],'ins_lib_yifu_hall_'+p,[(0,0),(1,0),(1,1),(0,1)])
        for s in(-1,1):f=[(x,y+s*.36,zb),(x+.1,y+s*.36,zb),(x+.1,y+s*.36,zt),(x,y+s*.36,zt)];b.face(f if s>0 else f[::-1],BR)
        b.box(x-.03,x,y-.5,y+.5,zt+.02,zt+.16,'lh_cap','e')
    b.box(11.75,12.3,4.6,9.2,A2,A2+.8,TI,'ben');b.box(11.85,12.3,4.7,9.1,A2+.8,A2+.801,'lh_soil','bsnwe')
    for i in range(3):
        y=22.0+5.2*i
        for s in(-1,1):
            X=s*13.24;q=[(X,y+.17,A2+4.05),(X,y-.17,A2+4.05),(X,y-.17,A2+4.25),(X,y+.17,A2+4.25)];b.face(q if s>0 else [(X,y-.17,A2+4.05),(X,y+.17,A2+4.05),(X,y+.17,A2+4.25),(X,y-.17,A2+4.25)],'ins_lib_yifu_hall_shelf',[(0,0),(1,0),(1,1),(0,1)])
    # LED line, lit points of .0145 m
    k=.0152
    for x0,x1,z0,z1 in json.load(open(TEX+I+'led.json')):b.face([((x0-505)*k,34.593,6.235+z0*k),((x1-505)*k,34.593,6.235+z0*k),((x1-505)*k,34.593,6.235+z1*k-.003),((x0-505)*k,34.593,6.235+z1*k-.003)],'lh_led')
def build():
    IV.clear();R=Room('lib_yifu_hall','逸夫馆大厅',spawn=(0,2.6,0,0));rd=random.Random(3)
    b=BB('half');half(b,R);b.mir=True;half(b,Room('x','x'));R.add(b)
    b=B('ceiling');coffers(b);R.add(b);b=B('middle');middle(b,R);R.add(b)
    # ---- furniture
    for s in(-1,1):
        for k,y in enumerate((19.25,22.7,26.1,29.5)):
            x=s*4.65;R.put('table',x,y,A2);
            for u in(-1.72,-.58,.58,1.72):R.put('lamp',x+u+rd.uniform(-.05,.05),y+rd.uniform(-.03,.03),A2+.80,rd.uniform(-8,8),1.12)
            for u in(-1.72,-.58,.58,1.72):
                for v in(-1,1):R.put('chair',x+u+rd.uniform(-.08,.08),y+v*(1.02+rd.uniform(-.08,.16)),A2,(180 if v<0 else 0)+rd.uniform(-22,22))
            for u,v in rd.sample([(u,v) for u in(-1.72,-.58,.58,1.72) for v in(-1,1)],3):R.put('papers',x+u,y+v*.5,A2+.761,(180 if v>0 else 0)+rd.uniform(-20,20))
            R.lamp((x,y,A2+1.10),26,(4.0,.5),2750,'area')
    for y in(29.0,26.2,23.4,20.6):R.put('opac',8.75,y,A2,0)
    for y in(23.6,27.2,30.2):R.put('opac',-8.75,y,A2,0)
    for x in(-6.95,-3.55):R.put('boardb' if x<-5 else 'boardg',x,34.75,A2,0)
    for x in(-1.05,3.9):R.put('boardw',x,34.8,A2,0)
    for x in(-2.62,2.62):R.put('pot',x,34.15,A2,x*30)
    R.put('pot',2.95,15.75,A2,40,1.3)
    for x in(-6.33,-4.97,-3.6,-1.33,0,1.33,3.6,4.97,6.33):R.put('shelf',x,37.6,A2+2.361,0,.97)
    for x in(-7.2,-5.6,-3.1,-1.4,1.0,3.5,5.2,7.2):R.put('monitor',x,36.95,A2+.76,180 if x in(-5.6,1.,5.2) else 0)
    R.put('monitor',1.3,35.5,A2+1.1,0)
    for x in(-6.6,-1.5,4.4,6.9):R.put('papers',x,35.5,A2+1.101,x*9)
    for s in(-1,1):
        for x in(5.5,6.15,6.8):R.put('monitor',s*x,15.35,A2+.76,180)
        for x in(4.2,6.7,1.45):R.put('carrel',s*x,33.05,A3,0)
        for x in(5.75,8.3):R.put('carrel',s*x,36.4,A3,0)
        for x,y in[(p+d,33.0+e) for p in(4.2,6.7,1.45) for d in(-.88,.88) for e in(-.05,)]+[(p+d,36.4+e) for p in(5.75,8.3) for d in(-.88,.88) for e in(-.48,.48)]:R.put('chair',s*x+rd.uniform(-.05,.05),y+rd.uniform(-.06,.06),A3,(-90 if (x>1.45 and (min((abs(x-q),q) for q in(1.45,4.2,6.7,5.75,8.3))[1]<x)) else 90)*s+rd.uniform(-15,15))
        for k in range(5):
            for d in(.85,2.5,4.15):
                for z in(A2,A2+2.84,A3):R.put('shelf',s*14.9,15+5*k+d,z,90)
            for d in(1.2,3.7):R.put('carrel',s*14.6,15+5*k+d,A4,90)
        for x,z in((.95,0),(2.95,0)):pass
        for y in(4.95,5.8,6.6,7.45,8.4):
            if s>0:R.put('fern',12.05,y,A2+.8,y*70)
        # black cans under the 3F floor and small ones under the galleries
        for x,y in[(x,y) for x in(1.55,3.8,6.2,9.6) for y in(3.6,6.4,11.6,14.2)]:R.put('can',s*x,y,7.0)
        for y in(17.5,22.5,27.5,32.5):
            for z in(7.0,A4-.6,A5-.6):
                if not(z>14 and y>30):R.put('can',s*11.3,y,z)
        for x in(3.6,6.4,9.8):
            for z in(A4-.6,A5-.6):R.put('can',s*x,13.7,z)
    for x,z in((0,A4-.6),(0,A5-.6)):R.put('can',x,13.7,z)
    for t in IV:
        if t[0]=='L':
            for s in(-1,1):R.put('can',s*t[1],t[2],t[3],0,.8)
        else:R.put('ivy'+t[0],*t[1:])
    for x in(-2.1,-.7,.7,2.1):b=0
    # yellow cabinets in the enclosure of the gallery
    b=B('cab')
    for x in(-2.35,-.7,.7,2.35):
        for i in range(3):b.box(x-.55,x+.55,36.0+.42*i,36.4+.42*i,A3,A3+1.22-.0*i,YE,'b')
    for x in(-8.0,8.95):b.box(x,x+.45,34.2,34.6,A2,A2+.62,'in_glass','b')
    R.add(b)
    # ---- light
    s=9.1;R.window([(-s,27.5-s,RB+.16),(-s,27.5+s,RB+.16),(s,27.5+s,RB+.16),(s,27.5-s,RB+.16)],.66)
    R.window([(4.0,.12,.1),(-4.0,.12,.1),(-4.0,.12,6.9),(4.0,.12,6.9)],.6);R.window([(-7,-.7,.2),(7,-.7,.2),(7,-.7,9.),(-7,-.7,9.)],.3)
    R.lamp((0,27.5,RB-.05),2500,(17,17),5600,'area')      # evening light of the hall (01)
    R.lamp((0,37.4,A2+2.0),420,(14,2.),4600,'area');R.lamp((0,37.2,6.9),330,(15.,3.5),3500,'area')
    R.lamp((0,36.4,9.0-.0),55,(16,3.),3000,'area');R.lamp((0,5.5,6.7),90,(12,8),3200,'area');R.lamp((0,14.0,6.7),45,(20,1.2),3200,'area');R.lamp((0,5.5,2.1),1,(1,1),3200,'area')
    R.lamp((0,12.2,10.7),330,(22,4.5),5000,'area');R.lamp((0,13.8,14.55),200,(22,1.8),5000,'area');R.lamp((0,13.85,18.3),110,(22,1.5),5000,'area')
    for q in(-1,1):
        for z,l in((6.7,18),(10.65,15),(14.5,11)):R.lamp((q*11.2,15+l/2,z),30,(.8,l),3300,'area')
        R.lamp((q*10.2,5.,6.6),320,(3,6),3400,'area');R.lamp((q*5.9,5.25,6.9),240,(.5,3.4),3000,'area',dir=(q*.8,0,-1));R.lamp((q*4.,40.6,13.4),7,(6,1.),3000,'area');R.lamp((q*4.,40.6,17.6),7,(6,1.),3000,'area')
    R.exit(-2.8,2.8,.0,.6)
    R.view('俯瞰大厅',(.05,16.04,A3+1.75),(0,31.5,4.75),60);R.view('回望楼梯',(0,33.7,A2+1.6),(0,17,A2+3.9),52);R.view('书桌之间',(0,17.4,A2+1.6),(1.2,33,A2+3.4),66);R.view('南廊北望',(-11.1,23.4,A3+1.6),(11,20.4,A3+1.7),52);R.view('四层西望',(.3,15.6,A4+1.6),(0,40,A4-.6),66);R.view('拱门格言',(-8.3,5.6,A2+1.6),(12.3,5.35,A2+1.95),21);R.view('入口门厅',(0,2.4,1.6),(0,14,3.0),66)
    return R
