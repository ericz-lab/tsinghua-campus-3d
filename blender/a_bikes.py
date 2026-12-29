"""Bicycles, mopeds and cargo trikes of the campus (research/bikes.md; ref/bikes/zoom_*.jpg).
ASSETS[name](lod) -> one object at the origin on z=0, front wheel towards -y. lod 2 stills, 1 web near, 0 web middle distance.
Parked bikes lean on their side stand towards the rider's left (+x) with the front wheel turned; mopeds, the roadster and trikes stand upright.
MIX    = suggested share of each asset in a parked row (sums to 1).
RIDE   = contact points of bike_ridden_a / bike_ridden_b in object coordinates for the rider asset: grip (+-x,y,z) centre of the hand,
         saddle top, bb (crank axle), crank length, pedal_x; the right pedal (-x side) stands forward at bb.y-crank, the left one back.
Inside the module everything is modelled in the RIDER'S frame: x right, y forward, z up (build() turns it by 180 degrees)."""
from kit import *
from kit import mat as _mat
import random
def _lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(round(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4,4) for x in c)
def P_(n,h,r=.4,m=0.):PLAIN['z_bk_'+n]=(_lin(h),r,m)
for n_,h_ in dict(black='#1C1D20',navy='#22345C',blue='#2A6FA8',sky='#6DB9DE',turq='#58C0B8',red='#B3262E',pink='#DB8FA6',purple='#5A3A78',cream='#E3D9BC',white='#E4E6E6',orange='#DB7A22',mt='#F2B90F',qj='#2FC1AE',hb='#2F9BE0',jdred='#C3231F',trike='#1F5E9E').items():P_(n_,h_,.32,.05)
P_('tyre','#302E2B',.88);P_('alu','#B9BCBE',.32,.75);P_('chrome','#C9CBCC',.2,.9);P_('guard','#C4C6C6',.34,.6);P_('plastic','#1A1A1A',.5);P_('steel','#3A3835',.45,.6);P_('saddle','#1E1E1E',.55);P_('tan','#7E4A2C',.6);P_('graph','#3A3E43',.3,.2);P_('champ','#B9A283',.4,.05);P_('whl0','#74716C',.7)
P_('refl','#C8202A',.2);P_('amber','#E0851C',.25);P_('brown','#7A3B2C',.6);P_('lock','#E06A1E',.5);P_('shell','#D8C9A8',.25,.1);P_('gloss','#15161A',.18,.1);P_('lamp','#DADDDD',.08,.3);P_('plate','#E8EAE8',.5);P_('decal','#F0F0EC',.45);P_('greyblue','#9FB3C4',.55)
def Z(n):return 'z_bk_'+n
R3=lambda d,a:Matrix.Rotation(math.radians(d),4,a)
T3=lambda x,y,z:Matrix.Translation((x,y,z))
def crv(p,k):
    """Catmull-Rom through p, k pieces per span"""
    p=[V(q) for q in p]
    if k<2 or len(p)<3:return p
    q=[2*p[0]-p[1]]+p+[2*p[-1]-p[-2]];o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for j in range(k):
            t=j/k;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[p[-1]]
def lerp(a,b,t):return a+(b-a)*t
MERGE1=dict(saddle='plastic',steel='plastic',gloss='plastic',alu='chrome');MERGE0=dict(chrome='guard',alu='guard',black='plastic',tyre='plastic',plate='white',lamp='guard')
class K:
    """indexed mesh builder with smooth tubes, rings about the x axis and lofts"""
    def __init__(s,name,L):s.name=name;s.L=L;s.v=[];s.f=[];s.m=[];s.s=[];s.mats=[];s.M=[Matrix()]
    def push(s,M):s.M.append(s.M[-1]@M)
    def pop(s):s.M.pop()
    def add(s,vs,fs,m,sm=True):
        i=len(s.v);M=s.M[-1];s.v+=[tuple(M@V(p)) for p in vs]
        if m not in s.mats:s.mats.append(m)
        k=s.mats.index(m)
        for f in fs:s.f.append(tuple(i+j for j in f));s.m.append(k);s.s.append(sm)
    def q(s,h,mid,lo=3):return (lo,mid,h)[s.L]
    def tube(s,p,r,m,n=None,cap=True,closed=False,flat=None,up=None,k=1,sm=True):
        """r: number or list per point; flat=(a,b): half axes multipliers along 'up x t' and 'up'"""
        p=[V(a) for a in p]
        if k>1:
            if isinstance(r,(list,tuple)):r=[lerp(r[i],r[i+1],j/k) for i in range(len(r)-1) for j in range(k)]+[r[-1]]
            p=crv(p,k)
        n=n or s.q(12,6);N=len(p);rr=r if isinstance(r,(list,tuple)) else [r]*N;T=[]
        for i in range(N):
            a=p[i-1] if closed or i else p[0];b=p[(i+1)%N] if closed or i<N-1 else p[-1];T.append((b-a).normalized())
        u=V(up) if up else (V((1,0,0)) if abs(T[0].x)<.8 else V((0,0,1)));A,Bv=flat or (1,1);vs=[];n1=None
        for i in range(N):
            t=T[i];w=(u if (up or n1 is None) else n1);n1=(w-t*w.dot(t)).normalized();n2=t.cross(n1)
            for j in range(n):
                a=2*math.pi*(j+.5)/n;vs.append(p[i]+(n1*math.cos(a)*Bv+n2*math.sin(a)*A)*rr[i])
        fs=[(i*n+j,i*n+(j+1)%n,((i+1)%N)*n+(j+1)%n,((i+1)%N)*n+j) for i in range(N if closed else N-1) for j in range(n)]
        s.add(vs,fs,m,sm)
        if cap and not closed:s.add(vs[:n],[tuple(range(n))[::-1]],m,False);s.add(vs[-n:],[tuple(range(n))],m,False)
    def rod(s,a,b,r,m,n=None,cap=False):s.tube([a,b],r,m,n or s.q(6,3),cap)
    def ring(s,prof,m,seg,y=0,z=0,a0=0,a1=360,closed=True,sm=True,x=0):
        """profile [(dx,r)] turned about the x axis, clockwise in (x,r) = outward; angle 0 forward, 90 up"""
        full=abs(a1-a0-360)<1e-6;np=len(prof);nj=seg if full else seg+1;vs=[]
        for d,r in prof:
            for j in range(nj):a=math.radians(a0+(a1-a0)*j/seg);vs.append((x+d,y+r*math.cos(a),z+r*math.sin(a)))
        fs=[]
        for i in range(np if closed else np-1):
            i2=(i+1)%np
            for j in range(seg):
                a,b,c,d=i*nj+j,i*nj+(j+1)%nj,i2*nj+(j+1)%nj,i2*nj+j
                if prof[i][1]<1e-6:fs.append((a,c,d))
                elif prof[i2][1]<1e-6:fs.append((a,b,c))
                else:fs.append((a,b,c,d))
        s.add(vs,fs,m,sm)
        if closed and not full:
            s.add([vs[i*nj] for i in range(np)],[tuple(range(np))],m,False);s.add([vs[i*nj+nj-1] for i in range(np)],[tuple(range(np))[::-1]],m,False)
    def disc(s,x0,x1,r,m,seg=None,y=0,z=0,sm=False):
        seg=seg or s.q(28,10);s.ring([(x0,r),(x1,r)],m,seg,y,z,closed=False);s.ring([(x0,0),(x0,r)],m,seg,y,z,closed=False,sm=sm);s.ring([(x1,r),(x1,0)],m,seg,y,z,closed=False,sm=sm)
    def box(s,x0,x1,y0,y1,z0,z1,m):
        x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));z0,z1=sorted((z0,z1))
        s.add([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,False)
    def quad(s,p,m,two=False):s.add(p,[(0,1,2,3)[:len(p)]]+([(3,2,1,0)[-len(p):] if len(p)==4 else (2,1,0)] if two else []),m,False)
    def loft(s,loops,m,cap=True,sm=True):
        """loops of equal length, counter-clockwise seen from the far end (last loop looking back at the first)"""
        n=len(loops[0]);vs=[p for l in loops for p in l]
        s.add(vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(loops)-1) for j in range(n)],m,sm)
        if cap:s.add(loops[0],[tuple(range(n))[::-1]],m,False);s.add(loops[-1],[tuple(range(n))],m,False)
    def hull(s,sec,m,n=None,e=2.6,cap=True,k=1):
        """superellipse loft along y from back to front. sec: (y,z0,z1,half width[,exponent])"""
        n=n or s.q(28,8);sec=[tuple(q)+((e,) if len(q)<5 else ()) for q in sec]
        if k>1:
            o=[]
            for i in range(len(sec)-1):
                g=[sec[max(i-1,0)],sec[i],sec[i+1],sec[min(i+2,len(sec)-1)]]
                for j in range(k):
                    t=j/k;o.append(tuple(lerp(g[1][c],g[2][c],t) if c in(0,4) else .5*(2*g[1][c]+(g[2][c]-g[0][c])*t+(2*g[0][c]-5*g[1][c]+4*g[2][c]-g[3][c])*t*t+(3*g[1][c]-g[0][c]-3*g[2][c]+g[3][c])*t**3) for c in range(5)))
            sec=o+[sec[-1]]
        L=[]
        for y,z0,z1,w,ex in sec:
            l=[]
            for j in range(n):
                a=2*math.pi*(j+.5)/n;c,d=math.cos(a),math.sin(a);l.append((-math.copysign(abs(c)**(2/ex),c)*w,y,(z0+z1)/2+math.copysign(abs(d)**(2/ex),d)*(z1-z0)/2))
            L.append(l)
        s.loft(L,m,cap)
    def plate(s,poly,x0,x1,m):
        """polygon [(y,z)] counter-clockwise seen from +x (y right, z up), thick from x0 to x1"""
        n=len(poly);s.add([(x1,*p) for p in poly],[tuple(range(n))],m,False);s.add([(x0,*p) for p in poly],[tuple(range(n))[::-1]],m,False)
        s.add([(x0,*p) for p in poly]+[(x1,*p) for p in poly],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,False)
    def build(s,lean=0,world=None):
        M=R3(180,'Z');v=[tuple(M@V(p)) for p in s.v]
        if v:
            z=min(p[2] for p in v);v=[(p[0],p[1],p[2]-z) for p in v] if abs(z)<.03 else v
        if s.L<2: # merge look-alike materials: fewer draw calls
            g={'z_bk_'+a:'z_bk_'+c for a,c in (MERGE1 if s.L else {**MERGE1,**MERGE0}).items()};nm=[g.get(m,m) for m in s.mats];u=list(dict.fromkeys(nm));s.m=[u.index(nm[i]) for i in s.m];s.mats=u
        me=bpy.data.meshes.new(s.name);me.from_pydata(v,[],s.f)
        for m in s.mats:me.materials.append(_mat(m))
        me.polygons.foreach_set('material_index',s.m);me.polygons.foreach_set('use_smooth',s.s);me.uv_layers.new(name='UVMap');me.validate();me.update()
        o=bpy.data.objects.new(s.name,me);bpy.context.collection.objects.link(o);return o
_txt={}
def glyphs(s,h,font='/System/Library/Fonts/STHeiti Medium.ttc'):
    if (s,h) not in _txt:
        c=bpy.data.curves.new('t','FONT');c.body=s;c.font=bpy.data.fonts.load(font,check_existing=True);c.size=h;c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=2;o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update()
        me=bpy.data.meshes.new_from_object(o);_txt[s,h]=([tuple(v.co) for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);bpy.data.objects.remove(o);bpy.data.meshes.remove(me);bpy.data.curves.remove(c)
    return _txt[s,h]
def label(b,s,h,M,m):
    """flat lettering in the local x-y plane of M"""
    if b.L<2:return
    v,f=glyphs(s,h);b.push(M);b.add(v,f,m,False);b.pop()
def tubelabel(b,s,h,a,c,r,m):
    """lettering wrapped round both sides of a tube a->c (a behind, c in front) of radius r"""
    if b.L<2:return
    v,f=glyphs(s,h);a,c=V(a),V(c);t=(c-a).normalized();up=t.cross(V((-1,0,0))).normalized();up=up if up.z>0 else -up;o=(a+c)/2
    for sd in(1,-1):
        vs=[o+t*(x*sd)+V((sd*math.cos(y/r),0,0))*(r+.0012)+up*(math.sin(y/r)*(r+.0012)) for x,y,_ in v];b.add(vs,f,m,False)
# ---------------------------------------------------------------- parts
def wheel(b,R,w,rim='alu',n=36,tyre='tyre',hub=.05,hubr=.018,knob=False,wall=None,spoke='alu',depth=.016,rmat=None,front=True):
    """spoked wheel centred on the origin, axle along x"""
    L=b.L;h=w*.95;Ri=R-h;ty=Z(tyre);rm=Z(rim);S=b.q(80,18)
    if L==2:pr=[(-w*.30,Ri),(-w*.5,R-h*.55),(-w*.44,R-h*.22),(-w*.24,R-h*.04),(0,R),(w*.24,R-h*.04),(w*.44,R-h*.22),(w*.5,R-h*.55),(w*.30,Ri)]
    else:pr=[(-w*.36,Ri),(-w*.46,R-h*.35),(0,R),(w*.46,R-h*.35),(w*.36,Ri)]
    b.ring(pr,ty,S,closed=False)
    if L==2 and wall:
        for s in(1,-1):b.ring(([(w*.505,R-h*.5),(w*.36,Ri+.002)] if s>0 else [(-w*.36,Ri+.002),(-w*.505,R-h*.5)]),Z(wall),S,closed=False)
    rw=w*.40;b.ring([(-rw,Ri+.004),(rw,Ri+.004),(rw,Ri-depth*.5),(rw*.55,Ri-depth),(-rw*.55,Ri-depth),(-rw,Ri-depth*.5)] if L==2 else [(rw,Ri+.003),(rw*.7,Ri-depth),(-rw*.7,Ri-depth),(-rw,Ri+.003)],rm,S,closed=L==2)
    if L==2 and knob:
        nk=62
        for i in range(nk):
            for x0,x1,da in((-w*.13,w*.13,0),(-w*.47,-w*.24,.5),(w*.24,w*.47,.5)):
                b.push(R3(360*(i+da)/nk,'X'));r0=R-.005 if not da else R-h*.24;b.box(x0,x1,-.010,.010,r0-.004,(R+.004 if not da else R-h*.09),ty);b.pop()
    # hub
    H=Z(rmat or 'alu');b.ring([(-hub,.006),(-hub,.0075),(-hub+.012,.0075),(-hub*.62,hubr+.006),(-hub*.55,hubr+.006),(-hub*.5,hubr),(hub*.5,hubr),(hub*.55,hubr+.006),(hub*.62,hubr+.006),(hub-.012,.0075),(hub,.0075),(hub,.006)] if L==2 else [(-hub,0),(-hub*.5,hubr+.004),(hub*.5,hubr+.004),(hub,0)],H,b.q(18,6),closed=False)
    # spokes, laced
    N=n if L==2 else 12;rs=.0011 if L==2 else .0022;re=Ri-depth*.8;rh=hubr+.004
    for i in range(N):
        s=1 if i%2 else -1;a=2*math.pi*i/N;d=(1 if (i//2)%2 else -1)*(1.15 if L==2 else .6);x=s*hub*.58
        p=(x,rh*math.cos(a+d),rh*math.sin(a+d));q=(s*w*.05,re*math.cos(a),re*math.sin(a));b.tube([p,q],rs,Z(spoke),4 if L==2 else 3,False)
        if L==2:b.tube([V(q)+(V(p)-V(q)).normalized()*.012,q],.0021,Z('chrome'),5,False)
    if L==2:
        a=1.3;b.tube([(0,(Ri-depth)*math.cos(a),(Ri-depth)*math.sin(a)),(0,(Ri-depth-.035)*math.cos(a),(Ri-depth-.035)*math.sin(a))],.0032,Z('plastic'),6)
        for a in(-.9,):
            c=V((0,Ri*.72*math.cos(a),Ri*.72*math.sin(a)));b.push(Matrix.Translation(c)@R3(math.degrees(a),'X'));b.box(-.005,.005,-.011,.011,-.034,.034,Z('amber'));b.pop()
        for s in(1,-1):b.ring([(0,.0),(0,.011),(s*.009,.011),(s*.011,.007),(s*.013,.0)][::1 if s>0 else -1] if s>0 else [(-.013,0),(-.011,.007),(-.009,.011),(0,.011),(0,0)],Z('steel'),6,x=s*(hub+.004),closed=False,sm=False)
def guard(b,Rg,w,a0,a1,m,flap=False):
    """mudguard shell round the origin"""
    S=b.q(44,8);d=.0016
    if b.L==2:
        o=[(-w/2,Rg-.020),(-w*.46,Rg-.008),(-w*.30,Rg-.001),(0,Rg+.002),(w*.30,Rg-.001),(w*.46,Rg-.008),(w/2,Rg-.020)];b.ring(o+[(x*.96,r-d) for x,r in o[::-1]],Z(m),S,a0=a0,a1=a1)
        for s in(1,-1):b.ring([(s*w/2-.0018,Rg-.021),(s*w/2-.0018,Rg-.018),(s*w/2+.0018,Rg-.018),(s*w/2+.0018,Rg-.021)],Z(m),S,a0=a0,a1=a1)
    else:
        o=[(-w/2,Rg-.016),(-w*.25,Rg),(w*.25,Rg),(w/2,Rg-.016)];b.ring(o,Z(m),S,a0=a0,a1=a1,closed=False);b.ring([(w*.45,Rg-.018),(0,Rg-.004),(-w*.45,Rg-.018)],Z(m),S,a0=a0,a1=a1,closed=False)
def basket(b,kind,top=(.345,.27),bot=(.26,.19),h=.25):
    """standing on the origin, centred"""
    L=b.L;m={'mesh':'plastic','wire':'chrome','white':'white','grey':'greyblue','brown':'brown','box':'plastic'}[kind];m=Z(m);nc=5 if L==2 else 1
    def loop(t,off=0):
        w,d=lerp(bot[0],top[0],t)/2+off,lerp(bot[1],top[1],t)/2+off;r=min(w,d)*.38;o=[]
        for cx,cy,a in((w-r,d-r,0),(-w+r,d-r,90),(-w+r,-d+r,180),(w-r,-d+r,270)):
            for j in range(nc+1):x=math.radians(a+90*j/nc);o.append(V((cx+r*math.cos(x),cy+r*math.sin(x),h*t)))
        return o
    def at(l,u):
        n=len(l);D=[(l[(i+1)%n]-l[i]).length for i in range(n)];u=u%1*sum(D)
        for i in range(n):
            if u<=D[i]:return l[i].lerp(l[(i+1)%n],u/D[i])
            u-=D[i]
        return l[0]
    nv,nh,r,f={'mesh':(84,17,.0009,None),'wire':(40,5,.0016,None),'white':(48,8,.0040,(.35,1)),'grey':(48,8,.0040,(.35,1)),'brown':(56,14,.0045,(.5,1)),'box':(26,4,.0045,None)}[kind]
    if L<2:nv,nh,r={'mesh':(16,4,.0022),'wire':(16,4,.0022),'white':(16,4,.0055),'grey':(16,4,.0055),'brown':(16,4,.0075),'box':(12,3,.0045)}[kind];f=None
    lt,lb=loop(1),loop(0)
    for i in range(nv):b.tube([at(lb,i/nv),at(lt,i/nv)],r,m,4 if L==2 else 3,False)
    for j in range(1,nh):b.tube(loop(j/nh),r,m,4 if L==2 else 3,closed=True)
    b.tube(lt,.0045 if kind not in('white','grey','brown') else .007,m,b.q(8,3),closed=True);b.tube(lb,.0035,m,b.q(6,3),closed=True)
    w,d=bot[0]/2,bot[1]/2
    if L==2:
        k=int(nv/4)
        for i in range(1,k):x=lerp(-w,w,i/k);b.tube([(x,-d*.98,0),(x,d*.98,0)],r,m,4,False)
        for i in range(1,k*2//3):y=lerp(-d,d,i/(k*2//3));b.tube([(-w*.98,y,0),(w*.98,y,0)],r,m,4,False)
        if kind in('mesh','wire','box'):
            for s in(1,-1):b.tube([(s*.05,-d-.002,0),(s*.05,-top[1]/2-.002,h)],.003,m,6)
            b.box(-.04,.04,-lerp(bot[1],top[1],.55)/2-.005,-lerp(bot[1],top[1],.55)/2,h*.45,h*.7,m)
    else:
        for i in(-.5,0,.5):b.tube([(w*i,-d,0),(w*i,d,0)],.004,m,3,False)
def saddle(b,m='saddle',kind='city'):
    """top of the seat at z=0, centre of the sit area at the origin"""
    L=b.L;k=b.q(4,1);W={'city':1,'sport':.72,'big':1.12}[kind]
    S=[(-.135,-.045,-.012,.050*W),(-.118,-.062,-.001,.086*W),(-.07,-.064,.003,.103*W),(-.01,-.052,-.002,.082*W),(.05,-.042,-.004,.046*W),(.10,-.038,-.002,.028),(.135,-.036,-.004,.020),(.145,-.030,-.012,.010)]
    if L<2:S=[S[i] for i in(0,2,3,4,7)]
    b.hull(S,Z(m),n=b.q(24,8),e=2.3,k=k)
    if L==2:
        for s in(1,-1):b.tube([(s*.035,-.10,-.055),(s*.022,-.05,-.078),(s*.022,.04,-.078),(s*.010,.115,-.040)],.0035,Z('chrome'),6,k=4)
        b.box(-.030,.030,-.045,-.005,-.092,-.066,Z('steel'))
        if kind!='sport':
            for s in(1,-1):
                h=[(s*.052+.013*math.cos(t*.9),-.095+.013*math.sin(t*.9),-.112+t*.0021) for t in range(28)];b.tube(h,.002,Z('chrome'),5,False);b.tube([(s*.052,-.095,-.114),(s*.024,-.03,-.09)],.004,Z('steel'),6)
def pedal(b,x,m='plastic'):
    s=1 if x>0 else -1
    if b.L<2:b.box(x,x+s*.09,-.032,.032,-.010,.010,Z(m));return
    b.tube([(x-s*.012,0,0),(x+s*.092,0,0)],.007,Z('steel'),8)
    for y in(-.034,.034):b.box(x+s*.004,x+s*.092,y-.005,y+.005,-.012,.012,Z(m))
    for d in(.004,.046,.086):b.box(x+s*d,x+s*(d+.007),-.030,.030,-.010,.010,Z(m))
    for y in(-.0393,.0393):b.box(x+s*.030,x+s*.066,y-.0008,y+.0008,-.007,.007,Z('amber'))
def crankset(b,bb,axle,rc,rs,case=None,ang=20,gear=1,col='alu',derail=False,cr=.168,xc=.040):
    """chainring, cranks, pedals, chain (drive side +x). bb, axle=(y,z). ang: right crank angle below forward"""
    L=b.L;al=Z(col);x=xc;by,bz=bb;ay,az=axle
    b.push(T3(0,by,bz));b.ring([(-.036,0),(-.036,.021),(.036,.021),(.036,0)],Z('steel'),b.q(18,6),closed=False)
    if case!='full':
        if L==2:
            t=int(rc*2*math.pi/.0127);b.ring([(x-.0012,rc-.016),(x-.0012,rc),(x+.0012,rc),(x+.0012,rc-.016)],Z('steel') if col!='alu' else al,48)
            for i in range(t):b.push(R3(360*i/t,'X'));b.box(x-.0010,x+.0010,-.0028,.0028,rc-.001,rc+.0045,Z('steel') if col!='alu' else al);b.pop()
            for i in range(5):b.push(R3(72*i+20,'X'));b.box(x-.002,x+.002,-.008,.008,.012,rc-.012,al);b.pop()
        else:b.ring([(x-.003,rc-.016),(x-.003,rc),(x+.003,rc),(x+.003,rc-.016)],al,12)
    for s in(1,-1):
        a=math.radians(-ang+(0 if s>0 else 180));xo=s*(x+.012);e=V((s*(x+.030),cr*math.cos(a),cr*math.sin(a)));b.tube([(xo,0,0),V((s*(x+.016),e.y*.5,e.z*.5)),e],[.0135,.0105,.0115],al,b.q(10,4),flat=(1.15,.62),up=(1,0,0))
        if L==2:b.disc(min(xo-.012*s,xo+.010*s),max(xo-.012*s,xo+.010*s),.015,Z('steel'),14)
        b.push(T3(0,e.y,e.z)@R3(8,'X'));pedal(b,s*(x+.040));b.pop()
    b.pop()
    # chain and sprocket
    if L==2:
        d=math.hypot(ay-by,az-bz);t=math.atan2(az-bz,ay-by);off=math.asin((rc-rs)/d);pts=[]
        for i in range(13):a=t-math.pi/2-off-0+math.pi*(-1)*i/12-0;a=(t+math.pi/2-off)+(-1)*(math.pi*2-0-2*(math.pi/2-off)-0)*0;break
        # arc round the ring on the side away from the sprocket, then round the sprocket
        a0,a1=t+math.pi/2-off,t-math.pi/2+off+2*math.pi
        pts+=[V((x,by+rc*math.cos(lerp(a0,a1,i/20)),bz+rc*math.sin(lerp(a0,a1,i/20)))) for i in range(21)]
        c0,c1=t-math.pi/2+off,t+math.pi/2-off
        if derail:
            p1=V((x,ay+.012,az-.075));p2=V((x,ay+.045,az-.165));pts+=[p2+V((0,.026*math.cos(a),.026*math.sin(a))) for a in(-1.6,-2.3,-3.0,-3.7)]+[p1+V((0,.026*math.cos(a),.026*math.sin(a))) for a in(-1.2,-.6,0,.6)]
            pts+=[V((x,ay+rs*math.cos(lerp(-1.3-0*c0,c1-2*math.pi,i/10)),az+rs*math.sin(lerp(-1.3,c1-2*math.pi,i/10)))) for i in range(11)]
        else:pts+=[V((x,ay+rs*math.cos(lerp(c0,c1,i/10)),az+rs*math.sin(lerp(c0,c1,i/10)))) for i in range(11)]
        pts.append(pts[0]);S=[0]
        for p,q in zip(pts,pts[1:]):S.append(S[-1]+(q-p).length)
        N=int(S[-1]/.0127)//2*2;j=0
        for i in range(N):
            u=S[-1]*i/N
            while S[j+1]<u:j+=1
            p=pts[j].lerp(pts[j+1],(u-S[j])/max(1e-9,S[j+1]-S[j]));dr=pts[j+1]-pts[j];b.push(Matrix.Translation(p)@R3(math.degrees(math.atan2(dr.z,dr.y)),'X'));w=.0040 if i%2 else .0028
            b.box(-w,w,-.0085,.0085,-.0040,.0040,Z('steel'));b.pop()
        b.ring([(x-.003,0),(x-.003,rs-.002),(x+.003,rs-.002),(x+.003,0)],Z('steel'),22,ay,az,closed=False,sm=False)
        if gear>1:
            for i in range(gear):r=rs+.004*(i+1);b.ring([(x-.004*(i+1)-.001,.012),(x-.004*(i+1)-.001,r),(x-.004*(i+1)+.001,r),(x-.004*(i+1)+.001,.012)],Z('steel'),28,ay,az,sm=False)
        if derail:
            for p in(p1,p2):b.ring([(x-.003,0),(x-.003,.022),(x+.003,.022),(x+.003,0)],Z('plastic'),14,p.y,p.z,closed=False,sm=False)
            for d_ in(-.008,.008):b.tube([(x+d_,p1.y,p1.z),(x+d_,p2.y,p2.z)],.010,Z('steel'),8,flat=(1,.2),up=(1,0,0))
            b.tube([(x+.018,ay,az-.012),(x+.024,ay-.010,az-.045),(x+.012,p1.y,p1.z)],.010,Z('alu'),10,k=3)
    elif case!='full':
        for s in(1,-1):b.tube([(x,by,bz+s*rc),(x,ay,az+s*rs)],.0035,Z('steel'),3,False)
    if case=='half':
        X0,X1=x+.007,x+.011;o=[];n=10 if L==2 else 4
        d=V((0,ay-by,az-bz));
        top=[(by+(rc+.018)*math.cos(math.radians(a)),bz+(rc+.018)*math.sin(math.radians(a))) for a in [lerp(-28,95,i/n) for i in range(n+1)]]
        poly=top+[(ay-.01,az+rs+.020),(ay-.03,az+rs+.010),(ay-.03,az+rs-.012),(by-.03,bz+rc-.022)]+[(by+(rc-.030)*math.cos(math.radians(a)),bz+(rc-.030)*math.sin(math.radians(a))) for a in [lerp(80,-28,i/n) for i in range(n+1)]]
        return poly,X0,X1
def stadium(by,bz,r0,ay,az,r1,n):
    d=math.hypot(ay-by,az-bz);t=math.atan2(az-bz,ay-by);o=math.acos((r0-r1)/d)
    return [(by+r0*math.cos(a),bz+r0*math.sin(a)) for a in [lerp(t+o,t-o+2*math.pi,i/n) for i in range(n+1)]]+[(ay+r1*math.cos(a),az+r1*math.sin(a)) for a in [lerp(t-o,t+o,i/n) for i in range(n+1)]]
def triplate(b,poly,x0,x1,m):
    """plate() for concave outlines"""
    n=len(poly);t=tessellate_polygon([[V((y,z,0)) for y,z in poly]]);F=[]
    for f in t:
        a,c,d=[V((*poly[i],0)) for i in f];F.append(tuple(f) if (c-a).cross(d-a).z>0 else tuple(f)[::-1])
    b.add([(x1,*p) for p in poly],F,m,False);b.add([(x0,*p) for p in poly],[f[::-1] for f in F],m,False);b.add([(x0,*p) for p in poly]+[(x1,*p) for p in poly],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,False)
def rack(b,y1,z,L_=.36,w=.13,axle=None,m='chrome',front=None):
    """rear carrier: front end at y1, going back; legs to the axle"""
    r=.0045;M=Z(m);c=.025;y0=y1-L_;lp=[(-w/2,y1,z),(-w/2,y0+c,z),(-w/2+c,y0,z),(w/2-c,y0,z),(w/2,y0+c,z),(w/2,y1,z)];b.tube(lp,r,M,b.q(8,4))
    for x in((-.035,0,.035) if b.L==2 else (0,)):b.tube([(x,y1,z),(x,y0,z)],r*.75,M,b.q(6,3),False)
    for i in range(4 if b.L==2 else 2):y=lerp(y1-.005,y0+.05,i/(3 if b.L==2 else 1));b.tube([(-w/2,y,z-.001),(w/2,y,z-.001)],r*.85,M,b.q(6,3),False)
    if axle:
        for s in(1,-1):
            for yy in((y0+.08,y1-.12) if b.L==2 else (y0+.08,)):b.tube([(s*w/2,yy,z),(s*(w/2+.002),lerp(yy,axle[0],.5),lerp(z,axle[1],.5)),(s*.064,axle[0]+(.012 if yy>axle[0] else -.012),axle[1]+.012)],r*.85,M,b.q(6,3))
    if front:
        for s in(1,-1):b.tube([(s*w/2,y1,z),(s*.02,front[0],front[1])],r,M,b.q(6,3),False)
    if b.L==2: # spring clip
        b.tube([(-.045,y1-.03,z+.012),(-.045,y0+.09,z+.016),(-.03,y0+.07,z+.018),(.03,y0+.07,z+.018),(.045,y0+.09,z+.016),(.045,y1-.03,z+.012)],.003,Z('steel'),6)
        for s in(1,-1):b.tube([(s*.025+.0,y1-.03,z+.010),(s*.052,y1-.03,z+.010)],.008,Z('steel'),8)
def grip(b,a,c,m='plastic',r=.0165):
    a,c=V(a),V(c)
    if b.L<2:b.tube([a,c],r,Z(m),5);return
    n=14;p=[a.lerp(c,i/n) for i in range(n+1)];b.tube(p,[r*(.93 if i%2 else 1.03) for i in range(n+1)],Z(m),12)
def lever(b,piv,tip,d,m='alu'):
    """brake lever from its clamp to its tip"""
    piv,tip=V(piv),V(tip);b.tube([piv,piv.lerp(tip,.4)+V(d),tip],[.0075,.006,.0065],Z(m),b.q(8,3),flat=(1.2,.6),k=b.q(4,1))
    if b.L==2:b.tube([piv-V((0,.012,0)),piv+V((0,.010,-.002))],.013,Z(m),12)
def cable(b,p,m='plastic',r=.0024):
    if b.L==2:b.tube(p,r if b.L==2 else .0032,Z(m),b.q(6,3),False,k=b.q(8,2))
def bell(b,p):
    if b.L<2:return
    b.push(Matrix.Translation(p));b.tube([(0,0,z) for z in(0,.006,.014,.022,.026)],[.024,.026,.023,.013,.003],Z('chrome'),20);b.pop()
# ---------------------------------------------------------------- the bicycle
DEF=dict(wb=1.08,R=.33,tw=.036,cs=.44,drop=.045,sta=70,hta=69,rake=.050,ht=(.60,.76),col='blue',frame='mixte',bar='swept',clamp=.94,grip=1.03,seat=.86,rim='alu',spokes=36,guard='guard',basket='mesh',rack='chrome',case='half',casecol=None,
  saddle='city',scol='saddle',stand='side',lean=8,steer=-24,lock='ring',brake='caliper',rc=.088,rs=.036,gear=1,ang=25,tr=.0180,fork=None,text=None,textc='decal',wall=None,knob=False,barm='chrome',cable=True,stem='chrome',depth=.016,hubm=None,stripe=None,refl=True,flask=None)
def anchors(p):
    A=dict();ay=-p['wb']/2;fy=p['wb']/2;R=p['R'];A['ax']=V((0,ay,R));A['fx']=V((0,fy,R));bz=R-p['drop'];A['bb']=V((0,ay+math.sqrt(p['cs']**2-p['drop']**2),bz))
    t=math.radians(p['sta']);A['sd']=V((0,-math.cos(t),math.sin(t)));A['seat']=lambda z:A['bb']+A['sd']*((z-A['bb'].z)/A['sd'].z)
    h=math.radians(p['hta']);A['hd']=V((0,-math.cos(h),math.sin(h)));o=A['fx']+V((0,-p['rake']/math.sin(h),0));A['head']=lambda z:o+A['hd']*((z-o.z)/A['hd'].z);return A
def bars(b,p,A,G):
    """handlebar built in the steering frame; returns grip ends"""
    c=A['head'](p['clamp']);M=Z(p['barm']);k=b.q(6,2);n=b.q(12,4);g=p['grip'];L=b.L;B=p['bar'];rb=.0112;sw=p.get('sweep',0)
    if B=='swept':H=[(0,0,0),(.045,.004,.004),(.095,.030,g-p['clamp']-.02),(.165,.036,g-p['clamp']+.012),(.225,-.004-.3*sw,g-p['clamp']+.012),(.262,-.080-.7*sw,g-p['clamp']+.004),(.285,-.175-sw,g-p['clamp']-.010)];fw=.06
    elif B=='flat':H=[(0,0,0),(.10,.004,.002),(.20,-.008,g-p['clamp']+.002),(.31,-.032,g-p['clamp'])];fw=.045;rb=.0125
    elif B=='riser':H=[(0,0,0),(.045,.008,.012),(.095,.035,g-p['clamp']-.02),(.155,.030,g-p['clamp']+.01),(.225,-.020,g-p['clamp']+.008),(.29,-.090,g-p['clamp'])];fw=.02;rb=.013
    elif B=='drop':H=[(0,0,0),(.17,.0,0),(.205,.030,0),(.212,.085,-.012),(.213,.105,-.055),(.214,.075,-.105),(.215,.030,-.128),(.216,-.03,-.130)];fw=.09
    st=c+V((0,fw,.0))
    # stem
    top=A['head'](p['ht'][1]);S=Z(p['stem'])
    if fw>.03 and B!='riser':b.tube([top,A['head'](p['clamp']-.02),A['head'](p['clamp']+.004)],.0125,S,n);b.tube([A['head'](p['clamp']-.006),st],[.015,.0135],S,n)
    else:b.tube([top,c],.0145,S,n);b.tube([c,st],.016,S,n)
    if L==2:b.tube([st-V((.024,0,0)),st+V((.024,0,0))],.0165,S,16);b.tube([A['head'](p['clamp']+.003),A['head'](p['clamp']+.012)],.006,Z('steel'),6)
    ends=[]
    for s in(1,-1):
        P=[st+V((s*x,y,z)) for x,y,z in H];Q=crv(P,k);b.tube(Q,rb,M,n)
        a,e=P[-2],P[-1]
        if B=='drop':
            b.tube(crv(P[1:],k),.0145,Z('plastic'),n);hd=P[3]+V((0,.012,.005));b.tube([hd+V((0,-.02,-.004)),hd+V((s*.004,.030,.018)),hd+V((s*.004,.050,.055))],[.015,.016,.010],Z('plastic'),b.q(12,5),k=b.q(4,1));lever(b,hd+V((0,.045,.02)),P[5]+V((0,.055,.01)),(0,.022,0))
            cable(b,[hd+V((0,.03,.0)),hd+V((-s*.05,.05,.10)),st+V((s*.06,.08,.04)),st+V((s*.01,-.02,-.12))]);ends.append((P[2],P[3]));continue
        L_=min(.115,(e-a).length*.98);d=(e-a).normalized();g0=e-d*L_;grip(b,g0-d*.0,e+d*.004,'plastic');ends.append((g0,e))
        if p['brake'] and not(L<2 and B=='swept' and False):
            ip=V((-s,0,0));q=g0-d*.012;fwd=V((0,1,0));o_=(fwd-d*fwd.dot(d)).normalized() if abs(fwd.dot(d))<.9 else V((s,0,0));lo=V((0,0,-.012))
            lever(b,q+lo*.6+o_*.012,g0+d*.085+o_*.040+lo*2,o_*.022,'alu' if p['barm']=='chrome' else 'plastic')
            if p['cable']:
                dst=A['head'](p['ht'][0]+.03)+V((s*.018,.02 if s<0 else -.02,0));m=(q+dst)/2+V((-s*.03,.085,-.01));cable(b,[q+o_*.016,q-d*.05+o_*.045+V((0,0,-.02)),m,dst])
    if p.get('rod') and L:
        for s in(1,-1):
            q=crv([st+V((s*x,y,z)) for x,y,z in H],1);u=[v+V((0,.004,-.030)) for v in q[1:]];b.tube([v+V((0,.0,.0)) for v in u],.0045,Z('chrome'),b.q(8,3),k=b.q(5,1));e=A['head'](p['ht'][1])+V((s*.018,.034,0));b.tube([u[0],e,A['head'](p['ht'][0]-.03)+V((s*.030,.030,0))],.0035,Z('chrome'),b.q(6,3),k=1);b.tube([ends[0 if s>0 else 1][0]+V((0,.010,-.030)),ends[0 if s>0 else 1][1]+V((0,.030,-.045))],.006,Z('chrome'),b.q(8,3))
    if p['bell']:bell(b,st+V((-.075,.018,.018 if B=='swept' else .010)))
    G['grip']=ends
def forkpart(b,p,A):
    """fork, brake, front guard and wheel in the steering frame"""
    L=b.L;R=p['R'];n=b.q(12,4);cr=A['head'](R+R*0+p['R']+.030 if False else p['ht'][0]-.022);fx=A['fx'];c=Z(p['fork'] or p['col']);w=.034+p['tw']*.35
    for s in(1,-1):
        if p.get('susp'):
            x=s*(p['tw']/2+.030);u=V((x,0,0));a=cr+u;q=fx+V((x,.0,0));m=a.lerp(q,.45);off=V((0,.018,0));b.tube([a+off,m+off],.0145,Z('chrome'),n,False);b.tube([m+off-(q-a)*.02,q+V((0,.004,.0))+off*.6],[.020,.0185],c,n)
            if L==2:b.tube([m+off-(q-a)*.05,m+off],.022,Z('plastic'),n)
            b.tube([a+off,q+V((-s*.010,0,0))][0:1]+[a+V((0,.018,.03))],.018,c,n)
        else:
            x=s*w*.75;P=[cr+V((s*.012,0,.006)),cr+V((x,0,-.018)),A['head'](lerp(R,cr.z,.45))+V((s*w,0,0)),A['head'](R+.07)+V((s*(w+.010),.010,0)),fx+V((s*(w+.014),0,0))];b.tube(P,[.013,.0135,.0125,.0095,.0075],c,n,k=b.q(4,1))
    if p.get('susp'):b.tube([cr+V((-p['tw']/2-.045,.018,.012)),cr+V((p['tw']/2+.045,.018,.012))],.021,c,n);b.tube([cr+V((-p['tw']/2-.03,.018,-.10)),cr+V((-p['tw']/2-.028,.030,-.05)),cr+V((p['tw']/2+.028,.030,-.05)),cr+V((p['tw']/2+.03,.018,-.10))],.011,c,n,k=b.q(3,1))
    b.tube([cr+V((-.028,0,0)),cr+V((.028,0,0))],.017,c,n);b.tube([cr,A['head'](p['ht'][0])],.0165,c,n)
    b.push(Matrix.Translation(fx));wheel(b,R,p['tw'],p['rim'],p['spokes'],knob=p['knob'],wall=p['wall'],spoke=p.get('spoke','alu'),depth=p['depth'],hub=w+.004,rmat=p['hubm'])
    if p['guard']:
        Rg=R+.020;W=p['tw']+.018;b.pop();b.push(Matrix.Translation(fx));guard(b,Rg,W,56,198,p['guard'])
        for s in(1,-1):
            for a in((190,165) if L==2 else (185,)):t=math.radians(a);b.tube([(s*W/2,Rg*math.cos(t),Rg*math.sin(t)),(s*(w+.012),0,0)],.0019 if L==2 else .003,Z('chrome'),b.q(5,3),False)
    b.pop()
    if p.get('disc'):
        b.push(Matrix.Translation(fx));b.ring([(-w+.004,.045),(-w+.004,.08),(-w+.006,.08),(-w+.006,.045)],Z('chrome'),b.q(40,10));b.pop();b.box(-w-.008,-w+.016,fx.y-.085,fx.y-.045,R+.035,R+.085,Z('plastic'))
    elif L==2 and p['brake']=='caliper':
        z=cr+V((0,.030,-.012))
        for s in(1,-1):b.tube([z+V((s*.004,0,.012)),z+V((s*.040,.004,0)),z+V((s*.036,.002,-.040))],[.007,.006,.006],Z('alu'),8,k=3);b.box(s*.019,s*.030,z.y-.022,z.y+.022,z.z-.050,z.z-.036,Z('plastic'))
    elif L==2 and p['brake']=='v':
        for s in(1,-1):e=A['head'](R*2-.065)+V((s*(p['tw']/2+.026),.026,0));b.tube([e,e+V((s*.004,0,.10))],.007,Z('plastic'),8,flat=(1.2,.6));b.box(s*(p['tw']*.42),s*(p['tw']*.42+.022),e.y-.035,e.y+.035,e.z+.020,e.z+.032,Z('plastic'))
def body(b,p,A):
    """frame in the rider's frame"""
    L=b.L;c=Z(p['col']);n=b.q(16,5);k=b.q(8,2);r=p['tr'];bb,ax=A['bb'],A['ax'];h0,h1=A['head'](p['ht'][0]),A['head'](p['ht'][1]);S=A['seat'];F=p['frame'];hd=A['hd'];st=p.get('sttop',.58)
    b.tube([h0,h1],r+.0015,c,n)
    if L==2:
        for h,d in((h0,-1),(h1,1)):b.tube([h-hd*.004*d,h+hd*.014*d],r+.006,Z('steel'),18)
    b.tube([bb+V((-.036,0,0)),bb+V((.036,0,0))],.0205,c,n);b.tube([bb,S(st)],r*.95,c,n)
    H=lambda t:h0.lerp(h1,t);la=None
    if F=='mixte':
        P=[H(.22),H(.22).lerp(bb,.5)+V((0,-.012,-.022)),bb+V((0,.01,.012))];b.tube(P,r*1.12,c,n,k=k);e=S(bb.z+.18);Q=[H(.80),H(.8).lerp(e,.42)+V((0,-.01,-.045)),H(.8).lerp(e,.80)+V((0,0,-.030)),e];b.tube(Q,r*.78,c,n,k=k);q=crv(P,2);la=(q[2],q[1])
    elif F=='swan':
        P=[H(.45),H(.4)+V((0,-.055,-.10)),bb+V((0,.20,.105)),bb+V((0,.10,.030)),bb+V((0,.0,.028))];b.tube(P,[r*1.3,r*1.3,r*1.3,r*1.2,r*1.1],c,n,k=k);la=(P[2],P[1])
    elif F=='double':
        P=[H(.18),H(.18).lerp(bb,.5)+V((0,-.02,-.035)),bb+V((0,.01,.012))];b.tube(P,r,c,n,k=k);e=S(bb.z+.15);Q=[H(.72),H(.72).lerp(e,.5)+V((0,-.02,-.045)),e];b.tube(Q,r,c,n,k=k);la=(P[1],P[0])
        if L==2:m0,m1=crv(P,8)[9],crv(Q,8)[9];b.tube([m0,m1],.008,c,8)
    elif F=='diamond':b.tube([H(.12),bb],r*1.1,c,n);b.tube([H(.82),S(st-.035)],r,c,n);la=(bb.lerp(H(.12),.35),bb.lerp(H(.12),.85))
    elif F=='mtb':b.tube([H(.25),bb],[r*1.35,r*1.2],c,n);b.tube([H(.80),S(st-.03)],r*1.1,c,n);la=(bb.lerp(H(.25),.3),bb.lerp(H(.25),.85))
    elif F=='beam':
        P=[H(.55),H(.35)+V((0,-.07,-.10)),bb+V((0,.17,.085)),bb+V((0,.03,.030)),S(bb.z+.10)];b.tube(P,[r*1.75,r*1.75,r*1.65,r*1.5,r*1.15],c,b.q(20,6),k=k,flat=(1.25,.8),up=(1,0,0));la=(P[2],P[1])
    elif F=='fold':
        e=S(bb.z+.10);b.tube([H(.45),H(.45).lerp(e,.5)+V((0,0,-.028)),e],r*1.5,c,n,k=k);
        if L:m=H(.45).lerp(e,.5)+V((0,0,-.028));b.tube([m-V((0,.020,.003)),m+V((0,.020,.003))],r*1.9,Z('alu'),n);b.tube([m+V((-.036,-.02,.0)),m+V((-.036,.05,-.01))],.005,Z('alu'),b.q(8,3))
    # stays
    wS=.064;sp=S(st-.045)
    for s in(1,-1):
        b.tube([bb+V((s*.016,-.02,0)),bb+V((s*.034,-.09,.004)),ax+V((s*(wS-.004),.10,.004)),ax+V((s*wS,-.012,0))],[.0105,.0105,.009,.008],c,b.q(10,4),k=b.q(4,1))
        if F=='beam':b.tube([S(bb.z+.12)+V((s*.012,0,0)),ax+V((s*wS,0,.01))],.0085,c,b.q(10,4))
        else:b.tube([sp+V((s*.014,-.01,0)),sp.lerp(ax,.15)+V((s*.040,0,0)),ax+V((s*wS,0,.008))],[.0085,.0085,.0075],c,b.q(10,4),k=b.q(3,1))
        if L==2:b.box(s*wS-.003,s*wS+.003,ax.y-.022,ax.y+.022,ax.z-.016,ax.z+.020,c)
    if L==2 and F!='beam':q=sp.lerp(ax,.17);b.tube([q+V((-.038,0,0)),q+V((.038,0,0))],.007,c,8);q=bb.lerp(ax,.24);b.tube([q+V((-.034,0,.003)),q+V((.034,0,.003))],.007,c,8)
    # seatpost and saddle
    top=S(p['seat']-.066);b.tube([S(st-.03),top],.0132 if p['frame']!='beam' else .0155,Z('chrome' if p['stem']=='chrome' else p['stem']),b.q(12,5));b.tube([S(st-.012),S(st+.014)],r+.004,Z('steel'),n)
    if L==2:q=S(st);b.tube([q+V((-.03,-.012,0)),q+V((-.03,.045,.004))],.005,Z('alu'),8)
    sa=S(p['seat']);b.push(Matrix.Translation(sa+V((0,-.012,0))));saddle(b,p['scol'],p['saddle']);b.pop()
    if p['stripe'] and la and L:
        a,d=la;rr=r*(1.3 if F in('swan','mtb') else 1.12)
        if F in('diamond','mtb'):
            for t0,t1 in((.0,.06),(.94,1.0)):b.tube([a.lerp(d,t0),a.lerp(d,t1)],rr+.0022,Z(p['stripe']),n)
    if p['text'] and la:
        a,d=la;rr=r*{'swan':1.3,'mtb':1.32,'mixte':1.12,'double':1.0,'beam':1.75,'diamond':1.1}[F];tubelabel(b,p['text'],min(.050,rr*1.55),a,d,rr*1.02+.001,Z(p['textc']))
def bicycle(name,lod,**k):
    p={**DEF,**dict(bell=True),**k}
    if lod==0:return bike0(name,p)
    b=K(name,lod);A=anchors(p);lean=-p['lean'] if p['stand']=='side' else 0;LM=R3(lean,'Y');b.push(LM);G={};R=p['R'];L=lod;ax,bb=A['ax'],A['bb']
    body(b,p,A)
    # rear wheel, guard, rack
    b.push(Matrix.Translation(ax));wheel(b,R,p['tw'],p['rim'],p['spokes'],knob=p['knob'],wall=p['wall'],spoke=p.get('spoke','alu'),depth=p['depth'],hub=.060,hubr=.024 if p['hubm'] else .02,rmat=p['hubm'])
    Rg=R+.020;W=p['tw']+.020
    if p['guard']:
        guard(b,Rg,W,18,186,p['guard'])
        for s in(1,-1):
            for a in((178,150) if L==2 else (170,)):t=math.radians(a);b.tube([(s*W/2,Rg*math.cos(t),Rg*math.sin(t)),(s*.062,0,0)],.0019 if L==2 else .003,Z('chrome'),b.q(5,3),False)
        if p['refl']:
            t=math.radians(152);c=V((0,(Rg+.002)*math.cos(t),(Rg+.002)*math.sin(t)));d=V((0,math.cos(t)*.95,math.sin(t)*.15)).normalized();b.tube([c-d*.004,c+d*.016],.024,Z('plastic' if p['guard']!='guard' else 'guard'),b.q(20,6));b.tube([c+d*.016,c+d*.022],[.0205,.017],Z('refl'),b.q(20,6))
    b.pop()
    if p['guard'] is None and L:
        q=A['seat'](p['seat']-.12);b.tube([q+V((0,-.014,0)),q+V((0,-.030,-.003))],.020,Z('refl'),b.q(16,6))
    zr=2*R+.052
    if p['rack']:
        y1=A['seat'](zr).y-.045;rack(b,y1,zr,axle=(ax.y,ax.z),m=p['rack'],front=(A['seat'](p.get('sttop',.58)-.03).y-.012,p.get('sttop',.58)-.03))
    # drive
    c=crankset(b,(bb.y,bb.z),(ax.y,ax.z),p['rc'],p['rs'],p['case'],p['ang'],p['gear'],'alu' if not p.get('blackcrank') else 'steel',p['gear']>1)
    if c:triplate(b,*c,Z(p['casecol'] or 'plastic'))
    if p['case']=='full':
        n=b.q(16,5);X=.040;o=stadium(bb.y,bb.z,p['rc']+.022,ax.y,ax.z,p['rs']+.022,n);b.plate(o,X-.010,X+.011,Z(p['casecol'] or p['col']))
        if L==2:o=stadium(bb.y,bb.z,p['rc']-.006,ax.y,ax.z,p['rs']-.004,n);b.plate(o,X+.010,X+.0135,Z(p['casecol'] or p['col']));b.disc(X+.0,X+.0165,.036,Z('chrome'),24,bb.y,bb.z)
    # rear brake
    if p['brake']=='v':
        if L==2:
            e0=A['seat'](p.get('sttop',.58)-.045).lerp(ax,.42)
            for s in(1,-1):e=e0+V((s*(p['tw']/2+.024),-.014,0));b.tube([e,e+V((0,.030,.095))],.007,Z('plastic'),8,flat=(1.2,.6))
    elif p.get('disc'):b.push(Matrix.Translation(ax));b.ring([(-.053,.045),(-.053,.08),(-.050,.08),(-.050,.045)],Z('chrome'),b.q(40,10));b.pop();b.box(-.060,-.040,ax.y+.02,ax.y+.06,ax.z+.045,ax.z+.095,Z('plastic'))
    elif p['brake']:
        b.disc(-.056,-.030,.048,Z('steel') if p['barm']!='chrome' else Z('alu'),b.q(28,8),ax.y,ax.z)
        if L==2:b.tube([ax+V((-.045,.02,.03)),bb.lerp(ax,.45)+V((-.045,0,.0))],.005,Z('steel'),6);cable(b,[ax+V((-.05,.03,.045)),bb.lerp(ax,.5)+V((-.04,0,.05)),bb+V((-.02,.0,.06)),A['head'](p['ht'][0])+V((-.02,-.06,-.02))])
    # locks
    if p['lock']=='ring':
        c0=A['seat'](p.get('sttop',.58)-.045).lerp(ax,.16);d=(ax-c0).normalized();u=V((1,0,0));v=d;S=b.q(20,6);c1=c0+V((0,-.018,0));pts=[c1+u*(.050*math.cos(a))+v*(.055*math.sin(a)+.03) for a in [lerp(-math.pi-.35,.35,i/S) for i in range(S+1)]];b.tube(pts,.0085,Z('plastic'),b.q(8,3));
        if L==2:b.box(.032,.062,c1.y-.018,c1.y+.012,c1.z-.075,c1.z-.025,Z('plastic'));b.tube([(.062,c1.y,c1.z-.05),(.070,c1.y,c1.z-.05)],.005,Z('chrome'),8)
    if p['lock']=='cable': # coiled cable lock hanging on the seat post
        c0=A['seat'](p['seat']-.15);n=90 if L==2 else 12;m=3 if L==2 else 1;b.tube([c0+V((.075*math.sin(2*math.pi*m*i/n)*1.0,-.030-.004*i/n*3+.035*math.cos(2*math.pi*m*i/n),-.06+.075*math.cos(2*math.pi*m*i/n))) for i in range(n+1)],.0055,Z('lock'),b.q(8,3))
        if L==2:b.box(.055,.085,c0.y-.055,c0.y-.020,c0.z-.09,c0.z-.04,Z('plastic'))
    if p['lock']=='smart': # shared bike lock housing
        q=A['seat'](.52).lerp(ax,.35);b.hull([(q.y-.075,q.z-.055,q.z+.045,.040),(q.y-.05,q.z-.075,q.z+.075,.058),(q.y+.03,q.z-.07,q.z+.085,.058),(q.y+.06,q.z-.05,q.z+.06,.040)],Z('plastic'),e=4,k=b.q(3,1));b.quad([(-.0585,q.y+.012,q.z-.028),(-.0585,q.y-.036,q.z-.028),(-.0585,q.y-.036,q.z+.022),(-.0585,q.y+.012,q.z+.022)],Z('decal'))
        if L==2:
            r=random.Random(5)
            for i in range(11):
                for j in range(11):
                    if r.random()<.5 or (i in(0,1,2,8,9,10) and j in(0,1,2) ):y,z=q.y+.008-i*.0036,q.z-.024+j*.0038;b.quad([(-.0590,y,z),(-.0590,y-.0036,z),(-.0590,y-.0036,z+.0038),(-.0590,y,z+.0038)],Z('plastic'))
    # child / pillion pad
    if p.get('pad') and p['rack']:y1=A['seat'](zr).y-.06;b.hull([(y1-.30,zr+.006,zr+.050,.070),(y1-.27,zr+.006,zr+.064,.088),(y1-.05,zr+.006,zr+.064,.082),(y1-.02,zr+.006,zr+.050,.060)],Z('saddle'),e=3,k=b.q(3,1))
    # front end
    o=A['head'](.8);b.push(Matrix.Translation(o)@Matrix.Rotation(math.radians(-p['steer']),4,A['hd'])@Matrix.Translation(-o));forkpart(b,p,A);bars(b,p,A,G)
    if p['basket']:
        z=2*R+(.085 if p['bar']!='riser' else .10);T=(.345,.27) if p['basket']!='box' else (.36,.25);B_=(.26,.19) if p['basket']!='box' else (.31,.20);y=A['head'](p['ht'][1]).y+.045+T[1]/2;h=.25 if p['basket']!='box' else .20
        b.push(T3(0,y,z)@R3(-4,'X'));basket(b,p['basket'],T,B_,h);b.pop()
        for s in(1,-1):b.tube([(s*.085,y+.02,z),(s*.062,A['fx'].y+.02,R+.10),A['fx']+V((s*.052,0,0))],.0035,Z('chrome' if p['basket']!='box' else 'plastic'),b.q(6,3),False)
        if L==2 or p['basket']=='box':q=A['head'](p['ht'][1]+.02);b.box(-.022,.022,q.y,y-T[1]/2+.03,q.z+.02,q.z+.026,Z('steel'));b.box(-.03,.03,q.y+.012,y-B_[1]/2,z-.006,z-.002,Z('steel'))
    if p.get('lamp'):
        q=A['head'](p['ht'][1]-.03)+V((0,.075,0));b.tube([q-V((0,.07,-.0)),q],.006,Z('chrome'),6);b.tube([q-V((0,.03,0)),q-V((0,.01,0)),q+V((0,.03,0))],[.012,.032,.038],Z('chrome'),b.q(20,6),k=b.q(3,1));b.tube([q+V((0,.028,0)),q+V((0,.034,0))],[.034,.02],Z('lamp'),b.q(20,6))
    b.pop()
    if p['text'] and p['lock']=='smart':q=A['head'](p['ht'][1]);
    b.pop()
    # stand in the world frame so that it reaches the ground
    if p['stand']=='side':
        y0=ax.y+(.04 if p['frame']!='mtb' else .10);a=LM@V((-.066,y0,R-.015));f=V((a.x-.150,y0-.055,.005));d=(f-a).normalized();b.tube([a-d*.02,a.lerp(f,.5),f],[.009,.0075,.007],Z('chrome' if p['stem']=='chrome' else 'plastic'),b.q(10,4));b.tube([f-d*.006,f+V((-.028,.010,.001))],.007,Z('plastic'),b.q(8,3))
        if L==2:b.box(a.x-.004,a.x+.012,a.y-.018,a.y+.018,a.z-.016,a.z+.020,Z('steel'))
    elif p['stand']=='double':
        for s in(1,-1):b.tube([(s*.070,ax.y,R-.01),(s*.085,ax.y-.05,R*.45),(s*.135,ax.y-.10,.006)],.008,Z('steel'),b.q(10,4),k=b.q(3,1));b.tube([(s*.135,ax.y-.16,.007),(s*.135,ax.y-.05,.007)],.007,Z('steel'),b.q(8,3))
        b.tube([(-.10,ax.y-.066,R*.33),(.10,ax.y-.066,R*.33)],.006,Z('steel'),b.q(8,3))
    return b.build()
def bike0(name,p):
    """<=180 triangles, read from 15 m and more"""
    b=K(name,0);A=anchors(p);LM=R3(-p['lean'] if p['stand']=='side' else 0,'Y');b.push(LM);R=p['R'];ax,fx,bb=A['ax'],A['fx'],A['bb'];c=Z(p['col']);S=A['seat'];n=10;t=Z('whl0') if p['rim']!='plastic' else Z('tyre')
    def wh(q,n=10):
        b.push(Matrix.Translation(q));b.ring([(-.013,R-.046),(0,R),(.013,R-.046)],t,n,closed=False);b.pop()
    wh(ax);h0,h1=A['head'](p['ht'][0]),A['head'](p['ht'][1]);hm=h0.lerp(h1,.5);T=lambda a,q,r,m=c:b.tube([a,q],r,m,3,False)
    st=S(p['seat']-.05);T(bb,S(.58),.018);T(S(.58),st,.014,Z('chrome' if p['stem']=='chrome' else 'plastic'));T(ax,bb,.013);T(ax,S(.54),.011)
    F=p['frame']
    if F in('diamond','mtb'):T(h0,bb,.022);T(h1,S(.55),.018)
    elif F in('mixte','double'):T(h0,bb,.020);T(h1,S(.45),.015)
    else:m=bb+V((0,.18,.10));T(hm,m,.025);T(m,bb,.022)
    # saddle: wedge
    s=S(p['seat']);y,z=s.y,s.z;b.add([(-.10,y-.13,z-.01),(.10,y-.13,z-.01),(0,y+.14,z-.005),(0,y-.06,z-.075)],[(0,1,2),(0,3,1),(1,3,2),(2,3,0)],Z(p['scol']),False)
    if p['guard']:
        g=R+.02;w=.030;an=[math.radians(a) for a in(50,85,118,150,184)];vs=[(x,ax.y+g*math.cos(a),R+g*math.sin(a)) for a in an for x in(-w,w)];b.add(vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(4)],Z(p['guard']),True)
        q=V((0,ax.y+(g+.004)*math.cos(an[3]),R+(g+.004)*math.sin(an[3])));b.quad([q+V((-.034,-.006,-.022)),q+V((.034,-.006,-.022)),q+V((0,.014,.04))],Z('refl'))
    if p['rack']:
        z=2*R+.05;y1=S(z).y-.05;b.quad([(-.065,y1-.36,z),(.065,y1-.36,z),(.065,y1,z),(-.065,y1,z)],Z(p['rack']))
    cc=Z(p['casecol'] or 'plastic') if p['case'] else Z('steel');b.quad([(.045,bb.y+.10,bb.z-.05),(.045,bb.y+.10,bb.z+.07),(.045,ax.y,R+.035),(.045,ax.y,R-.02)],cc,True)
    a=math.radians(-p['ang'])
    for s_ in(1,-1):
        e=V((s_*.10,bb.y+s_*.17*math.cos(a),bb.z+s_*.17*math.sin(a)));b.quad([e+V((-.05,-.04,0)),e+V((.05,-.04,0)),e+V((.05,.04,0)),e+V((-.05,.04,0))],Z('plastic'))
    o=A['head'](.8);b.push(Matrix.Translation(o)@Matrix.Rotation(math.radians(-p['steer']),4,A['hd'])@Matrix.Translation(-o));wh(fx,9);T(fx,A['head'](p['clamp']),.016,Z(p['fork'] or p['col']))
    cl=A['head'](p['clamp']);g=p['grip'];sw={'swept':(.17,.05,.285,-.12),'flat':(.15,.05,.31,.01),'riser':(.12,.05,.29,-.07),'drop':(.21,.09,.215,.0)}[p['bar']]
    for s_ in(1,-1):
        m=cl+V((s_*sw[0],sw[1],g-cl.z));e=cl+V((s_*sw[2],sw[3],g-cl.z-(.13 if p['bar']=='drop' else 0)));T(cl,m,.012,Z(p['barm']));T(m,e,.017,Z('plastic'))
    if p['basket']: # two bands with a gap: reads as wire from a distance
        z=2*R+.09;y=A['head'](p['ht'][1]).y+.18;h=.25;m=Z({'mesh':'plastic','wire':'chrome','white':'white','grey':'greyblue','brown':'brown','box':'plastic'}[p['basket']])
        lp=lambda t:[(x*lerp(.13,.17,t),y+q*lerp(.09,.13,t),z+h*t) for x,q in((-1,-1),(1,-1),(1,1),(-1,1))]
        g0=(.0,.22,.72,1) if p['basket'] in('mesh','wire','box') else (0,.45,.55,1);b.add(lp(g0[0])+lp(g0[1])+lp(g0[2])+lp(g0[3]),[(i+o,(i+1)%4+o,(i+1)%4+4+o,i+4+o) for o in(0,8) for i in range(4)],m,False)
    b.pop();b.pop()
    if p['stand']=='side':a=LM@V((-.066,ax.y+.04,R));f=V((a.x-.16,ax.y-.02,0));b.quad([a+V((0,.016,0)),f,a-V((0,.016,0))],Z('steel'),True)
    return b.build()
# ---------------------------------------------------------------- mopeds
def fatwheel(b,R,w,m='plastic',spk=5,seg=None):
    """scooter wheel: wide tyre, cast rim, hub motor or brake disc"""
    S=seg or b.q(56,14);h=w*.72
    if b.L==2:
        a=[(w*.03,R-.0002),(w*.045,R-.0045),(w*.075,R-.0045),(w*.09,R-.0012),(w*.20,R-.004),(w*.215,R-.009),(w*.245,R-.0095),(w*.26,R-.0065),(w*.40,R-h*.22),(w*.49,R-h*.45),(w*.5,R-h*.60),(w*.42,R-h)];pr=[(-x,q) for x,q in a[::-1]]+a
    else:pr=[(-w*.42,R-h),(-w*.48,R-h*.3),(0,R),(w*.48,R-h*.3),(w*.42,R-h)]
    b.ring(pr,Z('tyre'),S,closed=False);r=R-h;b.ring([(-w*.42,r+.002),(w*.42,r+.002),(w*.36,r-.018),(-w*.36,r-.018)],Z(m),S)
    if spk:
        for i in range(spk):
            for d in((-14,14) if b.L==2 else (0,)):b.push(R3(360*i/spk+d,'X'));b.box(-w*.16,w*.16,-.010,.010,.03,r-.012,Z(m));b.pop()
        b.disc(-w*.4,w*.4,.040,Z(m),b.q(24,8));b.ring([(w*.42,.045),(w*.42,.085),(w*.46,.085),(w*.46,.045)],Z('chrome'),b.q(36,8))
    else:b.disc(-w*.36,w*.36,r-.014,Z(m),b.q(40,12));b.disc(-w*.44,w*.44,r*.62,Z('steel'),b.q(32,8))
def fender(b,R,w,a0,a1,m,dr=.10):
    n=b.q(26,6);o=[(-w/2,R-dr),(-w*.47,R-dr*.35),(-w*.30,R-.006),(0,R+.004),(w*.30,R-.006),(w*.47,R-dr*.35),(w/2,R-dr)] if b.L==2 else [(-w/2,R-dr),(-w*.3,R),(w*.3,R),(w/2,R-dr)]
    b.ring(o+[(x*.94,r-.005) for x,r in o[::-1]],Z(m),n,a0=a0,a1=a1)
def mirror(b,s,a,m='chrome'):
    a=V(a);S=b.q(24,5);e=a+V((s*.09,.02,.17));e=a+V((s*.075,.02,.10));b.tube([a,a+V((s*.02,.02,.055)),e],.0045,Z(m),b.q(8,3),k=b.q(4,1));b.push(Matrix.Translation(e+V((s*.025,0,.03)))@R3(90,'X'))
    b.tube([(0,0,-.010),(0,0,.002),(0,0,.012)],[.034,.050,.050],Z(m),S,up=(1,0,0));b.tube([(0,0,.0121),(0,0,.0125)],.045,Z('lamp'),S,up=(1,0,0));b.pop()
def scooterbar(b,c,w,g,m='chrome',lev=True,mir=True):
    """handlebar about centre c; g: rise"""
    c=V(c)
    for s in(1,-1):
        P=[c,c+V((s*.10,0,g*.6)),c+V((s*.20,-.02,g)),c+V((s*w,-.07,g*.9))];b.tube(P,.011,Z(m),b.q(10,4),k=b.q(4,1));d=(P[3]-P[2]).normalized();grip(b,P[3]-d*.12,P[3]+d*.004,r=.018)
        q=P[3]-d*.135;b.box(q.x-.022,q.x+.022,q.y-.016,q.y+.020,q.z-.022,q.z+.018,Z('plastic'));
        if lev:lever(b,q+V((0,.022,-.004)),P[3]+V((-s*.01,.055,-.012)),(0,.015,0),'chrome')
        if mir:mirror(b,s,q+V((0,.0,.016)),m)
def plate_no(b,y,z,tilt=12,m='plate'):
    b.push(T3(0,y,z)@R3(-tilt,'X'));b.box(-.11,.11,-.003,.0,-.055,.055,Z(m));label(b,'京A·27518',.036,T3(0,-.0036,0)@R3(90,'X'),Z('blue'));b.pop()
def stand2(b,y,z,w=.11,yf=-.03):
    for s in(1,-1):b.tube([(s*.05,y,z),(s*w,y+yf,.012)],.010,Z('steel'),b.q(8,3));b.tube([(s*w-s*.004,y+yf-.03,.010),(s*w+s*.02,y+yf+.03,.010)],.010,Z('steel'),b.q(8,3))
    b.tube([(-w*.75,y+yf*.6,z*.45),(w*.75,y+yf*.6,z*.45)],.007,Z('steel'),b.q(8,3))
def moped_retro(name,lod,c1='shell',c2='champ',seat='tan',box=False,steer=-18,face='chrome'):
    """rounded Vespa-like e-moped: zoom_4 (champagne), zoom_8 2nd strip (black, chrome face), lib15 (dark blue)"""
    if lod==0:return moped0(name,c1,c2,seat,box,False,steer)
    b=K(name,lod);L=lod;q=b.q;C,D,BL,ST,CH=Z(c1),Z(c2),Z('plastic'),Z('steel'),Z('chrome');R=.215;wb=1.22;fy,ay=wb/2,-wb/2;k=q(5,1)
    # tail: teardrop rising to the rear, dark belly under it
    b.hull([(-.885,.575,.605,.030,2),(-.86,.555,.625,.070,2.2),(-.78,.520,.665,.128,2.3),(-.65,.462,.695,.172,2.4),(-.50,.395,.710,.186,2.5),(-.35,.325,.708,.180,2.6),(-.22,.290,.685,.160,2.7),(-.13,.285,.640,.135,2.8),(-.09,.32,.58,.10,2.6)],C,k=k,n=q(36,9))
    b.hull([(-.46,.30,.42,.085,4),(-.40,.255,.45,.110,4),(.20,.235,.30,.120,4),(.30,.25,.30,.10,4)],BL,k=q(3,1),n=q(24,6))
    # inner shell: one C-shaped band from the seat over the floor to the dashboard
    P=[(0,-.115,.655),(0,-.180,.575),(0,-.170,.44),(0,-.085,.335),(0,.05,.300),(0,.19,.302),(0,.290,.350),(0,.338,.48),(0,.330,.68),(0,.300,.88),(0,.275,.985)]
    b.tube(P,[.075,.085,.100,.140,.162,.162,.160,.158,.150,.128,.095],D,q(22,8),flat=(.16,1),up=(1,0,0),k=q(4,1))
    b.box(-.105,.105,-.03,.225,.322,.330,BL)
    if L==2:
        for i in range(8):b.box(-.095,.095,-.015+i*.030,-.003+i*.030,.330,.334,BL)
    b.hull([(.262,.52,.67,.085,5),(.278,.505,.685,.100,5),(.33,.505,.685,.100,5)],D,n=q(28,6));b.box(-.02,.02,.256,.264,.645,.660,BL)
    # front shell
    lo=[];n=q(20,5)
    for z,y,w,bul in((.255,.315,.125,.035),(.33,.355,.160,.065),(.45,.375,.186,.085),(.62,.360,.196,.100),(.78,.330,.188,.115),(.90,.305,.166,.118),(.985,.285,.130,.100),(1.025,.270,.085,.065),(1.04,.262,.03,.030)):
        f=[V((w*math.copysign(abs(math.sin(a))**.85,math.sin(a)),y+bul*max(0,math.cos(a))**.85,z)) for a in [math.radians(lerp(-90,90,i/n)) for i in range(n+1)]];lo.append((f+[V((p.x*.94,y-.028,z)) for p in f[::-1]][0:n+1])[::-1])
    if L==2:
        o=[]
        for a in range(len(lo)-1):
            for j in range(4):o.append([crv([lo[max(a-1,0)][i],lo[a][i],lo[a+1][i],lo[min(a+2,len(lo)-1)][i]],4)[4+j] if 0<a<len(lo)-2 else lo[a][i].lerp(lo[a+1][i],j/4) for i in range(len(lo[0]))])
        lo=o+[lo[-1]]
    b.loft(lo,C)
    # headlight in the shell, chrome surround, indicators
    b.push(T3(0,.405,.905)@R3(9,'X'));b.tube([(0,-.03,0),(0,.028,0),(0,.040,0)],[.088,.082,.070],Z(face),q(36,8));b.tube([(0,.036,0),(0,.052,0),(0,.060,0)],[.064,.048,.018],Z('lamp'),q(32,8));b.pop()
    if L==2:b.push(T3(0,.445,.765)@R3(3,'X'));b.hull([(-.05,-.085,.075,.030,2.2),(.012,-.070,.070,.026,2.2)],Z(face),n=24);b.hull([(.010,-.012,.030,.012,2.2),(.016,-.010,.028,.010,2.2)],BL,n=16);b.pop()
    for s in(1,-1):b.tube([(s*.125,.400,.735),(s*.142,.440,.735),(s*.146,.452,.735)],[.030,.027,.014],Z('amber'),q(18,5))
    # seat
    b.hull([(-.70,.700,.740,.060,2.4),(-.675,.690,.768,.110,2.5),(-.55,.690,.790,.142,2.7),(-.42,.690,.775,.148,2.7),(-.33,.688,.757,.148,2.7),(-.22,.678,.758,.132,2.6),(-.12,.660,.742,.100,2.5),(-.075,.655,.715,.060,2.4)],Z(seat),k=k,n=q(30,8))
    b.tube([(-.105,-.60,.735),(-.120,-.70,.775),(-.085,-.84,.790),(.085,-.84,.790),(.120,-.70,.775),(.105,-.60,.735)],.009,CH,q(10,4),k=q(4,1))
    if L==2:
        for x in(-.045,.045):b.tube([(x,-.66,.745),(x,-.74,.782),(x,-.845,.790)],.006,CH,8,k=3)
        for s in(1,-1):b.tube([(s*.178,-.62,.60),(s*.190,-.48,.59),(s*.182,-.32,.565)],.006,CH,8,k=6);b.tube([(s*.150,-.45,.455),(s*.1935,-.45,.50),(s*.196,-.45,.502)],[.02,.020,.012],CH,16)
    # rear wheel, arm cover, shocks
    b.push(T3(0,ay,R));fatwheel(b,R,.090,'alu',6);b.pop()
    b.tube([(-.092,-.20,.315),(-.098,-.32,.300),(-.100,-.47,.262),(-.098,ay,R),(-.092,ay-.045,R-.004)],[.030,.048,.050,.046,.020],C,q(18,6),flat=(1,.42),up=(1,0,0),k=q(4,1));b.tube([(.085,ay,R),(.090,ay+.36,.31)],.017,ST,q(10,4))
    for s in(1,-1):
        b.tube([(s*.085,ay+.02,R+.05),(s*.090,ay+.09,.50)],.012,CH,q(10,4))
        if L==2:b.tube([(s*.088+.022*math.cos(i*.75),ay+.035+.05*i/70+.022*math.sin(i*.75),R+.10+.15*i/70) for i in range(71)],.0038,CH,6)
    # rear light, indicators, tongue with the number plate
    b.hull([(-.905,.578,.618,.040,2.4),(-.885,.560,.630,.062,2.4),(-.83,.548,.640,.080,2.4)],Z('refl'),n=q(24,6),k=q(3,1))
    for s in(1,-1):b.tube([(s*.105,-.765,.600),(s*.140,-.785,.600),(s*.146,-.790,.600)],[.026,.024,.012],Z('amber'),q(16,5))
    b.tube([(0,-.80,.545),(0,-.855,.43),(0,-.870,.30),(0,-.862,.255)],.075,BL,q(12,4),flat=(.10,1),up=(1,0,0),k=q(4,1));plate_no(b,-.882,.445,-9);b.box(-.035,.035,-.884,-.874,.33,.355,Z('refl'))
    if box:topbox(b,-.80,.80)
    stand2(b,-.20,.25)
    if L==2:
        for s in(1,-1):b.tube([(s*.10,-.02,.262),(s*.175,-.03,.258)],.010,ST,10)
    # steering: wheel, fork, fender, bar with a small dash
    o=V((0,.36,.90));t=math.radians(66);hd=V((0,-math.cos(t),math.sin(t)));b.push(Matrix.Translation(o)@Matrix.Rotation(math.radians(-steer),4,hd)@Matrix.Translation(-o))
    b.push(T3(0,fy,R));fatwheel(b,R,.085,'alu',6);fender(b,R+.040,.135,14,165,c1,.095);b.pop()
    for s in(1,-1):b.tube([(s*.058,fy,R),(s*.058,fy-.10,R+.21)],.016,CH,q(12,4));b.tube([(s*.058,fy-.06,R+.13),(s*.058,fy-.11,R+.235),(s*.02,fy-.14,R+.30)],.020,ST,q(10,3))
    b.tube([(0,.475,.50),(0,.40,.68)],.026,ST,q(12,4))
    b.tube([(0,.300,1.02),(0,.285,1.055)],.032,BL,q(14,5));b.hull([(.205,1.040,1.075,.055,3),(.225,1.030,1.088,.085,3),(.30,1.030,1.092,.090,3),(.335,1.035,1.075,.060,3)],BL,n=q(28,6),k=q(3,1));b.push(T3(0,.262,1.0905)@R3(0,'X'));b.box(-.05,.05,-.028,.028,-.004,.0025,Z('gloss'));b.pop()
    scooterbar(b,(0,.275,1.055),.33,.030);b.pop();return b.build()
def topbox(b,y,z,m='gloss'):
    """hard case: tub and domed lid with a seam"""
    n=b.q(40,8);b.push(T3(0,y,z)@R3(90,'X'));b.hull([(0,-.135,.135,.150,5),(.018,-.160,.160,.178,5),(.150,-.165,.165,.190,5)],Z(m),n=n,k=b.q(3,1));b.hull([(.150,-.158,.158,.183,5),(.156,-.158,.158,.183,5)],Z('plastic'),n=n) if b.L==2 else None
    b.hull([(.156,-.167,.167,.192,5),(.215,-.160,.160,.186,4.5),(.250,-.140,.140,.168,4),(.272,-.105,.105,.132,3.4),(.280,-.055,.055,.075,3)],Z(m),n=n,k=b.q(4,1));b.pop()
    b.box(-.045,.045,y-.176,y-.155,z+.115,z+.150,Z('plastic'))
    for s in(1,-1):b.box(s*.10-.035,s*.10+.035,y-.171,y-.155,z+.050,z+.080,Z('refl'))
def moped_modern(name,lod,c1='graph',c2='mt',box=True,steer=16):
    """Niu-type: flat body, round halo lamp in a square face, black trim, top box: zoom_8 (4th strip), zoom_9 (2nd strip)"""
    if lod==0:return moped0(name,c1,c2,'saddle',box,True,steer)
    b=K(name,lod);L=lod;q=b.q;C=Z(c1);BL=Z('plastic');R=.225;wb=1.24;fy,ay=wb/2,-wb/2;k=q(4,1)
    b.hull([(-.76,.56,.66,.060,3),(-.72,.52,.69,.105,3.2),(-.52,.46,.70,.140,3.4),(-.28,.42,.68,.145,3.6),(-.13,.40,.655,.130,3.6),(-.10,.41,.635,.118,3.4),(-.085,.44,.60,.095,3)],C,k=k,n=q(32,10))
    b.hull([(-.40,.27,.47,.105,4),(-.10,.245,.45,.120,4),(-.06,.245,.435,.112,4),(-.045,.255,.41,.095,4)],BL,k=k,n=q(24,8))
    b.hull([(-.12,.235,.300,.135,5),(.28,.235,.300,.140,5),(.35,.26,.34,.130,5)],BL,n=q(24,8),k=k)
    for s in(1,-1):b.hull([(-.10,.240,.285,.012,3),(.30,.240,.285,.012,3)],C,n=q(12,6)) if False else b.box(s*.138,s*.152,-.12,.30,.243,.290,Z(c2))
    if L==2:
        for i in range(9):b.box(-.115,.115,-.06+i*.036,-.048+i*.036,.300,.304,Z('steel'))
    # leg shield: flat, narrow
    lo=[];n=q(12,4)
    for z,y,w,bul in((.29,.375,.130,.035),(.42,.415,.150,.045),(.60,.385,.150,.05),(.78,.340,.128,.05),(.90,.312,.100,.045)):
        f=[(w*math.copysign(abs(math.sin(a))**.6,math.sin(a)),y+bul*abs(math.cos(a))**.6,z) for a in [math.radians(lerp(-90,90,i/n)) for i in range(n+1)]];g=[(x*.93,y-.040,z) for x,y2,z in f[::-1]];lo.append([V(t) for t in (f+g)][::-1])
    if L==2:lo=[a.lerp(c,0) and [p.lerp(r,j/4) for p,r in zip(A_,B_)] for A_,B_ in zip(lo,lo[1:]) for j in range(4) for a,c in [(A_[0],B_[0])]]+[lo[-1]]
    b.loft(lo,C)
    for s in(1,-1):b.tube([(s*.152,.395,.36),(s*.158,.392,.55),(s*.142,.362,.74),(s*.118,.332,.87)],.013,Z(c2),q(12,4),k=q(4,1),flat=(1.6,.5),up=(1,0,0))
    b.hull([(.285,.42,.80,.085,4),(.345,.40,.84,.100,4)],BL,n=q(20,6))
    b.hull([(-.735,.690,.730,.080,3),(-.70,.685,.765,.115,3),(-.52,.685,.775,.135,3),(-.40,.68,.757,.135,3),(-.18,.665,.745,.115,3),(-.09,.65,.715,.070,3)],Z('saddle'),k=k,n=q(28,8))
    b.push(T3(0,ay,R));fatwheel(b,R,.090,'gloss',0);b.pop()
    b.push(T3(0,ay,R));fender(b,R+.045,.130,70,168,'plastic',.05);b.pop()
    for s in(1,-1):b.tube([(s*.075,ay,R),(s*.080,ay+.32,.30)],.018,Z('steel'),q(10,4));b.tube([(s*.085,ay,R+.02),(s*.095,ay+.10,.50)],.014,Z('refl' if L else 'steel'),q(8,4))
    b.tube([(0,-.74,.565),(0,-.845,.50),(0,-.872,.38)],.065,BL,q(10,4),flat=(.12,1),up=(1,0,0),k=q(3,1));plate_no(b,-.880,.44,-14)
    b.hull([(-.785,.600,.640,.075,4),(-.74,.59,.65,.095,4)],Z('refl'),n=q(16,6))
    for s in(1,-1):b.tube([(s*.09,-.74,.575),(s*.15,-.755,.575)],[.010,.016],Z('amber'),q(10,4))
    b.tube([(-.10,-.50,.69),(-.115,-.70,.735),(-.09,-.90,.755),(.09,-.90,.755),(.115,-.70,.735),(.10,-.50,.69)],.010,BL,q(10,4),k=q(4,1));b.box(-.085,.085,-.90,-.72,.748,.758,BL)
    if box:topbox(b,-.82,.760)
    stand2(b,-.20,.25)
    o=V((0,.345,.90));t=math.radians(65);hd=V((0,-math.cos(t),math.sin(t)));b.push(Matrix.Translation(o)@Matrix.Rotation(math.radians(-steer),4,hd)@Matrix.Translation(-o))
    b.push(T3(0,fy,R));fatwheel(b,R,.085,'gloss',5);fender(b,R+.035,.115,25,160,'plastic',.045);b.pop()
    for s in(1,-1):b.tube([(s*.062,fy,R),(s*.062,fy-.155,.56)],.018,Z('steel'),q(12,4));b.tube([(s*.062,fy-.155,.56),(s*.03,fy-.17,.60)],.016,Z('steel'),q(10,4))
    b.tube([(-.07,fy-.158,.56),(.07,fy-.158,.56)],.018,Z('steel'),q(10,4));b.tube([(0,.47,.55),(0,.285,.98)],.024,Z('steel'),q(12,4))
    # head: rounded square with halo ring
    b.push(T3(0,.36,.905)@R3(8,'X'));b.hull([(-.06,-.075,.085,.085,4),(-.02,-.095,.105,.112,4.5),(.05,-.090,.100,.108,4.5),(.075,-.080,.090,.098,4.5)],C,n=q(32,8),k=q(3,1));y=.075
    b.push(R3(90,'Z'));b.disc(y,y+.006,.082,Z('gloss'),q(36,10),0,.005);b.ring([(y+.006,.060),(y+.006,.074),(y+.012,.072),(y+.012,.062)] if False else [(y,.060),(y,.076),(y+.012,.074),(y+.012,.062)],Z('lamp'),q(36,10),0,.005);b.disc(y,y+.010,.030,Z('lamp'),q(24,6),0,.005);b.pop();b.pop()
    b.push(T3(0,.262,1.012)@R3(25,'X'));b.box(-.06,.06,-.03,.035,-.008,.006,Z('gloss'));b.pop()
    for s in(1,-1):b.tube([(s*.11,.36,.84),(s*.155,.375,.84)],[.010,.016],Z('amber'),q(10,4))
    scooterbar(b,(0,.285,.975),.33,.05,'plastic');b.pop();return b.build()
def moped0(name,c1,c2,seat,box,sq,steer):
    b=K(name,0);C=Z(c1);R=.22;n=8
    def wh(y):b.push(T3(0,y,R));b.ring([(-.043,R-.07),(0,R+.005),(.043,R-.07)],Z('tyre'),n,closed=False);b.pop()
    def hx(S,m):b.hull(S,m,n=4 if len(S)<3 else 4,e=6)
    wh(-.61);hx([(-.80,.46,.62,.07),(-.50,.30,.69,.175),(-.06,.25,.62,.14)],C);hx([(-.74,.68,.76,.11),(-.10,.66,.74,.10)],Z(seat));hx([(-.10,.24,.31,.15),(.33,.24,.31,.15)],Z('plastic') if sq else C)
    b.loft([[V((-w,y,z)),V((-w,y+.05,z)),V((w,y+.05,z)),V((w,y,z))][::1] for z,y,w in((.27,.36,.15),(.52,.40,.18),(.93,.30,.09))] and [[V((w,y,z)),V((w,y+.06,z)),V((-w,y+.06,z)),V((-w,y,z))] for z,y,w in((.27,.36,.15),(.52,.40,.18),(.93,.30,.09))],C)
    b.quad([(-.05,-.815,.63),(-.05,-.825,.56),(.05,-.825,.56),(.05,-.815,.63)],Z('refl'))
    b.quad([(-.10,-.835,.46),(-.10,-.835,.36),(.10,-.835,.36),(.10,-.835,.46)],Z('plate'),True)
    if box:hx([(-.98,.77,1.05,.185),(-.67,.77,1.05,.185)],Z('gloss'))
    o=V((0,.35,.9));t=math.radians(66);hd=V((0,-math.cos(t),math.sin(t)));b.push(Matrix.Translation(o)@Matrix.Rotation(math.radians(-steer),4,hd)@Matrix.Translation(-o));wh(.61);b.tube([(0,.61,.24),(0,.40,.80)],.045,Z('steel'),3,False);hx([(.22,.90,1.03,.12),(.42,.88,1.03,.08)],C);b.quad([(-.05,.423,.92),(.05,.423,.92),(.05,.423,1.01),(-.05,.423,1.01)][::-1],Z('lamp'))
    for s in(1,-1):b.tube([(s*.08,.28,1.0),(s*.33,.21,1.04)],.018,Z('plastic'),3,False)
    b.pop();return b.build()
# ---------------------------------------------------------------- cargo trikes
def trike(name,lod,col='trike',closed=False,sign='可回收物'):
    """electric cargo trike 2.9 x 1.1 m, wheelbase 1.95. Open tilt-side bed: ref/bikes/清華大學C樓.jpg; closed box: Dormitory_area_7, 何善衡樓"""
    b=K(name,lod);L=lod;q=b.q;C=Z(col);BL=Z('plastic');ST=Z('steel');fy,ay=1.17,-.78;RF,RR=.235,.250;y0,y1=-1.42,.10;W=.52;zb=.56
    if L==0:
        def hx(a,m,t=False):x0,x1,Y0,Y1,z0,z1=a;b.box(x0,x1,Y0,Y1,z0,z1,m)
        def wh(x,y,R):b.push(T3(x,y,R));b.ring([(-.05,R-.09),(0,R+.005),(.05,R-.09)],Z('tyre'),7,closed=False);b.pop()
        for x in(-.45,.45):wh(x,ay,RR)
        wh(0,fy,RF)
        if closed:hx((-W,W,y0,y1,zb,1.72),C)
        else:
            hx((-W,W,y0,y1,zb,zb+.06),C);v=[(-W,y0,zb),(W,y0,zb),(W,y1,zb),(-W,y1,zb)];u=[(x,y,zb+.42) for x,y,_ in v]
            for i in range(4):j=(i+1)%4;b.quad([v[i],v[j],u[j],u[i]],C,True)
        hx((-.10,.10,-.10,.95,.36,.46),ST);hx((-.20,.20,.12,.44,.62,.70),Z('saddle'));hx((-.16,.16,.12,.42,.46,.62),C)
        b.tube([(0,fy,RF),(0,.88,1.0)],.05,C,3,False);b.tube([(-.33,.76,1.06),(.33,.76,1.06)],.02,BL,3,False);b.quad([(-.08,.98,.80),(.08,.98,.80),(.08,.95,.93),(-.08,.95,.93)][::-1],Z('lamp'))
        for x in(-.45,.45):b.quad([(x-.05,y0-.01,.44),(x+.05,y0-.01,.44),(x+.05,y0-.01,.54),(x-.05,y0-.01,.54)],Z('refl'))
        return b.build()
    # chassis
    for s in(1,-1):b.box(s*.22-.025,s*.22+.025,y0+.05,y1+.05,.44,.50,ST);b.box(s*.16-.02,s*.16+.02,y1+.0,.72,.34,.39,ST);b.tube([(s*.16,.70,.365),(s*.05,.86,.62)],.022,ST,q(10,4));b.tube([(s*.16,.04,.365),(s*.22,-.04,.47)],.024,ST,q(8,4))
    for i in range(q(5,2)):y=lerp(y0+.12,y1-.08,i/q(4,1));b.box(-W+.03,W-.03,y-.02,y+.02,.50,zb,ST)
    # rear axle, leaf springs, wheels
    b.tube([(-.42,ay,RR),(.42,ay,RR)],.028,ST,q(12,5));b.push(T3(.05,ay,RR));b.hull([(-.10,-.09,.09,.10,2),(0,-.11,.11,.13,2),(.10,-.09,.09,.10,2)],ST,n=q(20,6),k=q(3,1));b.pop()
    for s in(1,-1):
        for i in range(4 if L==2 else 0):l=.36-.07*i;b.tube([(s*.31,ay-l,.43-.02*i),(s*.31,ay,RR+.055+.0-.010*i+.0),(s*.31,ay+l,.43-.02*i)],.024,ST,q(6,4),flat=(.16,1),up=(1,0,0),k=q(5,2)) if L<2 or i<4 else None
        b.push(T3(s*.455,ay,RR));fatwheel(b,RR,.105,'alu',0);b.pop();b.push(T3(s*.455,ay,RR));fender(b,RR+.055,.150,8,172,'plastic',.03);b.pop()
        if L==2:
            for i in range(5):a=2*math.pi*i/5;b.tube([(s*.500,ay+.052*math.cos(a),RR+.052*math.sin(a)),(s*.512,ay+.052*math.cos(a),RR+.052*math.sin(a))],.008,Z('chrome'),6)
    # bed
    b.box(-W,W,y0,y1,zb,zb+.030,C);H=.40
    if not closed:
        for x in(-W,W-.03):
            b.box(x,x+.03,y0,y1,zb+.030,zb+.03+H,C)
            for i in range(q(6,3)):
                y=lerp(y0+.03,y1-.07,i/(q(6,3)-1));o=x-.018 if x<0 else x+.03;b.box(o,o+.018,y,y+.04,zb+.0,zb+.03+H,C)
        for y in(y0,y1-.03):b.box(-W+.03,W-.03,y,y+.03,zb+.030,zb+.03+H,C)
        for x in(-W-.005,W-.035):b.box(x,x+.04,y0-.004,y1+.004,zb+.03+H,zb+.05+H,C)
        for y in(y0-.004,y1-.036):b.box(-W+.035,W-.035,y,y+.04,zb+.03+H,zb+.05+H,C)
        if L==2:
            for s in(1,-1):
                b.box(s*(W+.010),s*(W+.0205),-1.18,-.14,zb+.10,zb+.36,C);label(b,sign,.145,T3(s*(W+.0217),-.60,zb+.225)@R3(90*s,'Z')@R3(90,'X'),Z('decal'))
                # recycling triangle: three bars
                for i in range(3):
                    b.push(T3(s*(W+.0212),-.60-.44*s,zb+.225)@R3(90*s,'Z')@R3(90,'X')@R3(120*i,'Z'));b.add([(-.062,-.048,0),(.040,-.048,0),(.052,-.026,0),(-.050,-.026,0)],[(0,1,2,3)],Z('decal'),False);b.pop()
            for s in(1,-1):b.tube([(s*(W-.05),y0-.012,zb+.20),(s*(W-.05),y0-.012,zb+.30)],.007,Z('chrome'),8);b.box(s*(W-.05)-.02,s*(W-.05)+.02,y0-.010,y0,zb+.18,zb+.32,ST)
    else:
        Hc=1.16;b.box(-W,W,y0,y1,zb+.030,zb+Hc,C)
        for x in(-W-.012,W-.012):
            for y in(y0-.012,y1-.012):b.box(x,x+.024,y,y+.024,zb+.0,zb+Hc,Z('alu'))
        for z in(zb,zb+Hc-.012):
            for x in(-W-.011,W-.011):b.box(x,x+.022,y0+.012,y1-.012,z,z+.022,Z('alu'))
            for y in(y0-.011,y1-.011):b.box(-W+.012,W-.012,y,y+.022,z,z+.022,Z('alu'))
        # rear double door, side hatch
        b.box(-.006,.006,y0-.004,y0,zb+.05,zb+Hc-.03,BL)
        for s in(1,-1):
            b.tube([(s*.05,y0-.022,zb+.10),(s*.05,y0-.022,zb+Hc-.10)],.009,Z('chrome'),q(8,3));b.box(s*.05-.02,s*.05+.02,y0-.035,y0,zb+.55,zb+.60,Z('chrome'))
            if L==2:
                for z in(.15,.60,1.0):b.box(s*(W-.03)-.018,s*(W-.03)+.018,y0-.018,y0,zb+z,zb+z+.07,Z('chrome'))
            label(b,sign,.20,T3(s*(W+.0012),-.66,zb+.68)@R3(90*s,'Z')@R3(90,'X'),Z('decal'));b.quad([(s*(W+.0010),-1.34,zb+.36),(s*(W+.0010),.02,zb+.36),(s*(W+.0010),.02,zb+.42),(s*(W+.0010),-1.34,zb+.42)][::s],Z('decal'))
    for s in(1,-1):b.box(s*.45-.06,s*.45+.06,y0-.025,y0-.0,.46,.53,Z('refl'));b.box(s*.33-.03,s*.33+.03,y0-.022,y0,.46,.53,Z('amber'))
    plate_no(b,y0-.03,.40,0)
    # battery case and seat, foot board
    b.box(-.19,.19,.11,.45,.39,.63,C);b.box(-.195,.195,.105,.455,.60,.625,BL);b.hull([(.10,.625,.690,.15,3),(.14,.625,.715,.195,3),(.38,.625,.710,.190,3),(.46,.625,.680,.12,3)],Z('saddle'),k=q(4,1),n=q(24,8))
    b.hull([(.125,.73,.89,.12,3),(.140,.71,.95,.17,3),(.172,.73,.94,.15,3)],Z('saddle'),k=q(3,1),n=q(24,8));b.box(-.03,.03,.118,.130,.60,.84,ST);b.box(-.17,.17,.45,.82,.390,.402,BL)
    if L==2:
        for i in range(8):b.box(-.16,.16,.48+i*.04,.492+i*.04,.402,.406,ST)
    # front fork, fender, bars, lamp, windshield
    o=V((0,.90,.90));hd=V((0,-.40,.92)).normalized();b.push(Matrix.Translation(o)@Matrix.Rotation(math.radians(-10),4,hd)@Matrix.Translation(-o))
    b.push(T3(0,fy,RF));fatwheel(b,RF,.095,'alu',5);fender(b,RF+.050,.145,20,175,col,.055);b.pop();T=lambda z:V((0,1.13-(z-.235)*.40/.92,z))
    for s in(1,-1):b.tube([(s*.075,fy,RF),T(.62)+V((s*.075,0,0))],.021,Z('chrome'),q(14,5));b.tube([T(.40)+V((s*.075,.0,0)),T(.72)+V((s*.075,0,0))],.026,ST,q(14,5))
    if L==2:
        for s in(1,-1):b.tube([T(.30+.10*i/60)+V((s*.075+.031*math.cos(i*.7),.031*math.sin(i*.7),0)) for i in range(61)],.004,Z('refl'),6)
    for z in(.70,.88):b.tube([T(z)+V((-.095,0,0)),T(z)+V((.095,0,0))],.022,ST,q(12,4))
    b.tube([T(.60),T(1.0)],.024,ST,q(12,5))
    lo=[]
    for z,w,d in((.60,.13,.07),(.75,.20,.09),(.95,.21,.10),(1.05,.17,.08)):
        n=q(12,4);y=T(z).y+.03;f=[(w*math.sin(math.radians(lerp(-90,90,i/n))),y+d*math.cos(math.radians(lerp(-90,90,i/n))),z) for i in range(n+1)];g=[(x*.95,y-.025,z) for x,y2,z in f[::-1]];lo.append([V(t) for t in (f+g)][::-1])
    b.loft(lo,C);l=T(.86)+V((0,.115,0));b.tube([l,l+V((0,.030,0)),l+V((0,.045,0))],[.068,.075,.070],Z('chrome'),q(28,8));b.tube([l+V((0,.043,0)),l+V((0,.056,0)),l+V((0,.060,0))],[.066,.045,.015],Z('lamp'),q(28,8))
    for s in(1,-1):b.tube([T(.80)+V((s*.17,.05,0)),T(.80)+V((s*.235,.06,0))],[.012,.022],Z('amber'),q(12,5))
    scooterbar(b,T(1.02),.36,.05,'plastic');b.pop();return b.build()
# ---------------------------------------------------------------- the fleet
CITY=dict();OLD=dict(R=.355,wb=1.15,tw=.040,cs=.47,ht=(.66,.84),clamp=.98,grip=1.06,seat=.90,sttop=.64)
MTB=dict(frame='mtb',R=.338,tw=.052,cs=.436,drop=.030,sta=73,hta=68,rake=.040,wb=1.09,ht=(.70,.83),clamp=.965,grip=1.005,seat=.90,sttop=.62,bar='flat',saddle='sport',guard=None,basket=None,rack=None,case=None,rc=.085,gear=6,brake='v',barm='plastic',stem='plastic',rim='plastic',spokes=32,knob=True,tr=.0185,susp=True,fork='plastic',lock='cable',lean=10,blackcrank=True)
SHARE=dict(frame='beam',R=.305,tw=.044,wb=1.05,cs=.44,drop=.030,ht=(.62,.78),clamp=.93,grip=1.06,seat=.86,sttop=.56,bar='riser',barm='plastic',stem='plastic',guard='plastic',basket='box',rack=None,case='full',casecol='plastic',rc=.075,rs=.034,lock='smart',tr=.020,rim='plastic',spoke='steel',spokes=28,scol='plastic',lean=7,hubm='steel',blackcrank=True,stand='side',cable=True)
F=dict(
 bike_city_blue=dict(col='blue',frame='mixte',basket='wire',text='FLYING',steer=-26,ang=-150),
 bike_city_navy=dict(col='navy',frame='double',basket='mesh',rack='plastic',steer=-32,lean=9,ang=70,casecol='alu'),
 bike_city_red=dict(col='red',frame='mixte',basket='white',steer=-15,ang=110,wall=None,casecol='red'),
 bike_city_turquoise=dict(col='turq',frame='double',basket='mesh',scol='tan',guard='white',casecol='white',R=.305,steer=-28,ang=40,wb=1.05),
 bike_stepthru_white=dict(col='white',frame='swan',basket='white',guard='white',casecol='white',R=.305,wb=1.05,steer=-20,ang=-60,rack='white',wall='cream',seat=.83),
 bike_stepthru_pink=dict(col='pink',frame='swan',basket='brown',scol='tan',guard='pink',casecol='pink',R=.305,wb=1.05,steer=-35,ang=160,seat=.82),
 bike_stepthru_purple=dict(col='purple',frame='swan',basket=None,rack='chrome',steer=-12,ang=15,seat=.84,pad=True),
 bike_commuter_black=dict(col='black',frame='diamond',bar='flat',barm='plastic',stem='plastic',basket='mesh',guard='plastic',rack='plastic',clamp=.95,grip=.985,seat=.89,sttop=.62,ht=(.62,.79),sta=72,steer=-22,ang=60,lock='cable',tr=.0170,stripe='decal'),
 bike_commuter_grey=dict(col='alu',frame='diamond',bar='flat',barm='plastic',stem='plastic',basket=None,guard='guard',rack='plastic',clamp=.95,grip=.985,seat=.90,sttop=.62,ht=(.62,.79),sta=72,steer=-10,ang=-20,gear=5,case=None,rs=.034,stripe='black'),
 bike_roadster_black=dict(OLD,col='black',frame='diamond',basket=None,guard='black',rack='steel',case='full',casecol='black',scol='tan',saddle='big',stand='double',steer=-8,rim='chrome',lamp=True,rc=.095,lock='ring',tr=.0155,wall=None,ang=30,rod=True,brake=None),
 bike_mtb_black=dict(MTB,col='black',text='MOUNTAIN',textc='mt',steer=-30,ang=20),
 bike_mtb_blue=dict(MTB,col='white',fork='white',text='SPORT 27',textc='hb',steer=-14,ang=95,stripe='hb'),
 bike_mtb_red=dict(MTB,col='red',text='ALLOY',steer=-38,ang=-40,guard='plastic',lean=9),
 bike_road_white=dict(col='white',frame='diamond',bar='drop',R=.338,tw=.026,wb=.99,cs=.415,drop=.070,sta=73.5,hta=72.5,rake=.045,ht=(.70,.82),clamp=.90,grip=.90,seat=.95,sttop=.74,saddle='sport',guard=None,basket=None,rack=None,case=None,gear=7,rs=.030,rc=.100,rim='plastic',depth=.030,spokes=24,barm='plastic',stem='plastic',lock='cable',lean=10,steer=-8,ang=5,bell=False,tr=.0165,fork='plastic',text='ROAD',textc='red'),
 bike_folding_orange=dict(col='orange',frame='fold',R=.255,tw=.042,wb=1.00,cs=.41,drop=-.030,ht=(.52,.66),clamp=.955,grip=.965,seat=.88,sttop=.50,sta=71,hta=71,rake=.030,bar='flat',barm='plastic',stem='alu',basket=None,guard='plastic',rack='plastic',rc=.095,rs=.030,lean=8,steer=-16,tr=.0185,spokes=28,brake='v',ang=80,gear=6,case=None),
 bike_meituan_yellow=dict(SHARE,col='mt',stem='mt',text='美团',textc='plastic',steer=-18,ang=30),
 bike_hello_blue=dict(SHARE,col='hb',text='哈啰',steer=-25,ang=120,rim='alu',spoke='alu',guard='white',casecol='white'),
 bike_qingju_green=dict(SHARE,col='qj',stem='qj',text='青桔',steer=-12,ang=-70,guard='qj',casecol='qj'))
RIDDEN=dict(stand=None,lean=0,steer=0,seat=.92,grip=1.024,bar='swept',clamp=.95,sta=72,sweep=.054,ang=0,lock='ring')
ASSETS={n:(lambda lod,n=n,k=k:bicycle(n,lod,**k)) for n,k in F.items()}
ASSETS.update(
 bike_moped_cream=lambda l:moped_retro('bike_moped_cream',l),
 bike_moped_navy=lambda l:moped_retro('bike_moped_navy',l,'navy','plastic','saddle',False,steer=-10),
 bike_moped_black=lambda l:moped_modern('bike_moped_black',l),
 bike_moped_white=lambda l:moped_modern('bike_moped_white',l,'white','gloss',False,-14),
 bike_trike_blue=lambda l:trike('bike_trike_blue',l),
 bike_trike_red=lambda l:trike('bike_trike_red',l,'jdred',True,'校园快递'),
 bike_ridden_a=lambda l:bicycle('bike_ridden_a',l,**{**F['bike_city_blue'],'text':None,'basket':'mesh',**RIDDEN}),
 bike_ridden_b=lambda l:bicycle('bike_ridden_b',l,**{**F['bike_commuter_black'],**RIDDEN}))
MIX=dict(bike_city_blue=.13,bike_city_navy=.12,bike_city_red=.08,bike_city_turquoise=.04,bike_stepthru_white=.05,bike_stepthru_pink=.03,bike_stepthru_purple=.03,bike_commuter_black=.12,bike_commuter_grey=.05,bike_roadster_black=.02,bike_mtb_black=.09,bike_mtb_blue=.05,bike_mtb_red=.03,bike_road_white=.02,bike_folding_orange=.02,bike_meituan_yellow=.02,bike_hello_blue=.01,bike_qingju_green=.01,bike_moped_cream=.02,bike_moped_navy=.02,bike_moped_black=.03,bike_moped_white=.01)
import os
def lineup(names,lod,dx=2.,x0=0):
    O=[]
    for i,n in enumerate(names):o=ASSETS[n](lod);o.location.x=x0+i*dx;t=sum(len(p.vertices)-2 for p in o.data.polygons);print('ASSET',n,'lod',lod,'faces',len(o.data.polygons),'tris',t,'mats',len(o.data.materials),flush=True);O.append(o)
    return O
def build():
    L=os.environ.get('BK');return lineup(L.split(',') if L else list(ASSETS),int(os.environ.get('LOD',2)),float(os.environ.get('DX',2)))
def row():
    """a 60-bike test row at pitch .45 (LOD from the environment)"""
    r=random.Random(3);N=list(MIX);lod=int(os.environ.get('LOD',0));C={n:ASSETS[n](lod) for n in N}
    for i in range(60):
        n=r.choices(N,list(MIX.values()))[0];o=C[n].copy();bpy.context.collection.objects.link(o);o.location=(i*.47+r.uniform(-.08,.08),r.uniform(-.2,.2),0);o.rotation_euler.z=math.radians(180-15+r.uniform(-8,8))
    for o in C.values():o.location=(0,-500,0)
def lib14():
    """the ivy-wall row of ref/lib14.jpg, seen from behind"""
    r=random.Random(7);x=0
    for n in('bike_stepthru_purple','bike_city_red','bike_commuter_black','bike_mtb_black','bike_folding_orange','bike_stepthru_white','bike_city_red','bike_stepthru_pink','bike_city_red','bike_city_blue','bike_stepthru_turq','bike_city_navy','bike_city_blue'):
        if n not in ASSETS:continue
        o=ASSETS[n](int(os.environ.get('LOD',2)));o.location=(x,r.uniform(-.15,.15),0);o.rotation_euler.z=math.radians(-15+r.uniform(-8,8));x+=.47+r.uniform(-.05,.25)
def check():
    """rays from outside: share of hits that see a back face, per asset and level"""
    from mathutils.bvhtree import BVHTree
    r=random.Random(1)
    for n in (os.environ.get('BK').split(',') if os.environ.get('BK') else ASSETS):
        for lod in(2,1,0):
            o=ASSETS[n](lod);me=o.data;T=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices for p in me.polygons]);bad={};h=0;lo=[min(v.co[i] for v in me.vertices) for i in range(3)];hi=[max(v.co[i] for v in me.vertices) for i in range(3)]
            for _ in range(6000):
                t=V((r.uniform(lo[0],hi[0]),r.uniform(lo[1],hi[1]),r.uniform(lo[2],hi[2])));d=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized();q,nn,i,_d=T.ray_cast(t-d*6,d)
                if q is None:continue
                h+=1
                if nn.dot(d)>1e-4:k=me.materials[me.polygons[i].material_index].name[5:];bad[k]=bad.get(k,0)+1
            print('CHECK',n,lod,'tris',sum(len(p.vertices)-2 for p in me.polygons),'mats',len(me.materials),'back',f'{100*sum(bad.values())/max(1,h):.1f}%',dict(sorted(bad.items(),key=lambda a:-a[1])[:4]),'size',[round(hi[i]-lo[i],2) for i in range(3)],flush=True);bpy.data.objects.remove(o)
def _ride():
    out={}
    for n,k in(('bike_ridden_a',{**DEF,**F['bike_city_blue'],**RIDDEN}),('bike_ridden_b',{**DEF,**F['bike_commuter_black'],**RIDDEN})):
        A=anchors(k);s=A['seat'](.92);G={};bars(K('x',1),{**k,'bell':False},A,G);g=(G['grip'][0][0]+G['grip'][0][1])/2;out[n]=dict(grip=(round(abs(g.x),3),round(-g.y,3),round(g.z,3)),bb=(0,round(-A['bb'].y,3),round(A['bb'].z,3)),saddle=(0,round(-s.y+.012,3),.92),crank=.168,pedal_x=.125,wheel_r=k['R'],wheelbase=k['wb'])
    return out
RIDE=_ride()
