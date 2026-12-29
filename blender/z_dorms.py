"""Zone "dorms": 1-3 (and 4) hao lou with the big Chinese roofs, the southern and northern student slabs, Xin Zhai, the canteens Tingtao / Dingxiang / Wenxin (now Ning Zhai) / Qingfen, Schwarzman College.
Evidence: research/bld_student.md, ref/bld_student/*, research/sat.jpg.  Coordinates are in each building's own frame (Bld)."""
import context
from zkit import *
PLAIN.update(d_stone=((.255,.205,.150),.85,0),d_stone_lt=((.60,.55,.45),.8,0),d_joint=((.20,.155,.105),.9,0),d_mould=((.30,.245,.17),.85,0),d_brown=((.045,.030,.023),.4,.1),d_door=((.175,.050,.038),.5,0),d_green=((.020,.082,.055),.5,0),d_red=((.36,.030,.028),.5,0),
  d_soffit=((.66,.60,.48),.8,0),d_cream=((.66,.61,.50),.75,0),d_lintel=((.022,.022,.030),.45,.2),d_woodfr=((.060,.026,.020),.45,0),d_louvre=((.115,.095,.080),.6,0),d_louvre_d=((.030,.025,.022),.7,0),d_tan=((.42,.38,.31),.75,0),
  d_pier=((.33,.30,.24),.85,0),d_concp=((.37,.33,.272),.8,0),d_lime=((.66,.63,.55),.7,0),d_limej=((.40,.385,.34),.8,0),d_verm=((.31,.060,.040),.55,0),d_brickd=((.10,.034,.022),.9,0),d_hole=((.022,.012,.010),.95,0),d_fin=((.105,.112,.12),.45,.4),
  d_sign=((.80,.79,.75),.4,.2),d_wash=((.27,.262,.235),.85,0),d_fins=((.50,.49,.45),.8,0),d_grime=((.40,.39,.36),.85,0),d_white=((.70,.69,.65),.6,0),d_mint=((.52,.70,.60),.15,0),d_brass=((.42,.29,.08),.35,.7),d_board=((.42,.15,.03),.5,0),d_boardg=((.03,.16,.09),.5,0),d_render=((.50,.49,.46),.85,0),d_block=((.46,.36,.25),.9,0),d_redroof=((.30,.10,.07),.7,0),d_shed=((.10,.17,.27),.35,.1),d_sky=((.30,.42,.50),.25,.1))
SONG='/System/Library/Fonts/Supplemental/Songti.ttc'
SIZE.update(d_buff=2,d_buffp=2,d_greyb=2)   # textures: python blender/z_sci_north.py tex d_buff d_buffp d_greyb
KAI='/System/Library/Fonts/STHeiti Medium.ttc'
# ================================================================== helpers
def seg(b,L,z0,z1,m,ops=(),x0=0,lv=None):
    """wall (x0..L, z0..z1) facing -y with rectangular openings ops=[dict(x0,x1,z0,z1,f=fn(b,o),far=material)]; faces are cut exactly round the openings"""
    lv=LV if lv is None else lv
    if L-x0<1e-3 or z1-z0<1e-3:return
    ops=[o for o in ops if o['x1']>x0+.01 and o['x0']<L-.01]
    if lv<0:
        b.face([(x0,0,z0),(L,0,z0),(L,0,z1),(x0,0,z1)],m)
        for o in ops:b.face([(o['x0'],-.05,o['z0']),(o['x1'],-.05,o['z0']),(o['x1'],-.05,o['z1']),(o['x0'],-.05,o['z1'])],o.get('far','glass'))
        return
    Z=sorted({z0,z1}|{min(max(o[k],z0),z1) for o in ops for k in('z0','z1')});rows=[]
    for a,c in zip(Z,Z[1:]):
        if c-a<1e-4:continue
        mid=(a+c)/2;h=sorted((max(o['x0'],x0),min(o['x1'],L)) for o in ops if o['z0']<mid<o['z1']);x=x0;s=[]
        for p,q in h:
            if p>x+1e-4:s.append((x,p))
            x=max(x,q)
        if x<L-1e-4:s.append((x,L))
        if rows and rows[-1][2]==s:rows[-1][1]=c
        else:rows.append([a,c,s])
    for a,c,s in rows:
        for p,q in s:b.face([(p,0,a),(q,0,a),(q,0,c),(p,0,c)],m)
    for o in ops:
        if o.get('f'):o['f'](b,o)
def reveal(b,o,d,m,sill=None):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    b.face([(x0,0,z0),(x0,d,z0),(x0,d,z1),(x0,0,z1)],m);b.face([(x1,0,z1),(x1,d,z1),(x1,d,z0),(x1,0,z0)],m);b.face([(x0,0,z1),(x0,d,z1),(x1,d,z1),(x1,0,z1)],m);b.face([(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],sill or m)
def W(s,S,m):
    """window opening filler using the shared window"""
    def f(b,o):context.win(b,(o['x0']+o['x1'])/2,o['z0'],S,m,s.lv,s.rng,o['x1']-o['x0'],o['z1']-o['z0'])
    return f
def op(x0,x1,z0,z1,f=None,far='glass'):return dict(x0=x0,x1=x1,z0=z0,z1=z1,f=f,far=far)
def hole(m='d_hole',d=.5,rm=None):
    def f(b,o):
        reveal(b,o,d,rm or m);b.face([(o['x0'],d,o['z0']),(o['x1'],d,o['z0']),(o['x1'],d,o['z1']),(o['x0'],d,o['z1'])],m)
    return f
def glaz(nx,nz,fr='frame_dark',d=.2,rm='conc',glass='glass_b',bar=.03):
    def f(b,o):
        reveal(b,o,d,rm);x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];b.face([(x0,d,z0),(x1,d,z0),(x1,d,z1),(x0,d,z1)],glass)
        X=[x0+(x1-x0)*i/nx for i in range(nx+1)] if isinstance(nx,int) else [x0+(x1-x0)*t for t in nx];Z=[z0+(z1-z0)*i/nz for i in range(nz+1)] if isinstance(nz,int) else [z0+(z1-z0)*t for t in nz]
        for i,x in enumerate(X):
            a,c=max(x0,x-bar),min(x1,x+bar)
            if LV>1:b.box(a,c,d-.07,d,z0,z1,fr,'nbt')
            else:b.face([(a,d-.012,z0),(c,d-.012,z0),(c,d-.012,z1),(a,d-.012,z1)],fr)
        for i,z in enumerate(Z):
            a,c=max(z0,z-bar),min(z1,z+bar)
            if LV>1:b.box(x0,x1,d-.06,d,a,c,fr,'nwe')
            else:b.face([(x0,d-.014,a),(x1,d-.014,a),(x1,d-.014,c),(x0,d-.014,c)],fr)
    return f
def chequer(b,x0,x1,z0,z1,m='d_hole',y=0,c=(.30,.165)):
    """perforated brickwork: dark half-brick openings in quincunx"""
    if LV<0:return
    if LV==0:b.face([(x0,y-.012,z0),(x1,y-.012,z0),(x1,y-.012,z1),(x0,y-.012,z1)],'d_brickd');return
    k=1 if LV>1 else 1.6;cx,cz=c[0]*k,c[1]*k;nx,nz=max(1,int((x1-x0)/cx)),max(1,int((z1-z0)/cz));cx,cz=(x1-x0)/nx,(z1-z0)/nz
    for j in range(nz):
        for i in range(nx):
            if (i+j)%2:continue
            a,e=x0+cx*(i+.10),z0+cz*(j+.12);b.face([(a,y-.008,e),(a+cx*.80,y-.008,e),(a+cx*.80,y-.008,e+cz*.76),(a,y-.008,e+cz*.76)],m)
def quad(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def acu(b,x,z,y=-.1,k=1.):
    """split-type outdoor unit hung on the wall, foot at z"""
    w,h,d=.42*k,.56*k,.32*k;b.box(x-w,x+w,y-d,0 if -.2<y<0 else y,z,z+h,'acbox','n');quad(b,x-w+.05,x+w-.28*k,z+.05,z+h-.05,y-d-.006,'grille')
    if LV>0:b.face([(x-.10*k+.2*k*math.cos(t*math.pi/4),y-d-.012,z+h/2+.2*k*math.sin(t*math.pi/4)) for t in range(8)],'pipe')
def rail(b,x0,x1,z,h=.95,y=0,m='frame_dark',n=.13):
    b.box(x0,x1,y-.03,y+.03,z+h-.05,z+h,m,'');b.box(x0,x1,y-.02,y+.02,z+.06,z+.10,m,'')
    if LV>1:
        k=max(1,int((x1-x0)/n))
        for i in range(k+1):x=x0+(x1-x0)*i/k;b.box(x-.012,x+.012,y-.012,y+.012,z,z+h-.05,m,'bt')
def pipes(b,xs,z0,z1,m='pipe'):
    if LV<1:return
    for x in xs:b.box(x-.055,x+.055,-.15,-.04,z0,z1,m,'b')
def solars(b,x0,x1,y0,y1,z,pitch=1.9,ax='y',m='solar'):
    """solar thermal collectors in tilted rows; ax = direction of the rows"""
    if LV<0:b.box(x0,x1,y0,y1,z,z+.8,m,'b');return
    A,Bb=(x0,x1) if ax=='y' else (y0,y1);n=max(1,int((Bb-A)/pitch));w=(Bb-A)/n
    for i in range(n):
        a,c=A+w*i+.12,A+w*(i+1)-.25;zl,zh=z+.35,z+.95
        P=lambda u,v,h:(u,v,h) if ax=='y' else (v,u,h);p,q=(y0,y1) if ax=='y' else (x0,x1)
        f=[P(a,p,zl),P(c,p,zh),P(c,q,zh),P(a,q,zl)];g=[P(a,p,zl-.06),P(a,q,zl-.06),P(c,q,zh-.06),P(c,p,zh-.06)]
        if ax!='y':f=f[::-1];g=g[::-1]
        b.face(f,m);b.face(g,'steel')
        if LV>0:
            e=P(c+.02,p,0),P(c+.16,q,0);b.box(min(e[0][0],e[1][0]),max(e[0][0],e[1][0]),min(e[0][1],e[1][1]),max(e[0][1],e[1][1]),zh-.08,zh+.10,'d_white','')
            for v in(p+.2,q-.2):
                l=P(c-.05,v-.03,0),P(c+.0,v+.03,0);b.box(min(l[0][0],l[1][0]),max(l[0][0],l[1][0]),min(l[0][1],l[1][1]),max(l[0][1],l[1][1]),z,zh-.08,'steel','bt')
_door=context.door
CUSTOM={}
def door(b,xc,za,kind,w,h,m,fm,lv,mz):
    """extra door kinds for this zone go through CUSTOM; everything else to the shared one"""
    if kind in CUSTOM:return CUSTOM[kind](b,xc,za,w,h,m,lv)
    return _door(b,xc,za,kind,w,h,m,fm,lv,mz)
context.door=door
# ================================================================== D1: the big roofs (1-4 hao lou)
def glide(t,H):return H*(.72*t+.28*t*t)
def bigroof(s,x0,x1,y0,y1,zt,kind='xie',ax='y',ov=1.75,H=5.4,t1=.5,red=False,well=3.6,brk=3.3,blind=()):
    """Chinese roof over the wall rectangle at wall top zt. kind xie (gable-and-hip) | hip | skirt (tile skirt round a flat well). ridge along ax."""
    b=s.b;lv=s.lv;cx,cy=(x0+x1)/2,(y0+y1)/2;hx,hy=(x1-x0)/2,(y1-y0)/2
    A,D=((hx,hy) if ax=='x' else (hy,hx));A+=ov;D+=ov;TILE='tile_grey';zs=zt+.72;ze=zs+.46   # soffit level, tile edge
    if kind=='skirt':t1=well/D
    LC,LA=6.0,(.85 if lv>=0 else 0)
    f1=lambda u:max(0,1-u/LC)**2
    lift=lambda u,e:LA*f1(u)*f1(e*.9)
    fr=[1] if lv<0 else ([.5,1] if lv<2 else [.12,.3,.55,1])
    T=[0,t1] if lv<0 else [0,t1*.3,t1*.65,t1]
    with b.at(cx,cy,0,0 if ax=='x' else 90):
        def cols(L,e):
            h=L-e;lc=min(LC,h*.98);R_=[h-lc*q for q in([0]+fr)];return [-r for r in R_]+R_[::-1]
        def P(side,q,e,L):
            z=ze+glide(e/D,H)+lift(L-abs(q),e)
            d=(D if L==A else A)-e
            return {0:(q,-d,z),1:(d,q,z),2:(-q,d,z),3:(-d,-q,z)}[side]
        for side in range(4):
            L=A if side%2==0 else D;t2=t1
            for a,c in zip(T,T[1:]):
                ea,ec=a*D,c*D;Ca,Cc=cols(L,ea),cols(L,ec)
                for i in range(len(Ca)-1):b.face([P(side,Ca[i],ea,L),P(side,Ca[i+1],ea,L),P(side,Cc[i+1],ec,L),P(side,Cc[i],ec,L)],TILE)
        # edge: tile ends, red / green strips with white dentils, soffit
        for side in range(4):
            L=A if side%2==0 else D;C=cols(L,0)
            def E(q,out,z):
                k=lift(L-abs(q),0);d=(D if L==A else A)+out
                return {0:(q,-d,z+k),1:(d,q,z+k),2:(-q,d,z+k),3:(-d,-q,z+k)}[side]
            def band(o0,z0,o1,z1,m):
                for p,q in zip(C,C[1:]):
                    kp=1+o0/L;kq=1+o1/L;b.face([E(p*kp,o0,z0),E(q*kp,o0,z0),E(q*kq,o1,z1),E(p*kq,o1,z1)],m)
            if lv<0:band(0,zs,0,ze,'d_red' if red else 'd_green')
            else:
                band(.0,ze-.10,.03,ze,'roof_dark');band(.03,ze,-.02,ze+.01,'roof_dark');rz=ze-.10
                if red:band(-.02,rz-.19,-.02,rz,'d_red');rz-=.19
                band(-.05,zs,-.04,rz,'d_green');band(-.04,rz,.0,rz+(.19 if red else 0),'roof_dark');band(-.16,zs,-.05,zs,'d_soffit')      # no open joint between the strips
                if lv>1: # white dentils on the green strip and round tile ends
                    n=int(2*L/.34)
                    for i in range(n):
                        q=-L+2*L*(i+.5)/n;b.face([E(q-.05,-.03,zs+.04),E(q+.05,-.03,zs+.04),E(q+.05,-.025,rz-.03),E(q-.05,-.025,rz-.03)],'d_white')
                        b.face([E(q-.09,.035,ze-.12),E(q+.09,.035,ze-.12),E(q+.09,.045,ze+.05),E(q-.09,.045,ze+.05)],'greytrim')
            w=A-ov if L==A else D-ov;iw=(D if L==A else A)-ov
            for p,q in zip(C,C[1:]):
                kp=lambda v:max(-w,min(w,v))
                a,c=E(p*(1-.16/L),-.16,zs),E(q*(1-.16/L),-.16,zs)
                g=lambda v:{0:(v,-iw,zs),1:(iw,v,zs),2:(-v,iw,zs),3:(-iw,-v,zs)}[side]
                b.face([c,a,g(kp(p)),g(kp(q))] if abs(kp(p)-kp(q))>1e-6 else [c,a,g(kp(p))],'d_soffit')
            # frieze, wall moulding, brackets
            if (side,ax) in blind:continue
            with b.at(0,0,0,90*side):
                quad(b,-w,w,zt,zs,-iw-.02,'d_soffit' if lv>=0 else 'd_green')
                if lv<0:continue
                b.box(-w-.12,w+.12,-iw-.14,-iw,zt-.10,zt+.06,'d_mould','n');b.box(-w,w,-iw-.06,-iw,zs-.16,zs-.01,'d_green','n')
                n=max(2,round(2*w/brk))
                for i in range(n+1):
                    x=-w+2*w*i/n;x=max(-w+.12,min(w-.12,x));pr=[(0,zt+.10),(.38,zt+.12),(.46,zt+.32),(.95,zt+.40),(1.10,zs-.10),(1.30,zs-.10),(1.30,zs-.015),(0,zs-.015)]
                    for e in(-1,1):
                        g=[(x+e*.09,-iw-.02-d,z) for d,z in pr];b.fill(g if e<0 else g[::-1],'d_green')
                        if lv>1:
                            for (d0,z0),(d1,z1) in zip(pr[:5],pr[1:6]):
                                q=[(x+e*.095,-iw-.02-d0,z0),(x+e*.095,-iw-.02-d1,z1),(x+e*.095,-iw-.02-d1,z1+.045),(x+e*.095,-iw-.02-d0,z0+.045)];b.face(q if e<0 else q[::-1],'d_white')
                    for (d0,z0),(d1,z1) in zip(pr[:6],pr[1:7]):b.face([(x-.09,-iw-.02-d1,z1),(x-.09,-iw-.02-d0,z0),(x+.09,-iw-.02-d0,z0),(x+.09,-iw-.02-d1,z1)],'d_green')
                    if i<n:
                        xm=x+w/n;b.box(xm-.09,xm+.09,-iw-.10,-iw-.02,zt+.06,zs-.16,'d_green','nbt')
                        if lv>1:b.box(xm-.2,xm+.2,-iw-.12,-iw-.02,zs-.30,zs-.16,'d_green','n');b.face([(xm-.20,-iw-.62,zs-.004),(xm-.20,-iw-.92,zs-.004),(xm+.20,-iw-.92,zs-.004),(xm+.20,-iw-.62,zs-.004)][::-1],'d_red')
        cap='d_fins';e1=t1*D;z1=ze+glide(t1,H);zr=ze+H
        cr=.17 if lv>=0 else .22
        def hipcap(e_):
            for sx in(-1,1):
                for sy in(-1,1):
                    N=[0,e1*.35,e1] if lv>=0 else [0,e1]
                    for a,c in zip(N,N[1:]):
                        q=lambda e:(sx*(A-e),sy*(D-e),ze+glide(e/D,H)+lift(e,e)+.05);ridge(b,q(a),q(c),cr,cap)
                    if lv>0:
                        x,y,z=sx*(A-.35),sy*(D-.35),ze+lift(.3,.3);b.box(x-.17,x+.17,y-.17,y+.17,z,z+.62,'d_fins','b')
        hipcap(e1)
        if kind=='skirt':
            X,Y=A-e1,D-e1
            for a,c in(((-X,-Y),(X,-Y)),((X,-Y),(X,Y)),((X,Y),(-X,Y)),((-X,Y),(-X,-Y))):ridge(b,(*a,z1+.05),(*c,z1+.05),cr+.04,cap)
            zf=z1-1.15;q=[(-X,-Y),(X,-Y),(X,Y),(-X,Y)]
            for a,c in zip(q,q[1:]+q[:1]):b.face([(*c,zf),(*a,zf),(*a,z1),(*c,z1)],'conc')
            b.face([(*p,zf) for p in q],'roof_dark')
            if lv>=0:
                rg=random.Random(s.id)
                for i in range(int(X*2/1.9)):
                    for j in range(int(Y*2/2.0)):
                        if rg.random()<.62:b.box(-X+1.2+i*1.9-.5,-X+1.2+i*1.9+.5,-Y+1.1+j*2.0-.42,-Y+1.1+j*2.0+.42,zf,zf+rg.choice((1.1,1.5,.8)),'acbox','b')
            return
        TT=[t1,1] if lv<0 else [t1,(t1+1)/2,1]
        if kind=='hip':
            for a,c in zip(TT,TT[1:]):
                ea,ec=a*D,c*D;za,zc=ze+glide(a,H),ze+glide(c,H)
                for sg in(-1,1):
                    f=[(-(A-ea),-(D-ea),za),(A-ea,-(D-ea),za),(A-ec,-(D-ec),zc),(-(A-ec),-(D-ec),zc)];b.face([(x,y*(1 if sg<0 else -1),z) for x,y,z in f][::(1 if sg<0 else -1)],TILE)
                    f=[(A-ea,-(D-ea),za),(A-ea,D-ea,za),(A-ec,D-ec,zc),(A-ec,-(D-ec),zc)] if c<1 else [(A-ea,-(D-ea),za),(A-ea,D-ea,za),(A-ec,0,zc)];b.face([(x*sg,y,z) for x,y,z in f][::sg],TILE)
                for sx in(-1,1):
                    for sy in(-1,1):ridge(b,(sx*(A-ea),sy*(D-ea),za+.05),(sx*(A-ec),sy*(D-ec),zc+.05),cr,cap)
            X=A-D
        else:
            X=A-e1+.55;xg=A-e1-.02
            for a,c in zip(TT,TT[1:]):
                ea,ec=a*D,c*D;za,zc=ze+glide(a,H),ze+glide(c,H)
                for sg in(-1,1):
                    f=[(-X,-(D-ea),za),(X,-(D-ea),za),(X,-(D-ec),zc),(-X,-(D-ec),zc)];b.face([(x,y*-sg,z) for x,y,z in f][::-1 if sg>0 else 1],TILE)
            for sg in(-1,1):
                with b.at(0,0,0,90*sg):
                    # gable triangle in the plane x=xg, seen from outside (local: x across, -y outside)
                    Y=D-e1;p=[(-Y,z1),(Y,z1)]+[(D*(1-t),ze+glide(t,H)) for t in TT[1:]]+[(-D*(1-t),ze+glide(t,H)) for t in reversed(TT[1:-1])]
                    b.fill([(x,-xg,z) for x,z in p],'d_green')
                    if lv>=0:
                        k=.52;b.fill([(-Y*k,-xg-.02,z1+.25),(Y*k,-xg-.02,z1+.25),(0,-xg-.02,z1+.25+(zr-z1)*k)],'d_white')
                        b.box(-.16,.16,-xg-.05,-xg,z1+.55,z1+1.15,'d_green','n')
                        for q in(-1,1):
                            for r in(.30,.62):b.face([(q*Y*(1-r)*.80+.13*math.cos(t*math.pi/4),-xg-.02,z1+(zr-z1)*r*.86+.13*math.sin(t*math.pi/4)) for t in range(8)],'d_brass')
                    for q in(-1,1):
                        for a,c in zip(TT,TT[1:]):
                            u0,w0,u1,w1=q*D*(1-a),ze+glide(a,H),q*D*(1-c),ze+glide(c,H)
                            f=[(u0,-X,w0-.34),(u1,-X,w1-.34),(u1,-X,w1),(u0,-X,w0)];b.face(f if q<0 else f[::-1],'d_green')
                            f=[(u0,-X,w0-.34),(u0,-xg,w0-.34),(u1,-xg,w1-.34),(u1,-X,w1-.34)];b.face(f if q<0 else f[::-1],'d_green')
                            ridge(b,(u0,-X+.12,w0+.04),(u1,-X+.12,w1+.04),.17,cap)
                    b.box(-Y-.1,Y+.1,-xg-.30,-xg,z1-.05,z1+.16,cap,'nb')
                    if lv>=0: # stone chiwei on the ridge end
                        b.box(-.24,.24,-X-.05,-X+.75,zr-.1,zr+.62,'d_fins','b');b.box(-.20,.20,-X+.10,-X+.55,zr+.62,zr+1.15,'d_fins','b');b.box(-.24,.24,-X+.02,-X+.35,zr+1.15,zr+1.45,'d_fins','')
                        if lv>0:b.tube((0,-X+.2,zr+1.4),(0,-X+.2,zr+3.0),.022,'iron',4)
        r=.26 if lv>=0 else .3;b.box(-X,X,-r*.6,r*.6,zr-.12,zr+.36,cap,'b')
        if kind=='hip' and lv>=0:
            for sg in(-1,1):b.box(sg*X-.3,sg*X+.3,-.22,.22,zr-.1,zr+.95,'d_fins','b')
def lattice_bal(b,xc,z,w=2.3,d=1.0,cons=True):
    """stone balcony with key-fret balustrade on double consoles; z = floor"""
    m='d_mould';x0,x1=xc-w/2,xc+w/2
    if LV<0:b.box(x0,x1,-d,0,z-.2,z+.9,m,'n');return
    b.box(x0-.06,x1+.06,-d-.06,0,z-.30,z-.12,m,'n');b.box(x0,x1,-d,0,z-.12,z,m,'n')
    for x in(x0+.07,x1-.07):b.box(x-.10,x+.10,-d,-d+.2,z,z+1.12,m,'b')
    b.box(xc-.08,xc+.08,-d,-d+.14,z,z+.98,m,'b')
    def bar(a,c,e,g):b.box(a,c,-d+.03,-d+.11,e,g,m,'')
    bar(x0,x1,z+.86,z+.98);bar(x0,x1,z+.66,z+.74);bar(x0,x1,z+.0,z+.12)
    if LV>0:
        for s_ in(-1,1):
            a,c=(x0+.17,xc-.08) if s_<0 else (xc+.08,x1-.17);l=c-a
            for u,v,p,q in((.0,.72,.50,.56),(.28,1,.22,.28),(.28,.34,.28,.50),(.66,.72,.28,.50),(.12,.5,.36,.42),(.5,.88,.36,.42)):bar(a+l*u,a+l*v,z+p,z+q)
    for x,sg in((x0,1),(x1,-1)):
        for e,g in((.86,.98),(.66,.74),(.0,.12),(.33,.40)):b.box(min(x,x+sg*.10),max(x,x+sg*.10),-d+.1,0,z+e,z+g,m,'n')
    if cons:
        for x in(x0+.22,x1-.22):
            p=[(0,z-1.25),(.14,z-1.25),(.20,z-1.05),(.34,z-.95),(.42,z-.70),(.66,z-.60),(.76,z-.30),(0,z-.30)]
            for e in(-1,1):g=[(x+e*.12,-u,h) for u,h in p];b.fill(g if e<0 else g[::-1],m)
            for (a,h),(c,k) in zip(p,p[1:-1]):b.face([(x-.12,-c,k),(x-.12,-a,h),(x+.12,-a,h),(x+.12,-c,k)],m)
def octo(xc,w,z0,z1,c):return [(xc-w/2,z0),(xc+w/2,z0),(xc+w/2,z1-c),(xc+w/2-c,z1),(xc-w/2+c,z1),(xc-w/2,z1-c)]
def portalD(b,xc,za,w,h,m,lv,name=None,hood=True,steps=True,plate=1):
    """chamfered stone portal with a hood moulding on two hanging posts; the hole (w x h) is already cut in the wall"""
    x0,x1=xc-w/2,xc+w/2;z1=za+h;st='d_stone_lt';c=w*.24
    if lv<0:quad(b,x0,x1,za,z1,.0,'d_door');return
    out=octo(xc,w,za,z1,c);t=.42;inn=octo(xc,w-2*t,za,z1-t,c*.86)
    # wall corners left by the rectangular cut
    b.fill([(x0,0,z1-c),(x0+c,0,z1),(x0,0,z1)],m);b.fill([(x1,0,z1-c),(x1,0,z1),(x1-c,0,z1)],m)
    b.fill([(x,-.10,z) for x,z in out],st,[[(x,-.10,z) for x,z in inn]])
    for i in range(1,len(out)):
        p,q=out[i],out[(i+1)%len(out)];b.face([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],-.10,q[1]),(p[0],-.10,p[1])],st)
    D=1.15
    for i in range(1,len(inn)):
        p,q=inn[i],inn[(i+1)%len(inn)];b.face([(p[0],-.10,p[1]),(q[0],-.10,q[1]),(q[0],D,q[1]),(p[0],D,p[1])],'d_white')
    b.face([(x0,-.1,za),(x1,-.1,za),(x1,D,za),(x0,D,za)],'granite')
    a,e=xc-w/2+t,xc+w/2-t;b.fill([(x,D,z) for x,z in inn],'d_door');n=4;q=(e-a)/n
    b.box(a,e,D-.05,D,za+2.30,za+2.38,'d_brown','n')
    b.face([(a+.05,D-.02,za+2.42),(e-.05,D-.02,za+2.42),(e-.05,D-.02,min(z1-t-.1,za+2.85)),(a+.05,D-.02,min(z1-t-.1,za+2.85))],'glass')
    for i in range(n):
        l=a+q*i;quad(b,l+q*.34,l+q*.66,za+1.25,za+1.95,D-.015,'glass')
        if lv>1:b.box(l-.02,l+.02,D-.04,D,za,za+2.3,'d_brown','nb');b.box(l+.12,l+q-.12,D-.03,D,za+.15,za+.95,'d_door','n')
    for x in(xc-.12,xc+.12):b.box(x-.03,x+.03,D-.10,D,za+.95,za+1.2,'d_brass','n')
    for x in(x0-.02,x1+.02):b.box(x-.36,x+.36,-.34,.0,za-.3,za+.62,m,'nb');b.box(x-.40,x+.40,-.38,0,za+.62,za+.72,'d_mould','n')
    if hood:
        zh=z1+.42;W_=w/2+.95
        b.box(xc-W_,xc+W_,-.30,0,zh,zh+.16,'d_mould','n');b.box(xc-W_-.1,xc+W_+.1,-.42,0,zh+.16,zh+.36,'d_mould','n');b.box(xc-W_-.2,xc+W_+.2,-.55,0,zh+.36,zh+.52,'d_mould','n')
        for e_ in(-1,1):
            x=xc+e_*(W_-.32);b.box(x-.24,x+.24,-.26,0,zh-1.25,zh,'d_mould','n');b.box(x-.17,x+.17,-.20,0,zh-1.5,zh-1.25,'d_mould','n')
            if lv>1:b.box(min(x-e_*.24,x-e_*1.2),max(x-e_*.24,x-e_*1.2),-.12,0,zh-.32,zh-.08,'d_mould','n')
    if name and lv>0:
        px=x1+.95;b.box(px-.40,px+.40,-.06,0,za+1.65,za+2.15,'d_brass','n')
        if lv>1:text(b,name,px,-.06,za+1.79,.21,'ink',SONG,.012)
    if steps:stairs(b,xc,w+2.0,za,1.7,'granite',False)
def big14(s,parts,brick='d_buff',red=False,name=''):
    """parts: dict(q=(x0,x1,y0,y1), n storeys, roof 'xie'|'hip'|'skirt'|None, ax, portals=[(side,pos)], bal=[(side,pos,storey)])"""
    b=s.b;lv=s.lv;G=3.95;F=3.3;PL=.55
    WG=style(bay=3.35,w=1.12,h=1.85,sill=1.0,cols=2,rows=2,fr='d_brown',sm='d_mould',lint=None,mg=.75,rev=.16,ac=.18,min=3,curt=.15)
    WU=style(bay=3.35,w=1.12,h=1.85,sill=.72,cols=2,rows=2,fr='d_brown',sm=brick,lint=None,mg=.75,rev=.16,ac=.42 if not red else .12,min=3,curt=.2)
    WT=dict(WU,sill=.62)
    for p in parts:
        n=p['n'];q=p['q'];x0,x1,y0,y1=q;zt=PL+G+F*(n-1)+(.35 if p.get('roof') else .3)
        doors=[(sd,pos,'dormP',w,3.25)+tuple(r) for sd,pos,w,*r in p.get('portals',())]
        s.mass(q,[G],'d_stone',[WG],None,doors,pl=PL,plm='d_stone')
        for k in range(n-1): # one mass per storey so that single wide windows can be placed
            h=F if k<n-2 else zt-PL-G-F*(n-2);S_=WU if k<n-2 else WT
            s.mass(q,[h],brick,[S_],None,[(sd,pos,'wide%d'%(k==0 and w>3),2.1,S_['sill']+S_['h']) for sd,pos,w,*r in p.get('portals',()) if p.get('roof')=='xie'],z=PL+G+F*k,pl=0)
        for z in([PL+G-.05]+([PL+G+F*(n-2)-.12] if n>2 else [])): # triple mouldings
            pr=[(0,z-.02),(.13,z-.02),(.13,z+.09),(.06,z+.11),(.06,z+.17),(.13,z+.19),(.13,z+.30),(.06,z+.32),(.06,z+.38),(.17,z+.40),(.17,z+.52),(0,z+.55)] if lv>0 else [(0,z),(.14,z),(.14,z+.52),(0,z+.52)]
            if lv>=0:b.sweep(R(*q),pr,'d_mould',True)
        if p.get('roof'):bigroof(s,*q,zt,p['roof'],p.get('ax','y'),red=red,**p.get('kw',{}))
        elif p.get('low'):
            z=zt;b.fill([(x,y,z-.35) for x,y in R(*q)],'roof_rust');b.sweep(R(*q),[(0,z),(.14,z+.02),(.14,z+.42),(-.3,z+.44),(-.3,z-.35)],'d_mould',True)
        else: # links: flat brown roof, moulded cornice with a small tile coping
            z=zt;b.fill([(x,y,z-.25) for x,y in R(*q)],'roof_rust');b.sweep(R(*q),[(0,z-.3),(.12,z-.28),(.12,z-.1),(.22,z-.06),(.22,z+.14),(.32,z+.16),(.40,z+.16)],'d_mould',True);b.sweep(R(*q),[(.40,z+.16),(.40,z+.24),(.0,z+.46),(-.30,z+.30),(-.30,z-.25)],'tile_grey',True)
        # stone courses, blind panels between the top windows, balconies, bars
        for i,(sd,L,ang,ox,oy) in enumerate((('s',x1-x0,0,x0,y0),('e',y1-y0,90,x1,y0),('n',x1-x0,180,x1,y1),('w',y1-y0,270,x0,y1))):
            with b.at(ox,oy,0,ang):
                P=[-ang%360,0];nb=max(1,round((L-1.5)/3.35));bw=(L-1.5)/nb
                def vis(x,z):
                    t=math.radians(ang);wx,wy=ox+math.cos(t)*x+math.sin(t)*.7,oy+math.sin(t)*x-math.cos(t)*.7
                    return not any(o['z']-.1<=z<o['top']+.3 and inside(o['q'],wx,wy) for o in s.M)
                loc=lambda pos:{'s':pos-x0,'e':pos-y0,'n':x1-pos,'w':y1-pos}[sd]
                ps=[(loc(pos),w) for d,pos,w,*r in p.get('portals',()) if d==sd]
                if lv>1:
                    for j in range(nb+1):
                        a=.75+bw*(j-.5)+.56;c=a+bw-1.12;a,c=max(a,.05),min(c,L-.05)
                        if c-a<.5 or not vis((a+c)/2,3):continue
                        if any(abs((a+c)/2-u)<w/2+1.6 for u,w in ps):continue
                        for z in(1.35,1.95,2.55,3.15):b.face([(a+.02,-.006,z),(c-.02,-.006,z),(c-.02,-.006,z+.022),(a+.02,-.006,z+.022)],'d_joint')
                if lv>0 and n>2 and p.get('roof') and not red:
                    z=PL+G+F*(n-2)+.75
                    for j in range(nb-1):
                        a=.75+bw*(j+.5)+.82;c=a+bw-1.64
                        if not vis((a+c)/2,z+1):continue
                        for e in((a,c,z,z+.09),(a,c,z+1.55,z+1.64),(a,a+.09,z+.09,z+1.55),(c-.09,c,z+.09,z+1.55)):b.box(e[0],e[1],-.05,0,e[2],e[3],brick,'n')
                        b.box((a+c)/2-.14,(a+c)/2+.14,-.03,0,z+.72,z+1.0,'d_mould','n')
                if lv>1:
                    for j in range(nb):
                        x=.75+bw*(j+.5);z=PL+1.0
                        if any(abs(x-u)<w/2+.9 for u,w in ps) or not vis(x,z+1):continue
                        for k in range(8):u=x-.52+1.04*k/7;b.face([(u-.012,-.075,z),(u+.012,-.075,z),(u+.012,-.075,z+1.85),(u-.012,-.075,z+1.85)],'iron')
                        for zz in(z+.12,z+1.7):b.box(x-.56,x+.56,-.085,-.06,zz,zz+.03,'iron','')
                for d,pos,k in p.get('bal',()):
                    if d==sd:lattice_bal(b,loc(pos),PL+G+F*(k-2)+.45)
def dormP(b,xc,za,w,h,m,lv):portalD(b,xc,za,w,h,m,lv,NAME[0])
def wide(frame_):
    def f(b,xc,za,w,h,m,lv):
        x0,x1=xc-w/2,xc+w/2;zs=za+h-1.85;quad(b,x0,x1,za,zs,0,m);S=style(cols=3,rows=2,w=w,h=1.85,fr='d_brown',sm=m,lint=None,rev=.18,curt=.1)
        context.win(b,xc,zs,S,m,lv,random.Random(3),w,1.85)
        if frame_ and lv>0:
            for a,c,e,g in((x0-.34,x0-.26,zs,zs+2.2),(x1+.26,x1+.34,zs,zs+2.2),(x0-.34,x1+.34,zs+2.2,zs+2.28)):b.box(a,c,-.05,0,e,g,m,'n')
    return f
CUSTOM['wide0']=wide(0);CUSTOM['wide1']=wide(1)
NAME=['']
CUSTOM['dormP']=dormP
def near(L0,L1,pos):
    """centre of the window bay nearest to pos on a wall L0..L1 (same rule as the wall builder)"""
    n=max(1,round((L1-L0-1.5)/3.35));w=(L1-L0-1.5)/n;return L0+.75+w*(min(n-1,max(0,int((pos-L0-.75)/w)))+.5)
def triple(b,xc,za,w,h,m,lv):
    """1 hao lou: three chamfered openings"""
    k=w/3
    if lv<0:quad(b,xc-w/2,xc+w/2,za,za+h,0,'d_door');return
    z1=za+h;st='d_stone_lt';D=1.5;x0,x1=xc-w/2,xc+w/2;H=[]
    for i in(-1,0,1):H.append(octo(xc+i*(k-.12),k-.62,za,z1-.38,.52))
    c=.55;out=octo(xc,w,za,z1,c);b.fill([(x0,0,z1-c),(x0+c,0,z1),(x0,0,z1)],m);b.fill([(x1,0,z1-c),(x1,0,z1),(x1-c,0,z1)],m)
    b.fill([(x,-.16,z) for x,z in out],st,[[(x,-.16,z) for x,z in g] for g in H])
    for i in range(1,len(out)):p,q=out[i],out[(i+1)%len(out)];b.face([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],-.16,q[1]),(p[0],-.16,p[1])],st)
    for g in H:
        for i in range(1,len(g)):p,q=g[i],g[(i+1)%len(g)];b.face([(p[0],-.16,p[1]),(q[0],-.16,q[1]),(q[0],.45,q[1]),(p[0],.45,p[1])],st)
        a,e=g[0][0],g[1][0];b.face([(a-.31,D,za),(e+.31,D,za),(e+.31,D,z1),(a-.31,D,z1)],'d_white');quad(b,a+.12,e-.12,za,za+2.75,D-.03,'d_door')
        for q in(a+.3,(a+e)/2+.18):quad(b,q,q+.32,za+1.2,za+1.75,D-.04,'glass')
        if lv>0:b.box((a+e)/2-.02,(a+e)/2+.02,D-.05,D-.03,za,za+2.75,'d_brown','nb')
    b.face([(x0,.45,za),(x0,D,za),(x0,D,z1),(x0,.45,z1)],'d_white');b.face([(x1,.45,z1),(x1,D,z1),(x1,D,za),(x1,.45,za)],'d_white');b.face([(x0,.45,z1),(x0,D,z1),(x1,D,z1),(x1,.45,z1)],'d_white')
    b.face([(x0,-.16,za),(x1,-.16,za),(x1,D,za),(x0,D,za)],'granite')
    for i in(-1.5,-.5,.5,1.5):x=xc+i*(k-.12)*(1 if abs(i)<1 else 1.02);b.box(x-.42,x+.42,-.40,-.0,za-.4,za+1.0,'d_stone','nb');b.box(x-.44,x+.44,-.43,-.0,za+1.0,za+1.1,'d_mould','n')
    for x in[xc+i*(k-.12) for i in(-1.45,-.5,.5,1.45)]:b.box(x-.14,x+.14,-.24,0,z1+.02,z1+.34,'d_mould','n')
    b.box(x0-.5,x1+.5,-.45,0,z1+.34,z1+.52,'d_mould','n');b.box(x0-.7,x1+.7,-.62,0,z1+.52,z1+.74,'d_mould','n')
    if lv>0:b.box(x1+.55,x1+1.05,-.07,0,za+1.9,za+2.4,'ink','n')
    if lv>1:text(b,'1',x1+.80,-.07,za+2.02,.26,'gold',SONG,.012)
    n=4;r=za/n
    for i in range(n):b.box(x0-1.6-.3*(n-1-i),x1+1.6+.3*(n-1-i),-(2.3+(n-1-i)*.38),0,r*i,r*(i+1),'granite','nb')
CUSTOM['triple']=triple
def lou1(s):
    NAME[0]='一号楼'
    cx=near(-28.7,35.2,3.2);nb=19;c=[near(-28.7,35.2,3.2+d) for d in(-6.7,-3.35,0,3.35)]
    W1,E1=(-51.7,-38.3,-17.1,17.3),(46.9,59.2,-17,17.6);xw,xe=near(*W1[:2],-45),near(*E1[:2],53)
    P=[dict(q=(-28.7,35.2,0,12.3),n=5,roof='hip',ax='x',bal=[('s',x,4) for x in c],kw=dict(H=5.4)),
       dict(q=W1,n=4,roof='xie',bal=[('w',near(-17.1,17.3,0),3)]),dict(q=E1,n=4,roof='xie',bal=[('e',near(-17,17.6,0),3)]),
       dict(q=(-38.3,-28.7,.5,10),n=3),dict(q=(35.2,46.9,.8,10),n=3),
       dict(q=(-51.2,-38.8,-21.8,-17.1),n=1,low=1,portals=[('s',-45,3.6)]),dict(q=(47.2,58.9,-21.6,-17),n=1,low=1,portals=[('s',53,3.6)])]
    big14(s,P);m=s.M[0]
    m['doors']=[('s',(c[1]+c[2])/2,'triple',7.2,3.35)]
    for x0,x1 in((-39.3,-36.2),(44.5,47.6)):s.b.box(x0,x1,3.6,8,10,16.6,'d_buff','bt');s.b.box(x0-.2,x1+.2,3.4,8.2,16.6,16.85,'conc','')
def lou2(s):
    NAME[0]='二号楼';W1,E1=(-51.6,-38.5,-24.6,19.7),(45.4,59,-23.1,21.2)
    P=[dict(q=(-27.7,34.7,-7.6,5.4),n=5,roof='hip',ax='x',bal=[('s',near(-27.7,34.7,3.5+d),4) for d in(-1.7,1.7)]),
       dict(q=W1,n=4,roof='xie',portals=[('w',near(-24.6,19.7,12.5),3.7)],bal=[('w',near(-24.6,19.7,-2),3)]),dict(q=E1,n=4,roof='xie',bal=[('e',near(-23.1,21.2,-1),3)]),
       dict(q=(-38.5,-27.7,-6.8,3.8),n=3),dict(q=(34.7,45.4,-5.8,4.4),n=3),
       dict(q=(-51.1,-39,-29.2,-24.6),n=1,low=1,portals=[('s',-45,3.6)]),dict(q=(45.9,58.5,-27.7,-23.1),n=1,low=1,portals=[('s',52,3.6)])]
    big14(s,P,'d_buffp');s.M[0]['doors']=[('s',3.5,'dormP',3.7,3.25)]
    for x0,x1 in((-40,-36.7),(43.4,46.6)):s.b.box(x0,x1,-3.6,.4,10,16.6,'d_buffp','bt');s.b.box(x0-.2,x1+.2,-3.8,.6,16.6,16.85,'conc','')
def lou34(name,wing,link,block):
    def f(s):
        NAME[0]=name;x0,x1,y0,y1=wing;c=(x0+x1)/2;o='w' if wing[0]<block[0] else 'e'
        big14(s,[dict(q=wing,n=4,roof='xie',portals=[('s',c,3.7)],bal=[('s',c,4),(o,near(y0,y1,(y0+y1)/2),3)]),dict(q=link,n=3),dict(q=block,n=3,roof='skirt',ax='x',kw=dict(H=4.6,well=4.3))],red=True,brick='d_buffp')
        # south front: three windows a floor, the middle one wide -> handled by widening in walls3
    return f
lou3=lou34('三号楼',(-16.8,-3.7,-17.5,11),(-3.7,6.4,-16,-5.7),(6.4,27.3,-16.9,-4.7))
# ================================================================== D2: southern slabs, rebuilt 2016-18 (6-11, 10 north) in clean red brick
RB='orangebrick'
def eave(b,poly,z,over,slope,closed=True,fas='d_lintel',sof='d_cream',th=.2):
    b.sweep(poly,[(-.5,z+over*slope-th),(.0,z+over*slope-th),(over,z-th)],sof,closed);b.sweep(poly,[(over,z-th),(over+.03,z+.03),(over-.04,z+.03)],fas,closed)
def verge(s,x,ya,yb,z,over,gover,slope,sg,tile,fas='d_lintel',sof='d_cream',th=.2,m=RB,louv=True,wall_=True):
    """gable end at x (outside = sg*x) of a roof with ridge along x: wall triangle, soffit under the projecting roof, barge board. z = eave edge height"""
    b=s.b;H=(yb-ya)/2;yc=(ya+yb)/2;zw=z+over*slope-th;zr=zw+H*slope
    with b.at(x,yc,0,90*sg):
        if wall_:b.fill([(-H,0,zw),(H,0,zw),(0,0,zr)],m)
        for q in(-1,1):
            A,Z=q*(H+over),z-th
            f=[(A,0,Z),(A,-gover-.02,Z),(0,-gover-.02,zr),(0,0,zr)];b.face(f[::-1] if q<0 else f,sof)
            f=[(A,-gover-.02,Z),(0,-gover-.02,zr),(0,-gover-.02,zr+th+.04),(A,-gover-.02,Z+th+.04)];b.face(f if q<0 else f[::-1],fas)
            if LV>0:ridge(b,(A,-gover+.12,Z+th+.05),(0,-gover+.12,zr+th+.05),.10,tile)
        if louv and LV>=0 and H>4:
            k=.60;h=H*slope;zb=zr-h*k-.25;w=H*k-.3
            b.fill([(-w-.45,-.05,zb-.28),(w+.45,-.05,zb-.28),(0,-.05,zr-.02)],'d_cream');b.fill([(-w,-.07,zb),(w,-.07,zb),(0,-.07,zb+w*slope)],'d_louvre_d')
            if LV>0:
                n=int(w*slope/.16)
                for i in range(1,n):zz=zb+i*.16;u=w-(zz-zb)/slope;b.box(-u,u,-.10,-.07,zz,zz+.05,'d_louvre','n') if u>.1 else None
                b.box(-.09,.09,-.12,-.05,zb,zb+w*slope-.1,'d_cream','nb')
def win3(b,x0,x1,z0,z1,d,rng,tilt=False,fr='d_woodfr',n=3):
    """three light window set at depth d"""
    G='glass_c' if rng.random()<.22 else 'glass' if rng.random()<.6 else 'glass_b'
    quad(b,x0,x1,z0,z1,d,G)
    if LV<0:return
    t=.045;X=[x0+(x1-x0)*i/n for i in range(n+1)]
    for i,x in enumerate(X):
        a,c=max(x0,x-t),min(x1,x+t)
        if LV>1:b.box(a,c,d-.05,d,z0,z1,fr,'nbt')
        else:quad(b,a,c,z0,z1,d-.01,fr)
    for a,c in((z0,z0+.07),(z1-.07,z1)):b.box(x0,x1,d-.05,d,a,c,fr,'nwe') if LV>1 else quad(b,x0,x1,a,c,d-.012,fr)
    if tilt and LV>1:
        a,c=X[0]+.05,X[1]-.02 if tilt<2 else X[1]-.02;o=.32
        if tilt==2:a,c=X[-2]+.03,X[-1]-.05
        e,g=z0+.08,z1-.08
        f=[(a,d-o,e),(c,d-o,e),(c,d-.05,g),(a,d-.05,g)];b.face(f,'d_mint');b.face([(p[0],p[1]+.03,p[2]) for p in f[::-1]],'glass_b')
        for u in(a,c):b.face([(u-.03,d-o-.01,e),(u+.03,d-o-.01,e),(u+.03,d-.06,g),(u-.03,d-.06,g)],fr)
        for q in(e,g):y=d-o-.012 if q==e else d-.062;b.face([(a,y,q-.03),(c,y,q-.03),(c,y,q+.03),(a,y,q+.03)],fr)
def louv(b,x0,x1,z0,z1,y=0):
    quad(b,x0,x1,z0,z1,y-.02,'d_louvre_d' if LV>=0 else 'd_louvre')
    if LV<1:return
    n=int((z1-z0)/.085)
    for i in range(n):z=z0+(z1-z0)*(i+.15)/n;b.face([(x0+.03,y-.045,z),(x1-.03,y-.045,z),(x1-.03,y-.037,z+.05),(x0+.03,y-.037,z+.05)],'d_louvre')   # steep, so that from the ground its front is seen and not its back
    if LV>1:
        for a,c in((x0-.03,x0+.03),(x1-.03,x1+.03)):b.box(a,c,y-.06,y,z0-.03,z1+.03,'d_louvre','n')
F2,Z2=3.0,.62      # storey height, floor of storey 1
def face_L(s,L,n6,zw,ent=None,slot=None):
    """louvre facade (6-9 hao lou, seen): per room pair a strip window | cream panel | window under one dark lintel, sill stepping up over the AC louvres. ent = x of the entrance module, slot = module index of the brick slot column"""
    b,rng=s.b,s.rng;n=max(1,round((L-1.0)/5.5));mw=(L-1.0)/n;ops=[];D_=[]
    ei=None if ent is None else min(n-1,max(0,int((ent-.5)/mw)));si=slot
    for k in range(n6):
        zf=Z2+F2*k;top=k==n6-1;hs,ls=zf+1.10,zf+.84;zt=zf+2.45 if not top else zw
        for j in range(n):
            a=.5+mw*j+.42;c=a+mw-.84;mir=(j%2==0);w1,wp=(c-a)*.385,(c-a)*.245
            if j==ei and k==0:continue
            if j==si:
                sl=a+w1+.75;ops.append(op(sl,sl+1.35,zf+.35 if k else zf+.9,zf+2.75 if not top else zw-.15,hole(RB,.9),'d_brickd'))
                D_.append(('half',k,a,c,w1,wp,hs,ls,zt,top));c_=a+w1
                ops.append(op(a,c_,hs if not top else hs,zt,None))
                continue
            if top:continue
            ops+=[op(a,a+w1,hs,zt,None),op(a+w1,c-w1*.52,ls,zt,None),op(c-w1*.52,c,hs,zt,None)]
            D_.append(('full',k,a,c,w1,wp,hs,ls,zt,top))
    zf=Z2+F2*(n6-1);hs=zf+1.10
    # top storey: one continuous band under the eave
    slx=[(o['x0'],o['x1']) for o in ops if si is not None and o['z1']>zw-.3 and o.get('f')]
    lo=.5;runs=[]
    if slx:runs=[(lo,slx[0][0]-.75-(0)),(slx[0][1]+.35,L-.5)]
    else:runs=[(lo,L-.5)]
    ops=[o for o in ops if not(o['z1']>zw-.01 and not o.get('f'))]
    for a,c in runs:ops.append(op(a,c,hs,zw,None,'d_cream'))
    if ei is not None:
        e0=.5+mw*ei+.42;e1=e0+mw-.84;ops.append(op(e0,e1,.55,zf*0+3.2,glaz(6,(0,.72,1),'d_brown',.8,RB),'glass'))
    seg(b,L,0,zw,RB,ops)
    if LV<0:
        for t_,k,a,c,w1,wp,hs,ls,zt,top in D_:
            if t_=='full':quad(b,a+w1,a+w1+wp,ls,zt,-.07,'d_cream')
        for j in range(n):
            a=.5+mw*j+.42;c=a+mw-.84;w1=(c-a)*.385
            for u,v in((a,a+w1),(c-w1,c)):quad(b,u,v,zf+1.15,zw-.1,-.07,'glass')
        return
    d=.17
    for t_,k,a,c,w1,wp,hs,ls,zt,top in D_:
        if top:continue
        e=c if t_=='full' else a+w1;z0=ls if t_=='full' else hs
        # reveals of the strip
        b.face([(a,0,hs),(a,d,hs),(a,d,zt),(a,0,zt)],RB);b.face([(e,0,zt),(e,d,zt),(e,d,hs),(e,0,hs)],RB);b.face([(a,0,zt),(a,d,zt),(e,d,zt),(e,0,zt)],'d_lintel')
        b.box(a-.08,e+.08,-.07,0,zt,zt+.17,'d_lintel','n')
        win3(b,a,a+w1,hs,zt,d,rng,int(rng.random()<.38))
        if t_=='full':
            m=c-w1*.52
            quad(b,a+w1,a+w1+wp,ls,zt,.06,'d_cream');b.face([(a+w1,.06,ls),(a+w1,.06,zt),(a+w1,d,zt),(a+w1,d,ls)],'d_cream');b.face([(a+w1+wp,.06,zt),(a+w1+wp,.06,ls),(a+w1+wp,d,ls),(a+w1+wp,d,zt)],'d_cream')
            win3(b,c-w1,c,ls,zt,d,rng,2 if rng.random()<.12 else 0);quad(b,m,c,ls,hs,d-.09,RB)
            if LV>0:b.box(a+w1+.3,a+w1+wp-.2,-.05,.06,zt-.26,zt-.10,'d_lintel','n')
            for u,v,z in((a-.08,a+w1,hs),(a+w1,m,ls),(m,c+.08,hs)):b.box(u,v,-.10,d,z-.13,z,'d_cream','')
            louv(b,a+w1*.52,a+w1-.05,hs-.66,hs-.15);louv(b,m+.02,m+w1*.48,hs-.66,hs-.15)
        else:b.box(a-.08,e+.08,-.10,d,hs-.13,hs,'d_cream','');louv(b,a+w1*.5,a+w1,hs-.66,hs-.15)
    zf=Z2+F2*(n6-1);hs=zf+1.10
    for a,c in runs:
        quad(b,a,c,hs,zw,.05,'d_cream');b.box(a-.05,c+.05,-.12,.05,hs-.16,hs,'d_cream','')
        b.face([(a,0,hs),(a,.05,hs),(a,.05,zw),(a,0,zw)],RB);b.face([(c,0,zw),(c,.05,zw),(c,.05,hs),(c,0,hs)],RB)
        for j in range(n):
            u=.5+mw*j+.42;v=u+mw-.84;w1=(v-u)*.385
            for p,q in((u,u+w1),(v-w1,v)):
                if p>a-.01 and q<c+.01 and not(j==si and p>u+.1):win3(b,p,q,hs+.06,zw-.08,.045,rng,0);louv(b,(p+q)/2-.1,(p+q)/2+w1*.42,hs-.70,hs-.19)
    if si is not None: # L-shaped cream sills of the slot column
        a=.5+mw*si+.42;w1=(mw-.84)*.385;sl=a+w1+.75
        for k in range(n6):zf=Z2+F2*k+(.35 if k else .9);b.box(sl-.42,sl+1.35,-.09,.10,zf-.12,zf,'d_cream','');b.box(sl-.42,sl-.31,-.09,.0,zf,zf+1.0,'d_cream','n')
    if ei is not None:entrance_n(b,(.5+mw*ei+mw/2),mw)
def entrance_n(b,xc,w):
    """glass canopy on steel ribs, platform with steps, ramp wall with pierced brick parapet"""
    b.box(xc-w/2-.3,xc+w/2+.8,-3.3,0,0,.55,RB,'nbt');b.box(xc-w/2-.35,xc+w/2+.85,-3.35,0,.5,.56,'granite','nb')
    for i in range(3):b.box(xc-1.6,xc+2.2,-3.3-.33*(3-i),-3.3,.137*i,.137*(i+1),'granite','nb')
    b.box(xc-w/2-.9,xc+w/2+.9,-3.4,0,3.45,3.53,'glass_green','');b.box(xc-w/2-.95,xc+w/2+.95,-3.45,-3.3,3.38,3.6,'d_lintel','')
    if LV>0:
        for i in range(6):x=xc-w/2-.8+(w+1.6)*i/5;b.box(x-.04,x+.04,-3.3,0,3.28,3.45,'d_lintel','n')
    b.box(xc-w/2-4.2,xc-w/2-.3,-3.3,-3.05,0,1.5,RB,'b');b.box(xc-w/2-4.25,xc-w/2-.25,-3.36,-2.99,1.5,1.6,'d_cream','')
    with b.at(0,-3.3,0,0):chequer(b,xc-w/2-4.0,xc-w/2-.5,1.0,1.4)
    for x in(xc-1.75,xc+2.35):b.tube((x,-4.3,.95),(x,-3.2,1.45),.03,'d_white',5);b.tube((x,-4.25,0),(x,-4.25,.95),.025,'d_white',5);b.tube((x,-3.25,.5),(x,-3.25,1.42),.025,'d_white',5)
def face_A(s,L,n6,zw):
    """AC-ledge facade (north side of 7 hao lou, seen): two window|panel|window groups between recessed AC ledges, then a glazed stair strip; stepped cream sill, dark lintel band"""
    b,rng=s.b,s.rng;G=17.2;n=max(1,round((L-1.2)/G));G=(L-1.2)/n;ops=[];X=[]
    for j in range(n):
        x=.6+G*j;ed=1.05;st=2.3 if j<n-1 else 0;w=(G-ed*3-st-(.0))/2-.35;X.append((x,ed,w,st))
    d=.15
    for k in range(n6):
        zf=Z2+F2*k;top=k==n6-1;hs,ls=zf+1.12,zf+.72;zt=zf+2.45 if not top else zw
        for x,ed,w,st in X:
            for g in(0,1):
                a=x+ed+.35*g+g*(w+ed)+.18;c=a+w-.2;w1=(c-a)*.355
                ops+=[op(a,a+w1,hs-.06,zt,None),op(c-w1,c,hs-.06,zt,None)]
            if st:ops.append(op(x+G-st+.35,x+G-.35,zf+.35,min(zf+3.05,zw),glaz(3,(0,.45,1),'d_brown',.25,'d_cream'),'glass'))
            for r in(x,x+ed+w,):ops.append(op(r+.02,r+ed-.02,zf+.55,zf+2.6 if not top else zw,hole('d_tan',.45,RB),'d_tan'))
    seg(b,L,0,zw,RB,ops)
    for k in range(n6):
        zf=Z2+F2*k;top=k==n6-1;hs,ls=zf+1.06,zf+.72;zt=zf+2.45 if not top else zw
        for x,ed,w,st in X:
            for g in(0,1):
                a=x+ed+.35*g+g*(w+ed)+.18;c=a+w-.2;w1=(c-a)*.355
                if LV<0:quad(b,a+w1,c-w1,hs,zt,-.07,'d_cream');continue
                for u,v in((a,a+w1),(c-w1,c)):
                    win3(b,u,v,hs,zt,d,rng,0,n=2);b.face([(u,0,hs),(u,d,hs),(u,d,zt),(u,0,zt)],RB);b.face([(v,0,zt),(v,d,zt),(v,d,hs),(v,0,hs)],RB)
                    b.face([(u,0,zt),(u,d,zt),(v,d,zt),(v,0,zt)],RB);b.face([(u,0,hs),(v,0,hs),(v,d,hs),(u,d,hs)],RB)
                b.box(a+w1,c-w1,-.03,0,hs,zt,'d_cream','nb')
                if top:quad(b,a-.2,a,hs,zt,-.02,'d_cream');quad(b,c,c+.2,hs,zt,-.02,'d_cream')
                # sill: up in the middle, down over the AC ledges
                m0,m1=a+w1*.35,c-w1*.35;L0=a-.2-ed if g==0 else a-.2-ed*.5;L1=c+.2+ed*.5 if g==0 else c+.2+(ed if not st else ed*.9)
                if top:b.box(L0,L1,-.16,0,hs-.16,hs,'d_cream','n')
                else:
                    for u,v,z in((L0,m0,ls),(m0,m1,hs),(m1,L1,ls)):b.box(u,v,-.16,.0,z-.14,z,'d_cream','n')
                    for u in(m0,m1):b.box(u-.07,u+.07,-.16,0,ls-.14,hs,'d_cream','n')
                    b.box(a-.3,c+.3,-.06,0,zt,zt+.14,'d_lintel','n')
            if LV>=0:
                for r in(x,x+ed+w):
                    b.box(r-.1,r+ed+.1,-.42,.1,ls-.14,ls,'d_cream','');acu(b,r+ed/2,ls+.02,.05)
                    if LV>0 and r>x:quad(b,r+ed*.5,r+ed-.05,ls+.1,zf+2.5 if not top else zw,-.03,'d_fin')
                if LV>0 and k==0:b.box(x+ed-.10,x+ed-.02,-.12,-.03,.3,zw-.3,'pipe','')
def gable_new(s,L,n6,zw):
    """end wall: dark lintel over a deep central slot, small square windows with L-shaped cream sills, pierced brick between storeys"""
    b,rng=s.b,s.rng;c=L/2;ops=[]
    for k in range(n6):
        zf=Z2+F2*k
        ops+=[op(c-.62,c+.62,zf+.25,zf+2.45,hole('d_brickd',.8,RB),'d_brickd')]
        for q in(-1,1):x=c+q*2.55;ops.append(op(x-.36,x+.36,zf+1.35,zf+2.45,glaz(1,1,'d_woodfr',.16,RB,'glass'),'glass'))
    seg(b,L,0,zw,RB,ops)
    if LV<0:return
    for k in range(n6):
        zf=Z2+F2*k;b.box(c-3.1,c+3.1,-.06,0,zf+2.45,zf+2.57,'d_lintel','n');quad(b,c-.45,c+.45,zf+.35,zf+2.35,.78,'glass')
        for q in(-1,1):x=c+q*2.55;b.box(x-.5 if q<0 else x-1.25,x+1.25 if q<0 else x+.5,-.10,.05,zf+1.20,zf+1.35,'d_cream','');b.box(x+q*-1*(-.5)-.06,x+q*.5+.06,-.10,0,zf+1.35,zf+1.75,'d_cream','n')
        if k<n6-1:chequer(b,c-.62,c+.62,zf+2.66,zf+3.14)
def newslab(s,q,nface,sface,ent=None,slot=None,slope=.38,over=.95,gover=1.25,n6=6):
    x0,x1,y0,y1=q;b=s.b;z=Z2+F2*n6+.0-.35;zw=z+over*slope-.2
    for (p,r),fn in(((x0,y0),(x1,y0)),sface),(((x1,y1),(x0,y1)),nface):
        with edge(b,p,r):
            L=x1-x0
            if fn=='A':face_A(s,L,n6,zw)
            else:face_L(s,L,n6,zw,ent if fn=='E' else None,slot if fn in('E','S') else None)
    for p,r in(((x1,y0),(x1,y1)),((x0,y1),(x0,y0))):
        with edge(b,p,r):gable_new(s,y1-y0,n6,zw)
    b.sweep(R(*q),[(.05,0),(.05,.42),(0,.46)],'granite',True)
    s.P.setdefault('tile_grey',[]).append(Pitch(R(*q),z,slope,'hghg',over,gover))
    for a in(((x0-gover,y0),(x1+gover,y0)),((x1+gover,y1),(x0-gover,y1))):eave(b,a,z,over,slope,False)
    verge(s,x1,y0,y1,z,over,gover,slope,1,'tile_grey');verge(s,x0,y0,y1,z,over,gover,slope,-1,'tile_grey')
    if LV>=0:
        zr=z+over*slope+(y1-y0)/2*slope;yc=(y0+y1)/2
        for t in(.33,.67):x=x0+(x1-x0)*t;b.box(x-.45,x+.45,yc-.45,yc+.45,zr-.4,zr+.5,'d_white','b');b.box(x-.7,x+.7,yc-.7,yc+.7,zr+.75,zr+.88,'d_white','');b.box(x-.3,x+.3,yc-.3,yc+.3,zr+.5,zr+.75,'grille','bt')
def rect_of(s):f=ortho(s.fp);X=[p[0] for p in f];Y=[p[1] for p in f];return min(X),max(X),min(Y),max(Y)
def slab(n='L',S='L',ent=.5,slot=None):
    def f(s):q=rect_of(s);L=q[1]-q[0];newslab(s,q,n,S,L*ent,slot if slot is not None else max(1,int(L*ent/5.5)-1 if L*ent/5.5>2 else int(L*ent/5.5)+1))
    return f
def lou10n(s):
    """10 hao lou north building: U open to the south, hipped arm ends (satellite)"""
    b=s.b;x0,x1,y0,y1=-26,32.1,-9.3,18.9;a,c,ym=-12.4,19.4,4.5;U=[(x0,y0),(a,y0),(a,ym),(c,ym),(c,y0),(x1,y0),(x1,y1),(x0,y1)];sl,ov,n6=.38,.95,6;z=Z2+F2*n6-.35;zw=z+ov*sl-.2
    for i,(p,q,L) in enumerate(edges(U)):
        with edge(b,p,q):
            if L<16:gable_new(s,L,n6,zw)
            else:face_L(s,L,n6,zw,L*.5 if i==2 else None,None)
    eave(b,U,z,ov,sl);b.sweep(U,[(.05,0),(.05,.42),(0,.46)],'granite',True)
    s.P.setdefault('tile_grey',[]).extend(Pitch(R(*r),z,sl,None,ov) for r in maxrects(U))
# ================================================================== the two old slabs kept in 2016-18: 12 (seen) and 5
OW=style(bay=3.3,w=1.2,h=1.55,sill=.95,cols=2,rows=2,fr='frame_dark',sm='d_cream',lint=None,mg=.55,rev=.18,ac=.45,curt=.2,min=3)
def simple_roof(s,q,z,slope,over,gover,tile,ax='x',m='redbrick',fas='d_brown',ends='gg',louv=False):
    x0,x1,y0,y1=q;b=s.b;e='hghg'
    s.P.setdefault(tile,[]).append(Pitch(R(*q),z,slope,e,over,gover))
    for a in(((x0-gover,y0),(x1+gover,y0)),((x1+gover,y1),(x0-gover,y1))):eave(b,a,z,over,slope,False,fas)
    for x,sg in((x1,1),(x0,-1)):verge(s,x,y0,y1,z,over,gover,slope,sg,tile,fas,m=m,louv=louv)
def pilasters(b,L,every,z0,z1,m='d_pier',w=.42,d=.14,mg=.55,bay=3.3,ends=True):
    n=max(1,round((L-2*mg)/bay));bw=(L-2*mg)/n
    for j in range(0,n+1):
        if j%every and j!=n:continue
        if not ends and j in(0,n):continue
        x=min(L-w/2-.02,max(w/2+.02,mg+bw*j));b.box(x-w/2,x+w/2,-d,0,z0,z1,m,'nbt')
def old_gable(s,L,z,zr,porch=False):
    """end wall of 12 hao lou: cream frame round the stair windows, cream string courses, small vent"""
    b=s.b;c=L/2
    if LV<0:quad(b,c-2,c+2,3.7,z,-.05,'d_cream');return
    for q in(-1,1):b.box(c+q*1.95-.38,c+q*1.95+.38,-.16,0,.5,z+1.6,'d_cream','nb')
    b.box(c-1.57,c+1.57,-.05,0,3.7,z+2.2,'d_cream','nb')
    for k in range(5):
        zz=1.9+3.0*k
        if zz+1.4<z+.6 and not(k==0 and porch):
            quad(b,c-.75,c+.75,zz,zz+1.5,-.06,'glass')
            if LV>0:
                for x in(-.75,-.25,.25,.75):quad(b,c+x-.03,c+x+.03,zz,zz+1.5,-.07,'d_brown')
                for u in(0,.5,1,1.5):quad(b,c-.78,c+.78,zz+u-.03,zz+u+.03,-.072,'d_brown')
    quad(b,c-.28,c+.28,z+1.25,z+1.75,-.07,'grille')
    for a,e in((.5,c-2.33),(c+2.33,L-.5)):
        for zz in(3.45,9.45):b.box(a-.5,e+.5 if e>c else e,-.12,0,zz,zz+.38,'d_cream','n')
    if porch:
        b.box(c-3.4,c+3.4,-4.2,0,3.0,3.28,'conc','n');b.box(c-3.5,c+3.5,-4.3,-4.15,2.95,3.36,'d_cream','')
        for x in(c-3.0,c+3.0):b.box(x-.14,x+.14,-4.05,-3.77,0,3.0,'d_cream','bt')
        b.box(c-2.95,c-2.75,-3.8,0,.0,3.0,'d_cream','nb')
        if LV>0: # pierced concrete screen
            for i in range(6):
                for j in range(4):x=c-2.9;b.box(x-.08,x-.045,-3.6+i*.6,-3.15+i*.6,1.0+j*.47,1.33+j*.47,'d_hole','eb')
        b.box(c-3.2,c+3.2,-4.1,0,0,.32,'granite','nb');quad(b,c-1.1,c+1.1,.35,2.7,-.06,'glass')
def lou12(s,q=None):
    x0,x1,y0,y1=q or rect_of(s);b=s.b;m='redbrick';H=[3.0]*4+[3.05];z=.5+sum(H);sl=.42;ov=.7
    s.mass((x0,x1,y0,y1),H,m,OW,None,pl=.5,blank='ew')
    for p,r in(((x0,y0),(x1,y0)),((x1,y1),(x0,y1))):
        with edge(b,p,r):
            quad(b,0,x1-x0,z,z+ov*sl,0,m);pilasters(b,x1-x0,2,.5,z+.2)
            for zz in(3.45,9.45):b.box(0,x1-x0,-.12,0,zz,zz+.34,'d_cream','n')
    zr=z+(ov+(y1-y0)/2)*sl
    for (p,r),po in((((x1,y0),(x1,y1)),0),(((x0,y1),(x0,y0)),1)):
        with edge(b,p,r):quad(b,0,y1-y0,z,z+ov*sl-.2,0,m);old_gable(s,y1-y0,z,zr,po)
    simple_roof(s,(x0,x1,y0,y1),z,sl,ov,.75,'tile_brown')
def lou5(s):
    """U open to the south, hipped arms (satellite); wall as 12 hao lou (inferred)"""
    b=s.b;x0,x1,y0,y1=-36.7,41.2,-7,14.1;a,c,ym=-23.4,27.5,1.9;U=[(x0,y0),(a,y0),(a,ym),(c,ym),(c,y0),(x1,y0),(x1,y1),(x0,y1)];m='redbrick';H=[3.0]*4+[3.05];z=.5+sum(H);sl=.42
    s.mass(U,H,m,OW,None,[('s',2,'canopy',2.4,2.5,ym),('n',-20,'canopy',2.2,2.5),('n',24,'canopy',2.2,2.5)],pl=.5)
    for p,r,L in edges(U):
        with edge(b,p,r):
            quad(b,0,L,z,z+.7*sl-.2,0,m)
            if L>10:pilasters(b,L,2,.5,z+.05)
            for zz in(3.45,9.45):b.box(0,L,-.12,0,zz,zz+.34,'d_cream','n')
    eave(b,U,z,.7,sl,True,'d_brown');s.P.setdefault('tile_brown',[]).extend(Pitch(R(*r),z,sl,None,.7) for r in maxrects(U))
def lou13(s):
    """5 storeys, rendered ground floor and top storey, grey-beige piers every two windows, small gabled roof dormers (seen from the court)"""
    b=s.b;x0,x1,y0,y1=-36.6,45,-10.8,15;a,c,ym=-19.8,29.6,-1;U=[(x0,y0),(a,y0),(a,ym),(c,ym),(c,y0),(x1,y0),(x1,y1),(x0,y1)];sl,ov=.46,.75
    S=style(bay=3.2,w=1.42,h=1.75,sill=.85,cols=2,rows=2,fr='frame_dark',sm='d_pier',lint=None,mg=.55,rev=.18,ac=0,curt=.05,min=3);k=dict(pl=0)
    s.mass(U,[3.3],'d_pier',[S],None,[('s',5,'canopy',2.6,2.6,ym),('n',4,'surround',2.4,2.6)],pl=.6);s.mass(U,[3.05]*3,'redbrick',[S]*3,None,z=3.9,**k);s.mass(U,[3.0],'d_pier',[dict(S,h=1.6)],None,z=13.05,**k);z=16.05
    for p,r,L in edges(U):
        with edge(b,p,r):
            if L>9:pilasters(b,L,2,.6,z-.55,'d_pier',.45,.16,bay=3.2)
            b.box(0,L,-.22,0,z-.55,z-.12,'d_pier','n')
            if LV>=0:b.box(0,L,-.10,0,3.82,4.02,'d_pier','n')
    # steel balconies on the west arm, court side (left edge of the photo)
    with edge(b,(a,y0),(a,ym)):
        if LV>=0:
            for k_ in range(1,5):
                zz=.6+3.1*k_+.1;b.box(1.6,6.6,-1.35,-.17,zz-.12,zz,'d_lintel','n')
                with b.at(0,-1.3,0):rail(b,1.6,6.6,zz)
                for x in(1.62,6.58):b.box(x-.03,x+.03,-1.3,-.17,zz+.9,zz+.95,'d_lintel','n')
    eave(b,U,z,ov,sl,True,'d_lintel');quad_top(b,U,z,ov*sl-.2,'d_pier');s.P.setdefault('tile_grey',[]).extend(Pitch(R(*r),z,sl,None,ov) for r in maxrects(U))
    if LV>=0:
        for x in(-13.5,-2.2,8.5,18,26.5):
            for y,r in((ym+1.6,0),(y1-1.6,180)):s.dormer(x,y,z+(ov+1.6)*sl,r,2.6,.85,sl,'tile_grey','d_lintel',louver=True,rs=.55)
def quad_top(b,U,z,h,m):
    for p,r,L in edges(U):
        with edge(b,p,r):quad(b,0,L,z,z+h,0,m)
# ================================================================== 29 hao lou: glass towers beside black louvred strips (seen)
def lou29(s):
    b=s.b;m='orangebrick';S=style(bay=3.2,w=1.4,h=1.6,sill=.95,cols=2,rows=2,fr='frame_dark',sm='conc',lint=None,mg=.6,rev=.16,ac=.2,curt=.1,min=2.5);H=[3.1]*6;U=[(-11.7,-3.5),(-1.8,-3.5),(-1.8,-18.7),(12.2,-18.7),(12.2,7.2),(7,7.2),(7,10),(-11.7,10)]
    s.mass(U,H,m,S,('flat','roof_mid',.7,'conc'),[('e',-4,'canopy',2.4,2.5)],pl=.5)
    def glass(p,r,L,cols):
        with edge(b,p,r):
            z0,z1=3.6,19.75
            b.box(0,L,-.9,-.02,z0,z1,'d_lintel','n')
            x=.0
            for w,k in cols:
                if k=='g':
                    n=max(1,round(w/1.15));quad(b,x+.05,x+w-.05,z0+.1,z1-.25,-.92,'glass_b')
                    for f in range(6):
                        zz=z0+.1+2.65*f
                        if zz>z1-.6:continue
                        quad(b,x+.05,x+w-.05,zz,min(zz+.62,z1-.25),-.935,'d_mint')
                    if LV>=0:
                        for i in range(n+1):u=x+.05+(w-.1)*i/n;b.box(u-.035,u+.035,-1.02,-.92,z0+.1,z1-.25,'d_lintel','nbt')
                        for f in range(7):
                            for d in(0,.62,1.75):
                                zz=z0+.1+2.65*f+d
                                if zz<z1-.25:quad(b,x,x+w,zz-.03,zz+.03,-.96,'d_lintel')
                    if LV>1:
                        for f in range(6):
                            for i in range(n):
                                if s.rng.random()<.22:u=x+.05+(w-.1)*i/n;v=x+.05+(w-.1)*(i+1)/n;zz=z0+.75+2.65*f;b.face([(u+.05,-1.32,zz),(v-.05,-1.32,zz),(v-.05,-.98,zz+1.05),(u+.05,-.98,zz+1.05)],'glass_b');b.face([(u+.05,-1.31,zz),(u+.05,-.97,zz+1.05),(v-.05,-.97,zz+1.05),(v-.05,-1.31,zz)],'glass_b')
                elif LV>0:
                    for i in range(int((z1-z0)/.17)):quad(b,x+.04,x+w-.04,z0+i*.17,z0+i*.17+.06,-.915,'d_louvre')
                x+=w
    glass((-11.7,-3.5),(-3.4,-3.5),8.3,[(3.4,'g'),(1.3,'k'),(1.75,'g'),(.6,'k'),(1.25,'g')]);glass((-1.8,-8.2),(-1.8,-18.7),10.5,[(3.5,'g'),(1.2,'k'),(3.5,'g'),(2.3,'g')]);glass((-1.8,-18.7),(1.8,-18.7),3.6,[(3.6,'g')])
    if LV>=0:solars(b,-10,8,-1.6,2.6,19.11,2.0);solars(b,1,11,-9,-4,19.11,2.0);s.head(6,11,2,6.5,19.1,2.8,m)
# ================================================================== flat student blocks without a photo: brick, white bands, solar rows on the roof (roof from the satellite)
SB=style(bay=3.3,w=1.6,h=1.55,sill=.95,cols=3,rows=1,fr='frame_white',sm='band',lint=None,mg=.7,rev=.14,ac=.4,curt=.25,min=2.4)
def flatdorm(parts=None,n=6,m='redbrick',sol=(),heads=(),doors=(),S=SB,rm='roof_mid',st=3.0,bands=(1,),cop='band',ph=.8,extra=None):
    def f(s):
        q=parts or [ortho(s.fp)]
        for p in q:s.mass(p,[st]*n,m,S,('flat',rm,ph,cop),doors,pl=.5,str_=tuple(.5+st*k-.12 for k in bands if k<n) if LV>=0 else (),strm=cop)
        z=.5+st*n+.02
        for r in sol:solars(s.b,*r[:4],z,r[4] if len(r)>4 else 1.9,r[5] if len(r)>5 else 'y')
        for r in heads:s.head(*r[:4],z,2.7,m) if LV>=0 else None
        if extra:extra(s,z)
    return f
def plain_poly(q):
    """drop points that lie on a straight line"""
    o=list(q);k=True
    while k:
        k=False
        for i in range(len(o)):
            a,b_,c=o[i-1],o[i],o[(i+1)%len(o)];l=math.dist(a,c)
            if l>1e-6 and abs((c[0]-a[0])*(b_[1]-a[1])-(c[1]-a[1])*(b_[0]-a[0]))/l<.35:o.pop(i);k=True;break
    return o
SIZE.update(sn_pink=2)
def _dir(a,b):
    l=math.dist(a,b);return ((b[0]-a[0])/l,(b[1]-a[1])/l)
def wave(n=7,m='sn_pink',rm='roof_dark',pent=(),strips=()):
    """31-37 hao lou, seen from the track (ref/ground/Zijing_Sports_Ground.., ref/c_north/Zijing_Sports_Ground_2/_3): seven storeys of pinkish brick under a grey rendered parapet; in every hollow of the folded
    plan white balcony parapets run round in one curve; the top storey has white segmental arches that reach two bays further. Raised grey attics (pent, world coordinates) over the folds from the satellite."""
    def f(s):
        q=plain_poly(s.fp);b=s.b;N=len(q);H=2.95;Z=.55;T=Z+n*H;P=T+.95;rg=s.rng
        cr=lambda i:(q[i][0]-q[i-1][0])*(q[(i+1)%N][1]-q[i][1])-(q[i][1]-q[i-1][1])*(q[(i+1)%N][0]-q[i][0])
        rf=[]
        for i in range(N): # hollows: an obtuse inward corner; right-angled inner corners of the stair bays are none
            a,c=_dir(q[i-1],q[i]),_dir(q[i],q[(i+1)%N]);rf.append(cr(i)<0 and a[0]*c[0]+a[1]*c[1]>.55)
        L=[math.dist(q[i],q[(i+1)%N]) for i in range(N)];cut=[[0,0] for _ in range(N)];Zs=[]
        i0=next((i for i in range(N) if not rf[i]),0);k=0
        while k<N:
            i=(i0+k)%N
            if not rf[i]:k+=1;continue
            g=[i]
            while rf[(g[-1]+1)%N] and L[g[-1]]<9:g.append((g[-1]+1)%N)
            k+=len(g);e0,e1=(g[0]-1)%N,g[-1]
            d0=min(11.,L[e0]-(3.2 if not rf[e0] else L[e0]/2+.4));d1=min(11.,L[e1]-(3.2 if not rf[(e1+1)%N] else L[e1]/2+.4))
            if min(d0,d1)<3:continue
            u=_dir(q[e0],q[g[0]]);v=_dir(q[e1],q[(e1+1)%N]);A=(q[g[0]][0]-u[0]*d0,q[g[0]][1]-u[1]*d0);C=(q[g[-1]][0]+v[0]*d1,q[g[-1]][1]+v[1]*d1)
            for x in g[:-1]:cut[x]=[0,L[x]]                     # short edge inside the hollow: all balcony
            cut[e0][1]=d0;cut[e1][0]=max(cut[e1][0],d1) if e1!=e0 else d1;Zs.append((A,[q[x] for x in g],C,u,v))
        w=lambda x0,x1,z0,z1:op(x0,x1,z0,z1,glaz((0,.5,1),(0,.68,1),'frame_dark',.14,m,'glass_b',.035))
        for i in range(N):
            c0,c1=cut[i];l=L[i];p,r=q[i],q[(i+1)%N]
            with edge(b,p,r):
                O=[];free=l-c0-c1
                if free>1.6:
                    nb=max(1,round((free-.6)/3.3)) if free>3.4 else 1;bw=(free-.6)/nb if free>3.4 else free;x0=c0+(.3 if free>3.4 else 0)
                    for j in range(nb):
                        x=x0+bw*(j+.5);ww=.62 if bw>2.3 else .42
                        for k in range(n):
                            z=Z+H*k+.95;O.append(w(x-ww-.2,x+ww+.2,z,z+1.5))
                    if LV>=1:
                        for x in ([c0+.12] if c0 else [])+([l-c1-.12] if c1 else []):b.box(x-.055,x+.055,-.12,-.01,.1,T,'pipe','nb')
                bal=[(c0*0,c0)] if c0 else []
                if c1:bal.append((l-c1,l))
                for x0,x1 in bal:                               # loggia wall behind the balconies
                    nb=max(1,round((x1-x0)/3.0));bw=(x1-x0)/nb
                    for j in range(nb):
                        for k in range(n):
                            z=Z+H*k
                            if k:O.append(op(x0+bw*j+.25,x0+bw*(j+1)-.25,z+.08,z+2.3,glaz((0,.32,.66,1),(0,.72,1),'frame_white',.10,m,'glass',.035)))
                            else:O.append(w(x0+bw*(j+.5)-.85,x0+bw*(j+.5)+.85,z+.95,z+2.45))
                seg(b,l,0,T,m,O);quad(b,0,l,T,P,0,'d_wash')
                if LV>=1:
                    for o in O:
                        if o['z1']-o['z0']<1.8:quad(b,o['x0']-.06,o['x1']+.06,o['z0']-.10,o['z0'],-.02,'d_fins');quad(b,o['x0']-.06,o['x1']+.06,o['z1'],o['z1']+.12,-.012,'d_fins')
                    for o in O:
                        if o['z1']-o['z0']<1.8 and rg.random()<.25:acu(b,o['x0']-.0+.3,o['z0']-.75)
                if LV>=0:b.box(0,l,-.05,.02,0,.5,'granite','nb')
        hol=[(x,y,T+.05) for x,y in q];b.fill(hol,rm);b.sweep(q,[(0,P),(-.25,P),(-.25,T+.05)],'d_wash',True)
        if LV>1:b.sweep(q,[(-.10,P+.95),(-.06,P+.95),(-.06,P+1.0),(-.10,P+1.0),(-.10,P+.95)],'steel',True)
        if LV>0:
            for p,r,l in edges(q):
                with edge(b,p,r):
                    for x in [1.6*j for j in range(int(l/1.6)+1)]:b.box(x-.02,x+.02,.06,.10,P,P+.95,'steel','tb')
        # ---- balconies
        def band(F,B,arch0,arch1):
            """F front points one per bay, B wall path; white parapets, slabs, cross walls and the arched top"""
            M=len(F)-1
            for k in range(1,n):
                z=Z+H*k
                for a,c in zip(F,F[1:]):
                    with edge(b,a,c):
                        l=math.dist(a,c)
                        if LV<0:quad(b,0,l,z-.3,z+.85,0,'d_white');continue
                        b.box(0,l,0,.12,z-.28,z+.85,'d_white','b')
                        if LV>1:b.tube((0,.06,z+1.02),(l,.06,z+1.02),.025,'steel',5)
                if LV>=0:
                    G=F+B[::-1];b.fill([(x,y,z-.28) for x,y in G][::-1],'d_white');b.fill([(x,y,z) for x,y in G],'d_wash')
                    for e in(0,-1):
                        a,c=(B[0],F[0]) if e==0 else (F[-1],B[-1])
                        with edge(b,a,c):b.box(0,math.dist(a,c),0,.1,z-.28,z+.85,'d_white','b')
            if LV>=1:                                           # thin posts between the bays
                for j,a in enumerate(F):
                    d=_dir(F[max(j-1,0)],F[min(j+1,M)])
                    with b.at(a[0],a[1],0,math.degrees(math.atan2(d[1],d[0]))):b.box(-.05,.05,.02,.9,Z+H-.28,T-.05,'d_white','tb')
            z=Z+H*(n-1)
            for a,c in list(zip(F,F[1:]))+arch0+arch1:
                with edge(b,a,c):
                    l=math.dist(a,c);R=l/2-.22;zs=z+1.42;rise=min(.86,R)
                    if LV<0:quad(b,0,l,z+2.0,T+.1,-.05,'d_white');continue
                    K=10 if LV>1 else 6;A=[(l/2-R*math.cos(math.pi*j/K),zs+rise*math.sin(math.pi*j/K)) for j in range(K+1)]
                    q_=[(0,zs-.1),(A[0][0],zs-.1)]+A+[(A[-1][0],zs-.1),(l,zs-.1),(l,T+.1),(0,T+.1)]
                    b.xz(q_,-.12,.02,'d_white')
            if LV>=0:b.fill([(x,y,T+.08) for x,y in F+B[::-1]],'d_white');b.fill([(x,y,T-.12) for x,y in F+B[::-1]][::-1],'d_white')
        def off(P_,d):
            o=[]
            for j in range(len(P_)):
                u=_dir(P_[max(j-1,0)],P_[min(j+1,len(P_)-1)]);o.append((P_[j][0]+u[1]*d,P_[j][1]-u[0]*d))
            return o
        for A,g,C,u,v in Zs:
            m0=(sum(x for x,_ in g)/len(g),sum(y for _,y in g)/len(g));l=math.dist(A,m0)+math.dist(m0,C);M=max(3,round(l/3.0))
            F=off([((1-t)**2*A[0]+2*t*(1-t)*m0[0]+t*t*C[0],(1-t)**2*A[1]+2*t*(1-t)*m0[1]+t*t*C[1]) for t in [j/M for j in range(M+1)]],1.15);B_=[A,*g,C]
            def ext(o,d,nrm):
                r=[]
                for j in range(2):
                    p=(o[0]+d[0]*(3.1*j)+nrm[0]*.16,o[1]+d[1]*(3.1*j)+nrm[1]*.16);r.append((p,(p[0]+d[0]*3.1,p[1]+d[1]*3.1)))
                return r
            e0=[(c,a) for a,c in ext(A,(-u[0],-u[1]),(u[1],-u[0]))];e1=ext(C,v,(v[1],-v[0]))
            def room(o,d):                                       # arches only where the wall goes on
                return any(abs((o[0]+d[0]*6.2-p[0])*(r[1]-p[1])-(o[1]+d[1]*6.2-p[1])*(r[0]-p[0]))/l_<.4 and -.1<((o[0]+d[0]*6.2-p[0])*(r[0]-p[0])+(o[1]+d[1]*6.2-p[1])*(r[1]-p[1]))/l_<l_+.1 for p,r,l_ in edges(q))
            band(F,B_,e0 if room(A,(-u[0],-u[1])) else [],e1 if room(C,v) else [])
        for ring in strips:                                      # straight balcony runs seen as white lines on the satellite
            a,c=to_frame(s.id,[ring[0],ring[1]]);best=min(edges(q),key=lambda e:abs((a[0]+c[0]-2*e[0][0])*(e[1][1]-e[0][1])-(a[1]+c[1]-2*e[0][1])*(e[1][0]-e[0][0]))/e[2]+(0 if math.dist(((e[0][0]+e[1][0])/2,(e[0][1]+e[1][1])/2),((a[0]+c[0])/2,(a[1]+c[1])/2))<e[2]/2 else 99))
            p,r,l=best;u=_dir(p,r);t=[max(1.5,min(l-1.5,(x[0]-p[0])*u[0]+(x[1]-p[1])*u[1])) for x in(a,c)];t0,t1=min(t),max(t);M=max(2,round((t1-t0)/3.0));B_=[(p[0]+u[0]*t0,p[1]+u[1]*t0),(p[0]+u[0]*t1,p[1]+u[1]*t1)]
            band([(p[0]+u[0]*(t0+(t1-t0)*j/M)+u[1]*1.2,p[1]+u[1]*(t0+(t1-t0)*j/M)-u[0]*1.2) for j in range(M+1)],B_,[],[])
        for ring in pent:
            t=to_frame(s.id,ring);t=t if area(t)>0 else t[::-1]
            for p,r,l in edges(t):
                with edge(b,p,r):seg(b,l,T+.05,P+2.75,'d_wash',[op(l/2-.6+e,l/2+.6+e,P+1.1,P+2.2,glaz(2,1,'frame_dark',.12,'d_wash')) for e in ((-3,3) if l>9 else (0,))] if l>3 and LV>=0 else ())
            b.fill([(x,y,P+2.6) for x,y in t],rm);b.fill([(x,y,T+.05) for x,y in t][::-1],'d_wash');b.sweep(t,[(0,P+2.75),(-.2,P+2.75),(-.2,P+2.6)],'d_wash',True)
        # door in the middle of the longest straight wall on the road side
        j=max(range(N),key=lambda k:L[k]-cut[k][0]-cut[k][1])
        with edge(b,q[j],q[(j+1)%N]):
            x=(cut[j][0]+L[j]-cut[j][1])/2;b.box(x-2.0,x+2.0,-1.8,0,3.1,3.35,'d_white','n');quad(b,x-1.3,x+1.3,.5,2.9,-.06,'glass');b.box(x-1.8,x+1.8,-1.7,0,0,.48,'granite','nb')
            if LV>=0:
                for e in(-1.3,-.03,1.24):b.box(x+e,x+e+.06,-.10,-.05,.5,2.9,'frame_dark','nb')
        if LV>=0 and not pent:s.clutter(q,T+.07,6)
    return f
BSHED=[((264.5,543.5),(299,544.5)),((335,476.8),(365,478.0)),((411,477.6),(425,478.2)),((458.5,481.5),(486.5,482.6))]   # blue arched cycle sheds south of 31-37 (satellite); axis along the building
BSHEDV=[((490.8,538.5),(490.6,571.)),((490.8,485.5),(490.4,514.))]
def cyclesheds():
    b=B('b_cyclesheds_31_37');w=2.0
    for a,c in BSHED+BSHEDV:
        l=math.dist(a,c)
        with b.at(a[0],a[1],0,math.degrees(math.atan2(c[1]-a[1],c[0]-a[0]))):
            K=8 if LV>0 else 4 if LV==0 else 2;A=[(-w*math.cos(math.pi*j/K)*1.0,2.25+.55*math.sin(math.pi*j/K)) for j in range(K+1)]
            for (y0,z0),(y1,z1) in zip(A,A[1:]):
                b.face([(0,y0,z0),(l,y0,z0),(l,y1,z1),(0,y1,z1)],'d_shed');b.face([(0,y1,z1-.03),(l,y1,z1-.03),(l,y0,z0-.03),(0,y0,z0-.03)],'d_shed')
                for x in(0,l):f=[(x,y0,z0-.03),(x,y1,z1-.03),(x,y1,z1),(x,y0,z0)];b.face(f if x else f[::-1],'d_shed')
            for y,o in((-w,1),(w,-1)):b.face([(0,y,2.22),(l,y,2.22),(l,y,2.25),(0,y,2.25)][::o],'d_shed')
            if LV>=0:
                n=max(2,round(l/3.5))
                for i in range(n+1):
                    x=.15+(l-.3)*i/n
                    for y in(-w+.1,w-.1):b.box(x-.04,x+.04,y-.04,y+.04,0,2.25,'steel','tb')
                    if LV>0:b.box(x-.03,x+.03,-w+.01,w-.01,2.2,2.24,'steel','')
    return [b.build()]
def yplain(n=6,m='orangebrick',rm='roof_dark'):
    """Y blocks without a photo: folded plan from the outline, white string bands"""
    def f(s):
        q=plain_poly(s.fp);S_=style(bay=3.2,w=1.75,h=1.6,sill=.9,cols=3,rows=1,fr='frame_dark',sm='band',lint=None,mg=.6,rev=.16,ac=.35,curt=.2,min=2.4)
        i=max(range(len(q)),key=lambda k:math.dist(q[k-1],q[k]));p,r=q[i-1],q[i]
        s.mass(q,[3.0]*n,m,S_,('flat',rm,.7,'band'),pl=.5,str_=tuple(.5+3*k-.1 for k in range(1,n)) if LV>=0 else (),strm='band');z=.5+3*n+.02;b=s.b
        with edge(b,p,r):
            L=math.dist(p,r)/2;b.box(L-1.9,L+1.9,-1.7,0,3.15,3.4,'band','n');quad(b,L-1.2,L+1.2,.5,2.9,-.03,'glass');b.box(L-1.7,L+1.7,-1.6,0,0,.48,'granite','nb')
            if LV>=0:b.box(L-.05,L+.05,-.07,-.03,.5,2.9,'frame_dark','nb')
        if LV>=0:s.clutter(q,z,8)
    return f
def wallbar(b,a,c,z,h,w,m='band'):
    with edge(b,a,c):b.box(.3,math.dist(a,c)-.3,-w/2,w/2,z,z+h,m,'b')
def yblock(rm):
    def f(s):
        yplain(rm=rm)(s);b=s.b;q=plain_poly(s.fp)
        # vertical cream stair strips on the arm ends
        for p,r,L in edges(q):
            if 9<L<15 and LV>=0 and not any(0 for _ in ()):
                mx,my=(p[0]+r[0])/2,(p[1]+r[1])/2
                if math.hypot(mx,my)>19:
                    with edge(b,p,r):b.box(L/2-1.3,L/2+1.3,-.12,0,.5,18.9,'d_cream','nb');[quad(b,L/2-.8,L/2+.8,1.6+3*k,3.0+3*k,-.14,'glass') for k in range(6)]
    return f
# ================================================================== Xin Zhai: king-letter plan, thin roofs, grey stone portal (seen)
def herring(b,x0,x1,z0,z1,m='d_brickd'):
    """zigzag brick panel between the storeys"""
    n=max(2,int((x1-x0)/.24));k=(x1-x0)/n;h=int((z1-z0)/.13)
    for i in range(n):
        for j in range(h):
            a,c=x0+k*i,x0+k*(i+1);z=z0+.03+(z1-z0-.18)*j/h;d=.09 if i%2 else -.09;b.face([(a,-.006,z-d/2+.06),(c,-.006,z+d/2+.06),(c,-.006,z+d/2+.078),(a,-.006,z-d/2+.078)],m)
def xinzhai(s):
    b=s.b;m='redbrick';U=ortho(s.fp)
    U=[(-27.3,-22.7),(29.3,-22.7),(29.3,-16.8),(5.2,-16.8),(5.2,-.6),(29.3,-.6),(29.3,5.2),(5.9,5.2),(5.9,25.5),(30.1,25.5),(30.1,31.7),(-27.7,31.7),(-27.7,25.5),(-3.7,25.5),(-3.7,5.2),(-27.5,5.2),(-27.5,-.8),(-3.4,-.8),(-3.4,-16.8),(-27.3,-16.8)]
    S=style(bay=3.25,w=1.45,h=1.95,sill=.95,cols=2,rows=2,fr='frame_dark',sm='d_wash',lint=None,mg=.7,rev=.16,ac=.05,curt=.12,min=3)
    s.mass(U,[3.75,3.55,3.45],m,[S,S,dict(S,h=1.75)],('hip',.52,'tile_brown',.55,None,'wood_eave'),[('s',1,'xin',5.5,4.95,-22.7),('n',1,'surround',2,2.7)],pl=.95,plm='d_wash',str_=() if LV<0 else (.95+.55,),strm='d_wash')
    for x0,x1,y in((-26.5,-23,-15.2),(26.2,29.3,-14.4)):s.mass(R(x0,x1,-16.8,-12.3),[3.3],m,[S],('flat','roof_pale',.35,'conc'),pl=.4)
    if LV>1: # zigzag panels under the first and second floor windows, bars on the ground floor (south front and the spine)
        for p,q,L in edges(U):
            if L<15:continue
            with edge(b,p,q):
                n=max(1,round((L-1.4)/3.25));w=(L-1.4)/n
                for j in range(n):
                    x=.7+w*(j+.5);X=p[0]+(q[0]-p[0])*x/L+(q[1]-p[1])/L*.7;Y=p[1]+(q[1]-p[1])*x/L-(q[0]-p[0])/L*.7
                    if inside(U,X,Y) or (p[1]<-22 and q[1]<-22 and abs(p[0]+x-1)<3.9):continue
                    for z in(.95+3.75-.72,.95+3.75+3.55-.55):herring(b,x-.72,x+.72,z,z+1.45 if z<5 else z+1.2)
                    for k in range(9):u=x-.66+1.32*k/8;quad(b,u-.011,u+.011,1.9,3.85,-.05,'iron')
def xinportal(b,xc,za,w,h,m,lv):
    x0,x1=xc-w/2,xc+w/2;g='d_wash';D=.9
    if lv<0:quad(b,x0,x1,za,za+h,0,g);return
    dw=1.95;z1=za+h;H=2.95
    b.fill([(x0,-.06,za),(x1,-.06,za),(x1,-.06,z1),(x0,-.06,z1)],g,[[(xc-dw/2,-.06,za),(xc+dw/2,-.06,za),(xc+dw/2,-.06,za+H),(xc-dw/2,-.06,za+H)]])
    for a,c in((x0,1),(x1,-1)):b.box(a-.01 if c>0 else a-.02,a+.02 if c>0 else a+.01,-.06,0,za,z1,g,'nb')
    b.box(x0,x1,-.06,.0,z1-.01,z1,g,'nb')
    # splayed inner frame, vestibule, glass door
    for e in(-1,1):
        b.box(xc+e*(dw/2+.18)-.18,xc+e*(dw/2+.18)+.18,-.16,-.06,za,za+H+.28,g,'nb');b.box(xc+e*(dw/2+.62)-.24,xc+e*(dw/2+.62)+.24,-.22,-.06,za,za+3.5,g,'nb')
        b.box(xc+e*1.98-.34,xc+e*1.98+.34,-.14,-.06,za,za+.85,g,'nb')
        if lv>1:b.box(xc+e*1.98-.18,xc+e*1.98+.18,-.17,-.14,za+.1,za+.6,g,'nb')
    b.box(xc-dw/2-.36,xc+dw/2+.36,-.16,-.06,za+H,za+H+.28,g,'n')
    x2,x3=xc-dw/2,xc+dw/2;b.face([(x2,-.06,za),(x2,D,za),(x2,D,za+H),(x2,-.06,za+H)],'d_white');b.face([(x3,-.06,za+H),(x3,D,za+H),(x3,D,za),(x3,-.06,za)],'d_white');b.face([(x2,-.06,za+H),(x2,D,za+H),(x3,D,za+H),(x3,-.06,za+H)],'d_white');b.face([(x2,-.06,za),(x3,-.06,za),(x3,D,za),(x2,D,za)],'d_red')
    quad(b,x2,x3,za,za+H,D,'glass')
    for x in(x2+.03,xc-.35,xc+.32,x3-.03):b.box(x-.03,x+.03,D-.05,D,za,za+H,'steel','nb')
    b.box(x2,x3,D-.05,D,za+2.15,za+2.25,'steel','n')
    for x in(xc-.08,xc+.05):b.box(x-.015,x+.015,D-.12,D-.09,za+.6,za+1.7,'steel','')
    # polygonal canopy with the name (right to left)
    c0,c1,zc=xc-2.0,xc+2.0,za+3.55;pol=[(c0,-.06),(c0+.62,-1.0),(c1-.62,-1.0),(c1,-.06)]
    for e,h0,h1 in((0,0,1.18),(.06,1.05,1.24),(-.05,-.14,0)):
        P=[(xc+(x-xc)*(1+e/2),y-(e if y<-.5 else 0)) for x,y in pol];b.prism([P[0],P[1],P[2],P[3]],zc+h0,zc+h1,g,True,True)
    if lv>0:text(b,'齋',xc-.55,-1.0,zc+.32,.52,'ink',KAI,.03);text(b,'新',xc+.55,-1.0,zc+.32,.52,'ink',KAI,.03)
    b.box(x0+.42,x0+.98,-.16,-.06,za+1.0,za+3.4,'d_board','n')
    if lv>1:
        for i,ch in enumerate('人文学院'):text(b,ch,x0+.70,-.16,za+2.80-i*.56,.42,'d_boardg',KAI,.02)
    for i in range(3):b.box(xc-2.6-.42*(2-i),xc+2.6+.42*(2-i),-(1.7+.42*(2-i)),0,za*i/3,za*(i+1)/3,'granite','nb')
    b.box(x1+.75,x1+2.55,-1.6,-.75,0,.62,'d_lintel','b')
    if lv>0:
        r=random.Random(5);Q=[(x1+1.65+X_,-1.17,Z_) for X_,Z_ in((1.35,.95),(1.30,1.18),(1.02,1.42),(.55,1.55),(.12,1.72),(-.35,1.66),(-.80,1.50),(-1.18,1.30),(-1.33,1.02),(-1.22,.74),(0,.60),(1.15,.68))];F_=[(x,-1.42,1.12+(z-1.12)*.8) for x,y,z in Q];G_=[(x,-.95,1.12+(z-1.12)*.8) for x,y,z in Q]
        for A,Bb,o in((F_,Q,1),(Q,G_,1)):
            for i in range(12):b.face([A[(i+1)%12],A[i],Bb[i],Bb[(i+1)%12]],'stone_grey',smooth=True)
        b.fill(F_,'stone_grey');b.fill(G_[::-1],'stone_grey')
        if lv>1:text(b,'人文学院',x1+1.65,-1.42,1.0,.24,'ink',KAI,.02)
CUSTOM['xin']=xinportal
# ================================================================== Schwarzman College (RAMSA 2016)
def lozenge(b,x0,x1,z0,z1,y=0,fr=True):
    """grey brick lozenge panel, optionally in a white stone frame"""
    quad(b,x0,x1,z0,z1,y-.012,'greytrim' if LV>=0 else 'd_greyb')
    if LV>1:
        n=max(1,int((x1-x0)/.32));k=(x1-x0)/n;h=(z1-z0)
        for i in range(n):
            for d in(1,-1):
                a=x0+k*i;c=a+k;e,g=(z0,z1) if d>0 else (z1,z0);b.face([(a,y-.018-.002*d,e-.02),(c,y-.018-.002*d,g-.02),(c,y-.018-.002*d,g+.02),(a,y-.018-.002*d,e+.02)],'stone_grey')
    if fr and LV>=0:
        t=.13
        for a,c,e,g in((x0-t,x1+t,z0-t,z0),(x0-t,x1+t,z1,z1+t),(x0-t,x0,z0,z1),(x1,x1+t,z0,z1)):b.box(a,c,y-.06,y,e,g,'d_lime','n')
def redwin(b,x0,x1,z0,z1,d=.22,nx=1,lat=False,rm='d_lime',fr='d_verm'):
    G='glass_b' if (x0*7.3+z0*3.1)%1<.5 else 'glass'
    if LV<0:return
    o=dict(x0=x0,x1=x1,z0=z0,z1=z1);reveal(b,o,d,rm);quad(b,x0,x1,z0,z1,d,G);t=.055
    def bar(a,c,e,g,y=.05):
        if LV>1:b.box(a,c,d-y,d,e,g,fr,'n')
        else:quad(b,a,c,e,g,d-y*.4,fr)
    for a,c in((x0,x0+t),(x1-t,x1)):bar(a,c,z0,z1,.06)
    for e,g in((z0,z0+t),(z1-t,z1)):bar(x0,x1,e,g,.07)
    for i in range(1,nx):x=x0+(x1-x0)*i/nx;bar(x-t/2,x+t/2,z0,z1,.055)
    if lat: # Chinese lattice
        w,h=x1-x0,z1-z0;L=[(.0,1,.78),(.0,1,.14),(.18,.82,.62),(.0,.18,.50),(.82,1,.50),(.18,.82,.32)];V_=[(.18,.14,1),(.82,.14,1),(.42,.32,.62),(.58,.62,1),(.5,0,.14)]
        for a,c,u in L:bar(x0+w*a,x0+w*c,z0+h*u-t*.5,z0+h*u+t*.5,.045)
        for u,a,c in V_:bar(x0+w*u-t*.5,x0+w*u+t*.5,z0+h*a,z0+h*c,.04)
def teave(b,line,z,over,slope,closed=False,wb=.5):
    """vermilion rafter band and soffit under a grey tile edge"""
    b.sweep(line,[(.02,z-wb-.05),(.10,z-wb-.05),(.10,z-.10),(over-.12,z-.16),(over-.12,z-.02)],'d_verm',closed);b.sweep(line,[(over-.12,z-.02),(over+.03,z-.02),(over+.03,z+.08),(over-.12,z+.08)],'greytrim',closed)
    if LV>0:
        P=list(line)+([line[0]] if closed else [])
        for p,q in zip(P,P[1:]):
            L=math.dist(p,q);k=.34 if LV>1 else .7;n=int(L/k)
            with edge(b,p,q):
                for i in range(n):
                    x=L*(i+.5)/n;b.box(x-.055,x+.055,-over+.13,-.12,z-.30,z-.16,'d_verm','t')
                    if LV>1:b.face([(x-.10,-over-.045,z-.04),(x+.10,-over-.045,z-.04),(x+.10,-over-.045,z+.13),(x-.10,-over-.045,z+.13)],'stone_grey')
def sgable(b,yc,H,z,over,slope,gover=.55,base=None,lattice=True,low=None):
    """gable in the frame of its wall (x across, -y out): lattice brick panel, grey-white barge board, tile verge; base = height where the roof below ends"""
    zw=z+over*slope;zr=zw+H*slope;bz=base or low or z-.2
    if base:k=(zr-bz)/slope;b.fill([(yc-k,0,bz),(yc+k,0,bz),(yc,0,zr)],'d_greyb')
    else:b.fill([(yc-H,0,bz),(yc+H,0,bz),(yc+H,0,zw),(yc,0,zr),(yc-H,0,zw)],'d_greyb');k=H
    if LV>=0 and lattice:
        for s_ in(-1,1):
            w=k*.62;h=min(1.5,(zr-max(bz,zw))*.42);zb=max(bz,zw)+.35;b.fill([(yc,-.02,zb),(yc+w,-.02,zb),(yc,-.02,zb+w*slope)] if s_>0 else [(yc-w,-.02,zb),(yc,-.02,zb),(yc,-.02,zb+w*slope)],'grille')
            if LV>1:
                for i in range(int(w/.28)):x=s_*(i+.5)*.28;t=(w-abs(x))*slope;b.box(yc+x-.05,yc+x+.05,-.05,-.02,zb,zb+max(.02,t),'greytrim','nb')
    k2=(k+over) if not base else k+.3
    for s_ in(-1,1):
        A,Z=yc+s_*k2,zr-k2*slope
        for y,z0,z1,m in((-gover,-.62,-.10,'d_lime'),(-gover-.05,-.10,.12,'greytrim')):
            f=[(A,y,Z+z0),(yc,y,zr+z0),(yc,y,zr+z1),(A,y,Z+z1)];b.face(f if s_<0 else f[::-1],m)
        f=[(A,0,Z-.62),(A,-gover,Z-.62),(yc,-gover,zr-.62),(yc,0,zr-.62)];b.face(f[::-1] if s_<0 else f,'d_lime')
        if LV>=0:ridge(b,(A,-gover+.12,Z+.14),(yc,-gover+.12,zr+.14),.13,'greytrim')
def schwarz(s):
    b=s.b;m='d_greyb';X0,X1,Y0,Y1=-32.3,50.3,-23.2,29.7;g='d_lime';sl=.53;ov=.9;ZH,ZT,ZL=19.7,16.6,12.1;yN=23.0   # heights: resection of the photos of the south-west and south-east corners; yN: low pavilion of the north-west corner (its lower eave is seen in the first)
    wn=dict(w=1.0,h=1.8)
    def base(L,z1,x0=0,ops=()):
        seg(b,L,0,z1,g,ops,x0)
        if LV>1:
            n=int(z1/.55)
            for i in range(1,n+1):
                z=z1*i/n;x=x0
                for a,c in sorted((o['x0'],o['x1']) for o in ops if o['z0']<z<o['z1'])+[(L,L)]:
                    if a-x>.02:quad(b,x,a,z-.012,z+.012,-.006,'d_limej')
                    x=c
            for i in range(n):
                for j in range(int((L-x0)/1.1)+1):
                    x=x0+.35+1.1*j+(.55 if i%2 else 0)
                    if x<L-.1 and not any(o['x0']-.05<x<o['x1']+.05 and o['z0']<z1*(i+1)/n and o['z1']>z1*i/n for o in ops):quad(b,x-.01,x+.01,z1*i/n+.012,z1*(i+1)/n-.012,-.006,'d_limej')
        if LV>=0:b.box(x0,L,-.08,0,z1-.02,z1+.16,g,'n')
    def trio(L,z,h,n,ops,w=1.0,gap=.42,k=3,rm=g):
        """groups of k windows with common sill and lintels"""
        bw=L/n;R_=[]
        for i in range(n):
            c=bw*(i+.5);t=k*w+(k-1)*gap
            for j in range(k):x=c-t/2+j*(w+gap);ops.append(op(x,x+w,z,z+h,lambda b,o:redwin(b,o['x0'],o['x1'],o['z0'],o['z1'],.25,1,False,rm,'d_door')));R_.append((x,x+w,z,z+h))
        return R_
    F3=(6.7,10.3,13.9)   # sills of the three storeys between the ground floor and the row under the eaves
    def cler(xa,xb,n,z0,z1):
        """row under the eaves: n lights between deep red posts, brick jambs, thin white sill"""
        def f(b,o):
            d=.45;reveal(b,o,d,m);quad(b,xa,xb,z0,z1,d,'glass_b');w=(xb-xa)/n
            for i in range(n+1):
                x=xa+w*i;a,c=(xa,xa+.10) if i==0 else (xb-.10,xb) if i==n else (x-.20,x+.20)
                if LV>0:b.box(a,c,.06,d,z0,z1,'d_verm','nbt')
                else:quad(b,a,c,z0,z1,d-.02,'d_verm')
            if LV>0:
                b.box(xa,xb,.30,d,z1-.16,z1,'d_verm','nt')
                if LV>1:
                    for i in range(n):quad(b,xa+w*i+.20,xa+w*(i+1)-.20,z0,z0+.09,d-.03,'d_verm')
        return op(xa,xb,z0,z1,f,'d_door')
    def pwin(w,h,d=.3,fr='d_door',rm=g,nx=1):return lambda b,o:redwin(b,o['x0'],o['x1'],o['z0'],o['z1'],d,nx,False,rm,fr)
    def rowfront(p,q,C,G,PX,P,big=(),slit=(),stair=()):
        """long fronts of the high range as photographed (west, south): every storey one white-framed row, window and two narrow lozenge panels in turn; sunk brick panels below; G groups under the eaves (x0,x1,lights), PX downpipes, P module"""
        with edge(b,p,q):
            L=math.dist(p,q);ops=[];zc,zt=ZH-2.35,ZH-.45;hw=.66;xa,xb=C[0]-P/2-.02,C[-1]+P/2+.02
            for x0,x1,n in G:ops.append(cler(x0,x1,n,zc,zt))
            for z in F3:
                for c in C:ops.append(op(c-hw,c+hw,z,z+1.8,pwin(1,1)))
            if LV>0:
                def sunk(x0,x1,z0,z1):ops.append(op(x0,x1,z0,z1,lambda b,o:(reveal(b,o,.07,m),quad(b,o['x0'],o['x1'],o['z0'],o['z1'],.07,m))))
                E=[C[0]-3.1]+list(C)+[C[-1]+3.1]
                for i,z in enumerate(F3):
                    if i==0:
                        for c in C:sunk(c-1.15,c+1.15,z-1.35,z-.45)
                    else:
                        for u,v in zip(E,E[1:]):sunk(max(.5,u+.13),min(L-.5,v-.13),F3[i-1]+2.2,z-.42)
            for c in big:ops.append(op(c-2.35,c+2.35,1.2,3.85,lambda b,o:redwin(b,o['x0'],o['x1'],o['z0'],o['z1'],.45,3,False,g,'d_door')))
            for x0,x1,z1 in slit:ops.append(op(x0,x1,1.2,z1,pwin(1,1)))
            for x0,x1 in stair:
                for z in F3[1:]:ops.append(op(x0,x1,z-1.75,z-.35,pwin(1,1)))
            seg(b,L,1.0,ZH,m,ops);base(L,1.0)
            if LV<0:
                for z in F3:quad(b,xa,xb,z-.1,z+1.9,-.03,g)
            else:
                for x0,x1,n in G:b.box(x0-.12,x1+.12,-.08,0,zc-.13,zc,g,'n')
                for z in F3:
                    b.box(xa,xb,-.06,0,z+1.8,z+1.92,g,'n');b.box(xa,xb,-.10,0,z-.13,z,g,'n')
                    for c in C:
                        for e in(-1,1):
                            u,v=sorted((c+e*hw,c+e*(P/2-.04)));w=v-u
                            if LV>0:
                                for a_,c_ in((u,u+w*.24),(v-w*.24,v)):b.box(a_,c_,-.06,0,z,z+1.8,g,'nbt')
                                for e_,g_ in((z,z+.18),(z+1.62,z+1.8)):b.box(u+w*.24,v-w*.24,-.06,0,e_,g_,g,'nwe')
                                for j in range(4 if LV>1 else 1):h=1.44/(4 if LV>1 else 1);lozenge(b,u+w*.24,v-w*.24,z+.18+h*j,z+.18+h*(j+1),0,False)
                            else:quad(b,u,v,z,z+1.8,-.02,g);quad(b,u+w*.24,v-w*.24,z+.18,z+1.62,-.035,'greytrim')
                for c in big:b.box(c-2.7,c+2.7,-.05,0,3.85,4.35,g,'n')
                for x0,x1,z1 in slit:b.box(x0-.12,x1+.12,-.05,0,z1,z1+.35,g,'n')
                for x0,x1 in stair:
                    for z in F3[1:]:b.box(x1,x1+.24,-.05,0,z-1.75,z-.35,g,'nbt');b.box(x0-.06,x1+.24,-.06,0,z-1.85,z-1.75,g,'n');b.box(x0-.06,x1+.24,-.05,0,z-.35,z-.27,g,'n')
            pipes(b,PX,1,ZH-.4,'d_woodfr')
    def high(p,q,z1,pl=1.0,cl=True,simple=False,n=None,px=()):
        """corner pavilions (two storeys of three windows in brick, white lintels and sills, one framed window at the ground, lights under the eaves) and the unseen court sides"""
        with edge(b,p,q):
            L=math.dist(p,q);ops=[];n=n or max(1,round(L/6.4));R_=[];pav=z1<17 and not simple
            for z in(F3[:2] if pav else (1.9,)+(F3[:2] if z1<17 else F3)):
                R_+=trio(L,z,1.8,n,ops,1.22,.42,rm=m) if pav else trio(L,z,1.8,n,ops)
            zc=z1-2.35;bw=L/n
            if cl:
                for i in range(n):
                    a,c=(bw*i+max(.9,bw*.13),bw*(i+1)-max(.7,bw*.10));ops.append(cler(a,c,4,zc,z1-.45))
            if pav and n==1:c=L/2;ops.append(op(c-.6,c+.6,1.9,3.7,pwin(1,1)))
            seg(b,L,pl,z1,m,ops);base(L,pl) if not simple else seg(b,L,0,pl,g)
            if LV>=0:
                for x0,x1,z0,z1_ in R_:b.box(x0-.02 if pav else x0-.10,x1+.10,-.05,0,z1_,z1_+.2,g,'n');b.box(x0-.02 if pav else x0-.10,x1+.10,-.09,.05,z0-.12,z0,g,'')
                if cl:
                    for i in range(n):a,c=(bw*i+max(.9,bw*.13),bw*(i+1)-max(.7,bw*.10));b.box(a-.1,c+.1,-.08,0,zc-.13,zc,g,'n')
                if pav and n==1:
                    c=L/2
                    for u,v,e,h_ in((c-.8,c-.6,1.75,3.9),(c+.6,c+.8,1.75,3.9),(c-.6,c+.6,3.7,3.9),(c-.6,c+.6,1.75,1.9)):b.box(u,v,-.07,0,e,h_,g,'n')
            pipes(b,[x if x>0 else L+x for x in px],1,z1-.4,'d_woodfr')
    def stackwall(L,z0,z1,n,ops,x0=0,C=None):
        """low ranges: two windows and two lozenge panels in turn in one white stone frame, the panel below"""
        out=C or [x0+(L-x0)*(i+.5)/n for i in range(n)];H_=(z0+1.15,z0+3.05,z0+4.40,min(z0+6.35,z1-.62))
        for c in out:
            for a,e in(H_[:2],H_[2:]):ops.append(op(c-.62,c+.62,a,e,lambda b,o:redwin(b,o['x0'],o['x1'],o['z0'],o['z1'],.22,1,False,'d_lime','d_verm')))
        def deco():
            if LV<0:return
            for c in out:
                for e in(-1,1):b.box(c+e*.73-.11,c+e*.73+.11,-.07,0,z0+.02,z1-.5,g,'nb')
                for z,h in((z0+.02,.16),(H_[0]-.16,.16),(H_[1],.18),(H_[2]-.18,.18),(H_[3],.12)):b.box(c-.62,c+.62,-.06,0,z,z+h,g,'nwe')
                lozenge(b,c-.62,c+.62,z0+.18,H_[0]-.16,0,False);lozenge(b,c-.62,c+.62,H_[1]+.18,H_[2]-.18,0,False)
        return deco
    # ---- high ranges
    xT,yT=-23,-16.5
    GX=[(-22.4,-15.8,4),(-14.8,-9.0,4),(-8.0,-2.2,4),(-1.2,4.6,4),(5.6,11.4,4),(12.4,18.2,4),(19.2,23.5,3)];CX=[3.4*k for k in range(-4,6)];BX=[-11.9,-5.1,1.7,8.5,15.3]
    rowfront((X0,yN),(X0,yT),[19.75+3.5*k for k in range(-4,5)],[(.6,6.6,4),(7.4,13.6,4),(14.55,24.95,7),(25.9,32.1,4),(32.9,38.9,4)],[14.1,25.4],3.5,[5.75,12.75,19.75,26.75,33.75])
    rowfront((xT,Y0),(24,Y0),[x-xT for x in CX],[(u-xT,v-xT,n) for u,v,n in GX],[-8.5-xT,11.9-xT],3.4,[x-xT for x in BX],[(-18.4-xT,-17.2-xT,2.6),(19.4-xT,20.5-xT,2.6)],[(-18.25-xT,-17.45-xT)])
    rowfront((24,Y1),(xT,Y1),[24-x for x in CX[::-1]],[(24-v,24-u,n) for u,v,n in GX[::-1]],[24-11.9,24+8.5],3.4,[24-x for x in BX[::-1]])   # north: not photographed, like the south
    high((X0,yT),(X0,Y0),ZT,n=1,px=(.2,-.3));high((X0,Y0),(xT,Y0),ZT,n=1,px=(-.2,));high((xT,Y1),(X0,Y1),ZT,n=1,px=(.2,));high((X0,Y1),(X0,yN),ZT,n=1,px=(.3,-.2))
    high((24,Y0),(31.5,Y0),ZT,n=1,px=(.2,));high((31.5,Y1),(24,Y1),ZT,n=1);high((31.5,Y0),(31.5,-10.1),ZT,n=2);high((31.5,15.3),(31.5,Y1),ZT,n=2)
    # inner court and the parts above the low entrance range
    for p,q,k in(((-16.5,15.3),(-16.5,-10.1),4),((-16.5,-10.1),(24,-10.1),6),((24,15.3),(-16.5,15.3),6)):high(q,p,ZH,simple=True,n=k)
    high((31.5,-10.1),(24,-10.1),ZT,simple=True,n=1);high((24,15.3),(31.5,15.3),ZT,simple=True,n=1)
    # ---- low arms: x 31.5..50.3
    def arch(c,w=1.12):
        """tall framed window with the sunk stone panel below"""
        return op(c-w,c+w,5.35,10.0,lambda b,o:redwin(b,o['x0'],o['x1'],o['z0'],o['z1'],.35,2,True),'d_verm')
    def panel(x0,x1,z0=10.45,z1=11.45):
        """lozenge panel in a white frame on the brick"""
        b.box(x0,x1,-.05,0,z0,z0+.13,g,'n');b.box(x0,x1,-.05,0,z1-.13,z1,g,'n')
        for u,v in((x0,x0+.13),(x1-.13,x1)):b.box(u,v,-.05,0,z0+.13,z1-.13,g,'nbt')
        lozenge(b,x0+.13,x1-.13,z0+.13,z1-.13,0,False)
    def archdeco(c,w=1.12):
        for e in(-1,1):b.box(c+e*(w+.17)-.17,c+e*(w+.17)+.17,-.10,0,4.85,10.35,g,'nb')
        b.box(c-w,c+w,-.10,0,10.0,10.35,g,'nwe');b.box(c-w,c+w,-.08,0,4.85,5.35,g,'nwb')
    def armside(p,q,n,big=0):
        """big: 1 / -1 = street side with five stacks and the tall window at its end / start (south side seen), 0 = court side"""
        with edge(b,p,q):
            L=math.dist(p,q);C=[1.75+2.48*i for i in range(5)] if big else [L*(i+.5)/n for i in range(n)];c=15.7
            if big<0:C=[L-x for x in C][::-1];c=L-c
            o1=[op(x-.5,x+.5,.95,3.25,lambda b,o:redwin(b,o['x0'],o['x1'],o['z0'],o['z1'],.3,1,False,'d_lime','d_door')) for x in C+([c] if big else [])];o2=[];d=stackwall(L,4.85,ZL,n,o2,C=C);base(L,4.7,0,sorted(o1,key=lambda o:o['x0']))
            if big:o2.append(arch(c,1.05))
            seg(b,L,4.7,ZL+.3,m,o2);d()
            if big and LV>=0:
                archdeco(c,1.05);panel(c-.9,c+.9)
                for e in(-1,1):panel(c+e*1.65-.42,c+e*1.65+.42)
                if LV>0:rail(b,c-1.0,c+1.0,5.35,1.15,.12)
    armside((31.5,Y0),(X1,Y0),6,1);armside((X1,-10.1),(31.5,-10.1),6);armside((31.5,15.3),(X1,15.3),6);armside((X1,Y1),(31.5,Y1),6,-1)
    for y0,y1 in((Y0,-10.1),(15.3,Y1)):
        with edge(b,(X1,y0),(X1,y1)):
            L=y1-y0;c=L/2;base(L,4.7,0,[op(c+d-.65,c+d+.65,1.0,3.3,lambda b,o:redwin(b,o['x0'],o['x1'],o['z0'],o['z1'],.3,1,False,'d_lime','d_brown')) for d in(-4,0,4)])
            seg(b,L,4.7,ZL+.3,m,[arch(c)])
            if LV>=0:
                archdeco(c);panel(c-1.35,c+1.35)
                for e in(-1,1):panel(c+e*3.05-1.2,c+e*3.05+1.2);panel(c+e*5.1-.55,c+e*5.1+.55)
                for d in(-4,0,4):
                    for u,v,e,h_ in((c+d-.9,c+d-.65,.1,3.55),(c+d+.65,c+d+.9,.1,3.55),(c+d-.65,c+d+.65,3.3,3.55)):b.box(u,v,-.07,0,e,h_,g,'nb')
    # ---- entrance range, east front towards the court
    with edge(b,(26,-10.1),(26,15.3)):
        L=25.4;c=12.7;d1=stackwall(5.6,4.85,ZL,2,o2:=[]);k=3.35;W3=[c-k,c,c+k]
        d2_ops=[];q=[]
        for x in(L-1.55,L-4.25):
            for a,e in((6.0,7.9),(9.25,11.2)):o2.append(op(x-.62,x+.62,a,e,lambda b,o:redwin(b,o['x0'],o['x1'],o['z0'],o['z1'],.16,1,False,'d_lime','d_verm')))
            q.append(x)
        for x in W3:o2.append(op(x-1.15,x+1.15,5.5,10.15,lambda b,o:redwin(b,o['x0'],o['x1'],o['z0'],o['z1'],.35,2,True),'d_verm'))
        base(L,4.7,0,[op(x-.45,x+.45,1.4,3.6,lambda b,o:redwin(b,o['x0'],o['x1'],o['z0'],o['z1'],.25,1,False,'d_lime','d_verm')) for x in(2.2,L-2.2)]);seg(b,L,4.7,ZL+.3,m,o2);d1()
        if LV>=0:
            for x in q:
                for e in(-1,1):b.box(x+e*.73-.11,x+e*.73+.11,-.07,0,4.87,ZL-.5,g,'nb')
                for z,h in((4.87,.16),(5.84,.16),(7.9,.18),(9.07,.18),(11.2,.12)):b.box(x-.62,x+.62,-.06,0,z,z+h,g,'nwe')
                lozenge(b,x-.62,x+.62,5.03,5.84,0,False);lozenge(b,x-.62,x+.62,8.08,9.07,0,False)
            for x in(c-1.5*k,c-.5*k,c+.5*k,c+1.5*k):b.box(x-.53,x+.53,-.22,0,4.85,11.55,g,'nb')
            for x in W3:b.box(x-1.15,x+1.15,-.14,0,10.15,10.4,g,'nwe');lozenge(b,x-1.12,x+1.12,10.42,11.2,-.05,False);b.box(x-1.15,x+1.15,-.18,0,11.22,11.55,g,'nwe');b.box(x-1.15,x+1.15,-.18,0,5.25,5.5,g,'nwe')
        # stone porch with parapet panels
        P=5.75;yp=-2.6;b.box(c-P,c+P,yp,0,0,5.05,g,'nb')
        for z0,z1,o in((0,.45,.12),(4.55,4.8,.12)):b.box(c-P-o,c+P+o,yp-o,0,z0,z1,g,'nb' if z0==0 else 'n')
        for x in(c-P+.45,c-1.95,c+1.95,c+P-.45):b.box(x-.45,x+.45,yp-.05,yp+.5,5.05,6.35,g,'b');b.box(x-.52,x+.52,yp-.12,yp+.57,6.35,6.5,g,'')
        for a,e in((c-P+.9,c-2.4),(c-1.5,c+1.5),(c+2.4,c+P-.9)):
            b.box(a,e,yp+.05,yp+.4,5.05,6.0,g,'b');b.box(a,e,yp-.02,yp+.45,6.0,6.15,g,'')
            with b.at(0,yp+.05,0):lozenge(b,a+.12,e-.12,5.2,5.85,0,False)
        for x,sg in((c-P,1),(c+P,-1)):b.box(min(x,x+sg*.4),max(x,x+sg*.4),yp+.5,0,5.05,6.1,g,'b')
        with b.at(0,yp,0):
            if LV>1:
                for i in range(1,8):
                    z=.45+.55*i
                    for a,e in((c-P+.02,c-1.77),(c+1.77,c+P-.02)):
                        quad(b,a,e,z-.012,z+.012,-.006,'d_limej')
                        for x in(a+.5+(.5 if i%2 else 0),e-.4-(.5 if i%2 else 0)):quad(b,x-.01,x+.01,z-.538,z-.012,-.006,'d_limej')
            b.box(c-1.75,c+1.75,-.10,0,0,3.95,g,'nb');quad(b,c-1.3,c+1.3,.05,3.45,-.11,'bronze')
            if LV>0:
                for e in(-1,1):
                    x=c+e*.65;b.box(x-.58,x+.58,-.16,-.11,.12,3.38,'bronze','n')
                    if LV>1:
                        for z in(.3,1.35,2.4):b.box(x-.42,x+.42,-.19,-.16,z,z+.85,'d_brown','n')
                    lx=c+e*2.35;b.box(lx-.19,lx+.19,-.62,-.24,2.45,3.5,'ink','');b.box(lx-.13,lx+.13,-.635,-.225,2.6,3.35,'globe','n');b.box(lx-.05,lx+.05,-.3,0,3.3,3.4,'ink','n');b.box(lx-.27,lx+.27,-.70,-.16,3.5,3.6,'ink','')
                    b.box(c+e*4.2-.95,c+e*4.2-.88,-.03,0,.9,3.9,g,'n');b.box(c+e*4.2+.88,c+e*4.2+.95,-.03,0,.9,3.9,g,'n');b.box(c+e*4.2-.95,c+e*4.2+.95,-.03,0,3.9,3.97,g,'n')
            b.box(c-3,c+3,-1.4,0,0,.05,'granite','nb')
    with edge(b,(11.1,15.3),(11.1,-10.1)):
        ops=[];d=stackwall(25.4,4.85,ZL,8,ops);seg(b,25.4,0,4.85,g,[op(2+i*3.1,4.4+i*3.1,.4,4.0,lambda b,o:redwin(b,o['x0'],o['x1'],o['z0'],o['z1'],.2,3,False)) for i in range(7)]);seg(b,25.4,4.85,ZL+.3,m,ops);d()
    # ---- roofs
    T='tile_grey';P=s.P.setdefault(T,[]);p=lambda q,z,e,gv=.55:P.append(Pitch(R(*q),z,sl,e,ov,gv))
    p((xT,24,15.3,Y1),ZH,'hghg');p((X0,-16.5,yT,yN),ZH,'ghgh');p((xT,24,Y0,-10.1),ZH,'hghg')
    p((X0,xT,Y0,yT),ZT,'hggh',0);p((X0,xT,yN,Y1),ZT,'gghh',0);p((24,31.5,15.3,Y1),ZT,'hhhg',0);p((24,31.5,Y0,-10.1),ZT,'hhhg',0)
    for y0,y1 in((Y0,-10.1),(15.3,Y1)):p((31.5,47.4,y0,y1),ZL,'hghg',.45);p((31.5,X1,y0,y1),ZL,'hhhg',0)
    p((11.1,26,-10.1,15.3),ZL,'ghgh',0)
    for ln,z in(([(xT-.55,Y0),(24.55,Y0)],ZH),([(24,-10.1),(-16.5,-10.1),(-16.5,15.3),(24,15.3)],ZH),([(24.55,Y1),(xT-.55,Y1)],ZH),([(X0,yN+.55),(X0,yT-.55)],ZH),([(xT,Y1),(X0,Y1),(X0,yN)],ZT),([(X0,yT),(X0,Y0),(xT,Y0)],ZT),([(24,Y0),(31.5,Y0),(31.5,-10.1),(24,-10.1)],ZT),([(24,15.3),(31.5,15.3),(31.5,Y1),(24,Y1)],ZT),
        ([(31.5,Y0),(X1,Y0),(X1,-10.1),(31.5,-10.1)],ZL),([(26,-10.1),(26,15.3)],ZL),([(31.5,15.3),(X1,15.3),(X1,Y1),(31.5,Y1)],ZL),([(11.1,15.3),(11.1,-10.1)],ZL)):teave(b,ln,z,ov,sl)
    for x,y,o,fc in((X0,yN,(-1,0),(0,-1)),(xT,Y1,(0,1),(1,0)),(X0,yT,(-1,0),(0,1)),(xT,Y0,(0,-1),(1,0)),(24,Y0,(0,-1),(-1,0)),(24,Y1,(0,1),(-1,0))):   # ends of the pavilion eaves against the high range
        q=[(x+o[0]*t+fc[0]*.004,y+o[1]*t+fc[1]*.004,ZT+h) for t,h in((0,-.12),(ov-.10,-.18),(ov,.0),(0,ov*sl))];b.face(q if o[0]*fc[1]-o[1]*fc[0]>0 else q[::-1],'d_verm')
    with b.at(24,(15.3+Y1)/2,0,90):sgable(b,0,(Y1-15.3)/2,ZH,ov,sl,low=ZT-.2)
    with b.at(24,(Y0-10.1)/2,0,90):sgable(b,0,(-10.1-Y0)/2,ZH,ov,sl,low=ZT-.2)
    with b.at(xT,(Y0-10.1)/2,0,-90):sgable(b,0,(-10.1-Y0)/2,ZH,ov,sl,low=ZT-.2)
    with b.at(xT,(15.3+Y1)/2,0,-90):sgable(b,0,(Y1-15.3)/2,ZH,ov,sl,low=ZT-.2)
    for y,a in((yT,0),(yN,180)):
        with b.at((X0-16.5)/2,y,0,a):sgable(b,0,(-16.5-X0)/2,ZH,ov,sl,low=ZT-.2)
    for y0,y1 in((Y0,-10.1),(15.3,Y1)):
        with b.at(47.4,(y0+y1)/2,0,90):sgable(b,0,(y1-y0)/2,ZL,ov,sl,.45,ZL+(X1-47.4+ov)*sl-.1)
    if LV>=0: # white dormer boxes, plant well in the west roof, chimney row over the entrance range
        for y in((15.3+Y1)/2,(Y0-10.1)/2):
            for x in(-12.7,11.6):
                zr=ZH+(ov+7)*sl;b.box(x-1.7,x+1.7,y-3.3,y+.1,zr-2.4,zr+.02,g,'b');b.box(x-1.85,x+1.85,y-3.45,y+.25,zr+.02,zr+.17,g,'');b.box(x-1.3,x+1.3,y-3.33,y-3.3,zr-1.3,zr-.2,'grille','n')
        zr=ZH+(ov+7.9)*sl;b.box(-27,-21.8,-9.5,12,zr-1.6,zr+.1,g,'bt');b.box(-26.7,-22.1,-9.2,11.7,zr-.4,zr-.02,'roof_dark','bnswe')
        q=[(-27,-9.5),(-21.8,-9.5),(-21.8,12),(-27,12)];b.sweep(q,[(.06,zr-.05),(.06,zr+.22),(-.35,zr+.22),(-.35,zr-.4)],g,True)
        for y in(-2.6,5.4):b.box(-26.7,-22.1,y-.2,y+.2,zr-.4,zr+.2,g,'b')
        zl=ZL+(ov+7.4)*sl
        for i in range(8):b.box(17.7,19.3,-6.6+i*2.2,-5.5+i*2.2,zl-1.0,zl-.12,'stone_grey' if i%2 else 'steel','b')
    # ---- street wall with two tiled gate pavilions (east)
    xw=49.6
    def pav(yc):
        with b.at(xw,yc,0,90):
            for e in(-1,1):b.box(e*1.75-.75,e*1.75+.75,-2.1,2.1,0,3.75,g,'b');b.box(e*1.75-.82,e*1.75+.82,-2.18,2.18,0,.5,g,'b')
            b.box(-1.0,1.0,-2.0,2.0,2.95,3.75,g,'');b.box(-1.0,1.0,-2.06,2.06,2.9,3.6,'d_verm','')
            if LV>0:
                for f in(-2.09,2.06):
                    for i in range(8):b.box(-.95+i*.26,-.85+i*.26,f,f+.03,2.75,3.5,'d_verm','')
            q=R(-2.5,2.5,-2.1,2.1);teave(b,q,4.2,.62,.55,True,.45)
            for sd in range(1):s_=.55;zz=4.2;A,D=2.5+.62,2.1+.62;r=A-D;zt=zz+D*s_
            b.face([(-A,-D,zz),(A,-D,zz),(r,0,zt),(-r,0,zt)],T);b.face([(A,D,zz),(-A,D,zz),(-r,0,zt),(r,0,zt)],T);b.face([(A,-D,zz),(A,D,zz),(r,0,zt)],T);b.face([(-A,D,zz),(-A,-D,zz),(-r,0,zt)],T)
            for x,y in((-A,-D),(A,-D),(A,D),(-A,D)):ridge(b,(x,y,zz+.04),(math.copysign(r,x),0,zt+.04),.11,'greytrim')
            b.box(-r-.1,r+.1,-.13,.13,zt-.05,zt+.28,'greytrim','b')
    ya,yb=-6.2,10.6;pav(ya);pav(yb)
    for y0,y1,n in((-10.1,ya-2.5,1),(ya+2.5,yb-2.5,5),(yb+2.5,15.3,1)):
        with b.at(xw,y0,0,90):
            L=y1-y0;b.box(0,L,-.28,.28,0,.95,g,'bt');b.box(-.0,L,-.24,.24,.95,2.05,m,'bt');b.box(0,L,-.34,.34,.9,1.0,g,'');b.box(0,L,-.36,.36,2.05,2.17,'d_verm','')
            for e in(-1,1):f=[(0,e*.55,2.17),(L,e*.55,2.17),(L,0,2.52),(0,0,2.52)];b.face(f if e<0 else f[::-1],T)
            b.face([(0,.55,2.17),(L,.55,2.17),(L,-.55,2.17),(0,-.55,2.17)],'greytrim');ridge(b,(0,0,2.54),(L,0,2.54),.12,'greytrim')
            if LV>=0:
                for i in range(n):
                    a,e=L*i/n+.3,L*(i+1)/n-.3
                    with b.at(0,-.24,0):lozenge(b,a+.13,e-.13,1.2,1.85)
                    with b.at(L,.24,0,180):lozenge(b,L-e+.13,L-a-.13,1.2,1.85)
# ================================================================== Qingfen Yuan (Song Yehao, 2016)
def poly(b,P,y,m):b.fill([(x,y,z) for x,z in P],m)
def fins(b,x0,x1,z0,z1,d=.5,p=.36,rm=RB):
    """strip window behind black vertical fins"""
    if LV<0:return
    reveal(b,op(x0,x1,z0,z1),d,rm);quad(b,x0,x1,z0,z1,d,'glass')
    n=int((x1-x0)/(p if LV>0 else 1.0))
    for i in range(n+1):x=x0+.04+(x1-x0-.08)*i/n;b.box(x-.035,x+.035,.06,d-.05 if LV>1 else .1,z0,z1,'d_lintel','nbt')
    b.box(x0,x1,.04,.3,z0,z0+.08,'d_lintel','n');b.box(x0,x1,.04,.3,z1-.08,z1,'d_lintel','n')
def qingfen(s):
    b=s.b;m=RB;Zr=14.0;rng=s.rng;sil=lambda x0,x1,z:b.box(x0,x1,-.07,0,z-.09,z,'d_cream','n') if LV>=0 else None
    # ---- north-west glass front over the outside stair
    p,q=(10.1,57.2),(-10.3,31.8);L=math.dist(p,q);zt=lambda x:12.1+.9*x/L
    st=[(9.6,8.3),(12.2,7.1),(14.2,7.1),(17.8,5.55),(19.9,5.55),(23.4,4.1),(25.4,4.1),(28.0,2.95),(L,2.95)]   # underside of the glass volume (steel box beam)
    bw=[(9.6,5.9),(12.2,4.7),(14.2,4.7),(17.8,3.15),(19.9,3.15),(23.4,1.7),(25.4,1.7),(29.2,.0)]             # top of the brick stair parapet
    with edge(b,p,q):
        GL=9.6
        seg(b,GL,0,12.0,m,[op(6.6,8.6,3.0,5.5,hole('d_hole',.9,m),'d_hole')]);poly(b,[(0,12.0),(GL,12.0),(GL,zt(GL)+.6),(0,zt(0)+.6)],0,m)
        poly(b,[(GL,zt(GL)),(L,zt(L)),(L,zt(L)+.6),(GL,zt(GL)+.6)],0,m)
        up=[(x,z+.62) for x,z in st]
        if LV<0:poly(b,up+[(L,zt(L)),(GL,zt(GL))],0,'glass_b')
        else:
            poly(b,up+[(L,zt(L)),(GL,zt(GL))],.35,'glass_b')
            n=17
            ly=lambda P,x:next(z0+(z1-z0)*(x-x0)/(x1-x0) for (x0,z0),(x1,z1) in zip(P,P[1:]) if x0<=x<=x1+1e-6)
            for i in range(n+1):
                x=GL+.1+(L-GL-.2)*i/n;b.box(x-.13,x+.13,-.22 if LV>0 else .1,.35,ly(up,x),zt(x),'d_fin','nbt')
            for k in range(1,7):
                z=zt(L)-1.45*k;a=GL
                xs=[x for x in[GL+.05*j for j in range(int((L-GL)/.05))] if ly(up,x)<z]
                if xs:b.box(xs[0],L,.29,.35,z-.03,z+.03,'d_fin','n')
            b.face([(GL,0,zt(GL)),(GL,.35,zt(GL)),(L,.35,zt(L)),(L,0,zt(L))],'d_lintel')
        for (a,z0),(c,z1) in zip(st,st[1:]):
            b.face([(a,-.06,z0),(c,-.06,z1),(c,-.06,z1+.62),(a,-.06,z0+.62)],'d_fin');b.face([(a,2.4,z0),(c,2.4,z1),(c,-.06,z1),(a,-.06,z0)],'d_fin');b.face([(a,-.06,z0+.62),(c,-.06,z1+.62),(c,.35,z1+.62),(a,.35,z0+.62)],'d_fin')
        # recess with the stair: back wall of pierced brick, brick parapet in the wall plane
        D=2.4;b.face([(GL,D,0),(L,D,0),(L,D,9),(GL,D,9)],m);b.face([(GL,0,0),(GL,D,0),(GL,D,9),(GL,0,9)],m)
        if LV>=0:
            with b.at(0,D,0):
                on=lambda P,x:next((z0+(z1-z0)*(x-x0)/(x1-x0) for (x0,z0),(x1,z1) in zip(P,P[1:]) if x0<=x<=x1),0.)     # pierced brick over the whole back wall, between the parapet and the glass volume (photos: Schwarzman_College..JPG, qingfen_web1)
                if LV>0:
                    k=1 if LV>1 else 1.6;cx,cz=.30*k,.165*k
                    for i in range(int((L-2.2-9.7)/cx)):
                        x=9.7+cx*(i+.5);lo,hi=max(.3,on(bw,x)-1.1),on(st,x)+.35
                        for j in range(int(lo/cz),int(hi/cz)):
                            if (i+j)%2 or 18.2<x<19.8:continue
                            b.face([(x-cx*.4,-.008,cz*(j+.12)),(x+cx*.4,-.008,cz*(j+.12)),(x+cx*.4,-.008,cz*(j+.88)),(x-cx*.4,-.008,cz*(j+.88))],'d_hole')
                else:
                    for (a,z0),(c,z1) in zip(st,st[1:]):b.face([(a,-.012,max(.3,on(bw,a)-1.1)),(c,-.012,max(.3,on(bw,min(c,29.1))-1.1)),(c,-.012,z1+.3),(a,-.012,z0+.3)],'d_brickd')
            b.box(18.4,19.6,D-.06,D,3.2,5.5,'glass','n')
        pw=bw+[(GL,0)];poly(b,[(GL,0),(29.2,0)]+[(x,z) for x,z in bw[::-1][1:]],0,m)
        for (a,z0),(c,z1) in zip(bw,bw[1:]):
            b.face([(a,-.05,z0),(c,-.05,z1),(c,.3,z1),(a,.3,z0)],'d_cream');b.face([(a,-.05,z0-.1),(c,-.05,z1-.1),(c,-.05,z1),(a,-.05,z0)],'d_cream');u0,u1=max(.02,z0-1.05),max(.02,z1-1.05);b.face([(c,.3,u1),(a,.3,u0),(a,.3,z0),(c,.3,z1)],m);b.face([(a,.3,u0),(c,.3,u1),(c,D,u1),(a,D,u0)],'granite')
        for (a,z0,c,z1) in((0,zt(0)+.6,L,zt(L)+.6),):b.face([(a,-.05,z0),(c,-.05,z1),(c,.36,z1),(a,.36,z0)],'d_lintel');b.face([(a,-.05,z0-.12),(c,-.05,z1-.12),(c,-.05,z1),(a,-.05,z0)],'d_lintel')
    # north corner block: roof line climbs to the corner, pierced panels wrap round it
    with edge(b,(-10.3,31.8),(-23.6,30.7)):
        L=math.dist((-10.3,31.8),(-23.6,30.7));poly(b,[(0,0),(L,0),(L,14.9),(L*.62,15.9),(0,13.6)],0,m);chequer(b,L-6.2,L-.1,7.3,10.4);chequer(b,L-7.4,L-.1,3.9,6.2);sil(L-6.4,L,7.2);sil(L-7.6,L,3.8);b.face([(0,-.05,13.6),(L*.62,-.05,15.9),(L*.62,.3,15.9),(0,.3,13.6)],'d_lintel');b.face([(L*.62,-.05,15.9),(L,-.05,14.9),(L,.3,14.9),(L*.62,.3,15.9)],'d_lintel')
    # ---- west front: five folded bays, each a strip under black fins and a taller pierced pier
    y=30.7;B_=13.0;back=[(-23.6,30.7)]
    for i in range(5):
        ya,yb,yc=30.7-B_*i,30.7-B_*i-9.8,30.7-B_*(i+1);A,C,E_,G_=(-23.6,ya),(-22.5,yb),(-23.7,yb),(-23.45,yc)
        with edge(b,A,C):
            L=math.dist(A,C);zp=14.9 if i==0 else 14.5;ent=i==3;ops=[op(.5,L-.05,11.5,13.9,lambda b,o:fins(b,o['x0'],o['x1'],o['z0'],o['z1']),'glass')];w=glaz(3,(0,.3,1),'d_lintel',.35,m,'glass_b')
            if i in(0,2):ops+=[op(4.6,6.0,7.3,10.4,w),op(6.3,9.5,7.6,10.4,w),op(3.9,6.9,4.0,6.4,w),op(7.2,9.5,4.0,6.4,w)]
            elif i==1:ops+=[op(.8,3.6,7.3,10.4,w),op(6.4,8.0,7.3,10.4,w),op(.8,2.4,4.0,6.4,w),op(5.0,8.4,4.0,6.4,w)]
            elif i==3:ops+=[op(.4,2.6,7.6,10.4,w),op(1.0,2.4,3.6,6.6,w)]
            else:ops+=[op(1.0,4.0,7.4,10.4,w),op(6.4,8.8,3.9,6.6,w)]
            if ent:ops+=[op(3.0,9.4,.35,3.15,hole('glass',1.6,'d_lintel'),'glass'),op(.6,1.9,.6,3.0,lambda b,o:(reveal(b,o,.3,m),louv(b,o['x0'],o['x1'],o['z0'],o['z1'],.3)))]
            else:ops+=[op(.7+1.5*j,1.75+1.5*j,.75,2.95,hole('d_hole',.9,m),'d_hole') for j in range(6)]
            seg(b,L,0,zp,m,ops);b.box(0,L,-.05,.35,zp,zp+.1,'d_cream','');sil(0,L,11.42);sil(0 if i!=1 else .6,L,7.15 if i!=3 else 3.45)
            if i==0:chequer(b,.1,4.3,7.3,10.6);chequer(b,.1,3.6,3.9,6.4)
            if i==1:chequer(b,3.9,6.1,7.3,10.6)
            if i==3:chequer(b,2.9,9.4,7.4,10.8);chequer(b,2.7,9.4,3.6,6.5)
            if i==4:chequer(b,4.4,9.4,7.4,10.8);chequer(b,.6,6.0,3.6,6.5)
            if ent: # steel canopy with the standing letters
                b.box(2.4,10.6,-2.7,.0,3.2,3.5,'d_fin','n');b.box(2.3,10.7,-2.8,-2.65,3.15,3.6,'d_lintel','')
                for x in(3.0,10.2):b.box(x-.07,x+.07,-2.5,-2.36,0,3.2,'d_lintel','bt')
                if LV>0:
                    for j,ch in enumerate('清芬园'):text(b,ch,5.0+j*1.7,-2.35,4.15,.95,'d_sign','/System/Library/Fonts/STHeiti Medium.ttc',.08);[b.box(5.0+j*1.7+u-.02,5.0+j*1.7+u+.02,-2.37,-2.33,3.5,4.3,'d_sign','') for u in(-.3,.3)]
                    text(b,'QING   FEN   YUAN',6.7,-2.70,3.6,.36,'d_sign','/System/Library/Fonts/Helvetica.ttc',.05)
                    b.box(3.2,9.2,1.4,1.45,2.3,2.36,'d_lintel','')
                    for x in(3.0,4.3,5.6,6.9,8.2,9.35):b.box(x-.03,x+.03,1.45,1.55,.35,3.15,'d_lintel','')
                b.box(-.5,11,-3.4,0,0,.35,'granite','nb')
        with edge(b,C,E_):quad(b,0,math.dist(C,E_),0,16.3,0,m);chequer(b,.15,1.1,7.0,15.4) if LV>0 else None
        with edge(b,E_,G_):
            L=math.dist(E_,G_);poly(b,[(0,0),(L,0),(L,15.6),(0,16.4)],0,m);chequer(b,.15,L-.15,4.4,15.0);b.face([(0,-.05,16.4),(L,-.05,15.6),(L,.3,15.6),(0,.3,16.4)],'d_lintel')
        with edge(b,G_,(-23.6,yc)):quad(b,0,math.dist(G_,(-23.6,yc)),0,15,0,m)
        # backs of the parapets standing above the roof
        b.face([(-23.4,yc,Zr),(-23.4,yb,Zr),(-23.4,yb,16.4),(-23.4,yc,15.6)][::-1],m);b.face([(-22.4,yb,Zr),(-23.5,ya,Zr),(-23.5,ya,14.5),(-22.4,yb,14.5)],m);b.face([(-23.4,yb+.0,Zr),(-22.4,yb,Zr),(-22.4,yb,16.4),(-23.4,yb,16.4)][::-1],m)
        b.face([(-23.5,yc,15.6),(-22.4,yc,14.9),(-22.4,yb,15.7),(-23.5,yb,16.4)],'roof_dark');b.face([(-22.4,yc,14),(-22.4,yb,14),(-22.4,yb,15.7),(-22.4,yc,14.9)],m);b.face([(-23.4,yc,14),(-22.4,yc,14),(-22.4,yc,14.9),(-23.4,yc,15.6)],m)
    # ---- south: block with the steel colonnade and glass boxes, set-back wall with tall windows
    ys=-34.3;tall=lambda a,c,z0=5.4,z1=13.2:op(a,c,z0,z1,glaz(1,(0,.12,.36,.60,.84,1),'d_lintel',.45,m,'glass_b'))
    with edge(b,(-23.6,ys),(-11.3,ys)):seg(b,12.3,0,14.5,m,[op(1.2+2.6*j,2.5+2.6*j,7.4,10.4,glaz(2,(0,.3,1),'d_lintel',.3,m,'glass_b')) for j in range(4)]+[op(1.2+2.6*j,2.5+2.6*j,1.0,3.4,glaz(2,1,'d_lintel',.3,m,'glass_b')) for j in range(4)]);chequer(b,.8,11,11.2,13)
    with edge(b,(-11.3,ys),(-11.3,-38.1)):quad(b,0,3.8,0,14.6,0,m)
    with edge(b,(-11.3,-38.1),(6,-38.1)):
        L=17.3;poly(b,[(0,5.0),(L,5.0),(L,15.3),(0,14.2)],0,m);quad(b,0,L,0,5,0,'glass_b');chequer(b,8.5,14.8,10.6,12.6);chequer(b,.8,6.5,9.2,11.0)
        for a,c,z0,z1,d in((9.6,13.6,6.2,9.8,1.5),(5.4,8.0,6.0,9.0,1.1),(2.4,4.2,5.9,8.2,.8)):
            b.box(a,c,-d,0,z0,z1,'glass_b','n')
            if LV>=0:
                for x in(a,(a+c)/2,c):b.box(x-.05,x+.05,-d-.05,-d+.05,z0,z1,'d_lintel','')
                for z in(z0,z1):b.box(a-.05,c+.05,-d-.06,0,z-.06,z+.06,'d_lintel','')
        b.box(-1.2,L+.2,-3.3,.0,4.75,5.15,'d_lintel','n')
        if LV>=0:
            for j in range(10):x=-.9+j*(L+.9)/9;b.box(x-.12,x+.12,-3.2,-2.9,0,4.75,'d_woodfr','bt');b.box(x-.05,x+.05,-2.9,0,4.4,4.75,'d_woodfr','n')
            for j in range(12):x=L*j/11;b.box(x-.04,x+.04,-.08,0,.1,4.75,'d_lintel','nbt')
        b.box(-1.4,L+.4,-3.6,0,0,.3,'granite','nb')
    with edge(b,(6,-38.1),(6,-31.1)):
        L=7;seg(b,L,5.0,14.2,m);poly(b,[(0,14.2),(L,14.2),(L,14.4),(0,15.3)],0,m);quad(b,0,L,0,5,0,'glass_b');chequer(b,1.0,4.6,9.8,13.6);chequer(b,.7,4.4,5.9,8.6)
        if LV>=0:
            for j in range(7):b.box(j*L/6-.04,j*L/6+.04,-.08,0,.1,4.75,'d_lintel','nbt')
            b.box(-.2,L,-.3,0,4.75,5.15,'d_lintel','n')
    with edge(b,(6,-31.1),(19.9,-30.9)):
        L=13.9;ops=[tall(.5+1.68*j,1.35+1.68*j) for j in range(8)];seg(b,L,0,14.6,m,ops);sil(.2,L,5.35);chequer(b,9.5,12.8,2.6,4.4);b.box(0,L,-2.2,-1.95,0,1.5,m,'b');b.box(-.0,L+.05,-2.25,-1.9,1.5,1.6,'d_cream','')
        with b.at(0,-2.2,0):chequer(b,.4,L-.4,.6,1.25,c=(.7,.65))
    # ---- east side and the tip
    w=glaz(2,(0,.3,1),'d_lintel',.3,m,'glass_b')
    with edge(b,(19.9,-30.9),(19.7,-.7)):seg(b,30.2,0,14.5,m,[op(2+3.1*j,3.7+3.1*j,z,z+2.5,w) for j in range(9) for z in(1.0,5.0,9.4) if (j*3+int(z))%4])
    with edge(b,(19.7,-.7),(10.6,-.7)):seg(b,9.1,0,14.5,m)
    with edge(b,(10.6,-.7),(10.3,57.2)):seg(b,57.9,0,13.4,m,[op(3+3.4*j,4.7+3.4*j,z,z+2.4,w) for j in range(15) for z in(5.2,9.4) if (j*5+int(z))%3]+[op(31+3.4*j,32.6+3.4*j,1,3.3,w) for j in range(7)])
    s.mass(R(10.6,15.3,-.6,28.7),[4.6],m,[None],('flat','roof_pale',.4,'conc'),pl=0)
    # ---- roof
    west=[p for i in range(5) for p in((-23.5,30.7-B_*i),(-22.4,20.9-B_*i),(-23.4,20.9-B_*i),(-23.4,17.7-B_*i))]           # the roof follows the folded front
    b.fill([(x,y,Zr) for x,y in[(-11.3,-34.3),(-11.3,-38.1),(6,-38.1),(6,-31),(19.9,-30.9),(19.7,-.7),(10.6,-.7),(10.44,30),(-10.5,31.4),(-10.3,31.8)]+west],'roof_mid')
    b.fill([(-10.5,31.4,12.6),(10.44,30,12.6),(10.3,57.2,12.2),(10.1,57.2,12.2),(-10.3,31.8,12.6)],'roof_mid');b.face([(10.44,30,0),(-10.5,31.4,0),(-10.5,31.4,Zr),(10.44,30,Zr)],m);b.face([(-10.5,31.4,0),(-10.3,31.8,0),(-10.3,31.8,Zr),(-10.5,31.4,Zr)],m)
    with edge(b,(10.44,30),(-10.5,31.4)):       # the end of the recess under the stair is the glazed entrance (qingfen_web1: dark doors, 3 m wide, up to the soffit)
        W_=math.dist((10.44,30),(-10.5,31.4));quad(b,W_-3.1,W_-.05,.02,2.95,-.03,'glass')
        if LV>=0:
            for i in range(5):x=W_-3.05+2.95*i/4;b.box(x-.035,x+.035,-.09,-.03,.02,2.95,'d_lintel','nbt')
            for z in(.06,2.3,2.9):b.box(W_-3.1,W_-.05,-.08,-.03,z-.04,z+.04,'d_lintel','n')
    with edge(b,(10.6,-.7),(10.44,30)):quad(b,0,30.7,13.4,Zr,0,m)
    if LV>=0:                  # inner sides of the walls that stand above the roofs
        with edge(b,(10.3,57.2),(10.44,30)):quad(b,0,27.2,0,13.4,-.02,m)
        q=(-10.3,31.8);p=(10.1,57.2);L=math.dist(p,q)
        with edge(b,q,p):poly(b,[(0,zt(L)),(L,zt(0)),(L,zt(0)+.6),(0,zt(L)+.6)],-.35,m)
        with edge(b,(-23.6,30.7),q):L=math.dist((-23.6,30.7),q);poly(b,[(0,Zr),(L-1.5,Zr),(L*.38,15.9),(0,14.9)],-.02,m)
        with edge(b,(6,-38.1),(-11.3,-38.1)):poly(b,[(0,Zr),(17.3,Zr),(17.3,14.2),(0,15.3)],-.02,m)
        with edge(b,(6,-31.1),(6,-38.1)):poly(b,[(0,Zr),(7,Zr),(7,15.3),(0,14.4)],-.02,m)
        with edge(b,(-11.3,-38.1),(-11.3,-34.3)):quad(b,0,3.8,Zr,14.6,-.02,m)
    with edge(b,(-10.3,31.8),(-23.6,30.7)):poly(b,[(0,13.6),(1.6,Zr),(0,Zr)],0,m)
    if LV>=0:
        for (p,q) in(((-23.6,-34.3),(-11.3,-34.3)),((6,-31.1),(19.9,-30.9)),((19.9,-30.9),(19.7,-.7)),((19.7,-.7),(10.6,-.7))):
            with edge(b,q,p):quad(b,0,math.dist(p,q),Zr,14.5,-.02,m)
        for j in range(5):
            yy=26-6.0*j;b.box(-13,-4.4,yy-1.0,yy+1.0,Zr,Zr+1.7,'steel','b');b.cyl(1.0,Zr+1.7,Zr+2.6,'steel',-5.6,yy,12)
        for j in range(5):b.box(1.2+1.7*j,2.2+1.7*j,14,27,Zr+.4,Zr+1.3,'roof_rust','');[b.box(1.3+1.7*j,2.1+1.7*j,y-.1,y+.1,Zr,Zr+.41,'roof_rust','bt') for y in(15.5,25.5)]
        b.box(-14.5,-2,-27,-15.5,Zr,Zr+1.6,'skylight','b');b.box(-14.6,-1.9,-27.1,-15.4,Zr+1.6,Zr+1.7,'d_white','')
        for j in range(6):b.box(-14.5+j*2.5-.06,-14.5+j*2.5+.06,-27,-15.5,Zr+1.7,Zr+1.8,'d_white','b')
        b.box(-1.2,4,-26.5,-17,Zr,Zr+3,m,'b')
        for j in range(8):b.box(-15+j*2.4,-13.4+j*2.4,-13.4,-11.2,Zr,Zr+1.6,'steel','b')
        s.ac(6,3,Zr,5,'y');s.ac(8.5,3,Zr,5,'y')
    # curved block retaining wall and ramp in front of the entrance
    P=[(-30.5,-12),(-30.9,-15),(-30.2,-18),(-28.4,-20.4),(-25.6,-21.4)]
    N_=[(10.5,58.6),(5.5,60.2),(-1,58.2),(-7,53.5),(-11.5,47.5),(-13.2,42.5),(-11.6,39.6),(-8.6,38.6)]
    if LV>=0:
        for q in(P,N_):b.sweep(q,[(0,0),(0,.95),(-.35,.95),(-.35,0)],'d_block')
# ================================================================== Tingtao Yuan (SOUTH front on Zhishan Lu, seen; the east side on Xuetang Lu is the plain service side)
def tingtao(s):
    """Front: ref/bld_student/清華大學聽濤園.jpg and ref/c_north/Tingtaoyuan..jpg (camera at the south-east corner: river willows close the view in the west, the yellow line is Zhishan Lu, the curved gable is the east end of the
    40 m south hall that the satellite shows). East side and the block with two half-round windows: ref/c_north/Haidian..panoramio_251 (from a window of No.15). Roofs: satellite."""
    b=s.b;m='redbrick';co='d_white';ZB=8.6;xa,xb,ya=-11.2,29.3,-34.2;L=xb-xa;yn=-15.6;rg=s.rng
    def g(x0,x1,y0,y1):
        c=to_frame(s.id,[((x0+x1)/2,(y0+y1)/2)]*2)[0] if 0 else to_frame(s.id,[((x0+x1)/2,(y0+y1)/2),(0,0)])[0];return c[0]-(x1-x0)/2,c[0]+(x1-x0)/2,c[1]-(y1-y0)/2,c[1]+(y1-y0)/2
    def grp(ops,x0,x1,zs,fr='d_brown'):
        """window group split by white posts"""
        ws=[.26,.48,.26] if x1-x0>4 else [.35,.65];x=x0
        for w in ws:
            e=x+(x1-x0)*w;ops.append(op(x,e-.24,*zs,glaz(1 if e-x<2 else 2,1 if zs[1]-zs[0]<2 else (0,.72,1),'d_brown',.22,m,'glass')));POST.append((e-.24,e,zs));x=e
    S=[(.9,9.0),(23.2,31.9)]                                    # the two porches
    with b.at(xa,ya,0):
        ops=[];POST=[];G=[(10.0,13.6),(14.7,18.3),(19.3,22.6),(33.0,38.3)]
        for a,c in G:
            for zs in((1.35,4.55),(5.35,7.15)):grp(ops,a,c,zs)
        seg(b,L,0,ZB,m,ops)
        for a,c,zs in POST:
            if LV>=0:b.box(a,c,-.08,.1,zs[0]-.0,zs[1],co,'n')
        for a,c in((0,.9),(9.0,23.2),(31.9,39.0)):b.box(a,c,-.10,0,4.72,5.12,co,'n')
        b.box(-.1,L+.1,-.10,.3,ZB,ZB+.22,co,'')
        if LV>0:
            for x in(4.9,9.6,14.15,18.8,23.0,32.4,38.8):b.box(x-.035,x+.035,-.012,0,.2,ZB,'d_brickd','n')
            for ch,x in zip('听涛园',(11.9,17.2,22.8)):text(b,ch,x,0,7.42,.85,'d_brown',KAI,.10)
            for x in(9.35,32.2):b.box(x-.08,x+.08,-.20,-.04,.1,8.2 if x<20 else 5.2,co,'b')
            for x in(14.2,21.2):b.box(x-.45,x+.45,-.95,0,.15,1.5,'acbox','n');b.box(x-.36,x+.36,-.965,-.95,.35,1.3,'grille','n')
        d=4.2
        for a,c in S:                                           # flat brick porch: white concrete fins to the south, glass door on its east side
            with b.at(0,-d,0):
                w0,w1=a+.7,c-.6;seg(b,c,0,5.4,m,[op(w0,w1,.9,3.95,hole('d_tan',.45,m),'d_white')],a);b.box(a-.05,c+.05,-.08,0,4.0,4.35,co,'n')
                if LV>=0:
                    n=12
                    for i in range(n):
                        x=w0+.15+(w1-w0-.3)*i/(n-1);b.box(x-.09,x+.09,-.02,.32,.9,3.95,co,'nbt')
                        if LV>1 and i<n-1:
                            for j in range(6):b.box(x+.09,x+.20+(.1 if (i+j)%2 else 0),.10,.2,1.05+j*.5,1.3+j*.5,co,'n')
            with b.at(c,-d,0,90):seg(b,d,0,5.4,m,[op(.6,3.9,.12,3.9,glaz((0,.2,.5,.8,1),(0,.66,1),'d_lintel',.25,m,'glass'))]);b.box(-.05,d,-.08,0,4.0,4.35,co,'n');b.box(1.8,2.6,-.10,.25,2.75,3.1,'d_boardg','n') if LV>=0 else None
            with b.at(a,0,0,-90):quad(b,0,d,0,5.4,0,m)
            b.box(a-.06,c+.06,-d-.1,0,5.4,5.62,co,'');b.box(a+.3,c-.3,-d+.2,0,5.62,5.66,'roof_mid','b')
    # the hall: low arched roof, curved gables at both ends
    w=yn-ya;K=16 if LV>0 else 8;ac=lambda t:ZB-.28+(1.65*math.sin(math.pi*min(1,max(0,t/w)))**.8);P=[(w*i/K,ac(w*i/K)) for i in range(K+1)]
    for x_,y_,rot in((xb,ya,90),(xa,yn,-90)):
        with b.at(x_,y_,0,rot):
            east=rot==90
            seg(b,w,0,5.1,m);seg(b,w,5.1,7.6,m,[op(1.0,1.9,5.35,7.1,glaz(1,1,'d_brown',.2,m)),op(2.15,4.3,5.35,7.1,glaz(3,1,'d_white',.2,m)),op(4.55,5.6,5.35,7.1,glaz(1,1,'d_brown',.2,m))] if east else ())
            Y=P if east else [(w-t,z) for t,z in P[::-1]];poly(b,[(0,7.6),(w,7.6)]+Y[::-1],0,m)
            for (t0,z0),(t1,z1) in zip(Y,Y[1:]):b.face([(t0,-.08,z0-.05),(t1,-.08,z1-.05),(t1,-.08,z1+.22),(t0,-.08,z0+.22)],co);b.face([(t0,-.08,z0+.22),(t1,-.08,z1+.22),(t1,.3,z1+.22),(t0,.3,z0+.22)],co);b.face([(t0,.3,z0+.22),(t1,.3,z1+.22),(t1,.3,z1-.05),(t0,.3,z0-.05)],co)
            b.box(.35,.5,-.2,-.03,.1,8.0,co,'b') if east and LV>0 else None
    with b.at(xb,yn,0,180):quad(b,0,L,0,ZB-.28,0,m)
    for (t0,z0),(t1,z1) in zip(P,P[1:]):b.face([(xa+.3,ya+t0,z0),(xb-.3,ya+t0,z0),(xb-.3,ya+t1,z1),(xa+.3,ya+t1,z1)],'roof_mid' if t0>=w/2 else 'roof_pale')
    # east wing on Xuetang Lu: 4.7 m of plain brick under a white coping, flush with the front line
    SM=style(bay=6.0,w=1.5,h=1.5,sill=1.5,cols=2,rows=1,fr='frame_dark',sm='conc',lint=None,mg=1.5,rev=.15,min=5)
    s.mass((xb+.02,37.6,ya+.05,3.4),[4.5],m,[SM],('flat','roof_mid',.2,'d_white'),[('e',-8.5,'plain',1.8,2.4)],pl=.2,blank='s')
    q=g(242.2,246.4,299.5,321);b.box(37.62,40.9,q[2],q[3],0,3.0,m,'btw');b.face([(37.62,q[2],3.9),(40.9,q[2],3.0),(40.9,q[3],3.0),(37.62,q[3],3.9)],'d_sky');b.face([(37.62,q[2],3.0),(40.9,q[2],3.0),(37.62,q[2],3.9)],m);b.face([(40.9,q[3],3.0),(37.62,q[3],3.0),(37.62,q[3],3.9)],m)
    if LV>=0:
        with b.at(40.9,q[2],0,90):[quad(b,2.2+5.4*i,3.6+5.4*i,1.2,2.3,-.02,'glass') for i in range(4)]
    # north-east range: low gabled hall along the street, sloped rooflight strip behind it
    q=g(229.2,243.0,322.6,346.2);yS,yN=q[2],q[3];s.mass(q,[4.3],m,[SM],('gable',.24,'roof_mid',.35,'y','d_white'),[('e',yS+9,'plain',2.0,2.5)],pl=.2)
    b.box(q[0]-8,q[0],yS,yN-1.5,0,4.6,m,'bt');b.face([(q[0]-8,yS,6.0),(q[0],yS,4.6),(q[0],yN-1.5,4.6),(q[0]-8,yN-1.5,6.0)],'glass_b');b.face([(q[0]-8,yS,4.6),(q[0],yS,4.6),(q[0]-8,yS,6.0)],m);b.face([(q[0],yN-1.5,4.6),(q[0]-8,yN-1.5,4.6),(q[0]-8,yN-1.5,6.0)],m)
    if LV>0:
        for i in range(12):y=yS+(yN-1.5-yS)*(i+.5)/12;b.face([(q[0]-8,y-.05,6.03),(q[0],y-.05,4.63),(q[0],y+.05,4.63),(q[0]-8,y+.05,6.03)],'steel')
    # tall north-west block: two half-round windows and slits over a white course on its east face, four pale chimneys
    x1=q[0]-8;x0=-15.4;T=8.8;s.mass((x0,x1,yS+1.0,yN-1.6),[5.2],m,[SM],None,pl=.2,blank='e')
    with b.at(x1,yS+1.0,0,90):
        l=yN-1.6-yS-1.0;C=lambda x,r:[(x-r,6.35)]+[(x-r*math.cos(math.pi*i/10),6.35+r*.95*math.sin(math.pi*i/10)) for i in range(1,10)]+[(x+r,6.35)]
        H_=[C(4.0,1.7),C(8.6,1.7)];b.fill([(0,0,5.4),(l,0,5.4),(l,0,T),(0,0,T)],m,[[(x,0,z) for x,z in h] for h in H_]) if LV>=0 else quad(b,0,l,5.4,T,0,m)
        for h in H_:
            b.fill([(x,.25 if LV>=0 else -.05,z) for x,z in h],'glass')
            if LV>=0:
                for (a,z0),(c,z1) in zip(h,h[1:]+h[:1]):b.face([(a,0,z0),(c,0,z1),(c,.25,z1),(a,.25,z0)][::-1],m)
        b.box(0,l,-.06,0,6.0,6.2,co,'n');quad(b,0,l,0,5.4,0,m) if 0 else None
        if LV>=0:[b.box(11.4+1.5*i,11.7+1.5*i,-.03,0,6.7,7.7,'glass','n') for i in range(4) if 11.7+1.5*i<l-.4]
    for p,r in(((x0,yS+1.0),(x1,yS+1.0)),((x1,yN-1.6),(x0,yN-1.6)),((x0,yN-1.6),(x0,yS+1.0))):
        with edge(b,p,r):quad(b,0,math.dist(p,r),5.4,T,0,m)
    b.face([(x0,yS+1.0,T-.5),(x1,yS+1.0,T-.5),(x1,yN-1.6,T-.5),(x0,yN-1.6,T-.5)],'roof_mid');b.sweep(R(x0,x1,yS+1.0,yN-1.6),[(0,T-.02),(.06,T-.02),(.06,T+.2),(-.35,T+.2),(-.35,T-.5)],co,True)
    if LV>=0:
        for i in range(4):x=x1-2.5-4.3*i;b.box(x-.45,x+.45,yS+2.4,yS+3.3,T-.5,T+2.0,'d_cream','b');b.box(x-.55,x+.55,yS+2.3,yS+3.4,T+2.0,T+2.15,'conc','')
        b.box(x0+8,x1-9,yS+5.5,yN-5,T-.5,T+1.7,'d_white','b')
    # kitchens between the halls
    a=g(194.4,218.5,303.2,323.6);s.mass((-13.6,12.4,yn+.02,yS+1.0),[5.0],m,[SM],('flat','roof_pale',.4),[('w',-6,'canopy',2.6,2.6)],pl=.2)
    s.mass((12.4,xb,yn+.02,-3.4),[4.4],m,[SM],('gable',.18,'roof_pale',.2,'x','d_white'),pl=.2);s.mass((12.4,xb,-3.4,yS),[4.4],m,[None],('flat','roof_mid',.4),pl=.2)
    if LV>=0:
        s.clutter(R(-12,11,yn+1.5,yS-.5),5.25,9);s.clutter(R(13,xb-1,-3,yS-.5),4.65,4);s.clutter(R(30.5,36.5,-30,2),4.75,5)
        for x0_,x1_,yy in((13.5,28,-14.6),(-10,8,-4)):b.box(x0_,x1_,yy-.4,yy+.4,5.6,6.4,'steel','');[b.box(x-.1,x+.1,yy-.3,yy+.3,4.6,5.62,'steel','bt') for x in(x0_+1,x1_-1)]
# ================================================================== Dingxiang Yuan: round hall
def dingxiang(s):
    b=s.b;cx,cy,r=4.2,1.3,16.4;m='d_grime';zt=4.7;N=48
    # wall as 24 bays, windows between; the porch bay looks south-east
    n=24;ea=-28
    for i in range(n):
        a0,a1=360*i/n+ea-360/n/2,360*(i+1)/n+ea-360/n/2;p=(cx+r*math.cos(math.radians(a0)),cy+r*math.sin(math.radians(a0)));q=(cx+r*math.cos(math.radians(a1)),cy+r*math.sin(math.radians(a1)));mid=(a0+a1)/2%360
        with edge(b,p,q):
            L=math.dist(p,q);w=120<mid<250
            if i==0:seg(b,L,0,zt,m,[op(.5,L-.5,.15,3.2,glaz((0,.2,.8,1),(0,.75,1),'d_white',.2,m,'glass'))])
            elif w:seg(b,L,0,zt,m)
            else:seg(b,L,0,zt,m,[op(.55,L-.55,1.15,3.05,glaz(3,(0,.7,1),'d_white' if i%3 else 'd_brown',.18,m,'glass'))]);b.box(.4,L-.4,-.06,0,1.03,1.15,m,'n') if LV>=0 else None
            if LV>=0:b.box(-.25,.25,-.16,0,0,zt,m,'nbt')
    b.lathe([(0,zt-.02),(r,zt-.02),(r+.9,zt+.0),(r+.9,zt+.55),(r+.6,zt+.62),(r+.1,zt+.62)],'d_grime',N,cx,cy,smooth=False);b.lathe([(r+.1,zt+.62),(r*.98,zt+.55),(2.2,zt+2.35),(2.2,zt+2.75),(0,zt+3.1)],'roof_dark',N,cx,cy,smooth=False)
    if LV>=0:
        for i in range(6): # triangular skylights in a ring
            a=math.radians(60*i+20);R0=6.2;x,y=cx+R0*math.cos(a),cy+R0*math.sin(a);z=zt+.55+(r-R0)*.13
            with b.at(x,y,0,math.degrees(a)+90):b.face([(-1,-1.2,z-.1),(1,-1.2,z-.1),(0,-1.2,z+1.1)],'skylight');b.face([(1,-1.2,z-.1),(0,1.6,z+.2),(0,-1.2,z+1.1)],'d_white');b.face([(-1,-1.2,z-.1),(0,-1.2,z+1.1),(0,1.6,z+.2)],'d_white')
    # flat-topped porch, curved glass awning, sign
    with b.at(cx,cy,0,ea+90):
        d=-r-1.5
        for e in(-1,1):b.box(e*3.6-.45,e*3.6+.45,d,-r+.6,0,3.2,m,'bt')
        b.box(-4.05,4.05,d,-r+.6,3.2,4.9,m,'');b.box(-4.2,4.2,d-.12,-r+.6,4.9,5.1,m,'')
        for e in(-1,1):quad(b,e*2.45-.6,e*2.45+.6,.1,3.2,d+.25,'glass')
        quad(b,-1.85,1.85,.1,3.2,d+.25,'glass')
        if LV>=0:
            for x in(-1.85,-.62,.62,1.85):b.box(x-.05,x+.05,d+.17,d+.25,.1,3.2,'d_white','nb')
            b.box(-3.1,3.1,d+.16,d+.25,2.35,2.45,'d_white','n');n=8
            for i in range(n):
                t0,t1=[(-1+2*j/n) for j in(i,i+1)];z=lambda t:3.25+.75*(1-t*t);b.face([(t0*2.6,d-1.5,z(t0)-.25),(t1*2.6,d-1.5,z(t1)-.25),(t1*2.6,d,z(t1)),(t0*2.6,d,z(t0))],'glass_green');b.face([(t0*2.6,d,z(t0)-.03),(t1*2.6,d,z(t1)-.03),(t1*2.6,d-1.5,z(t1)-.28),(t0*2.6,d-1.5,z(t0)-.28)],'glass_green')
            for x in(-2.6,0,2.6):b.tube((x,d,3.25+.75*(1-(x/2.6)**2)),(x,d-1.5,3.0+.75*(1-(x/2.6)**2)),.035,'d_white',5)
        if LV>0:text(b,'丁香园',0,d,4.25,.5,'d_brass',KAI,.05)
        b.box(-3.4,3.4,d-1.3,d,0,.14,'granite','nb')
    K=style(bay=3.6,w=1.7,h=1.4,sill=1.2,cols=2,rows=1,fr='frame_white',sm='conc',lint=None,rev=.14,mg=.6)
    s.mass(R(-36.4,-13.4,-14,4.2),[4.2],m,[K],('flat','roof_mid',.4),pl=.2);s.mass(R(-36.5,2.8,-29.9,-16.2),[4.0],m,[K],('flat','roof_pale',.4),[('s',-20,'canopy',2,2.4)],pl=.2);s.mass(R(-28,-20,-9,1),[2.42],m,[None],('flat','roof_dark',.3),z=4.38,pl=0);s.mass(R(-36.4,-14,-16.2,-14),[3.6],m,[None],('flat','roof_mid',.2),pl=.2)
    if LV>=0:s.clutter(R(-35,-14,-13,3),4.45,6);s.clutter(R(-35,1,-29,-17),4.25,8);b.box(-38,-32,-17,-10,4.2,5.2,'d_white')
# ================================================================== Wenxin Yuan, since 2024/26 Ning Zhai (west front as photographed 2026-12)
def ningzhai(s):
    b=s.b;m='d_concp';x0,x1,y0,y1=-29.6,17.3,-21.8,-4.6;z1,z2,zt=3.95,4.85,8.75
    def g(x0_,x1_,z0,z1_,nx,nz):return op(x0_,x1_,z0,z1_,glaz(nx,nz,'d_lintel',.35,m,'glass_b'))
    def front(p,q,n,first=None,sign=False):
        with edge(b,p,q):
            L=math.dist(p,q);w=(L-.0)/n;lo,up=[],[]
            for i in range(n):
                a=w*i+.45;c=w*(i+1)-.45
                if first and i==first[0]:lo.append(op(a+.2,c-.0,.32,3.5,glaz((0,.22,.44,.72,1),(0,.62,1),'d_lintel',.4,m,'glass_b')))
                else:lo.append(g(a+.5,c-.5,1.15,3.35,(0,.2,.8,1),(0,.72,1)))
                if sign and i==1:up.append(g(a+1.9,c,z2+.05,zt-.35,(0,.3,1),(0,.3,.72,1)))
                else:up.append(g(a,c,z2+.05,zt-.35,(0,.17,.83,1),(0,.3,.72,1)))
            seg(b,L,0,z1,m,lo);seg(b,L,z1,zt,m,up)
            if LV>=0:
                for i in range(n+1):x=min(L-.3,max(.3,w*i));b.box(x-.30,x+.30,-.55,0,z2,zt-.01,m,'nbt');b.box(x-.32,x+.32,-.18,0,0,z1,m,'nbt')
            if LV>1:
                for i in range(n):
                    for z in(1.1,3.55):quad(b,w*i+.33,w*(i+1)-.33,z-.012,z+.012,-.006,'d_joint')
            if sign:
                x=w+.45;b.box(x,x+1.75,-.30,0,z2+.1,zt-.02,'d_lime','n')
                if LV>0:text(b,'宁',x+.87,-.30,z2+2.05,.95,'gold',KAI,.05);text(b,'斋',x+.87,-.30,z2+.75,.95,'gold',KAI,.05)
            if first and LV>0:
                a=w*first[0]+.65;quad(b,a+.02,w*(first[0]+1)-.47,.34,.95,.385,'d_red')
                for k in range(3):b.box(a-.5,w*(first[0]+1)+.2,-2.0+.35*k,0,.10*k,.10*(k+1),'granite','b')
            if LV>1:
                for j in range(1,int(L/2)):quad(b,j*2-.012,j*2+.012,zt+.02,zt+1.0,-1.627,'d_joint')
    front((x0,y1),(x0,y0),3,(0,),True);front((x1,y1),(x0,y1),9);front((x0,y0),(x1,y0),9,(4,));front((x1,y0),(x1,y1),3)
    q=R(x0,x1,y0,y1);b.sweep(q,[(0,z1),(1.0,z1),(1.0,z2),(.92,z2),(0,z2)],m,True);b.sweep(q,[(0,zt),(1.5,zt+.0),(1.62,zt+.02),(1.62,zt+1.0),(-.4,zt+1.02),(-.4,zt+.4)],m,True);b.fill([(x,y,zt+.4) for x,y in q],'roof_dark')
    if LV>0:
        for i,(p,r,L) in enumerate(edges([(x0-1,y0-1),(x1+1,y0-1),(x1+1,y1+1),(x0-1,y1+1)])):
            with edge(b,p,r):b.box(0,L,.02,.07,z2+.22,z2+.28,'d_white','')
            n=int(L/2.4)
            with edge(b,p,r):
                for j in range(n+1):b.box(L*j/n-.02,L*j/n+.02,.03,.06,z2,z2+.25,'d_white','bt')
    # two flights meeting at the upper door of the north side, solid parapets with white rails
    def flight(xa,xb,y,w,za,zb):
        n=int((zb-za)/.16);sg=1 if xb>xa else -1
        for i in range(n):
            a=xa+(xb-xa)*i/n;b.box(a,xb if LV<0 else a+(xb-xa)/n,y,y+w,za+(zb-za)*i/n-(.25 if i else 0),za+(zb-za)*(i+1)/n,'conc','b' if i==0 else '')
        for yy in(y-.12,y+w):
            P=[(xa-sg*.2,za),(xb,zb),(xb,zb+.95),(xa-sg*.2,za+.95)];P=P if sg>0 else P[::-1];Q=[(xa-sg*.2,max(0,za-.35)),(xb,zb-.55)]+[(xb,zb+.95),(xa-sg*.2,za+.95)];Q=Q if sg>0 else Q[::-1];b.xz(Q,yy,yy+.12,m)
            if LV>0:b.tube((xa,yy+.06,za+1.15),(xb,yy+.06,zb+1.15),.035,'d_white',6)
    xd=x0+5.2;b.box(xd-1.5,xd+1.5,y1+1.0,y1+4.0,z2-.35,z2,m,'');flight(xd-9.2,xd-1.5,y1+1.6,2.0,0,z2);flight(xd+9.2,xd+1.5,y1+1.6,2.0,0,z2)
    s.mass(R(-8,18.8,-4,14.5),[3.6],m,[style(bay=3.8,w=1.6,h=1.3,sill=1.3,cols=2,rows=1,fr='frame_white',sm='conc',lint=None,rev=.12)],('flat','roof_mid',.4),[('n',4,'canopy',2,2.4)],pl=.2)
    if LV>=0:s.clutter(R(-28,16,-21,-6),zt+.42,9);b.box(-7,1,2,8,3.8,4.7,'paint_blue','b')
# ================================================================== small and service buildings (no photo: outline, roof type and size from the satellite)
SH=style(bay=3.6,w=1.6,h=1.5,sill=1.0,cols=2,rows=2,fr='frame_white',sm='conc',lint='conc',mg=.7,rev=.14,ac=.2,min=2.4)
def shed(st=(3.4,),m='redbrick',roof_=('flat','roof_mid',.4),doors=(),pl=.25,S=SH,q=None):
    def f(s):s.mass(q or ortho(s.fp),list(st),m,S,roof_,doors,pl=pl);roof_[0]=='flat' and LV>0 and s.clutter(q or ortho(s.fp),pl+sum(st)+.02,3)
    return f
def link(s): # three-storey link between 16, 17 and 18
    s.mass(ortho(s.fp),[3.0]*3,'redbrick',dict(SB,bay=3.0,min=2),('flat','roof_mid',.5,'band'),pl=.5,str_=(3.4,) if LV>=0 else (),strm='band')
def jibei(s): # old environment building: flat, three storeys, higher west range behind a parapet, small court to the south
    m='redbrick';F=('flat','roof_mid',.9,'conc');S=dict(SB,ac=.3)
    s.mass(R(-26.2,8,-.9,16.2),[3.6,3.5,3.5],m,S,F,[('n',-8,'canopy',2.4,2.6)],pl=.5,str_=(4.0,) if LV>=0 else ());s.mass([(6.3,-17),(19.4,-17),(19.4,16.2),(8,16.2),(8,-.9),(13.9,-.9),(13.9,-6.2),(6.3,-6.2)],[3.6,3.5],m,S,('flat','roof_mid',.6,'conc'),[('e',-3,'canopy',2.6,2.7)],pl=.5,str_=(4.0,) if LV>=0 else ())
    if LV>=0:s.b.box(-21,5,1.8,12,11.1,12.6,'roof_mid','b');s.clutter(R(9,18.5,-16,15),7.65,5)
def boke(s): # broadcast station: old L-shaped house with pitched roofs
    m='greybrick';S=dict(SH,fr='frame_green',ac=.1,sm='granite',lint='granite');s.mass([(-14.4,-12.5),(16.3,-12.5),(16.3,12.8),(5.5,12.8),(5.5,-.1),(-14.4,-.1)],[3.5,3.2],m,S,('hip',.5,'tile_brown',.6),[('s',4,'porch',2,2.6),('w',6,'surround',1.6,2.5)],pl=.5,brk=1.0 if LV>0 else 0);s.mass(R(-14.4,-6,5.5,10),[2.8],m,[SH],('gable',.35,'tile_red',.35,'x'),pl=.2)
def beiyuan(s): # former North Courtyard residence: single-storey cross-gabled house
    m='greybrick';S=dict(SH,fr='frame_green',ac=0);s.mass(R(-6.5,2.8,-13.8,12.2),[3.4],m,S,('gable',.5,'tile_grey',.55,'y'),pl=.45);s.mass(R(-10.5,10,-13.8,-6.3),[3.4],m,S,('gable',.5,'tile_grey',.55,'x'),[('s',-1,'surround',1.5,2.5)],pl=.45);s.mass(R(2.8,7.2,6.1,12.2),[2.9],m,[SH],('gable',.4,'tile_grey',.4,'x'),pl=.3);s.chimney(-3,2,5,8.2,m)
def food1(s): # food processing centre, south hall: low dark gable inside a light rim, loading canopy to the south
    q=rect_of(s);s.mass(q,[4.4,3.4],'render_white',[SH,dict(SH,h=1.3)],('gable',.10,'roof_olive',.15,'x','d_white'),[('s',-4,'canopy',3,3.0),('s',10,'canopy',3,3.0)],pl=.3);s.b.box(-2,12,q[2]-4,q[2],3.9,4.15,'d_white','n')
    for x in(-1.8,5,11.8):s.b.box(x-.08,x+.08,q[2]-3.9,q[2]-3.74,0,3.9,'steel','bt')
def food2(s): # white low gable, east wing with solar rows round a small glass-roofed court
    s.mass(R(-23.6,1.3,-19.5,4.8),[4.6,4.4],'render_white',[SH,dict(SH,h=1.3)],('gable',.08,'d_white',.2,'x','d_white'),[('w',-6,'canopy',3,3)],pl=.3);s.mass(R(1.3,21.3,-19.5,-9.5),[4.2,3.6],'render_white',SH,('flat','roof_mid',.6),pl=.3);s.mass(R(14,21.3,-9.5,4.1),[4.2,3.6],'render_white',SH,('flat','roof_mid',.6),pl=.3);s.mass(R(1.3,14,-9.5,8.5),[3.8],'render_white',SH,('flat','skylight',.3),pl=.3)
    if LV>=0:solars(s.b,2.5,13,-18.5,-11,8.15,2.4)
def media(s): # single-storey laboratory hall with weathered light roof sheets
    q=rect_of(s);s.mass(q,[3.6],'render_grey',dict(SH,w=2.4,cols=3),('flat','roof_mid',.35,'conc'),[('w',2,'canopy',2.6,2.5)],pl=.25)
    if LV>=0:
        for i,x in enumerate((-15.5,-8.5,-.5,6,13)):s.b.box(x,x+(5,6.5,5.5,6,6)[i],q[2]+.8,q[3]-.8,3.87,4.02,('roof_pale','roof_mid','roof_pale')[i%3],'b')
def arcade(s): # Qingxi shopping arcade: two-storey west range with a rounded south-east corner, low glazed shops to the street
    S=dict(SB,w=2.4,cols=4);c=[(-9.6,-22.1),(-2,-22.1)]+[(-2+4.5*math.sin(t*math.pi/12),-17.6-4.5*math.cos(t*math.pi/12)) for t in range(1,7)]+[(2.5,25.8),(-1.7,25.8),(-1.7,22.7),(-9.6,22.7)]
    s.mass(c,[3.9,3.4],'render_grey',S,('flat','roof_mid',.7,'band'),pl=.2);s.mass(R(2.5,8.5,-13.9,25.8),[3.7],'d_white',dict(SH,bay=4,w=3.3,h=2.5,sill=.3,cols=3,fr='frame_al',sm=None,lint=None,ac=0),('flat','roof_pale',.7,'band'),pl=.15)
    if LV>0:s.b.box(8.5,8.75,-13.5,25.4,2.95,3.75,'d_red','w')
def bikeshed(s):
    q=rect_of(s);b=s.b;x0,x1,y0,y1=q;ym=(y0+y1)/2
    for y,e in((y0-.3,-1),(y1+.3,1)):f=[(x0-.3,y,2.5),(x1+.3,y,2.5),(x1+.3,ym,3.3),(x0-.3,ym,3.3)];b.face(f if e<0 else f[::-1],'roof_slate');b.face([(p[0],p[1],p[2]-.08) for p in (f[::-1] if e<0 else f)],'steel');b.face([(x0-.3,y,2.42),(x1+.3,y,2.42),(x1+.3,y,2.5),(x0-.3,y,2.5)][::-e],'roof_slate');[b.face([(x,y,2.42),(x,ym,3.22),(x,ym,3.3),(x,y,2.5)][::(1 if (x>x0)==(e<0) else -1)],'roof_slate') for x in(x0-.3,x1+.3)]
    n=max(2,int((x1-x0)/4.5))
    if LV>=0:
        for i in range(n+1):
            x=x0+(x1-x0)*i/n
            for y in(y0,y1):b.box(x-.05,x+.05,y-.05,y+.05,0,2.55,'steel','b')
            b.box(x-.04,x+.04,y0,y1,2.42,2.52,'steel','')
    b.box(x0,x1,y1-.1,y1,0,1.1,'redbrick','b')
def dorm17(s): # low two-storey block, brown low gable, ridge north-south
    s.mass(rect_of(s),[3.1,2.9],'redbrick',dict(SH,ac=.4),('gable',.22,'tile_brown',.5,'y'),[('e',4,'surround',1.6,2.4)],pl=.35)
Q3=dict(n=6)
# ================================================================== far level: one quad per wall with the windows laid 4 cm in front (the shared routine cuts every storey round every window)
def walls_far(s,m):
    b,q,rng=s.b,m['q'],s.rng;ph=m['roof'][2] if m['roof'] and m['roof'][0]=='flat' else 0;zt=m['top']+ph
    for i in range(len(q)):
        p,r=q[i],q[(i+1)%len(q)];L=math.dist(p,r);t=math.atan2(r[1]-p[1],r[0]-p[0]);dx,dy=math.cos(t),math.sin(t);side='s' if dx>.7 else 'n' if dx<-.7 else 'e' if dy>0 else 'w'
        with b.at(p[0],p[1],0,math.degrees(t)):
            za=m['z']+m['pl'];D=[]
            for d in m['doors']:
                x=(d[1]-p[0])*dx if side in'sn' else (d[1]-p[1])*dy
                if d[0]==side and .3<x-d[3]/2 and x+d[3]/2<L-.3 and (len(d)<6 or abs((p[1] if side in'sn' else p[0])-d[5])<1):D.append((x-d[3]/2,x+d[3]/2,d))
            D.sort(key=lambda o:o[0]);x=0;zd=max([za+d[2][4] for d in D],default=za)
            for a,c,d in D:
                quad(b,x,a,m['z'],zd,0,m['m']);x=c
                if za+d[4]<zd-1e-3:quad(b,a,c,za+d[4],zd,0,m['m'])
                if za>m['z']:quad(b,a,c,m['z'],za,0,m['m'])
            if D:quad(b,x,L,m['z'],zd,0,m['m'])
            quad(b,0,L,zd if D else m['z'],zt,0,m['m']);z0=za
            for k,h in enumerate(m['st']):
                S=m['S'][k]
                if S and k==len(m['st'])-1 and m['roof'] and m['roof'][0]!='flat' and S['sill']+S['h']>h-.92:S=dict(S,h=h-.92-S['sill'])
                if S and L>S['min'] and side not in m['blank']:
                    n=max(1,round((L-2*S['mg'])/S['bay'])) if L-2*S['mg']>S['w']+.2 else (1 if L>S['w']+.7 else 0);bw=(L-2*S['mg'])/n if n else 0;ww=min(S['w'],bw-.35) if n>1 else S['w'];z=z0+S['sill']
                    for j in range(n):
                        x=S['mg']+bw*(j+.5)
                        if k==0 and any(x+ww/2+.25>o[0] and x-ww/2-.25<o[1] for o in D) or s.hidden(m,p[0]+dx*x+dy*.7,p[1]+dy*x-dx*.7,z+S['h']*.5):continue
                        quad(b,x-ww/2,x+ww/2,z,z+S['h'],-.04,'glass_c' if rng.random()<(S.get('curt') or 0)*.7 else 'glass')
                z0+=h
            for a,c,d in D:door(b,(a+c)/2,za,d[2],d[3],d[4],m['m'],(m['S'][0] or {}).get('dfr','frame_green'),-1,m['z'])
    if m['pl'] and m['z']<.1:b.sweep(q,[(.1,0),(.1,m['pl']-.1),(0,m['pl'])],m['plm'],True)
def farwalls(f):
    def g(s):
        if LV<0:s.walls=lambda m:walls_far(s,m)
        f(s)
    return g
SPEC={84112067:lou1,84112055:lou2,84112040:lou3,81140527:slab('E','L',.45),81140528:slab('A','L',.5),83805170:slab('E','L',.6),83805171:slab('E','L',.5),83805172:slab('E','L',.5),82714382:slab('E','L',.5),82714858:lou10n,
 80716195:lou12,83805221:lou5,226623627:lou13,85632230:lou29,83810686:xinzhai,
 83892621:yblock('roof_mid'),83892622:yblock('roof_mid'),80341905:yblock('membrane'),
 79793748:wave(pent=([(401,534.4),(421,534.4),(416,547.8),(408,547.8)],[(460.7,536.6),(478.3,536.6),(473,549.2),(467.8,549.2)]),strips=[((388.5,541.8),(402,535.7))]),79793749:wave(pent=([(338.8,532),(358.3,532),(352.3,545),(348.5,545)],),strips=[((318,542.),(340,530.8))]),79793750:wave(),79793751:wave(),
 84100756:flatdorm(sol=[(-15,18,-4.2,6)],heads=[(-23,-18,-2,4)],doors=[('s',-2,'canopy',2.2,2.5)]),84652038:flatdorm(sol=[(-9,24,-6,4.8)],heads=[(-19,-13,-3,3)],doors=[('s',6,'canopy',2.2,2.5)]),226666778:flatdorm(sol=[(-6,26.5,-8.8,2.8)],heads=[(-14,-8,-5,1)],doors=[('s',10,'canopy',2.2,2.5)]),
 15774593:schwarz,544328791:__import__('b_qingfen').qingfen,80342046:__import__('b_dingxiang_tingtao').tingtao,80342091:__import__('b_dingxiang_tingtao').dingxiang,84652150:__import__('b_dingxiang_tingtao').ningzhai,
 80341564:arcade,80813584:jibei,83892406:beiyuan,83892638:food1,937969592:food2,84100851:media,84720750:link,743191144:link,226666792:boke,226936358:dorm17,1113711597:bikeshed,
 1060959370:shed((4.6,),'redbrick',('flat','roof_mid',.6),[('s',4,'canopy',2.4,2.6)]),1113711599:shed((3.0,),'render_grey',('flat','roof_pale',.3)),1123293329:shed((2.7,),'render_white',('flat','paint_blue',.12),[('s',0,'plain',2.2,2.2)]),
 1150459899:shed((3.2,2.7),'greybrick'),1150459900:shed((4.2,),'greybrick',('gable',.25,'roof_rust',.35,'x')),1177717915:shed((2.8,2.6),'render_grey',('flat','roof_pale',.3),[('s',2,'plain',1.6,2.2)]),
 82714383:flatdorm(sol=[(-17,3,-15,-4.8),(8,20,16,26.5),(8,20,5,14.5),(8,20,-6,3.5)],heads=[(6.5,12.5,-14,-8)],doors=[('w',8,'canopy',2.2,2.5)]),
}
for i_,(o_) in {85632228:0,85632231:1,85632232:2,85632233:3}.items():
    SPEC[i_]=flatdorm(sol=[(-6,8,-10,-5.2,2.4),(1.5,9,-2.2,1.6,2.2)],heads=[(-6.5,-.5,-3.6,1.8)],doors=[('n',1,'canopy',2.2,2.5)],rm='roof_dark')
SPEC.update({219072643:flatdorm(sol=[(-16,1,-6.4,3.8),(8,25.5,-6.4,3.8)],heads=[(2,7,-3,3)],doors=[('n',4,'canopy',2.2,2.5)]),219072644:flatdorm(sol=[(-16,1,-6.5,3.8),(8,25.5,-6.5,3.8)],heads=[(2,7,-3,3)],doors=[('n',4,'canopy',2.2,2.5)]),
 226623631:flatdorm(sol=[(-31,-14.5,-7,3.6),(-10,2,-7,3.6),(6,20,-4.8,5.6),(25,39.5,-4.8,5.6)],heads=[(-14,-10.5,-3,3),(20.5,24.5,-2,4)],doors=[('n',-12,'canopy',2.2,2.5),('n',22,'canopy',2.2,2.5)]),
 83811713:flatdorm(sol=[(-28,-14.5,-6.3,3),(-9,1,-6.3,3),(5,19,-3.9,5),(24,38.5,-3.9,5)],heads=[(-14,-10,-4,2),(19.5,23.5,-1,4.5)],doors=[('n',-12,'canopy',2.2,2.5),('n',21,'canopy',2.2,2.5)]),
 83811714:flatdorm(sol=[(-12,29.5,-5,3,3.0)],heads=[(-19.5,-14,-4,2.5)],doors=[('n',5,'canopy',2.2,2.5)]),
 219072645:flatdorm(parts=[[(-27.8,12.7),(19,12.7),(19,-14.3),(-20.6,-14.3),(-20.6,-28.8),(23.5,-28.8),(31.3,-15.5),(31.3,25.7),(-27.8,25.7)]],sol=[(-20,-10,14,24.4),(-6,7,14,24.4),(20.5,29,5,16),(20.5,29,-12,1.5),(-19,-6,-27.5,-15.8),(-3,8,-27.5,-15.8)],heads=[(8.5,17,14.5,21),(10,18,-27,-20)],doors=[('n',5,'canopy',2.2,2.5),('w',0,'canopy',2.2,2.5)])})
# No.4 (84110336) stands in zone "old": ready here as the mirror image of No.3, not built by this module unless asked for
lou4=lou34('四号楼',(10.3,23.4,-13.2,15.5),(2.6,10.3,-11.6,-1.2),(-19.4,2.6,-12.4,-.2));EXTRA_SPEC={84110336:lou4}
if os.environ.get('Z_LOU4'):SPEC.update(EXTRA_SPEC)
SPEC={i:farwalls(f) for i,f in SPEC.items()}
build=zone(SPEC,cyclesheds)
