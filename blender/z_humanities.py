"""Zone "humanities": 新清华学堂 group (drum, 校史馆, 蒙民伟音乐厅, raised plaza), 人文社科图书馆 (Botta), 蒙民伟人文楼, 新土木馆, 何善衡馆, 焊接馆.
Every landmark is written in WORLD coordinates (see W), each in a small frame laid along its own walls. Heights are above z=0 (street); the plaza of the 新清华学堂 group is a deck at Zp.
Evidence: research/bld_center.md, ref/bld_center, ref/z_humanities (校史馆 fronts, finished 新土木馆, four library photos the research did not have)."""
from zkit import *
import glob
def _f(n,d='/System/Library/Fonts/Supplemental/Songti.ttc'):
    g=glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/'+n);return g[0] if g else d
XING=_f('Xingkai.ttc');LI=_f('Libian.ttc')
PLAIN.update(zh_slab=((.395,.385,.33),.78,0),zh_slab2=((.355,.347,.298),.78,0),zh_slab3=((.42,.405,.345),.78,0),zh_pinks=((.39,.245,.185),.78,0),zh_granite=((.185,.185,.175),.75,0),zh_railw=((.40,.35,.29),.5,.1))   # the export reads the colours at import
PLAIN.update(zh_t0=((.205,.052,.029),.62,0),zh_t1=((.189,.047,.026),.62,0),zh_t2=((.220,.058,.033),.62,0),zh_tj=((.075,.022,.015),.8,0),
  zh_l0=((.258,.188,.155),.72,0),zh_l1=((.229,.163,.133),.72,0),zh_l2=((.286,.212,.177),.72,0),zh_l3=((.243,.178,.150),.72,0),zh_lj=((.095,.066,.055),.85,0),
  zh_r0=((.385,.300,.232),.7,0),zh_r1=((.345,.262,.200),.7,0),zh_r2=((.425,.338,.266),.7,0),zh_r3=((.365,.272,.212),.7,0),zh_rj=((.15,.112,.088),.85,0),
  zh_fin=((.255,.085,.027),.5,0),zh_brass=((.255,.185,.082),.42,.6),zh_brass_d=((.125,.088,.045),.45,.5),zh_gold=((.62,.46,.16),.4,.3),zh_dg=((.013,.030,.027),.05,0),zh_steel=((.055,.060,.064),.45,.4),zh_dgrey=((.125,.130,.132),.8,0),zh_lamp=((.33,.50,.45),.12,0),
  zh_step=((.30,.232,.195),.8,0),zh_step2=((.205,.145,.122),.85,0),zh_cream=((.56,.475,.365),.75,0),zh_cream2=((.47,.41,.335),.75,0),zh_pinkg=((.50,.29,.215),.75,0),zh_brown=((.22,.145,.115),.85,0),
  zh_olive=((.118,.116,.072),.5,0),zh_conc=((.42,.415,.395),.8,0),zh_beige=((.44,.41,.34),.85,0),zh_white=((.50,.487,.448),.85,0),zh_pink=((.36,.255,.215),.9,0),zh_red=((.21,.052,.032),.6,0),zh_grey=((.27,.265,.25),.8,0),zh_pebble=((.33,.275,.205),.95,0),zh_pebd=((.25,.235,.205),.9,0),
  zh_roof=((.50,.46,.38),.9,0),zh_glassd=((.020,.027,.028),.06,0),zh_blackst=((.045,.048,.05),.3,0),zh_soff=((.10,.10,.10),.7,0),zh_led=((.75,.03,.02),.5,0))
# ------------------------------------------------------------------ cladding: courses (T,L) or upright panels (R) cut into every flat face, joints are real gaps of a darker material, nothing overlaps
K=dict(T=dict(h=.45,L=2.7,j=.02,t=('zh_t0','zh_t1','zh_t0','zh_t2'),m='zh_tj',up=0,sub=0),L=dict(h=.36,L=.95,j=.016,t=('zh_l0','zh_l1','zh_l2','zh_l3','zh_l0'),m='zh_lj',up=0,sub=1),
  R=dict(h=.62,L=1.9,j=.014,t=('zh_r0','zh_r1','zh_r2','zh_r3','zh_r0'),m='zh_rj',up=1,sub=1),C=dict(h=1.2,L=2.4,j=.012,t=('zh_conc','zh_conc'),m='zh_grey',up=0,sub=1))
def _h(a,b,n):
    v=(int(a)*374761393+int(b)*668265263)&0xffffffff;v=((v^(v>>13))*1274126177)&0xffffffff;v=((v^(v>>16))*2246822519)&0xffffffff;return (v^(v>>13))%n
def cla(b,pts,k,lv=None):
    """flat convex face with cladding k; plain material names pass straight through"""
    c=K.get(k);lv=LV if lv is None else lv
    if not c:b.face(pts,k);return
    if lv<1:b.face(pts,c['t'][0]);return
    p=[V(q) for q in pts];n=V((0,0,0))
    for i in range(len(p)):
        u,v=p[i],p[(i+1)%len(p)];n+=V(((u.y-v.y)*(u.z+v.z),(u.z-v.z)*(u.x+v.x),(u.x-v.x)*(u.y+v.y)))
    if n.length<1e-9:return
    n.normalize()
    if abs(n.z)>.93:b.face(pts,c['t'][0]);return
    t=V((-n.y,n.x,0)).normalized();d=n.cross(t);d=d/d.z;p0=p[0];u0=p0.dot(t);bk=lambda q:[p0+t*(u-u0)+d*(z-p0.z) for u,z in q]
    q=[(v.dot(t),v.z) for v in p];up=c['up'];A=0 if up else 1;H=c['h'];j=c['j'];lo=min(v[A] for v in q);hi=max(v[A] for v in q);ax=(1,0) if up else (0,1);cx=(0,1) if up else (1,0)
    band=lambda q,e,a,z:(lambda r:clip(r,(-e[0],-e[1],z)) if r else r)(clip(q,(e[0],e[1],-a)))
    for i in range(math.floor(lo/H+1e-6),math.ceil(hi/H-1e-6)):
        a=i*H;g=band(q,ax,a,a+j)
        if g:b.face(bk(g),c['m'])
        g=band(q,ax,a+j,a+H)
        if not g:continue
        if lv<2 or (not c['sub'] and _h(i,7,3)==0):b.face(bk(g),c['t'][_h(i,3,len(c['t']))]);continue
        ph=(i%2)*.5 if not up else _h(i,5,100)/100;L=c['L'];l0=min(v[1-A] for v in g);l1=max(v[1-A] for v in g)
        for m in range(math.floor((l0/L)-ph+1e-6),math.ceil(l1/L-ph-1e-6)):
            s=(m+ph)*L
            if c['sub']:
                r=band(g,cx,s,s+j)
                if r:b.face(bk(r),c['m'])
                r=band(g,cx,s+j,s+L)
            else:r=band(g,cx,s,s+L)
            if r:b.face(bk(r),c['t'][_h(i*31+m,m+i,len(c['t']))])
def wal(b,k,x0,x1,z0,z1,ops=(),y=0,lv=None):
    """wall in the plane y (front -y) with rectangular openings (x0,x1,z0,z1)"""
    ops=[(max(a,x0),min(c,x1),max(e,z0),min(g,z1)) for a,c,e,g in ops];ops=[o for o in ops if o[1]-o[0]>1e-4 and o[3]-o[2]>1e-4];X=sorted({x0,x1,*[o[0] for o in ops],*[o[1] for o in ops]});R_=[]
    for a,c in zip(X,X[1:]):
        if c-a<1e-5:continue
        g=sorted((o[2],o[3]) for o in ops if o[0]<(a+c)/2<o[1]);z=z0;s=[]
        for e,f in g:
            if e>z+1e-5:s.append((z,e))
            z=max(z,f)
        if z<z1-1e-5:s.append((z,z1))
        if R_ and R_[-1][2]==s:R_[-1][1]=c
        else:R_.append([a,c,s])
    for a,c,s in R_:
        for e,f in s:cla(b,[(a,y,e),(c,y,e),(c,y,f),(a,y,f)],k,lv)
def rev(b,x0,x1,z0,z1,y0,y1,m,sk='',lv=None):
    """reveals of a rectangular opening from the front y0 back to y1"""
    if 'l' not in sk:cla(b,[(x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)],m,lv)
    if 'r' not in sk:cla(b,[(x1,y1,z0),(x1,y0,z0),(x1,y0,z1),(x1,y1,z1)],m,lv)
    m=K[m]['t'][0] if m in K else m
    if 't' not in sk:b.face([(x0,y0,z1),(x0,y1,z1),(x1,y1,z1),(x1,y0,z1)],m)
    if 'b' not in sk:b.face([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],m)
def gl(b,x0,x1,z0,z1,y,nx=1,nz=1,g='glass_b',fr='alu_dark',t=.06,d=.08,zs=None):
    """dark glazing at depth y with mullions; zs: explicit transom heights"""
    b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],g)
    if LV<0:return
    X=[x0+(x1-x0)*i/nx for i in range(nx+1)];Z=zs or [z0+(z1-z0)*i/nz for i in range(nz+1)]
    if LV>1:
        for x in X:b.box(max(x0,x-t/2),min(x1,x+t/2),y-d,y,z0,z1,fr,'nbt')
        for z in Z:b.box(x0,x1,y-d*.75,y,max(z0,z-t/2),min(z1,z+t/2),fr,'nwe')
    else:
        for x in X:b.face([(max(x0,x-t/2),y-.03,z0),(min(x1,x+t/2),y-.03,z0),(min(x1,x+t/2),y-.03,z1),(max(x0,x-t/2),y-.03,z1)],fr)
        for z in Z:b.face([(x0,y-.034,max(z0,z-t/2)),(x1,y-.034,max(z0,z-t/2)),(x1,y-.034,min(z1,z+t/2)),(x0,y-.034,min(z1,z+t/2))],fr)
def cl(b,k,x0,x1,y0,y1,z0,z1,skip='',lv=None):
    """clad box"""
    for s,p,q in(('s',(x0,y0),(x1,y0)),('e',(x1,y0),(x1,y1)),('n',(x1,y1),(x0,y1)),('w',(x0,y1),(x0,y0))):
        if s not in skip:cla(b,[(*p,z0),(*q,z0),(*q,z1),(*p,z1)],k,lv)
    m=K[k]['t'][0] if k in K else k
    if 't' not in skip:b.face([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],m)
    if 'b' not in skip:b.face([(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)],m)
def rf(b,q,z,m='zh_roof',ph=.7,cm='zh_t1',holes=()):
    """flat roof behind a parapet whose walls end at z"""
    if LV<0:b.fill([(x,y,z) for x,y in q],m,holes and [[(x,y,z) for x,y in h] for h in holes]);return
    b.sweep(q,[(0,z),(.04,z+.01),(.04,z+.06),(-.32,z+.07),(-.32,z-ph)],cm,True);b.fill([(x,y,z-ph) for x,y in q],m,holes and [[(x,y,z-ph) for x,y in h] for h in holes])
def rail(b,p,h=1.05,m='steel',glass=False,posts=1.6,r=.025):
    """handrail along 3-D points p"""
    if LV<0:return
    for a,c in zip(p,p[1:]):
        a,c=V(a),V(c);L=(c-a).length;n=max(1,round(L/posts));up=V((0,0,h));t=(c-a).normalized();s=V((t.y,-t.x,0)).normalized()*.012
        b.tube(a+up,c+up,r,m,6 if LV>1 else 4)
        if LV>0:b.tube(a+up*.12,c+up*.12,r*.6,m,4)
        for i in range(n+1):q=a+(c-a)*i/n;b.tube(q,q+up,r*.8,m,5 if LV>1 else 3)
        if glass:
            f=[a+up*.16,c+up*.16,c+up*.86,a+up*.86];b.face([q+s for q in f],'zh_lamp');b.face([q-s for q in f][::-1],'zh_lamp')
        elif LV>1:b.tube(a+up*.55,c+up*.55,r*.6,m,4)
def vtext(b,s,xc,z,h,m,font=XING,dep=.07,sp=1.12,y=0):
    """letters one under another, first one at the top (z = top)"""
    if LV<0:return
    for i,ch in enumerate(s):text(b,ch,xc,y,z-h*sp*(i+1),h,m,font,dep)
def htext(b,s,xc,z,h,m,font=XING,dep=.07,y=0,sp=1.15):
    if LV>=0:text(b,s,xc,y,z,h,m,font,dep,sp)
class W:
    """with W(s) as b: the builder takes world coordinates"""
    def __init__(w,s):w.s=s
    def __enter__(w):s=w.s;s.b.push(Matrix.Rotation(-math.radians(s.A),4,'Z')@Matrix.Translation((-s.cx,-s.cy,0)));return s.b
    def __exit__(w,*a):w.s.b.pop()
def plant(b,rg,x0,x1,y0,y1,z,n):
    """air handling plant on a roof: rows of condensers, ducts, pipes"""
    if LV<0:return
    for _ in range(n):
        x,y=rg.uniform(x0+1.5,x1-1.5),rg.uniform(y0+1.2,y1-1.2);t=rg.random()
        if t<.45:
            for i in range(rg.randint(2,4)):b.box(x+i*1.15-.5,x+i*1.15+.5,y-.4,y+.4,z,z+1.5,'acbox','b');b.lathe([(.34,z+1.51),(0,z+1.51)],'grille',8,x+i*1.15,y)
        elif t<.7:b.box(x-2,x+2,y-.35,y+.35,z,z+1,'steel','b')
        elif t<.85:b.box(x-.35,x+.35,y-2.2,y+2.2,z,z+1,'steel','b')
        else:b.box(x-1,x+1,y-1,y+1,z,z+1.6,'zh_beige','b')
# ================================================================== 新清华学堂 group
Zp=2.7;GA=3.6;GC=(429.5,-235.0)          # plaza level, grid angle, drum centre
def G(b):return b.at(GC[0],GC[1],0,GA)
def toG(x,y):c,s=math.cos(math.radians(GA)),math.sin(math.radians(GA));x-=GC[0];y-=GC[1];return x*c+y*s,-x*s+y*c
DL=5.25                                   # degrees per diamond window
def xuetang(s):
    with W(s) as w:
        b=G(w)
        P=lambda a,r,z:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),z)
        z1,z15,z2,z3,z4,zm,zt,zs,zc=[Zp+q for q in(3.3,3.85,5.1,7.45,9.55,12.1,14.45,15.15,17.7)]
        rb,rt=32.35,34.05;h=DL/2;hw=math.degrees(.80/34);cc=K['T']['t'];tri=lambda p,m='T':cla(b,p,m)
        def period(c,door):
            j0=round((c-180)/DL)*2
            for e in(-1,1):
                # pleats beside the diamond window: e=+1 to the right (seen from outside)
                T0=P(c,rt+.05,zs);T=P(c,rt,zt);S_=P(c+e*hw,33.86,zm);Bt=P(c,33.45,z4);M=P(c+e*h,rt+.74,zs);A=P(c+e*h,33.55,z4+.12)
                for f in((T,S_,M),(T,M,T0),(S_,A,M),(Bt,A,S_)):tri(f if e>0 else f[::-1])
                # sloping cap back to the crown ring, then the crown
                r1=32.85;N0,N1=P(c,r1,zs+.42),P(c+e*h,r1,zs+.42)
                for f in((T0,M,N1),(T0,N1,N0)):b.face(f if e>0 else f[::-1],'zh_t2')
                f=[N0,N1,P(c+e*h,r1-.12,zc),P(c,r1-.12,zc)];tri(f if e>0 else f[::-1])
                f=[P(c,r1-.12,zc),P(c+e*h,r1-.12,zc),P(c+e*h,r1-.55,zc),P(c,r1-.55,zc)];b.face(f if e>0 else f[::-1],'zh_t2')
                if LV>=0:f=[P(c,r1-.55,zc-.5),P(c+e*h,r1-.55,zc-.5),P(c+e*h,r1-.55,zc),P(c,r1-.55,zc)];b.face(f[::-1] if e>0 else f,'zh_t1')
            # diamond window, set back a little behind a dark frame
            D=[P(c,33.45,z4),P(c+hw,33.86,zm),P(c,rt,zt),P(c-hw,33.86,zm)];b.face(D,'zh_glassd' if LV<0 else 'alu_dark')
            if LV>=0:
                C=sum((V(q) for q in D),V())/4;I=[C+(V(q)-C)*.90+V(P(c,.02,0)) for q in D];b.face(I,'zh_dg' if (j0//2)%4 else 'zh_glassd')
                bar=lambda p,q,t:b.face([p+t,p-t,q-t,q+t],'alu_dark') if LV>0 else None
                o=V(P(c,.035,0))
                for u,t in((.23,.03),(.5,.055),(.74,.03)):
                    y=I[0].lerp(I[2],u);k=(1-abs(2*u-1));a_=y.lerp(y+(I[3]-I[1])/2,k);d_=y.lerp(y+(I[1]-I[3])/2,k);q=V((0,0,t));b.face([a_-q+o,d_-q+o,d_+q+o,a_+q+o],'alu_dark') if LV>0 else None
                    if LV>1 and u==.23:
                        for v in(.09,.15,.29,.36):
                            y=I[0].lerp(I[2],v);k=2*v;a_=y+(I[3]-I[1])/2*k;d_=y+(I[1]-I[3])/2*k;b.face([a_-q*.5+o,d_-q*.5+o,d_+q*.5+o,a_+q*.5+o],'alu_grey')
                if LV>0:
                    q=V(P(c+90,.028,0));b.face([I[0].lerp(I[2],.5)-q+o,I[0].lerp(I[2],.5)+q+o,I[2]+o-V((0,0,.5))+q,I[2]+o-V((0,0,.5))-q],'alu_dark')
            for j in(0,1): # two teeth of the ribbon under every diamond, 2.6 degrees each, tips under the diamond axis and half way
                a=c+h*(j-1)+h/1  # tooth axis: c, c+h
                a=c+h*j;a0,a1=a-h/2,a+h/2;r2,r3,r4=32.55,33.0,33.5;rB=33.32;zB=(z3+z4)/2+.1
                # band above the ribbon: faint rhombus folds
                X0,X1=P(a-h/2,rB,zB),P(a+h/2,rB,zB);Q3,Q4=P(a,r3,z3),P(a,33.45 if j==0 else 33.55,z4 if j==0 else z4+.12)
                Y4=P(a+h,33.55 if j==0 else 33.45,z4+.12 if j==0 else z4);Y3=P(a+h,r3,z3)
                for f in((Q3,X1,Q4,X0),(Q3,Y3,X1),(X1,Y4,Q4)):
                    if len(f)==4:tri((Q3,X1,X0));tri((X0,X1,Q4))
                    else:tri(f)
                # glass V between the red upright teeth
                g=h*.455;U0,U1,Bt=P(a-g,r3,z3),P(a+g,r3,z3),P(a,r2,z2);ins=lambda p,k:V(p)-V(P(a,k,0))
                if LV<0:b.face([Bt,U1,U0],'glass_b')
                else:
                    i0,i1,i2=ins(U0,.22),ins(U1,.22),ins(Bt,.12);b.face([i2,i1,i0],'glass_b')
                    for p,q,pi,qi in((Bt,U1,i2,i1),(U1,U0,i1,i0),(U0,Bt,i0,i2)):b.face([p,pi,qi,q][::-1],'alu_dark')
                    if LV>0:
                        up=(i0+i1)/2;ou=V(P(a,.03,0));tq=V(P(a+90,.022,0))
                        for sg in(-1,1):p=i2.lerp(i0 if sg<0 else i1,.62);q=(i0 if sg<0 else i1).lerp(up,.45);b.face([p-tq+ou,p+tq+ou,q+tq+ou,q-tq+ou],'alu_dark')
                        for v,t in((.3,.03),(.4,.02),(.2,.02)):p,q=i2.lerp(i0,v)+ou,i2.lerp(i1,v)+ou;k=V((0,0,t));b.face([p-k,q-k,q+k,p+k],'alu_grey')
                Bn=P(a+h,r2,z2);tri((Bt,Bn,P(a+h-g,r3,z3),U1)) if LV<1 else (tri((Bt,Bn,U1)),tri((Bn,P(a+h-g,r3,z3),U1)))
                f=[U1,P(a+h-g,r3,z3),P(a+h,r3,z3),P(a,r3,z3)]
                # folded zigzag below the ribbon
                D0,D1=P(a-h/2,rb-.12,z15),P(a+h/2,rb-.12,z15);tri((D0,D1,Bt));tri((D1,Bn,Bt))
                # ground floor: door windows in pairs, every third bay blank
                jj=j0+j;k=(jj)%3;w0,w1=P(a-h/2,rb-.12,0),P(a+h/2,rb-.12,0);L=math.dist(w0,w1);inp=abs(a-180)<15.9
                with b.at(w0[0],w0[1],0,math.degrees(math.atan2(w1[1]-w0[1],w1[0]-w0[0]))):
                    o=[(L/2-.52,L/2+.52,Zp,z1)] if k in(0,1) and not inp and door else []
                    wal(b,'T',0,L,0,z15,o)
                    if o:
                        x0,x1,e,g_=o[0];rev(b,x0,x1,e,g_,0,.42,'T');gl(b,x0,x1,e,g_,.42,1,1,'zh_glassd',zs=[e+.05,e+2.25,g_-.03])
        for k in range(-16,20):period(180+k*DL,True)
        a=180-16.5*DL;b.face([P(a,*q) for q in((31.5,0),(rb-.12,0),(rb-.12,z15),(32.55,z2),(33.0,z3),(33.55,z4+.12),(rt+.74,zs),(32.85,zs+.42),(32.73,zc),(31.5,zc))],'zh_t1')
        # flat roof of the ring, the raised auditorium roof behind its white parapet
        A0,A1=180-16.5*DL,180+19.5*DL;arc=[P(A0+(A1-A0)*i/36,32.3,0)[:2] for i in range(37)];q=arc+[(20,-26),(20,24)];zr=zc-.5
        b.fill([(x,y,zr) for x,y in q],'zh_roof')
        for p,k in((q[36],q[37]),(q[37],q[38]),(q[38],q[0])):b.face([(*p,zr-1.6),(*k,zr-1.6),(*k,zr),(*p,zr)],'zh_t1');b.face([(*k,zr-1.6),(*p,zr-1.6),(*p,zr),(*k,zr)],'zh_t1')
        q=[(-13.5+13.5-13.5*math.sin(t)*1.45+0,17*math.cos(t)) for t in [math.pi*i/12 for i in range(13)]]+[(18.4,-17),(18.4,17)];b.prism(q,zr,zr+3,'zh_white',True,False,'zh_grey')
        # ---- stage house and wings (east side, services): sheer terracotta
        portal(b,rb)
        H=20.7
        def m(x0,x1,y0,y1,z1,skip='',ops={}):
            for sd,p,q in(('s',(x0,y0),(x1,y0)),('e',(x1,y0),(x1,y1)),('n',(x1,y1),(x0,y1)),('w',(x0,y1),(x0,y0))):
                if sd in skip:
                    if sd!='w':
                        with edge(b,p,q):wal(b,'T',0,math.dist(p,q),15.0,z1)
                    continue
                with edge(b,p,q):
                    L=math.dist(p,q);o=ops.get(sd,[]);wal(b,'T',0,L,0,z1,o)
                    for x,xx,e,g in o:rev(b,x,xx,e,g,0,.35,'T');gl(b,x,xx,e,g,.35,max(1,round((xx-x)/1.3)),max(1,round((g-e)/2.2)),'glass_b')
            rf(b,R(x0,x1,y0,y1),z1)
        slot=[(a,a+1.0,Zp+4.2,17.6) for a in(8,12,16,20,24)]
        m(4.6,39.2,-38.2,-15,H,'n',{'s':slot+[(28.2,30.6,0,2.6)],'w':[]})
        m(39.2,51.2,-26.4,35,17.5,'w',{'e':[(4+i*6.5,5.8+i*6.5,8.2,12.2) for i in range(9)]+[(6,10,0,3.4),(24,28.5,0,4.2),(44,47,0,3)],'s':[(5,6.2,4,14)]})
        m(-2.3,39.2,15,33.4,19.2,'es',{'n':[(8+i*5.2,9.2+i*5.2,9,15.5) for i in range(5)]})
        with edge(b,(39.2,35),(39.2,33.4)):wal(b,'T',0,1.6,0,17.5)
        for z0,z1_,k in((H-.5,27.2,'T'),):cl(b,k,18.4,40.6,-17.4,16,z0-4,z1_,'b');
        if LV>=0:
            for i in range(11):y=-16.6+i*3.15;b.box(18.9,40.1,y-.13,y+.13,27.2,27.65,'white','b')
            for x,y in((43,28.5),(43,22)):b.box(x,x+6,y,y+5.4,16.8,19.6,'zh_t1','b');b.lathe([(1.9,19.61),(0,19.61)],'grille',16,x+3,y+2.7)
            for x,y in((44,0),(45,-8),(43.5,8)):b.box(x,x+1.4,y,y+1.1,16.8,18.1,'acbox','b')
        b.pop()
def portal(b,rb):
    """stepped brass portal on the plaza axis (west tip of the drum) with the inner bronze door box and the name standing on it"""
    with b.at(-rb,0,Zp,-90):
        S=[(8.9,4.95,8.35,4.55,-2.7),(8.35,4.55,7.95,4.25,-2.3),(7.95,4.25,7.55,3.98,-1.9)]
        for i,(w0,t0,w1,t1,y) in enumerate(S):
            b.xz([(-w0,0),(-w1,0),(-w1,t1),(w1,t1),(w1,0),(w0,0),(w0,t0),(-w0,t0)],y,1.75 if i==0 else -.42,'zh_brass')
        for e in(-1,1): # darker panelled cheeks
            x=e*8.905;f=[(x,-2.66,0),(x,1.7,0),(x,1.7,4.92),(x,-2.66,4.92)];b.face(f if e>0 else f[::-1],'zh_brass_d')
            if LV>0:
                for z in(1.25,2.5,3.7):f=[(x+e*.004,-2.66,z),(x+e*.004,1.7,z),(x+e*.004,1.7,z+.02),(x+e*.004,-2.66,z+.02)];b.face(f if e>0 else f[::-1],'zh_tj')
        if LV>0:
            for i in range(1,12):x=-8.9+17.8*i/12;b.face([(x-.008,-2.704,4.56),(x+.008,-2.704,4.56),(x+.008,-2.704,4.94),(x-.008,-2.704,4.94)],'zh_brass_d')
        gl(b,-7.55,7.55,0,3.98,-.42,10,1,'zh_glassd','zh_brass_d',zs=[.03,2.6,3.95])
        
        # inner box: four piers, lintel, three glazed bays
        yf=-3.15;X=[-6.75,-2.95,2.35,6.15] ;X=[-6.75,-2.75,2.15,6.15]
        for x in X:b.box(x,x+.6,yf,-.45,0,3.0,'zh_brass_d','btn')
        b.box(-6.85,6.85,yf-.1,-.45,2.95,3.38,'zh_brass_d','n');b.box(-6.95,6.95,yf-.18,-.45,3.38,3.46,'zh_brass','n')
        for a,c,n in((-6.15,-2.75,4),(-2.15,2.15,6),(2.75,6.15,4)):
            y=-1.5;b.face([(a,y,0),(c,y,0),(c,y,2.95),(a,y,2.95)],'zh_glassd');b.box(a,c,y-.1,y,2.45,2.62,'zh_brass','n');b.box(a,c,y-.1,y,2.85,2.95,'zh_brass','n')
            if LV<0:continue
            for i in range(n+1):x=a+(c-a)*i/n;b.box(max(a,x-.075),min(c,x+.075),y-.09,y,0,2.5,'zh_brass','nbt')
            for i in range(n):
                p,q=a+(c-a)*i/n+.075,a+(c-a)*(i+1)/n-.075;b.box(p,q,y-.06,y,0,.22,'zh_brass','nb')
                if LV>0 and (n==4 or 0<i<5):x=q-.06 if (i%2==0)==(n==4) else p+.06;b.tube((x,y-.16,.55),(x,y-.16,2.1),.035,'zh_brass',6)
        htext(b,'新清華學堂',0,3.5,.78,'zh_gold',XING,.09,-2.95)
def jiaoxiao_louvre(b,x0,x1,z0,z1,y=0,ret=None):
    """red slats in front of dark glazing"""
    if LV<0:b.face([(x0,y+.2,z0),(x1,y+.2,z0),(x1,y+.2,z1),(x0,y+.2,z1)],'zh_tj');return
    b.face([(x0,y+.75,z0),(x1,y+.75,z0),(x1,y+.75,z1),(x0,y+.75,z1)],'glass_b');n=round((z1-z0)/.245)
    for i in range(n):
        z=z0+(z1-z0)*(i+.45)/n
        if LV>0:b.box(x0,x1,y-.02,y+.16,z,z+.085,'zh_t1','we' if x1-x0>9 else '')
        else:b.face([(x0,y,z),(x1,y,z),(x1,y,z+.1),(x0,y,z+.1)],'zh_t1')
    m=max(1,round((x1-x0)/1.45))
    for i in range(m+1):x=x0+(x1-x0)*i/m;b.box(max(x0,x-.05),min(x1,x+.05),y+.18,y+.32,z0,z1,'zh_steel','bt')
    b.face([(x0,y,z0),(x1,y,z0),(x1,y+.75,z0),(x0,y+.75,z0)],'zh_t0');b.face([(x0,y+.75,z1),(x1,y+.75,z1),(x1,y,z1),(x0,y,z1)],'zh_soff')
def xiaoshi(s):
    """校史馆: long three-storey bar; plaza front with arched brass gate between louvres, street front with canopy box and long outside stair"""
    with W(s) as w:
        O=(369.71,-199.66);b=w.at(O[0],O[1],0,GA);Ln,D,H=100.6,20.6,Zp+11.2;Z=lambda z:Zp+z
        # south (plaza) front: x from the wall of the concert hall
        ea,eb=5.1,10.7;yr=2.6;w1=[(12.0,17.6),(18.3,23.9),(24.6,28.4),(30.2,33.4)]
        wal(b,'T',0,ea,0,Z(5.15));wal(b,'T',eb,Ln,0,Z(5.15),[(a,c,Z(1.05),Z(4.25)) for a,c in w1]+[(40+i*6,43.4+i*6,Z(1.1),Z(3.9)) for i in range(9)])
        for a,c in w1:rev(b,a,c,Z(1.05),Z(4.25),0,.55,'T');gl(b,a,c,Z(1.05),Z(4.25),.55,round((c-a)/1.12),3,'glass_b')
        for i in range(9):a=40+i*6;rev(b,a,a+3.4,Z(1.1),Z(3.9),0,.4,'T');gl(b,a,a+3.4,Z(1.1),Z(3.9),.4,3,2,'glass_b')
        jiaoxiao_louvre(b,0,ea,Z(5.15),Z(9.9));jiaoxiao_louvre(b,eb,62,Z(5.15),Z(9.9));wal(b,'T',62,Ln,Z(5.15),Z(9.9));wal(b,'T',0,Ln,Z(9.9),H)
        # recess of the entrance
        for x,e in((ea,1),(eb,-1)):
            f=[(x,0,Z(.95)),(x,yr,Z(.95)),(x,yr,Z(5.15)),(x,0,Z(5.15))];cla(b,f if e>0 else f[::-1],'T')
            f=[(x,0,Z(5.15)),(x,yr,Z(5.15)),(x,yr,Z(9.9)),(x,0,Z(9.9))];b.face(f if e>0 else f[::-1],'zh_steel')
            if LV>0:
                for i in range(19):z=Z(5.15+.12+i*.25);b.box(x,x+e*.14,-.02,yr,z,z+.085,'zh_t1','n')
        b.face([(ea,0,Z(9.9)),(ea,yr,Z(9.9)),(eb,yr,Z(9.9)),(eb,0,Z(9.9))],'zh_t1');gl(b,ea,eb,Z(.95),Z(9.9),yr,6,1,'glass_b',zs=[Z(q) for q in(1,3.5,4.2,4.95,5.7,7,7.8,8.5,9.85)])
        c=(ea+eb)/2;ou,inn=2.02,1.62
        A=lambda r,zz:[(c+r,Z(.95))]+[(c+r*math.cos(math.pi*i/20),Z(zz)+r*math.sin(math.pi*i/20)) for i in range(21)]+[(c-r,Z(.95))]
        for r0,r1,y0,y1 in((1.82,2.05,yr-1.55,yr),(1.55,1.82,yr-1.4,yr)):
            o,i_=A(r1,7.0),A(r0,7.0);b.xz(o+i_[::-1],y0,y1,'zh_brass')
        gl(b,c-1.55,c+1.55,Z(.95),Z(3.55),yr-.5,4,1,'zh_glassd',zs=[Z(1),Z(1.9),Z(3.5)],t=.1)
        htext(b,'清華大學校史館',c-.1,Z(10.25),.74,'zh_gold');htext(b,'吴邦国题',c+1.6,Z(9.98),.27,'zh_gold')
        n=7;                                             # seven granite steps, ramp and rails to the left
        b.box(ea-.6,eb+1.2,-1.4,yr,Zp-.02,Z(.95),'zh_step','bn')
        for i in range(n):b.box(ea-1.1,eb+1.7,-1.4-(n-i)*.33,-1.4-(n-i-1)*.33,Zp-.02,Z(.95*(i+.0)/n+.95/n*.0+.95/n*(i+0)*0+.95*(i+1)/n-.95/n*.0) if i<n-1 else Z(.95*(n-1)/n)+0,'zh_step','bn')
        for x in(ea-.9,eb+1.45):rail(b,[(x,-1.2,Z(.95)),(x,-3.6,Zp+.05)],1.0,'steel',False)
        b.face([(.3,-1.5,Zp+.02),(.3,-2.9,Zp+.02),(ea-1.1,-2.9,Z(.95)),(ea-1.1,-1.5,Z(.95))][::1],'zh_step2');b.box(.3,ea-1.1,-3.0,-2.9,Zp,Zp+.25,'zh_step','b');rail(b,[(.3,-2.9,Zp+.05),(ea-1.1,-2.9,Z(.95))],1.0,'steel',False)
        # north front (street level) and ends
        with edge(b,(Ln,D),(0,D)):
            x0,x1=Ln-15.4,Ln        # porch zone at the west end
            g=[(3+i*6.4,8.4+i*6.4) for i in range(12) if 8.4+i*6.4<x0];wal(b,'T',0,x0,0,4.6,[(a,c_,1.0,3.6) for a,c_ in g]);wal(b,'T',0,x0,Z(9.6),H);wal(b,'T',0,1.2,4.6,Z(9.6));wal(b,'T',x0-.9,x0,4.6,Z(9.6))
            for a,c_ in g:rev(b,a,c_,1,3.6,0,.4,'T');gl(b,a,c_,1,3.6,.4,5,2,'glass_b')
            jiaoxiao_louvre(b,1.2,x0-.9,4.6,8.3);jiaoxiao_louvre(b,1.2,x0-.9,8.75,Z(9.6));b.box(1.2,x0-.9,-.02,.3,8.3,8.75,'zh_t1','n')
        with edge(b,(Ln,0),(Ln,D)):
            o=[(3+i*4.2,4.3+i*4.2,q,q+2) for i in range(4) for q in(1.2,5.4,9.4)]+[(8.8,0,0,0)];wal(b,'T',0,D,0,H,o[:-1])
            for a,c_,e,f in o[:-1]:rev(b,a,c_,e,f,0,.3,'T');gl(b,a,c_,e,f,.3,1,2,'glass_b')
        with edge(b,(0,D),(0,0)):wal(b,'T',0,1.0,0,Zp+8.4);wal(b,'T',1.0,D,0,H)
        with edge(b,(.3,D-5.2),(.3,D)):wal(b,'T',0,5.2,3.95,H-3)
        b.face([(.3,D,3.95),(0,D,3.95),(0,D,H-3),(.3,D,H-3)],'zh_t0')
        # porch: terrace at 3.9, deep canopy box on tall piers, set-back upper box, glass behind, stair running up from the west
        zt=3.95;y0=D-5.2;y1=D+3.6;xe=15.4
        cl(b,'T',.0,xe,D-.01,y1,0,zt,'ts');b.face([(0,y0,zt),(xe,y0,zt),(xe,y1,zt),(0,y1,zt)],'zh_step')
        for z0,z1_,yy,x_ in((zt,H-3.1,y0,0),):
            with edge(b,(xe,y0),(0,y0)):wal(b,'T',0,xe,zt,H-3.0,[(2.5,8,zt,zt+3.0),(xe-3.6,xe-.2,zt,H-3.0)]);rev(b,2.5,8,zt,zt+3,0,.35,'T','b');rev(b,xe-3.6,xe-.2,zt,H-3,0,.35,'T','b');gl(b,2.5,8,zt,zt+3,.35,4,1,'glass_b');gl(b,xe-3.6,xe-.2,zt,H-3,.35,3,7,'glass_b');htext(b,'清华大学校史馆',xe-6.4,zt+4.6,.62,'zh_gold')
        with edge(b,(xe,D),(xe,y0)):wal(b,'T',0,1,zt,H);wal(b,'T',1,D-y0,zt,H-1)
        cl(b,'T',-.2,xe,D-1.2,y1+.5,Zp+6.3,Zp+8.4,'');cl(b,'T',0,xe,y0,D-1.0,Zp+8.4,H,'btwes');b.face([(-.2,y0,H-3),(xe,y0,H-3),(xe,D,H-3),(-.2,D,H-3)][::-1],'zh_soff')
        with edge(b,(xe,D-1.0),(0,D-1.0)):gl(b,1.2,xe-1.6,Zp+8.6,Zp+9.5,-.02,8,1,'glass_b')
        for x in(3.2,8.6):cl(b,'T',x,x+1.0,y1-1.6,y1-.7,zt,Zp+6.3,'tb')
        cl(b,'T',xe-1.2,xe,D-.5,y1,zt,Zp+6.3,'tb');cl(b,'T',0,xe,y1-.32,y1,zt,zt+1.0,'b')
        n=25;run=.36;                                   # stair along the north wall of the concert hall
        for i in range(n):b.box(-(n-i)*run,-(n-i-1)*run if LV<1 else -(n-i-1)*run,D-2.9,y1-.35,0,zt*(i+.6)/n,'zh_step','bns' if i else 'bns')
        for (xa,za),(xb,zb) in(((-n*run,.9),(-n*run*.55,.9+zt*.45)),((-n*run*.55,.9+zt*.45+.35),(0,zt+1.0))):
            q=[(xa,0),(xb,0),(xb,zb),(xa,za)]
            f=[(x,y1-.02,z) for x,z in q];cla(b,f[::-1],'T');cla(b,[(x,y1-.35,z) for x,z in q],'T');b.face([(xa,y1-.35,za),(xb,y1-.35,zb),(xb,y1,zb),(xa,y1,za)],'zh_cream')
            for xx,zz,e in((xa,za,-1),(xb,zb,1)):g=[(xx,y1-.02,0),(xx,y1-.35,0),(xx,y1-.35,zz),(xx,y1-.02,zz)];b.face(g if e<0 else g[::-1],'zh_t0')
        for i in range(5):b.box(-n*run+i*1.8,-n*run+i*1.8+1.8,D-4.3,D-2.9,0,.55+i*.75,'zh_step2','b')
        # roof with five sunk skylight boxes full of plant
        rf(b,[(0,0),(Ln,0),(Ln,D),(xe,D),(xe,D-1.0),(0,D-1.0)],H)
        if LV>=0:
            for x,y in((388.9,-190.2),(405,-189.6),(421.2,-189.4),(437,-188.3),(453.2,-186.6)):
                c_,s_=math.cos(math.radians(GA)),math.sin(math.radians(GA));u,v=x-O[0],y-O[1];u,v=u*c_+v*s_,-u*s_+v*c_
                for a in((u-4.6,u-3.9,v-4,v+6),(u+3.9,u+4.6,v-4,v+6),(u-3.9,u+3.9,v-4,v-3.4),(u-3.9,u+3.9,v+5.4,v+6)):b.box(*a,H-.7,H+1.6,'zh_cream','b')
                b.box(u-2.7,u+2.7,v-2.6,v+1.4,H-.7,H+1.2,'acbox','b');b.lathe([(1.2,H+1.21),(0,H+1.21)],'grille',12,u-1.3,v-.6);b.lathe([(1.2,H+1.21),(0,H+1.21)],'grille',12,u+1.3,v-.6)
            plant(b,s.rng,24,30,6,17,H-.7,5);plant(b,s.rng,76,84,6,15,H-.7,5)
        w.pop()
def yinyue(s):
    """蒙民伟音乐厅: tall hall between a south wing (V-grooves, plaza doors) and a north wing (grid of small windows)"""
    with W(s) as w:
        b=w.at(330.66,-214.25,0,GA)            # south-west corner of the tall hall; x east, y north
        HH,HW=19.6,15.4;xe=39.2;ys=-7.5;yn=18.4;yN=29.3;xs=6.1;xn=4.6
        # ---- west front of the hall: pleats whose tops step up in four teeth, long slots under the valleys
        wl=yn;nT=5;p=wl/nT;ztp=HH;zb=12.3
        with edge(b,(0,wl),(0,0)):
            sl=[(p*i-.12,p*i+.12,4.2,HH-.7) for i in range(1,nT)] if LV>=0 else ()
            wal(b,'T',0,wl,1.2,HH,sl)
            for q in sl:rev(b,*q,0,.3,'zh_tj');b.face([(q[0],.3,q[2]),(q[1],.3,q[2]),(q[1],.3,q[3]),(q[0],.3,q[3])],'zh_tj')
            for a,c in [(p*i+(.2 if i else 0),p*i+p*.58) for i in range(nT)]+[(wl-1.25,wl)]:   # wedges: flush at the left, proud at the right, running out downwards
                ap=(c,0,HH-5.3);T1=(c,-.95,HH);T0=(a,0,HH);cla(b,(ap,T1,T0),'T');cla(b,(ap,(c,0,HH),T1),'T');b.face([T0,T1,(c,0,HH)],'zh_t2')
            b.box(-.12,wl+.12,-.14,0,1.05,1.22,'zh_t2','n');wal(b,'zh_tj',0,wl,0,1.05,[(.3,wl-.3,.15,.95)]);b.face([(.3,.1,.15),(wl-.3,.1,.15),(wl-.3,.1,.95),(.3,.1,.95)],'grille');rev(b,.3,wl-.3,.15,.95,0,.1,'zh_tj')
        for y0,x1,f in((0,xs,0),(yn,xn,1)):       # visible returns of the hall beside the glass slots
            with (edge(b,(0,0),(xe,0)) if not f else edge(b,(xe,yn),(0,yn))):
                L=xe;wal(b,'T',0 if not f else xe-xn-3.4,xs+2.4 if not f else xe,0,HH);wal(b,'T',xs+2.4 if not f else 3,xe-3 if not f else xe-xn-3.4,HW-1.0,HH)
        with edge(b,(xe-3,0),(xe-3,yn)):wal(b,'T',0,yn,HW-1,HH)
        q=[(0,0),(xe-3,0),(xe-3,yn),(0,yn)];b.fill([(x,y,HH-.45) for x,y in q],'zh_beige');b.sweep(q,[(0,HH-.02),(.03,HH+.05),(-.3,HH+.06),(-.3,HH-.45)],'zh_t1',True) if LV>=0 else None
        # ---- south wing
        xa=xs;pit=(xe-xa)/17.4;x0=1.85*pit
        with edge(b,(xa,ys),(xe,ys)):
            L=xe-xa;zw0,zw1,zv=Zp+9.0,Zp+11.05,Zp+3.05;dr=[i for i in range(15) if i%4!=3];ops=[(x0+i*pit-.42,x0+i*pit+.72,Zp,Zp+2.35) for i in dr]
            wal(b,'T',0,L,0,zv,ops);wal(b,'T',0,L,zw1,HW)
            for a,c,e,f in ops:rev(b,a,c,e,f,0,.8,'T');gl(b,a,c,e,f,.8,2 if LV>1 else 1,1,'zh_glassd',zs=[e+.03,e+1.95,f-.03])
            X=[x0+i*pit for i in range(15)];tw=.71;dv=.45
            wal(b,'T',0,X[0]-tw,zv,zw1);wal(b,'T',X[-1]+tw,L,zv,zw1)
            for i,x in enumerate(X):
                # the solid tapering pier to the right of groove i, then the groove itself: two leaning flanks and the inverted window
                if i==0:cla(b,[(x-tw,0,zv),(x,0,zv),(x-tw,0,zw1)],'T')
                if i==14:cla(b,[(x,0,zv),(x+tw,0,zv),(x+tw,0,zw1)],'T')
                else:cla(b,[(x,0,zv),(X[i+1],0,zv),(X[i+1]-tw,0,zw1),(x+tw,0,zw1)],'T')
                if LV<0:b.face([(x,0,zv),(x+tw,0,zw1),(x-tw,0,zw1)],'zh_tj');continue
                bq=.13;Tl,Tr,Bo=(x-tw,0,zw1),(x+tw,0,zw1),(x,0,zv);wl_,wr=(x-tw+.05,dv,zw1),(x+tw-.05,dv,zw1);bl,br=(x-bq,dv,zw0),(x+bq,dv,zw0)
                for f in((Tl,Bo,bl),(Tl,bl,wl_)):cla(b,[f[0],f[1],f[2]],'T')
                for f in((Bo,Tr,br),(br,Tr,wr)):cla(b,f,'T')
                cla(b,(Bo,br,bl),'T');b.face([Tl,wl_,wr,Tr],'zh_t1');b.face([bl,br,wr,wl_],'zh_glassd')
                y=dv-.05;fr=lambda P_:b.face(P_,'alu_dark')
                fr([(x-bq,y,zw0),(x-bq+.08,y,zw0),(x-tw+.15,y,zw1),(x-tw+.05,y,zw1)]);fr([(x+bq-.08,y,zw0),(x+bq,y,zw0),(x+tw-.05,y,zw1),(x+tw-.15,y,zw1)]);fr([(x-tw+.1,y-.004,zw1-.09),(x+tw-.1,y-.004,zw1-.09),(x+tw-.1,y-.004,zw1),(x-tw+.1,y-.004,zw1)]);fr([(x-.42,y-.004,zw0+.9),(x+.42,y-.004,zw0+.9),(x+.42,y-.004,zw0+.96),(x-.42,y-.004,zw0+.96)])
            vtext(b,'蒙民伟音乐厅',x0-tw-1.15,Zp+8.9,.95,'zh_gold')
        with edge(b,(xa,0),(xa,ys)):              # west end: glass slot, wall, garage openings under the terrace
            wal(b,'T',2.3,-ys,0,HW);gl(b,0,2.3,3.0,HW-.9,.5,2,9,'glass_b');rev(b,0,2.3,3.0,HW-.9,0,.5,'T','lb');wal(b,'T',0,2.3,HW-.9,HW);wal(b,'T',0,2.3,0,3.0,[(.7,1.9,0,2.3)]);gl(b,.7,1.9,0,2.3,.3,1,1,'zh_red')
            b.box(-.1,2.6,-1.9,0,2.75,2.9,'zh_steel','n')
        with edge(b,(xe,ys),(xe,yn)):wal(b,'T',0,-ys,0,HW);wal(b,'T',-ys,yn-ys,0,HW-.7)
        rf(b,R(xa,xe,ys,0),HW);b.box(xe-3,xe-.01,0,yn,HW-1.2,HW-.7,'zh_roof','s')
        with edge(b,(xe,yn),(xe-1.2,yn)):wal(b,'T',0,1.2,0,HW-.7)
        # ---- north wing
        with edge(b,(xe-1.2,yN),(xn,yN)):
            L=xe-1.2-xn;ops=[];n=11
            for i in range(n):
                x=L-3.2-i*2.85
                for r in range(8):
                    if r<7 or i<2:ops.append((x-.27,x+.27,4.0+r*1.36,4.0+r*1.36+.62))
                if i<5:ops.append((x-.3,x+.3,1.0,2.3))
            if LV<0:ops=[]
            wal(b,'T',0,L,0,HW,ops)
            for o in ops:rev(b,*o,0,.35,'zh_t1');b.face([(o[0],.35,o[2]),(o[1],.35,o[2]),(o[1],.35,o[3]),(o[0],.35,o[3])],'zh_glassd')
            gl(b,L-6.5,L-5.6,0,2.4,-.02,1,1,'zh_glassd')
        with edge(b,(xn,yN),(xn,yn)):
            L=yN-yn;q=L-3.9;wal(b,'T',0,q,0,HW);wal(b,'T',q,L,HW-1.0,HW);gl(b,q,L,4.3,HW-1,.35,3,6,'glass_b');rev(b,q,L,.55,4.3,0,.35,'T','rbt');rev(b,q,L,4.3,HW-1,0,.35,'T','rb');b.face([(q,.35,.55),(L,.35,.55),(L,.35,4.3),(q,.35,4.3)],'zh_t1')
            for x in(q+.35,q+1.95,L-.35):b.box(x-.04,x+.04,.28,.35,.55,4.0,'zh_red','nb')
            b.box(q+.35,L-.35,.25,.35,3.9,4.05,'zh_red','n');b.box(q-.3,L,-3.6,.35,0,.55,'zh_step','bn')
            for i in range(3):b.box(q-.3-(i+1)*.34,q-.3-i*.34,-3.6,0,0,.55-(i+1)*.14,'zh_step','b')
            zz=4.35;b.box(q-.4,L+.1,-4.4,.3,zz,zz+.07,'zh_lamp','')       # cable hung glass canopy
            if LV>=0:
                for i in range(7):y=-4.2+i*.72;b.box(q-.4,L+.1,y-.04,y+.04,zz-.2,zz,'zh_steel','')
                for x in(q+.6,L-.8):b.tube((x,-3.9,zz),(x+.0,.2,zz+4.3),.06,'steel',6)
            b.box(.3,q-.5,-.1,0,.9,1.0,'zh_t2','n');b.face([(.4,-.01,.1),(q-.6,-.01,.1),(q-.6,-.01,.9),(.4,-.01,.9)],'grille')
        with edge(b,(xe-1.2,yn),(xe-1.2,yN)):wal(b,'T',0,yN-yn,0,HW)
        rf(b,R(xn,xe-1.2,yn,yN),HW);w.pop()
STAIR=[(0,0)]
def plaza():
    """raised granite deck of the 新清华学堂 group, the L-shaped stair round its south-west corner, terrace before the concert hall, low walls. Deck z=2.7"""
    b=B('plaza_xinqinghua');path=[(348.2,-227.4),(349.6,-272.6),(394.8,-270.0)];n1,n2=10,9;r=Zp/(n1+n2);t=.385;ld=4.4;pr=[];o=(n1+n2)*t+ld;z=0
    for i in range(n1):pr+=[(o,z),(o,z+r)];z+=r;o-=t
    o-=ld-0
    for i in range(n2):pr+=[(o,z),(o,z+r)];z+=r;o-=t
    pr[-1]=(o+t,Zp);pr.append((-.45,Zp));n=len(pr)
    if LV<0:b.sweep(path,[(pr[0][0],0),(o+t+ld+.0,r*n1),(o+t+n2*0+.0,Zp)],'zh_step')
    else:
        
        for q in range(len(pr)-1):
            if pr[q][0]==pr[q+1][0]:b.sweep(path,[pr[q],(pr[q][0],pr[q+1][1]-.04)],'zh_step2');b.sweep(path,[(pr[q][0],pr[q+1][1]-.04),pr[q+1]],'zh_step')
            else:b.sweep(path,pr[q:q+2],'zh_step')
        for (x,y),(dx,dy) in((path[-1],(0,-1)),):b.fill(([(x-.0,y-q,z_) for q,z_ in pr]+[(x,y+.45,0)])[::-1],'zh_step2')
    out=[(348.2,-227.4),(349.6,-272.6),(394.8,-270.0),(395.4,-257.4),(402.2,-256.0),(397,-246),(396.6,-230),(400.5,-217),(405,-212.5),(393.4,-211),(392.6,-198.0),(369.9,-199.5),(370.7,-219.6),(348.3,-220.9)]
    # paving bands: cream slabs, 1.2 m pink-red bands at about 9 m in both directions, seen in the photographs
    c_,s_=math.cos(math.radians(GA)),math.sin(math.radians(GA));T=lambda x,y:((x-348.2)*c_+(y+227.4)*s_,-(x-348.2)*s_+(y+227.4)*c_);I=lambda u,v:(348.2+u*c_-v*s_,-227.4+u*s_+v*c_)
    from mathutils.geometry import tessellate_polygon
    tr=[[T(*out[i]) for i in q] for q in tessellate_polygon([[V((*p,0)) for p in out]])];tr=[q if area(q)>0 else q[::-1] for q in tr]
    st=[];x=-4
    def cuts(a,e,st0,step,wd):
        L=[];x=a
        k=st0
        while x<e:
            if k>=e:L.append((x,e,0));break
            L.append((x,k,0));L.append((k,k+wd,1));x=k+wd;k+=step
        return L
    for q in tr if LV>1 else []:b.face([(*I(*p),Zp-.012) for p in q],'zh_step2')                    # joints
    PLAIN.update(zh_slab=((.395,.385,.33),.78,0),zh_slab2=((.355,.347,.298),.78,0),zh_slab3=((.42,.405,.345),.78,0),zh_pinks=((.39,.245,.185),.78,0))
    U=cuts(-2,60,1.0,9.6,1.25);Vv=cuts(-50,32,-45.3,9.2,1.25);tl=.9 if LV>1 else 0
    for u0,u1,pu in U:
        for v0,v1,pv in Vv:
            for q in tr:
                k=q
                for h_ in((1,0,-u0),(-1,0,u1),(0,1,-v0),(0,-1,v1)):k=clip(k,h_) if k else k
                if not k:continue
                if pu or pv or not tl:b.face([(*I(*p),Zp) for p in k],'zh_pinks' if pu or pv else 'zh_slab');continue
                for i in range(int(min(p[0] for p in k)//tl),int(max(p[0] for p in k)//tl)+1):
                    g=clip(k,(1,0,-i*tl-.007));g=clip(g,(-1,0,(i+1)*tl-.007)) if g else g
                    if not g:continue
                    ph=(i%2)*.5
                    for j in range(math.floor(min(p[1] for p in g)/(2*tl)-ph),math.ceil(max(p[1] for p in g)/(2*tl)-ph)):
                        e=clip(g,(0,1,-(j+ph)*2*tl-.007));e=clip(e,(0,-1,(j+ph+1)*2*tl-.007)) if e else e
                        if not e:continue
                        b.face([(*I(*p),Zp) for p in e],('zh_slab','zh_slab2','zh_slab3','zh_slab2','zh_slab')[_h(i,j,5)])
    # terrace in front of the concert hall, its red retaining walls and glass rail
    A,Bb,C_,D_=(336.75,-227.95),(348.25,-227.35),(348.6,-220.85),(337.15,-221.55);b.face([(*p,Zp) for p in(A,Bb,C_,D_)],'zh_cream');b.push(Matrix())
    with edge(b,A,Bb):cla(b,[(0,0,0),(11.52,0,0),(11.52,0,Zp+.12),(0,0,Zp+.12)],'T');b.box(0,11.5,-.06,.35,Zp+.12,Zp+.2,'zh_cream')
    with edge(b,D_,A):L=math.dist(D_,A);wal(b,'T',0,L,0,Zp+.12,[(.8,1.9,0,2.0),(2.7,5.8,.0,1.75)]);rev(b,.8,1.9,0,2,0,.5,'T');rev(b,2.7,5.8,0,1.75,0,.8,'T');b.face([(.8,.5,0),(1.9,.5,0),(1.9,.5,2),(.8,.5,2)],'zh_glassd');b.face([(2.7,.8,0),(5.8,.8,0),(5.8,.8,1.75),(2.7,.8,1.75)],'zh_grey');b.box(0,L,-.06,.35,Zp+.12,Zp+.2,'zh_cream')
    with edge(b,C_,D_):wal(b,'T',0,math.dist(C_,D_),0,Zp)
    b.pop();rail(b,[(337.3,-221.7,Zp+.2),(336.92,-227.75,Zp+.2),(348.0,-227.2,Zp+.2)])
    # low granite wall beside the ramp down to the basement, walls at the north-east and south-east edges of the deck
    def lw(p,q,h0,h1,z0=0,w=.35,m='zh_brown'):
        L=math.dist(p,q)
        with edge(b,p,q):
            f=[(0,z0),(L,z0),(L,z0+h1),(0,z0+h0)];b.face([(x,-w/2,z) for x,z in f],m);b.face([(x,w/2,z) for x,z in f][::-1],m);b.face([(0,-w/2,z0+h0),(L,-w/2,z0+h1),(L,w/2,z0+h1),(0,w/2,z0+h0)],'zh_step');z0 and b.face([(0,w/2,z0),(L,w/2,z0),(L,-w/2,z0),(0,-w/2,z0)],m)
            b.face([(0,w/2,z0),(0,-w/2,z0),(0,-w/2,z0+h0),(0,w/2,z0+h0)],m);b.face([(L,-w/2,z0),(L,w/2,z0),(L,w/2,z0+h1),(L,-w/2,z0+h1)],m)
    lw((312.5,-229.3),(336.6,-228.05),.75,1.5);PLAIN.update(zh_granite=((.185,.185,.175),.75,0),zh_railw=((.40,.35,.29),.5,.1))
    # north-east edge: granite kerb with a steel rail and a gate (photographs), no solid wall
    for p,q in(((393.0,-198.1),(393.8,-211.2)),((393.8,-211.2),(395.0,-211.73)),((396.2,-212.26),(400.6,-214.2))):lw(p,q,.17,.17,Zp,.3,'zh_granite');rail(b,[(*p,Zp+.17),(*q,Zp+.17)],1.0,'zh_steel',False,1.25,.024)
    if LV>=0:
        with edge(b,(395.0,-211.73),(396.2,-212.26)):
            L=1.311
            for z in(.1,1.0):b.box(.05,L-.05,-.02,.02,Zp+z,Zp+z+.04,'zh_steel')
            for i in range(12 if LV>1 else 5):x=.06+(L-.14)*i/(11 if LV>1 else 4);b.box(x,x+.02,-.01,.01,Zp+.14,Zp+1.0,'zh_steel','bt')
    lw((395.0,-270.0),(395.6,-257.3),1.1,1.1,Zp,.35,'zh_granite')
    # the wall follows the south stair down (top flight, landing, lower flight); steel fence with upright bars from its north end to the drum
    d1,d2,zl=n2*t,n2*t+ld,r*n1;T_=[(0,Zp+1.1),(d1,zl+1.1),(d2,zl+1.1),(d2+n1*t,1.1)]
    with b.at(395.0,-270.0,0,-90):b.xz([(0,0),(d2+n1*t,0)]+T_[::-1],-.175,.175,'zh_granite');b.xz(T_+[(x,z+.07) for x,z in T_[::-1]],-.2,.2,'zh_step')
    rail(b,[(395.6,-257.3,Zp),(401.8,-256.2,Zp)],1.05,'zh_steel',False,1.6,.026)
    if LV>0:
        with edge(b,(395.6,-257.3),(401.8,-256.2)):
            for i in range(1,48 if LV>1 else 24):x=6.297*i/(48 if LV>1 else 24);b.box(x-.009,x+.009,-.009,.009,Zp+.12,Zp+1.03,'zh_steel','bt')
    for p,q in(((394.8,-270.0),(395.4,-257.4)),((395.4,-257.4),(402.4,-255.8)),((405,-212.3),(393.6,-211)),((393.6,-211),(392.6,-198))):
        with edge(b,p,q):L=math.dist(p,q);wal(b,'zh_brown',0,L,0,Zp)
    # stair rails: two lines on the west flight, three on the south one
    def sr(p,out_):
        for o0,o1,z0,z1 in(((n1+n2)*t+ld,n2*t+ld,.15,r*n1),(n2*t,0,r*n1,Zp)):
            a=(p[0]+out_[0]*o0,p[1]+out_[1]*o0,z0);c=(p[0]+out_[0]*(o1-.4),p[1]+out_[1]*(o1-.4),z1);d=V(c)-V(a);up=V((0,0,.95))
            for q in(V(a)+d*.03,V(a)+d*.5,V(c)-d*.03):b.box(q.x-.05,q.x+.05,q.y-.05,q.y+.05,q.z-.4,q.z+.95,'zh_railw','b')
            # broad flat handrail: light top on a darker bar, running level a little past the end posts
            h=V((d.x,d.y,0)).normalized();n=V((-h.y,h.x,0))*.085;pts=[V(a)+up-h*.35,V(a)+up,V(c)+up,V(c)+up+h*.35];e=V((0,0,.035))
            for lo,w_,mt in((-1,.7,'zh_railw'),(0,1,'zh_cream2')):
                g=[[p+e*lo-n*w_,p+e*lo+n*w_,p+e*(lo+1)+n*w_,p+e*(lo+1)-n*w_] for p in pts]
                b.face(g[0][::-1],mt);b.face(g[-1],mt)
                for u,v in zip(g,g[1:]):
                    for i in range(4):j=(i+1)%4;b.face([u[i],u[j],v[j],v[i]],mt)
    if LV>=0:
        for y in(-238,-262):sr((348.2+(-227.4-y)*.031,y),(-1,-.03))
        for x in(361.6,373.8,385.6):sr((x,-272.6+(x-349.6)*.0575),(.05,-1))
    return b.build()
LANTERN_XY=[(341.9,-233.5),(342.4,-245.5),(342.9,-257.6),(343.4,-269.6),(353.7,-278.9),(365.6,-278.2),(377.4,-277.5),(389.3,-276.8)]
def lanterns():
    """Terracotta lantern pillars on the stair landing (positions measured on the satellite picture, z = landing)."""
    b=B('lanterns_xinqinghua');z0=Zp*10/19
    for x,y in LANTERN_XY:
        with b.at(x,y,z0,GA):
            cl(b,'T',-.62,.62,-.62,.62,-.3,5.0,'b')
            for r in(0,90,180,270):
                with b.at(0,0,0,r):
                    b.box(-.05,.05,-.64,-.615,0,5.0,'zh_tj','nbt')
                    lo=[(-.68,-.68,5.0),(.68,-.68,5.0)];hi=[(-1.02,-1.02,6.75),(1.02,-1.02,6.75)]
                    for p,q in((lo[0],lo[1]),(hi[0],hi[1]),(lo[0],hi[0]),((-.68,-.68,5.0),(-.4,-1.02,6.75)),((-.4,-1.02,6.75),(0.05,-.72,5.0)),((.05,-.72,5.0),(.45,-1.02,6.75)),((.45,-1.02,6.75),(.68,-.68,5.0)),((-.8,-.86,5.75),(.8,-.86,5.75))):b.tube(p,q,.045,'zh_steel',5)
            b.prism([(-.45,-.45),(.45,-.45),(.45,.45),(-.45,.45)],5.0,6.5,'zh_lamp')
    return b.build()
# ================================================================== 人文社科图书馆 (凯风楼, Mario Botta)
Zl=1.8;LC=(340.0,50.0)     # the library stands on a podium; its north street side is one low storey deeper
def library(s):
    with W(s) as b:
        H=20.0;ap=lambda z:23.75+(z-Zl-2.9)*.2645;da=5.0;tn=math.tan(math.radians(da/2))
        rows=((Zl+4.05,Zl+7.35,1.0),(Zl+8.4,Zl+11.7,1.24),(Zl+12.75,Zl+16.05,1.5));zs=Zl+2.9
        for k in range(52):
            a=135.0+k*da;c,sn=math.cos(math.radians(a)),math.sin(math.radians(a))
            Q=lambda x,r,z:(LC[0]+r*c-x*sn,LC[1]+r*sn+x*c,z)
            F=lambda x0,x1,z0,z1,u0=None,u1=None:cla(b,[Q(x0,ap(z0),z0),Q(x1,ap(z0),z0),Q(x1 if u1 is None else u1,ap(z1),z1),Q(x0 if u0 is None else u0,ap(z1),z1)],'L')
            hw=lambda z:ap(z)*tn
            z=zs
            for e,g,w in rows:
                F(-hw(z),hw(z),z,e,-hw(e),hw(e))
                for q in(-1,1):
                    if q<0:F(-hw(e),-w/2,e,g,-hw(g),-w/2)
                    else:F(w/2,hw(e),e,g,w/2,hw(g))
                rg=ap(e)-.95
                if LV<0:b.face([Q(-w/2,ap(e)-.02,e),Q(w/2,ap(e)-.02,e),Q(w/2,ap(g)-.02,g),Q(-w/2,ap(g)-.02,g)],'zh_glassd');z=g;continue
                cla(b,[Q(-w/2,ap(e),e),Q(-w/2,rg,e),Q(-w/2,rg,g),Q(-w/2,ap(g),g)],'L');cla(b,[Q(w/2,rg,e),Q(w/2,ap(e),e),Q(w/2,ap(g),g),Q(w/2,rg,g)],'L')
                b.face([Q(-w/2,ap(e),e),Q(w/2,ap(e),e),Q(w/2,rg,e),Q(-w/2,rg,e)],'zh_l2');b.face([Q(-w/2,rg,g),Q(w/2,rg,g),Q(w/2,ap(g),g),Q(-w/2,ap(g),g)],'zh_lj')
                b.face([Q(-w/2,rg,e),Q(w/2,rg,e),Q(w/2,rg,g),Q(-w/2,rg,g)],'glass_b' if _h(k,int(e*7),3) else 'glass_c')
                f=lambda x0,x1,z0,z1,d=.03:b.face([Q(x0,rg+d,z0),Q(x1,rg+d,z0),Q(x1,rg+d,z1),Q(x0,rg+d,z1)],'alu_dark')
                if LV>0:f(-w/2,-w/2+.07,e,g);f(w/2-.07,w/2,e,g);f(-w/2+.07,w/2-.07,e+.72,e+.80);f(-w/2+.07,w/2-.07,e,e+.07);f(-w/2+.07,w/2-.07,g-.75,g-.69)
                z=g
            F(-hw(z),hw(z),z,H,-hw(H),hw(H))
            b.face([Q(-hw(H),ap(H),H),Q(hw(H),ap(H),H),Q((ap(H)-.5)*tn,ap(H)-.5,H),Q(-(ap(H)-.5)*tn,ap(H)-.5,H)],'zh_l2')
            r0,r1=ap(zs),21.6;b.face([Q(-r1*tn,r1,zs),Q(r1*tn,r1,zs),Q(r0*tn,r0,zs),Q(-r0*tn,r0,zs)],'zh_soff')
            b.face([Q(-r1*tn,r1,Zl),Q(r1*tn,r1,Zl),Q(r1*tn,r1,zs),Q(-r1*tn,r1,zs)],'zh_glassd')
            if LV>=0:
                f=lambda x0,x1,z0,z1:b.face([Q(x0,r1+.05,z0),Q(x1,r1+.05,z0),Q(x1,r1+.05,z1),Q(x0,r1+.05,z1)],'alu_dark')
                f(-.05,.05,Zl,zs);f(-r1*tn,-r1*tn+.05,Zl,zs);f(-r1*tn,r1*tn,Zl+2.05,Zl+2.13);f(-r1*tn,r1*tn,Zl,Zl+.1)
                if k%3==1:x,y,_=Q(0,23.0,0);b.cyl(.43,Zl,zs,'zh_steel',x,y,20 if LV>0 else 10,False)
        # the drum ends 4 m short of the bar: glass wall in the radial plane
        a=392.5;c,sn=math.cos(math.radians(a)),math.sin(math.radians(a));f=[(LC[0]+q*c,LC[1]+q*sn,z) for q,z in((21.6,0),(28.1,0),(28.1,H),(ap(H),H),(ap(zs),zs),(21.6,zs))];b.face(f,'glass_b')
        if LV>0:
            for z in(Zl+2.9,Zl+6.2,Zl+9.4,Zl+12.6):q0=21.6 if z<=zs else ap(z);b.tube((LC[0]+q0*c,LC[1]+q0*sn,z),(LC[0]+28.1*c,LC[1]+28.1*sn,z),.05,'alu_dark',4)
        ring=lambda r,n=72:[(LC[0]+r*math.cos(2*math.pi*i/n),LC[1]+r*math.sin(2*math.pi*i/n)) for i in range(n)]
        b.fill([(x,y,H-.12) for x,y in ring(ap(H)-.3)],'roof_mid')
        with b.at(LC[0],LC[1],H-.12):
            b.lathe([(12.6,0),(12.6,.5),(12.3,.6)],'zh_grey',48);b.lathe([(12.3,.55),(0,2.6)],'glass_blue',32,smooth=False)
            if LV>=0:
                for i in range(16):t=2*math.pi*i/16;b.tube((12.3*math.cos(t),12.3*math.sin(t),.62),(0,0,2.68),.06,'alu_grey',4)
                for r in(4,8):n=32;P_=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),.62+2.06*(1-r/12.3)) for i in range(n)];[b.tube(P_[i-1],P_[i],.04,'alu_grey',4) for i in range(n)]
                b.box(-4.5,9.5,-22,-18.6,0,.9,'zh_grey','b');b.box(-4,0,-21.6,-19,.9,1.8,'acbox','b');b.box(1.5,8,-21.4,-19.2,.9,1.5,'steel','b')
        # ---- the straight wing: stone box floating over a glazed ground floor; T-shaped openings, pairs of slits
        NW,Kn,Ki,Ei,Ek,SE,NE=(309.61,83.56),(310.75,61.12),(320.15,69.63),(356.4,71.6),(364.82,64.08),(411.4,65.7),(410.37,87.3)
        def side(L,z0,fromcorner,n,glz=True):
            """long side in its own frame; module 12.5 m counted from one end"""
            ops=[];sl=[]
            for i in range(n):
                u=lambda a,c:(a+12.5*i,c+12.5*i) if fromcorner=='l' else (L-c-12.5*i,L-a-12.5*i)
                a,c=u(8.4,15.4);ops.append((a,c,15.9,18.4));a2,c2=u(10.2,12.6);ops.append((a2,c2,z0,15.9))
                for q in((5.0,5.42),(6.5,6.92)):sl.append((*u(*q),8.6,15.0))
            wal(b,'L',0,L,z0,H,ops+sl)
            for x0,x1,e,g in ops:
                top=g>16;rev(b,x0,x1,e,g,0,2.0 if top else 1.2,'L','b' if top else 't')
                if top:
                    gl(b,x0,x1,e,g,2.0,6,1,'glass_b');u0=x0+1.8 if fromcorner=='l' else x1-4.2
                    for a,c,yy in((x0,u0,0),(u0,u0+2.4,1.2),(u0+2.4,x1,0)):b.face([(a,yy,e),(c,yy,e),(c,2.0,e),(a,2.0,e)],'zh_l0')
                else:gl(b,x0,x1,e,g,1.2,2,4,'glass_b')
            for o in sl:rev(b,*o,0,.7,'zh_lj');gl(b,*o,.7,1,3,'glass_b')
        zg=5.9
        with edge(b,NE,NW):
            L=math.dist(NE,NW);side(L,zg,'r',7);wal(b,'L',0,5.5,0,zg);wal(b,'L',L-1.7,L,0,zg);rev(b,5.5,L-1.7,0,zg,0,2.6,'L','b')
            gl(b,5.5,L-1.7,0,zg,2.6,46,1,'zh_glassd','alu_dark',zs=[.05,2.5,3.35,4.0,5.85]);b.box(5.5,L-1.7,2.45,2.6,2.55,3.35,'zh_blackst','n')
        with edge(b,Ek,SE):L=math.dist(Ek,SE);side(L,zg,'r',3);wal(b,'L',0,1.2,0,zg);wal(b,'L',L-1.7,L,0,zg);rev(b,1.2,L-1.7,0,zg,0,2.4,'L','b');gl(b,1.2,L-1.7,0,zg,2.4,20,1,'zh_glassd','alu_dark',zs=[.05,2.5,3.0,5.85])
        with edge(b,SE,NE):L=math.dist(SE,NE);o=[(3.2,3.62,8.6,15),(4.6,5.02,8.6,15),(L-7.5,L-4.5,15.6,18.2),(9,12.6,0,4.2)];wal(b,'L',0,L,0,H,o);[(rev(b,*q,0,.7,'L'),gl(b,*q,.7,2 if q[1]-q[0]>1 else 1,3,'zh_glassd')) for q in o]
        with edge(b,NW,Kn):
            L=math.dist(NW,Kn);g=[(9.0,9.3,0,H),(L-1.8,L,Zl,Zl+2.5)];wal(b,'L',0,L,0,H,g);rev(b,9.0,9.3,0,H,0,.35,'zh_lj','tb');b.face([(9.0,.35,0),(9.3,.35,0),(9.3,.35,H),(9.0,.35,H)],'zh_lj');n0=b.M[-1]@V((L-1.8,0,0))
        with edge(b,Kn,Ki):
            L=math.dist(Kn,Ki);wal(b,'L',0,L,0,H,[(0,2.3,Zl,Zl+2.5)]);n1=b.M[-1]@V((2.3,0,0));kn=b.M[-1]@V((0,0,0))
            for z in(Zl+8.0,Zl+12.0):
                for x in(6.6,7.8):
                    C=[(x+.36*math.cos(math.pi*i/8),-.015,z+.42*math.sin(math.pi*i/8)) for i in range(16)];b.fill(C,'zh_blackst')
        I=b.M[-1].inverted();n0,n1,kn=[I@q for q in(n0,n1,kn)];e=lambda q,z:(q.x,q.y,z)
        cla(b,[e(n0,Zl),e(n1,Zl),e(n1,Zl+2.5),e(n0,Zl+2.5)],'L');b.face([e(n0,Zl+2.5),e(n1,Zl+2.5),e(kn,Zl+2.5)],'zh_soff')
        with edge(b,(n0.x,n0.y),(n1.x,n1.y)):b.box(.7,1.6,-.05,.02,Zl+1.0,Zl+1.45,'zh_gold','n')
        with edge(b,Ei,Ek):L=math.dist(Ei,Ek);wal(b,'L',0,L,0,H)
        for p,q in((Ki,(325.4,64.6)),((353.2,68.2),Ei)):      # glass slots where the cone meets the bar
            with edge(b,p,q):L=math.dist(p,q);gl(b,0,L,0,H-.1,0,4,8,'glass_b')
        b.fill([(x,y,H-.25) for x,y in(NW,Kn,Ki,(330,66),(350,68),Ei,Ek,SE,NE)],'roof_dark',[[(x,y,H-.25) for x,y in((327.6,75.6),(348,76.4),(347.7,82.4),(327.3,81.6))]])
        for p,q in((NW,Kn),(Kn,Ki),(Ei,Ek),(Ek,SE),(SE,NE),(NE,NW)):
            with edge(b,p,q):b.box(.6 if p==Kn else 0,math.dist(p,q)-(.6 if q==Kn else 0),.0,.45,H-.25,H,'zh_l0','bs')
        hq=[(327.6,75.6),(348,76.4),(347.7,82.4),(327.3,81.6)];b.fill([(x,y,H-6) for x,y in hq],'zh_glassd')
        for i in range(4):p,q=hq[i],hq[(i+1)%4];b.face([(*p,H-6),(*q,H-6),(*q,H-.25),(*p,H-.25)][::-1],'zh_soff')
        if LV>=0:
            for x,y in((313,79),(316,80),(406,84),(407,79),(407,69)):b.box(x,x+1.6,y,y+1.1,H-.25,H+1.0,'acbox','b')
def libground():
    """podium of the library: black granite ring under the cone, ring path, curved grass terraces to 学堂路, soft slope to the garden, stair up from the north street"""
    b=B('terraces_library');X=lambda r,a,z:(LC[0]+r*math.cos(math.radians(a)),LC[1]+r*math.sin(math.radians(a)),z);st=2.5 if LV>1 else 4 if LV>0 else 8
    def ringf(r0,r1,a0,a1,z0,z1,m):
        n=max(1,round((a1-a0)/st))
        for i in range(n):
            a,c=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n;f0=r0 if callable(r0) else lambda q:r0;f1=r1 if callable(r1) else lambda q:r1;b.face([X(f1(a),a,z1),X(f1(c),c,z1),X(f0(c),c,z0),X(f0(a),a,z0)],m)
    ringf(21.4,25.6,135,392,Zl,Zl,'zh_blackst');ringf(25.6,28.2,140,390,Zl,Zl,'grass');ringf(28.2,30.0,148,386,Zl,Zl,'zh_grey')
    ringf(25.6,30.0,133,140,Zl,Zl,'zh_cream2');ringf(28.2,30.0,140,148,Zl,Zl,'zh_cream2')
    rm=lambda a:min(45.0,38.3/max(.2,-math.cos(math.radians(a))));R0=30.0
    a0,a1=194,262;n=5;dz=Zl/n
    for i in range(n):
        ri=lambda a,i=i:R0+(rm(a)-R0)*i/n+(.0);rj=lambda a,i=i:R0+(rm(a)-R0)*(i+1)/n
        z=Zl-dz*i;ringf(ri,lambda a:rj(a)-.32,a0,a1,z,z-.02,'grass');ringf(lambda a:rj(a)-.32,rj,a0,a1,z+.03,z+.03,'zh_cream2')
        m=max(1,round((a1-a0)/st))
        for k in range(m):a,c=a0+(a1-a0)*k/m,a0+(a1-a0)*(k+1)/m;b.face([X(rj(a),a,z-dz),X(rj(c),c,z-dz),X(rj(c),c,z+.03),X(rj(a),a,z+.03)],'zh_grey');b.face([X(rj(a)-.32,a,z-.02),X(rj(a)-.32,a,z+.03),X(rj(c)-.32,c,z+.03),X(rj(c)-.32,c,z-.02)],'zh_grey')
        for a,sg in((a0,1),(a1,-1)):f=[X(ri(a),a,0),X(rj(a),a,0),X(rj(a),a,z+.03),X(ri(a),a,z+.03)];b.face(f[::sg],'zh_grey')
    aw=163;ringf(R0,rm,aw,a0,Zl,.02,'zh_cream2');f=[X(R0,aw,0),X(rm(aw),aw,0),X(rm(aw),aw,.02),X(R0,aw,Zl)];b.face(f,'zh_grey');f=[X(rm(a0),a0,0),X(R0,a0,0),X(R0,a0,Zl),X(rm(a0),a0,.02)]
    ringf(R0,38.0,a1,380,Zl,.0,'grass')
    for r0,r1,a in((21.4,25.6,392),(25.6,28.2,390),(28.2,30.0,386)):b.face([X(r1,a,0),X(r0,a,0),X(r0,a,Zl),X(r1,a,Zl)],'zh_grey')      # east end of the podium
    b.face([X(38,380,0),X(R0,380,0),X(R0,380,Zl)],'zh_grey')
    for q,p0,p1 in((25.6,390,392),(28.2,386,390),(30.0,380,386)):
        for i in range(2):a,c=p0+(p1-p0)*i/2,p0+(p1-p0)*(i+1)/2;b.face([X(q,a,0),X(q,c,0),X(q,c,Zl),X(q,a,Zl)],'zh_grey')
    
    # stair along the west wall, from the street in the north up to the entrance court
    ns=12
    for i in range(ns):y=85.5-i*.75;b.box(305.9,309.4+(85-y)*.05,66 if i<ns-1 else 66,y,Zl*i/ns,Zl*(i+1)/ns,'zh_step2','bs' if i else 'bs')
    for p,q in(((305.45,66),(305.45,60.5)),((305.45,86),(305.45,66))):
        with edge(b,p,q):L=math.dist(p,q);b.box(0,L,-.15,.15,0,Zl+.35,'zh_grey','b')
    ps=[(305.6,66),(305.6,60.6),X(R0,163,0)[:2],X(R0,155,0)[:2],X(R0,148,0)[:2],(311.2,66.02)];b.fill([(*p,Zl) for p in ps],'zh_cream2');b.face([(*ps[0],0),(*ps[1],0),(*ps[1],Zl),(*ps[0],Zl)],'zh_grey');b.face([(*ps[1],0),(*ps[2],0),(*ps[2],Zl),(*ps[1],Zl)],'zh_grey')
    if LV>=0:                                              # louvred air shaft beside the entrance
        with b.at(309.3,43.4,0,118):
            b.box(-1.4,1.4,-.65,.65,0,Zl+2.3,'zh_dgrey','b')
            for i in range(9):z=Zl+.5+i*.18;b.box(-1.2,1.2,-.69,-.65,z,z+.08,'zh_steel','n');b.box(-1.2,1.2,.65,.69,z,z+.08,'zh_steel','s')
    return b.build()
# ================================================================== 蒙民伟人文楼
def slotr(b,x0,x1,z0,z1,n=6,st=2,g='glass_b'):
    """deep upright slot, sides stepped inwards, full-height glazing"""
    y=0;a,c=x0,x1
    if LV<0:b.face([(x0,-.0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1)],g);return
    for i in range(st):
        rev(b,a,c,z0,z1,y,y+.42,'zh_r1');y+=.42;d=.26
        for p,q in((a,a+d),(c-d,c)):b.face([(p,y,z0),(q,y,z0),(q,y,z1),(p,y,z1)],'zh_r0')
        a+=d;c-=d
    rev(b,a,c,z0,z1,y,y+.3,'zh_r1');gl(b,a,c,z0,z1,y+.3,1,n,g)
def ofins(b,X,z0,z1,y,d=.55,w=.75):
    for x in X:b.box(x-w/2,x+w/2,y-d,y,z0,z1,'zh_fin','bt')
def renwen(s):
    H=17.2;Zh=8.4;NW,SW,SM,SE,NE,NM=(313.33,-4.75),(318.9,-33.9),(337.2,-31.6),(413.0,-28.6),(412.0,3.8),(345.6,1.8)
    with W(s) as b:
        # west front: stone box over the glazed hall
        with edge(b,NW,SW):
            L=math.dist(NW,SW);X=[L-L*q for q in(.172,.302,.425,.545,.663,.777,.887)];o=[(x-2.2,x,10.1,16.35) for x in X]
            wal(b,'R',0,L,Zh,H,o);[slotr(b,*q) for q in o];wal(b,'R',L-4.6,L,0,Zh);rev(b,L-6,L-4.6,0,Zh,0,1.6,'R','lbt')
            b.box(.9,2.3,.25,1.5,0,Zh,'zh_r0','tb');
            vtext(b,'蒙民伟人文楼',L-2.35,H-1.35,.78,'zh_gold',LI);P=[b.M[-1]@V(q) for q in((0,0,0),(L-4.6,0,0),(L-4.6,1.6,0))]
        I=b.M[-1].inverted();P=[I@q for q in P];A_=(319.0,-3.6);B_=(P[2].x,P[2].y)
        b.fill([(x,y,Zh) for x,y in(( NW[0],NW[1]),A_,B_,(P[1].x,P[1].y))],'zh_soff')
        with edge(b,A_,B_):
            L=math.dist(A_,B_);gl(b,0,L,0,Zh,0,18,1,'zh_glassd',zs=[.05,2.7,3.6,5.2,6.8,Zh-.05]);ofins(b,(.9,2.5,4.4,13.6,16.4,L-.5),0,Zh,0)
            if LV>=0:b.lathe([(1.35,0),(1.35,2.6)],'zh_glassd',20,8.7,-.5);b.lathe([(1.45,2.6),(1.45,3.0),(0,3.0)],'zh_steel',20,8.7,-.5);[b.tube((8.7+1.36*math.cos(q),-.5+1.36*math.sin(q),0),(8.7+1.36*math.cos(q),-.5+1.36*math.sin(q),2.6),.05,'zh_steel',5) for q in [math.pi+math.pi*i/4 for i in range(5)]]
        # north side, bent: slots above, orange-lined recess with stone piers below
        def low(L,x0,x1,dep=3.0,ends=(1,-1)):
            b.face([(x0,0,Zh),(x0,dep,Zh),(x1,dep,Zh),(x1,0,Zh)],'zh_soff');gl(b,x0,x1,0,Zh,dep,max(1,round((x1-x0)/1.4)),1,'zh_glassd',zs=[.05,2.7,3.6,5.2,6.8,Zh-.05])
            for x,e in((x0,1),(x1,-1)):
                if e in ends:f=[(x,0,0),(x,dep,0),(x,dep,Zh),(x,0,Zh)];cla(b,f if e>0 else f[::-1],'R')
            n=max(1,round((x1-x0)/2.8));ofins(b,[x0+(x1-x0)*(i+.5)/n for i in range(n)],0,Zh,dep)
        with edge(b,NM,NW):
            L=math.dist(NM,NW);o=[(1.0+i*2.75,2.65+i*2.75,9.6,16.35) for i in range(7)];pn=(L-9.4,L-5.6,9.6,16.1);wal(b,'R',0,L,Zh,H,o+[pn]);[slotr(b,*q) for q in o]
            rev(b,*pn,0,.5,'zh_r1');cla(b,[(pn[0],.5,pn[2]),(pn[1],.5,pn[2]),(pn[1],.5,pn[3]),(pn[0],.5,pn[3])],'R')
            low(L,0,L-7.0,ends=(-1,));wal(b,'R',L-7.0,L-5.4,0,Zh)
            for i in range(4):b.box(1.8+i*5.6,3.0+i*5.6,.0,1.0,0,Zh,'zh_r0','tb')
            f=[(L-5.4,0,0),(L-5.4,3,0),(L-5.4,3,Zh),(L-5.4,0,Zh)];cla(b,f,'R')
        with edge(b,NE,NM):
            L=math.dist(NE,NM);E_=14.5;o=[(2.6+i*2.75,4.1+i*2.75,1.0 if i<4 else 9.6,16.35) for i in range(22)];wal(b,'R',0,E_,0,H,o[:4]);wal(b,'R',E_,L,Zh,H,o[4:]);[slotr(b,*q,n=10 if q[2]<2 else 6) for q in o]
            low(L,E_,L,ends=(1,));
            for i in range(9):b.box(E_+2.4+i*5.6,E_+3.6+i*5.6,.0,1.0,0,Zh,'zh_r0','tb')
        with edge(b,SE,NE):
            L=math.dist(SE,NE);o=[(4.9+i*2.47,6.15+i*2.47,.35,16.0) for i in range(9)];wal(b,'R',0,L,0,H,o)
            for q in o:
                if LV<0:slotr(b,*q)
                else:rev(b,*q,0,.55,'zh_r1');gl(b,*q,.55,1,1,'glass_b',zs=[.4,1.4,3.1,4.3,5.4,7.1,8.3,9.4,11.1,12.3,13.4,15.0,15.95])
        # south side: recess with orange fins, long projecting frame, orange glazed base
        with edge(b,SM,SE):
            L=math.dist(SM,SE);r0,r1=L-15.2,L-4.9;wal(b,'R',r1,L,0,H);wal(b,'R',r0,r1,16.1,H);wal(b,'R',r0-3.4,r0,0,H);rev(b,r0,r1,0,16.1,0,2.6,'R','b')
            gl(b,r0,r1,0,16.1,2.6,8,5,'zh_glassd');b.box(r0,r1,.7,2.6,4.9,5.4,'zh_soff','new');ofins(b,[r0+.5+i*(r1-r0-1)/11 for i in range(12)],5.2,16.1,1.5,.75,.42)
            x0,x1=6.5,r0-3.4;yo=-2.5;zb,zt=8.0,15.7;wal(b,'R',0,x1,zt-.0,H);wal(b,'R',0,x0,Zh,zt,[(1,x0,9.4,zt)]);rev(b,1,x0,9.4,zt,0,1.6,'R');gl(b,1,x0,9.4,zt,1.6,3,3,'glass_b');rail(b,[(1,.1,9.4),(x0,.1,9.4)],1.05,'zh_steel',False)
            for a,c in((x0,x0+.55),(x1-.55,x1)):b.box(a,c,yo,0,zb,zt,'zh_r0','bt')
            b.box(x0,x1,yo,0,zt,zt+.55,'zh_r2','n');b.box(x0,x1,yo,0,zb-.35,zb+.45,'zh_r2','n');gl(b,x0+.55,x1-.55,zb+.45,zt,-.4,round((x1-x0)/1.3),3,'glass_b')
            if LV<0:b.face([(x0+.55,-1.9,zb+.45),(x0+.56,-1.9,zb+.45),(x0+.56,-1.9,zt),(x0+.55,-1.9,zt)],'zh_r0')
            n=round((x1-x0)/2.3)
            for i in range(1,n):x=x0+(x1-x0)*i/n;b.box(x-.3,x+.3,yo+.35,-.4,zb+.45,zt,'zh_r0','btn')
            rail(b,[(x0+.6,yo+.12,zb+.45),(x1-.6,yo+.12,zb+.45)],.9,'zh_steel',False)
            low(L,0,x1,1.8);
        with edge(b,SW,SM):
            L=math.dist(SW,SM);wal(b,'R',0,L,Zh,H,[(L-7,L-.01,9.4,15.7)]);rev(b,L-7,L,9.4,15.7,0,1.6,'R');gl(b,L-7,L,9.4,15.7,1.6,5,3,'glass_b');wal(b,'R',0,2.2,0,Zh);low(L,2.2,L,1.8);rail(b,[(L-7,.1,9.4),(L,.1,9.4)],1.05,'zh_steel',False)
        q=[SW,SM,SE,NE,NM,NW];ct=[(389,-17.4),(403,-16.8),(402.6,-8.2),(388.6,-8.8)];rf(b,q,H,'roof_mid',.6,'zh_r2',[ct]);b.fill([(x,y,6) for x,y in ct],'zh_glassd');zr=H-.6 if LV>=0 else H
        for i in range(4):p,k=ct[i],ct[(i+1)%4];b.face([(*k,6),(*p,6),(*p,zr),(*k,zr)],'zh_fin')
        with b.at(363,-12,zr,2):b.box(-3.6,3.6,-5.2,5.2,0,.5,'zh_grey','b');b.box(-3.4,3.4,-5,5,.5,.75,'glass_blue','b')
        plant(b,s.rng,322,356,-22,-4,zr,20);plant(b,s.rng,368,386,-20,-2,zr,16);plant(b,s.rng,390,408,-7,1,zr,7)
# ================================================================== 新土木馆
def fins(b,x0,x1,z0,n,h=3.3,back='dark',pit=.9,yo=-.95,cl_=0,cr_=0):
    """storeys of upright olive glass fins in dark steel frames before a gallery; back wall 'dark' glazing or 'light' render with a ribbon window"""
    z1=z0+n*h
    if LV<0:
        b.face([(x0,0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1)],'zh_glassd' if back=='dark' else 'zh_beige');m=max(1,round((x1-x0)/2.7))
        for i in range(n+1):z=z0+i*h;b.box(x0,x1,yo,0,z-.15,z+.15,'zh_steel','n')
        for i in range(m):x=x0+(x1-x0)*(i+.5)/m;b.face([(x-.45,yo,z0),(x+.45,yo,z0),(x+.45,yo,z1),(x-.45,yo,z1)],'zh_olive')
        return
    if not cl_:b.face([(x0,0,z0),(x0,.9,z0),(x0,.9,z1),(x0,0,z1)],'zh_steel')      # gallery ends; cl_/cr_: the gallery turns the corner there
    if not cr_:b.face([(x1,.9,z0),(x1,0,z0),(x1,0,z1),(x1,.9,z1)],'zh_steel')
    for i in range(n):
        z=z0+i*h;g0,g1=x0+cl_*.9,x1-cr_*.9
        if back=='dark':gl(b,g0,g1,z,z+h,.9,round((x1-x0)/1.8),2,'glass_b');b.face([(g0,.88,z+h-.75),(g1,.88,z+h-.75),(g1,.88,z+h),(g0,.88,z+h)],'zh_soff')
        else:
            o=(x0+.9,x1-.9,z+.35,z+2.35);wal(b,'zh_beige',x0,x1,z,z+h,[o],.9);rev(b,*o,.9,1.05,'zh_beige');gl(b,*o,1.05,round((x1-x0)/1.5),1,'glass_b')
        b.face([(x0,yo+.32,z+.02),(x1,yo+.32,z+.02),(x1,.9,z+.02),(x0,.9,z+.02)],'zh_grey');rail(b,[(x0,yo+.62,z+.01),(x1,yo+.62,z+.01)],1.0,'steel',False,3.6)
    for i in range(n+1):z=z0+i*h;b.box(x0,x1,yo+.32,.9,z-.28,z+.02,'zh_steel','nt' if i<n else 'n');b.box(x0,x1,yo+.02,yo+.32,z-.24,z-.12,'zh_steel','')
    m=round((x1-x0)/pit)
    for i in range(m+1):
        x=min(x1-.06,max(x0+.06,x0+(x1-x0)*i/m))
        for j in range(n):
            z=z0+j*h;a,c=z+.02,z+h-.26
            if LV>0:b.box(x-.055,x+.055,yo-.12,yo-.06,a,c,'zh_steel','');b.box(x-.055,x+.055,yo+.36,yo+.42,a,c,'zh_steel','');b.box(x-.03,x+.03,yo-.06,yo+.36,a+.05,c-.05,'zh_olive','sn')
            else:b.box(x-.04,x+.04,yo-.1,yo+.4,a,c,'zh_olive','nbt')
def tumu(s):
    with W(s) as w:
        b=w.at(423.1,4.77,0,2.45);yl=77.3;hs=3.3;z1=3.9;zw=z1+3*hs;zh=zw+hs;ya,yb=5.2,23.8
        def base(x0,x1,ops=()):
            b.face([(x0,0,z1-.28),(x0,.8,z1-.28),(x1,.8,z1-.28),(x1,0,z1-.28)],'zh_steel');wal(b,'redbrick',x0,x1,0,z1-.28,ops,.8);b.face([(x0,0,0),(x0,.8,0),(x0,.8,z1-.28),(x0,0,z1-.28)],'redbrick');b.face([(x1,.8,0),(x1,0,0),(x1,0,z1-.28),(x1,.8,z1-.28)],'redbrick')
            for o in ops:rev(b,*o,.8,.95,'redbrick');gl(b,*o,.95,2,2,'zh_glassd')
        # west wing: brick ground floor, three storeys of fins
        with edge(b,(0,yl),(0,yb)):L=yl-yb;base(0,L,[(3+i*7.2,5.2+i*7.2,.9 if i%3 else 0,3.0) for i in range(7)]);fins(b,0,L,z1,3,cl_=1)
        with edge(b,(0,ya),(0,0)):base(0,ya,[(1.4,3.4,0,2.8)]);fins(b,0,ya,z1,3)
        with edge(b,(10.9,yl),(0,yl)):wal(b,'redbrick',0,10.9,0,z1);fins(b,0,10.9,z1,3,cr_=1)
        b.fill([(x,y,zw-.02) for x,y in R(0,14.6,0,yl)],'roof_mid');b.box(-.72,.2,0,yl,zw-.02,zw+.22,'zh_steel')
        # entrance block: one storey higher, light wall behind the fins, bare concrete portal
        with edge(b,(0,yb),(0,ya)):
            L=yb-ya;fins(b,0,L,z1+hs,3,hs,'light');b.face([(-.03,.9,zw),(-.03,0,zw),(-.03,0,zh),(-.03,.9,zh)],'zh_steel');zc,zo=8.0,6.5;yp=-2.0;b.face([(2.5,yp+.1,zo-.55),(2.5,1.4,zo-.55),(L-2.6,1.4,zo-.55),(L-2.6,yp+.1,zo-.55)],'zh_soff')
            wal(b,'C',-.6,L+.6,0,zc,[(2.5,L-2.6,0,zo)],yp);b.box(2.5,L-2.6,yp+.1,1.4,zo-.55,zo,'zh_steel','ewn');rev(b,2.5,L-2.6,0,zo,yp,yp+.1,'zh_conc','lrb')
            for x,e in((2.5,1),(L-2.6,-1)):f=[(x,yp,0),(x,1.4,0),(x,1.4,zo),(x,yp,zo)];cla(b,f if e>0 else f[::-1],'C')
            for x,e in((-.6,-1),(L+.6,1)):f=[(x,.8,0),(x,yp,0),(x,yp,zc),(x,.8,zc)];cla(b,f if e<0 else f[::-1],'C')
            b.face([(-.6,yp,zc),(L+.6,yp,zc),(L+.6,.8,zc),(-.6,.8,zc)],'zh_grey')
            gl(b,2.5,L-2.6,0,zo-.55,1.4,10,1,'zh_glassd','zh_steel',zs=[.05,2.95,3.75,zo-.6],t=.09)
            if LV>=0:b.lathe([(1.75,0),(1.75,2.65)],'zh_glassd',24,8.0,1.2);b.lathe([(1.85,2.65),(1.85,3.0),(0,3.0)],'zh_steel',24,8.0,1.2);[b.tube((8+1.77*math.cos(q),1.2+1.77*math.sin(q),0),(8+1.77*math.cos(q),1.2+1.77*math.sin(q),2.65),.05,'zh_steel',5) for q in [math.pi+math.pi*i/5 for i in range(6)]]
            if LV>1: # tie holes of the shuttering
                for i in range(16):
                    for j in range(3 if 0 else 8):
                        x,z=-.2+i*1.27,.5+j*1.0
                        if not(2.4<x<L-2.5 and z<zo+.1):b.fill([(x+.025*math.cos(q*math.pi/3),yp-.004,z+.025*math.sin(q*math.pi/3)) for q in range(6)],'grille')
            vtext(b,'新土木館',.8,zc-1.3,1.0,'zh_red',LI,.08,1.1,yp)
        with edge(b,(14.6,yb),(0,yb)):fins(b,0,14.6,zw,1,cr_=1)
        with edge(b,(0,ya),(14.6,ya)):wal(b,'zh_beige',0,14.6,zw,zh)
        with edge(b,(0,0),(49,0)):wal(b,'redbrick',0,49,0,z1);gl(b,0,49,z1,zw,0,28,6,'glass_b')
        with edge(b,(14.6,ya),(14.6,yb)):wal(b,'zh_beige',0,yb-ya,zw-.1,zh)
        b.fill([(x,y,zh-.02) for x,y in R(0,14.6,ya,yb)],'roof_mid');b.box(-.72,.2,ya,yb,zh-.02,zh+.25,'zh_steel');b.box(8,12,8,14,zh,zh+1.3,'acbox','b')
        # laboratory hall: pale panels, strip of teal roof lights along both sides
        x0,x1,y0,y1=10.9,46.3,16.0,87.0;zt=17.3
        for p,q,za in(((x0,yl),(x0,y0),zw),((x0,y1),(x0,yl),0),((x1,y0),(x1,y1),0),((x1,y1),(x0,y1),0),((x0,y0),(x1,y0),13)):
            with edge(b,p,q):
                L=math.dist(p,q);o=[] if za or L<20 else [(2+i*5.4,3.6+i*5.4,1.2,11.5) for i in range(int((L-3)//5.4))];wal(b,'zh_white',0,L,za,zt-1.35,o);gl(b,0,L,zt-1.35,zt-.1,0,round(L/1.8),1,'glass_green','alu_grey');b.box(0,L,-.12,.0,zt-.12,zt+.1,'zh_steel')
                for k in o:rev(b,*k,0,.4,'zh_white');gl(b,*k,.4,1,7,'glass_b')
        b.fill([(x,y,zt) for x,y in R(x0,x1,y0,62)],'roof_pale');b.box(x0+3.4,x1-4,62,y1-.5,zt,zt+.12,'zh_roof','b');b.fill([(x,y,zt) for x,y in R(x0,x1,62,y1)],'roof_pale')
        for q in((x0+3,x0+3.2),(x1-3.8,x1-3.6)):b.box(*q,y0+2,y1-1,zt,zt+.5,'zh_grey','b')
        for p,q in(((0+14.6,0),(49,0)),((14.6,ya),(14.6,0)),((49,0),(49,16)),((49,16),(46.3,16))):
            with edge(b,p,q):L=math.dist(p,q);wal(b,'zh_beige',0,L,zw-.1 if q[1]==0 else 0,15.4)
        b.fill([(x,y,15.38) for x,y in R(14.6,49,0,16)],'roof_mid');plant(b,s.rng,18,46,2,14,15.4,5);w.pop()
        # south block with a roof light, same fins all round (its fronts have not been photographed)
        b=w.at(419.47,-26.37,0,2.45);X,Y=54.6,30.4
        for p,q in(((0,0),(X,0)),((X,0),(X,Y)),((X,Y),(0,Y)),((0,Y),(0,0))):
            with edge(b,p,q):L=math.dist(p,q);b.face([(0,0,z1-.28),(0,.8,z1-.28),(L,.8,z1-.28),(L,0,z1-.28)],'zh_steel');o=[(2.5+i*5.4,5.5+i*5.4,.0 if i%4==2 else .9,3.0) for i in range(int((L-3)//5.4))];wal(b,'redbrick',.8,L-.8,0,z1-.28,o,.8);[(rev(b,*k,.8,.95,'redbrick'),gl(b,*k,.95,3,2,'zh_glassd')) for k in o];fins(b,0,L,z1,4,cl_=1,cr_=1)
        b.fill([(x,y,zh-.02) for x,y in R(0,X,0,Y)],'roof_mid');b.sweep(R(0,X,0,Y),[(.72,zh-.02),(.72,zh+.25),(-.2,zh+.25),(-.2,zh-.02)],'zh_steel',True)
        for i in range(4):x,y=[(0,0),(X,0),(X,Y),(0,Y)][i]
        b.box(11,28,8.5,19.5,zh,zh+.7,'zh_grey','b');b.box(11.3,27.7,8.8,19.2,zh+.7,zh+.95,'glass_blue','b');plant(b,s.rng,30,50,6,24,zh,14);plant(b,s.rng,3,10,6,24,zh,4);w.pop()
# ================================================================== 何善衡馆 (土木馆)
def grid(b,rg,m,L,z0,fl,S,mg=1.0,skip=(),x0=0,top=None,lv=None):
    """wall with a regular window grid: fl = storey heights, S = style, skip = (x0,x1,z0,z1) zones without windows"""
    lv=LV if lv is None else lv;n=max(1,round((L-x0-2*mg)/S['bay']));bw=(L-x0-2*mg)/n;ops=[];z=z0
    for h in fl:
        for i in range(n):
            x=x0+mg+bw*(i+.5);o=(x-S['w']/2,x+S['w']/2,z+S['sill'],z+S['sill']+S['h'])
            if not any(o[1]>k[0] and o[0]<k[1] and o[3]>k[2] and o[2]<k[3] for k in skip):ops.append(o)
        z+=h
    wal(b,m,x0,L,z0,top or z,ops+[k for k in skip if len(k)>4 and k[4]])if 0 else wal(b,m,x0,L,z0,top or z,ops)
    for o in ops:context.win(b,(o[0]+o[1])/2,o[2],S,m,lv,rg,S['w'],S['h'])
def hesh(s):
    rg=s.rng;Wh,Rb='zh_white','redbrick';F=[.8,4.7,8.6,12.5,16.4];H=17.6
    with W(s) as w:
        b=w.at(486.18,-14.47,0,2.25);X=27.4;D=10.7
        def g(*o,nx=2,nz=2,d=.18,m=Wh):rev(b,*o,0,d,m);gl(b,*o,d,nx,nz,'zh_glassd' if o[1]-o[0]>6 else 'glass_b' if _h(int(o[0]*9),int(o[2]),3) else 'glass_c','alu_dark',.06,.05)
        with edge(b,(0,0),(X,0)):
            o1=[(.4,3.3),(4.4,7.3),(8.2,10.9),(13.0,15.7),(16.3,18.7)];o2=[(.8,3.1),(4.9,7.2),(8.8,11.1),(12.7,15.0),(16.6,19.0)];o3=[(.3,3.8),(4.2,7.7),(8.8,11.1),(12.7,15.0),(16.6,19.0)]
            G1=[(a,c,1.95,4.15) for a,c in o1];G2=[(a,c,6.45,8.35) for a,c in o2];G3=[(a,c,10.35,12.05) for a,c in o3];R4=(16.5,18.9,13.7,15.8);RR=(20.0,26.7,13.75,15.85);WW=(20.1,26.9,6.6,12.15)
            wal(b,Rb,0,X,0,4.6,G1+[(19.4,26.2,.8,4.4)]);wal(b,Wh,0,X,4.6,H,G2+G3+[R4,RR,WW])
            for q in G1:g(*q,nx=3,nz=2,m=Rb)
            for q in G2+G3:g(*q,nx=2 if q[1]-q[0]<3 else 3)
            g(*R4,nx=3);g(*RR,nx=6);g(*WW,nx=6,nz=4);g(19.4,26.2,.8,4.4,nx=5,nz=1,d=.3,m=Rb)
            if LV>0:
                for q in G1:                                       # lattice guards
                    for i in range(1,8):x=q[0]+(q[1]-q[0])*i/8;b.box(x-.015,x+.015,.03,.05,q[2],q[3],'white','nbt')
                    for z in(.3,.75,1.4,1.85):b.box(q[0],q[1],.03,.05,q[2]+z-.015,q[2]+z+.015,'white','nwe')
            for x in(3.85,7.75,11.4,12.4,16.0,19.05):b.box(x-.28,x+.28,-.14,0,0,4.5,Rb,'nb')
            b.box(0,19.4,-.1,0,0,.8,'zh_grey','n')
            # projecting white panels, stepped back to the east, and the top-floor box with twelve fins
            b.box(0,8.0,-1.5,0,4.45,6.35,Wh,'n');b.box(0,12.0,-1.0,0,8.35,10.2,Wh,'n')
            bx=(.0,16.0,-1.15);O4=[(.45+i*1.275,.45+i*1.275+.98,13.65,15.85) for i in range(12)];wal(b,Wh,0,16,12.15,H+.15,O4,-1.15)
            with b.at(0,-1.15):[g(*q,nx=1,nz=1,d=.3) for q in O4]
            for i in range(13):x=.45+i*1.275-.15;b.box(max(0,x-.09),x+.09,-1.4,-1.15,13.45,16.0,Wh,'n')
            for x,e in((0,-1),(16,1)):f=[(x,0,12.15),(x,-1.15,12.15),(x,-1.15,H+.15),(x,0,H+.15)];b.face(f if e<0 else f[::-1],Wh)
            b.face([(0,0,12.15),(16,0,12.15),(16,-1.15,12.15),(0,-1.15,12.15)],Wh);b.face([(0,-1.15,H+.15),(16,-1.15,H+.15),(16,0,H+.15),(0,0,H+.15)],Wh)
            b.tube((19.45,-.1,.3),(19.45,-.1,15.4),.06,'pipe',6);b.box(19.25,19.65,-.25,0,15.4,15.7,'pipe','n')
        with edge(b,(X,0),(X,84.7)):
            E=84.7;WW=(.6,9.0,6.6,12.15);RR=(.7,9.0,13.75,15.85);wal(b,Wh,0,9.6,4.6,H,[WW,RR]);g(*WW,nx=7,nz=4);g(*RR,nx=6);wal(b,Rb,0,9.6,0,4.6,[(1.4,9.2,.8,4.4)]);g(1.4,9.2,.8,4.4,nx=6,nz=1,d=.3,m=Rb)
            q=[(9.4,0),(9.4,-1.2),(10.6,-2.3),(14.2,-2.3),(14.8,-1.6),(14.8,0)];b.prism(q,0,18.8,Rb,True,False,'conc')     # brick pier with the names
            vtext(b,'土木馆',12.3,12.0,1.05,'ink',LI,.1,1.35,-2.3);vtext(b,'何善衡楼',11.6,3.75,.5,'ink',LI,.05,1.15,-2.3)
            Sw=style(bay=3.6,w=2.0,h=1.85,sill=1.2,cols=3,rows=2,fr='alu_dark',sm=None,lint=None,curt=.2,ac=.3);Sn=style(bay=1.45,w=.95,h=1.9,sill=1.15,cols=1,rows=2,fr='alu_dark',sm=None,lint=None,ac=.12)
            with b.at(14.8,0):grid(b,rg,'zh_pink',21.4,.8,[3.9]*3,Sw);grid(b,rg,'zh_pink',21.4,12.5,[3.9],Sn,top=16.6);b.box(0,21.4,-.08,0,0,.8,'zh_grey','n')
            with b.at(36.2,0):
                L=48.5;grid(b,rg,'zh_pink',L,.8,[3.9]*2,Sw);grid(b,rg,Wh,L,8.6,[3.9]*2,Sw,top=17.0);b.box(0,L,-.08,0,0,.8,'zh_grey','n')
                for z in(8.5,12.4,16.7):b.box(0,L,-.75,0,z-.2,z+.25,Wh,'n')          # white frame with crossed braces before the two upper floors
                n=9
                for i in range(n+1):x=L*i/n;b.box(max(0,x-.2),min(L,x+.2),-.75,-.35,8.7,16.5,Wh,'bt')
                if LV>=0:
                    for i in range(n):
                        for z in(8.75,12.65):
                            a,c=L*i/n+.2,L*(i+1)/n-.2;b.tube((a,-.55,z),(c,-.55,z+3.5),.11,Wh,5);b.tube((a,-.55,z+3.5),(c,-.55,z),.11,Wh,5)
                b.box(2,13,-3.4,0,0,8.4,'zh_pink','bn');b.box(5.5,8.5,-3.43,-3.4,.8,3.6,'zh_glassd','n');b.box(4.6,9.4,-5.4,-3.4,3.8,4.6,'conc','n');b.box(4.9,9.1,-5.2,-3.4,0,.75,'granite','bn')
                for q in((3,4.4),(9.8,11.2),(5.8,8.2)):gl(b,*q,5.8,7.6,-3.42,2,2,'glass_b')
        for p,q,m,fl in(((X,84.7),(-4.2,84.7),'zh_pink',[3.9]*4),((-4.2,84.7),(-4.2,36.2),'zh_pink',[3.9]*4),((-4.2,36.2),(11.5,36.2),'zh_pink',[3.9]*4),((11.5,36.2),(11.5,D),'zh_pink',[3.9]*4),((11.5,D),(0,D),Wh,[3.9]*4),((0,D),(0,0),Wh,[3.9]*4)):
            with edge(b,p,q):
                L=math.dist(p,q);S=style(bay=3.6,w=2.0,h=1.85,sill=1.2,cols=3,rows=2,fr='alu_dark',sm=None,lint=None,curt=.2,ac=.2);wal(b,Rb if m==Wh else m,0,L,0,.8);grid(b,rg,m,L,.8,fl,S,top=H if m==Wh else 16.6 if p[0]==q[0]==11.5 else 17.0)
        with edge(b,(11.5,14.8),(11.5,D)):wal(b,Wh,0,14.8-D,16.6,H)
        rf(b,[(0,0),(X,0),(X,14.8),(11.5,14.8),(11.5,D),(0,D)],H,'roof_mid',.7,'conc')
        with edge(b,(11.5,36.2),(X,36.2)):wal(b,'zh_pink',0,X-11.5,15.9,17.0)
        with edge(b,(X,14.8),(11.5,14.8)):wal(b,Wh,0,X-11.5,16.5,H)
        rf(b,R(11.5,X,14.8,36.2),16.6,'roof_mid',.6,'conc');rf(b,R(-4.2,X,36.2,84.7),17.0,'roof_dark',.6,'conc')
        # granite canopy round the entrance corner, its rail, steps
        x0,x1,y0,y1=19.9,31.2,-3.1,9.4;zc0,zc1=4.45,6.45
        cl(b,'zh_grey',x0,x1,y0,y1,zc0,zc1,'t');b.face([(x0,y0,zc1-.05),(x1,y0,zc1-.05),(x1,y1,zc1-.05),(x0,y1,zc1-.05)],'zh_grey')
        if LV>0:
            for x in [x0+i*1.13 for i in range(1,10)]:b.box(x-.008,x+.008,y0-.004,y0,zc0,zc1,'zh_blackst','nbt')
            for y in [y0+i*1.14 for i in range(1,11)]:b.box(x1,x1+.004,y-.008,y+.008,zc0,zc1,'zh_blackst','wbt')
        z=zc1-.05;rail(b,[(x0+.1,-.1,z),(x0+.1,y0+.15,z),(x1-.15,y0+.15,z),(x1-.15,y1-.1,z)],.5,'steel',False,2.2)
        cl(b,Rb,26.2,27.55,-.3,1.3,0,zc0,'tb')
        for i,z in enumerate((.95,1.55,2.15,2.75)):b.box(26.4,27.3,-.34,-.3,z,z+.45,['gold','ink','steel','gold'][i],'n')
        for i in range(5):e=(4-i)*.34;b.box(19.4-0*e,X+4.2+e,-3.6-e,9.4,.16*i,.16*(i+1),'granite','b')
        w.pop()
# ================================================================== 焊接馆
def hanjie(s):
    rg=s.rng;M='zh_pebble'
    with W(s) as w:
        b=w.at(497.34,-274.79,0,1.82);X,Y=19.3,100.25;H=12.4;zf=[1.0,4.75,8.5]
        Sg=style(w=1.5,h=2.45,cols=2,rows=2,fr='alu_dark',sm='zh_pebd',lint=None,rev=.18,curt=.5);S1=dict(Sg,h=2.25,fr='alu_white');S2=dict(Sg,h=2.0,cols=2,rows=3,fr='frame_white')
        def front(L,n,cen,porch):
            cw=5.0 if cen else 0;bw=(L-cw-1.0)/n;half=n//2;xs=[];x=.5
            for i in range(n):
                if cen and i==half:x+=cw
                xs.append(x+bw/2);x+=bw
            cx=.5+half*bw+cw/2;ops=[];W_=[(1.05,Sg),(5.1,S1),(8.75,S2)]
            for q in xs:
                for z,S in W_:ops.append((q-.75,q+.75,z,z+S['h']))
            cb=[(cx-1.35,cx+1.35,5.1,7.35),(cx-1.35,cx+1.35,8.75,10.75)] if cen else [];dr=[(cx-1.5,cx+1.5,.65,3.75)] if porch else ([(cx-1.35,cx+1.35,1.05,3.5)] if cen else [])
            wal(b,'zh_pebd',0,L,0,1.0,[(o[0],o[1],o[2],1.0) for o in dr if o[2]<1]);wal(b,M,0,L,1.0,11.0,ops+cb+[(o[0],o[1],max(1,o[2]),o[3]) for o in dr]);wal(b,'zh_pebd',0,L,11.0,H)
            for q in xs:
                for j,(z,S) in enumerate(W_):
                    context.win(b,q,z,S,M,LV,rg,1.5,S['h'])
                    if j<2 and LV>0:
                        for i in range(1,9):b.box(q-.75+i*1.5/9-.012,q-.75+i*1.5/9+.012,-.05,-.03,z,z+S['h'],'white','nbt')
                        for v in(.25,S['h']-.3):b.box(q-.75,q+.75,-.05,-.03,z+v,z+v+.03,'white','nwe')
                    if LV>0 and rg.random()<.45:a=q+rg.choice((-.35,.3));b.box(a-.42,a+.42,-.45,0,z-.75,z-.15,'acbox','n');b.fill([(a-.1+.23*math.cos(t*math.pi/6),-.455,z-.45+.23*math.sin(t*math.pi/6)) for t in range(12)],'grille')
            for o in cb+(dr if not porch else []):rev(b,*o,0,.18,M);gl(b,*o,.18,4,2,'glass_b')
            e=sorted({*[q-bw/2 for q in xs],*[q+bw/2 for q in xs]});p=[]
            for q in e:
                if not p or q-p[-1]>.3:p.append(q)
            for i,q in enumerate(p):
                a,c=max(0,q-.42),min(L,q+.42);b.box(a,c,-.10,0,1.0,10.95,M,'nb')
                if LV>=0 and i%2:b.box(q-.06,q+.06,-.24,-.12,.3,10.7,'conc','b');b.box(q-.16,q+.16,-.3,-.1,10.7,10.95,'conc','')
            b.sweep([(0,0),(L,0)],[(0,10.95),(.12,10.95),(.12,11.15),(0,11.15)],'zh_pebd');b.sweep([(-.45,0),(L+.45,0)],[(.0,H-.42),(.45,H-.26),(.5,H-.24),(.5,H),(-.3,H+.03)],'zh_pebd')
            if cen:
                for a,c in((cx-2.4,cx-1.62),(cx+1.62,cx+2.4)):b.box(a,c,-.22,0,3.9 if porch else 1.0,10.95,M,'nb')
            if porch:
                o=dr[0];rev(b,*o,0,.4,'zh_white');gl(b,*o,.4,4,1,'zh_glassd',zs=[.7,2.9,3.7]);b.box(cx-3.1,cx+3.1,-3.0,0,0,.65,'granite','bn')
                for i in range(4):b.box(cx-2.2,cx+2.2,-3.0-(i+1)*.33,-3.0-i*.33,0,.65-(i+1)*.13,'granite','bn')
                for q in(-1,1):b.box(cx+q*2.65-.45,cx+q*2.65+.45,-4.3,-3.0,0,1.05,'granite','b');b.box(cx+q*2.35-.2,cx+q*2.35+.2,-2.85,-2.45,.65,3.9,'zh_beige','bt');b.box(cx+q*2.35-.14,cx+q*2.35+.14,-.2,0,.65,3.9,'zh_beige','btn')
                for q in(-1,1):b.face([(cx+q*2.15,-2.6,.65),(cx+q*1.4,-2.6,.65),(cx+q*1.4,-2.6,3.85),(cx+q*2.15,-2.6,3.85)][::-q],'glass_b');b.face([(cx+q*2.15,-2.57,.65),(cx+q*1.4,-2.57,.65),(cx+q*1.4,-2.57,3.85),(cx+q*2.15,-2.57,3.85)][::q],'glass_b');b.box(cx+q*1.75-.42,cx+q*1.75+.42,-2.7,-2.62,2.75,3.25,'zh_gold','n')
                b.box(cx-2.75,cx+2.75,-3.1,0,3.9,4.15,'zh_white','n');b.box(cx-2.95,cx+2.95,-3.3,0,4.15,4.4,'zh_white','n')
                z=4.4;P=[(cx-2.85,-.1),(cx-2.85,-3.2),(cx+2.85,-3.2),(cx+2.85,-.1)]
                for (xa,ya),(xb,yb) in zip(P,P[1:]):
                    l=math.dist((xa,ya),(xb,yb));k=max(2,round(l/.72));at=lambda i:(xa+(xb-xa)*i/k,ya+(yb-ya)*i/k)
                    for v in(.1,.85):b.tube((xa,ya,z+v),(xb,yb,z+v),.022,'zh_white',5)
                    if LV>=0:
                        for i in range(k+1):b.tube((*at(i),z),(*at(i),z+.85),.018,'zh_white',4)
                        for i in range(k):b.tube((*at(i),z+.1),(*at(i+1),z+.85),.012,'zh_white',4);b.tube((*at(i),z+.85),(*at(i+1),z+.1),.012,'zh_white',4)
        with edge(b,(X,0),(X,Y)):front(Y,28,True,True)
        with edge(b,(0,Y),(0,0)):front(Y,28,True,False)
        with edge(b,(0,0),(X,0)):front(X,5,False,False)
        with edge(b,(X,Y),(0,Y)):front(X,5,False,False)
        rf(b,R(0,X,0,Y),H,'roof_dark',.35,'zh_pebd')
        if LV>=0:
            for y in(20,48,76):b.box(8,11,y,y+2.4,H-.35,H+1.0,'conc','b')
        w.pop()
from b_mengmw_yinyue import yinyue  # 蒙民伟音乐厅, rebuilt from photographs (blender/b_mengmw_yinyue.py)
from b_mengmw_renwen import renwen  # 蒙民伟人文楼, rebuilt from photographs (blender/b_mengmw_renwen.py)
SPEC={158112141:xuetang,226671389:xiaoshi,226671400:yinyue,226671429:library,80717723:renwen,1178099039:tumu,83799497:hesh,83805169:hanjie}
def extra():return [plaza(),libground()]+([lanterns()] if LV>=0 else [])
build=zone(SPEC,extra)
