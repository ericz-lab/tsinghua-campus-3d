"""西阶梯教室 (高田芳行馆, 2007, 关肇邺) and 第一教学楼 (1950s), rebuilt from photographs; called by teach.py. Facts, sources and what is inferred: research/b_xijie.md, research/b_yijiao.md.
Hall frame: X to the north from the middle of the front, Y to the west from the front of the gable fascia; every size of the front solved from three photographs (ref/xijie)."""
import os,importlib
from kit import *
from science import text,yzx,slope,tilelip,ridgeline,rq,KAI
import patch_xijie as PX
LV=int(os.environ.get('LV',2));N1=LV>=1;N0=LV>=0
SIZE.setdefault('jc_ggran',4);SIZE.setdefault('sw_brick',2)
SIZE.setdefault('yf_conc',4);SIZE.setdefault('seat_granite',.5);SIZE.setdefault('seat_granitepink',.5);SIZE.update(xj_ivy=3.2,y1_wall=4,y1_gran=.8,y1_perron=.7)      # textures: b_xijie_tex.py, b_yifu_tex.py, a_seats.py
PLAIN.update(xj_fas2=((.345,.325,.325),.85,0),xj_soffit=((.50,.46,.37),.85,0),xj_timber=((.060,.022,.015),.6,0),xj_frame=((.012,.040,.045),.4,0),xj_frost=((.27,.37,.35),.22,0),xj_glass=((.17,.19,.20),.04,1.),xj_glassin=((.017,.007,.007),.06,0),
  xj_louvre=((.012,.014,.015),.6,0),xj_purple=((.085,.012,.23),.4,0),xj_joint=((.12,.115,.10),.9,0),xj_mat=((.045,.040,.038),.95,0),xj_carpet=((.165,.135,.13),.95,0),xj_exit=((.02,.10,.05),.4,0),xj_plaque=((.33,.27,.10),.35,.4),xj_white=((.80,.80,.80),.5,0),xj_blue=((.02,.10,.42),.45,0),
  xj_slate=((.095,.115,.112),.75,0),xj_red=((.26,.012,.10),.5,0),xj_gold=((.45,.30,.06),.35,.6),
  y1_corner=((.505,.397,.29),.85,0),y1_joint=((.33,.25,.175),.9,0),y1_line=((.18,.135,.10),.9,0),y1_gjoint=((.10,.10,.10),.9,0),y1_frame=((.021,.012,.010),.4,0),y1_glass=((.15,.17,.20),.05,1.),y1_curt=((.018,.060,.145),.25,0),
  y1_door=((.042,.013,.012),.5,0),y1_board=((.42,.13,.025),.5,0),y1_step=((.27,.255,.23),.85,0),y1_steel=((.42,.43,.44),.35,.6),y1_fascia=((.052,.021,.023),.55,0),y1_soffit=((.53,.43,.32),.85,0))
BK='xj_brick';SIZE[BK]=2
# ------------------------------------------------------------------ 西阶梯教室
O=(-34.87,-59.97,95.33);L=26.3;SL=.4447;SF=.4315                        # frame, length of the roof, slope of the tiles and of the soffit
WX,WY=7.68,.415                                                       # corner of the brick walls
soff=lambda x:9.78-SF*abs(x)
head=lambda x:9.50-SF*abs(x)                                          # top of the glass
def hw(X,Y):
    a=math.radians(O[2]);l=X+8.99;return (O[0]+l*math.cos(a)-Y*math.sin(a),O[1]+l*math.sin(a)+Y*math.cos(a))
def clip(P,z0,z1):
    for s,z in((1,z0),(-1,z1)):
        R=[]
        for p,q in zip(P,P[1:]+P[:1]):
            a,c=s*(p[1]-z),s*(q[1]-z)
            if a>=0:R.append(p)
            if a*c<0:t=a/(a-c);R.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
        P=R
        if len(P)<3:return []
    return P
def pane(b,P,Q,zb,hs,zones,vs=(),low='xj_glass',stripe=None,ends=(1,1)):
    """one flat field of the curtain wall between plan points P and Q: glass from zb to the sloping head, bars at heights hs [(z,width)], uprights at vs (X of the hall)"""
    d=math.hypot(Q[0]-P[0],Q[1]-P[1]);a=math.degrees(math.atan2(Q[1]-P[1],Q[0]-P[0]));t0,t1=head(P[0]),head(Q[0]);top=lambda s:t0+(t1-t0)*s/d
    with b.at(P[0],P[1],0,a):
        G=[(0,zb),(d,zb),(d,t1),(0,t0)]
        for z0,z1,m in zones:
            q=clip(G,z0,z1)
            if q:b.fill([(x,.05,z) for x,z in q],low if m=='low' else m)
        if stripe:
            b.box(.03,d-.03,.044,.05,1.64,1.80,'xj_purple','nb')
            if N1:slogan(b,d/2,1.72,.043)
        if not N0:return
        f='xj_frame';w=.065
        for i,s in((0,0),(1,d)):
            if ends[i]:l,r=(s,s+w) if i==0 else (s-w,s);b.box(l,r,-.035,.05,zb,min(top(l),top(r)),f,'nt')
        for X in vs:s=(X-P[0])/(Q[0]-P[0])*d;b.box(s-w/2,s+w/2,-.035,.05,zb,top(s)-.03,f,'nt')
        for z,h in hs:
            if z<=zb+.01:continue
            q=clip(G,z-h/2,z+h/2)
            if q:x0,x1=min(p[0] for p in q),max(p[0] for p in q);b.box(x0,x1,-.030,.05,z-h/2,z+h/2,f,'new')
        b.box(0,d,-.03,.05,zb,zb+.055,f,'new');b.xz([(0,t0-.10),(d,t1-.10),(d,t1),(0,t0)],-.032,.05,f)
def slogan(b,x,z,y,w=.62):
    """white line of characters on the purple safety stripe"""
    text(b,'严谨勤奋  求实创新',KAI,.06,x+.05,z,y,'xj_white',.0,1,w,.062,0)
    b.fill([(x-w/2-.06+.032*math.cos(2*math.pi*k/10),y,z+.032*math.sin(2*math.pi*k/10)) for k in range(10)],'xj_white')
def ring(b,cx,zc,r0,r1,y,n,m=BK):
    """one ring of header bricks round an arch, in the plane y"""
    import random;R=random.Random(7)
    for i in range(n):
        s,t=math.pi*i/n,math.pi*(i+1)/n;f=lambda r,a:(cx+r*math.cos(a),y,zc+r*math.sin(a));k=R.randrange(30);c=R.randrange(8);u=(c-.5*(k%2))/8;v=1-(k+1)/30
        b.face([f(r0,s),f(r1,s),f(r1,t),f(r0,t)],m,[(u,v),(u+.12,v),(u+.12,v+1/30),(u,v+1/30)])
def barrel(b,cx,zc,r,y0,y1,n,m=BK,inside=True):
    for i in range(n):
        s,t=math.pi*i/n,math.pi*(i+1)/n;f=lambda y,a:(cx+r*math.cos(a),y,zc+r*math.sin(a));q=[f(y0,s),f(y0,t),f(y1,t),f(y1,s)];uv=[(y0/2,r*s/2),(y0/2,r*t/2),(y1/2,r*t/2),(y1/2,r*s/2)]
        if inside:q,uv=q[::-1],uv[::-1]
        b.face(q[::-1],m,uv[::-1],True)
def segs(a,c,cuts):
    """what is left of a..c without the cuts [(l,r)]"""
    R=[];x=a
    for l,r in sorted(cuts):
        if l>x+.01:R.append((x,min(l,c)))
        x=max(x,r)
    if c>x+.01:R.append((x,c))
    return R
def verge(b,Y,s):
    """gable fascia: three bands, the upper one proud; s=1 front (faces -Y), -1 back"""
    P=lambda t,k:(k*(8.99-.30*t),6.407-.687*t);A=lambda t:10.405-1.010*t
    for t0,t1,o,m in((0,.361,-.05,'yf_conc'),(.361,.589,.0,'yf_conc'),(.589,1,.035,'xj_fas2')):
        for k in(-1,1):
            q=[P(t1,k),(0,A(t1)),(0,A(t0)),P(t0,k)];q=q if k<0 else q[::-1]
            y0,y1=(Y+o,Y+.42) if s>0 else (Y-.42,Y-o);b.xz(q,y0,y1,m)
    if N1:                                                            # joints of the render and the lightning wire on its posts
        for k in(-1,1):
            for x in(2.35,4.7,7.05):
                f=lambda t,X:(k*X,A(t)+(P(t,1)[1]-A(t))*X/P(t,1)[0])
                for t0,t1,o in((.0,.36,-.052),(.60,.99,.033)):
                    (xa,za),(xb,zb)=f(t0,x),f(t1,x-.12);y=Y+o*s;q=[(xb-.006,y,zb),(xb+.006,y,zb),(xa+.006,y,za),(xa-.006,y,za)];b.face(q if s>0 else q[::-1],'xj_joint')
            n=8;pt=lambda i:(k*8.95*i/n,Y+.10*s,10.405-.4447*8.95*i/n)
            for i in range(n+1):p=pt(i);b.box(p[0]-.007,p[0]+.007,p[1]-.007,p[1]+.007,p[2]-.02,p[2]+.12,'iron','b')
            b.tube((*pt(0)[:2],pt(0)[2]+.12),(*pt(n)[:2],pt(n)[2]+.12),.007,'iron',4)
def lwin(b,x,w,z0,z1,rev=.22,lights=(.5,.5),fix=0):
    """window of the hall: dark frame, optional low fixed light, sliding lights"""
    y=rev-.07;f='xj_frame';b.box(x-w/2,x+w/2,y+.05,y+.06,z0,z1,'glass','btewn')
    if not N0:return
    for l,r in((x-w/2,x-w/2+.06),(x+w/2-.06,x+w/2)):b.box(l,r,y,y+.05,z0,z1,f,'nbt')
    for l,r in((z0,z0+.06),(z1-.06,z1)):b.box(x-w/2+.06,x+w/2-.06,y,y+.05,l,r,f,'new')
    s=x-w/2
    for q in lights[:-1]:s+=q*w;b.box(s-.03,s+.03,y+.005,y+.05,z0+.06,z1-.06,f,'nbt')
    if fix:b.box(x-w/2+.06,x+w/2-.06,y+.008,y+.05,z0+fix-.02,z0+fix+.02,f,'new')
def side(b,k):
    """long wall seen from outside, frame x = k*Y. k=1 north, -1 south"""
    B0,B1=WY,L-WY;pitch=3.7;c=[.15+B0+pitch*(i+.5) for i in range(6)];ar=B1-1.6;n={2:18,1:14,0:8}.get(LV,4);zt=soff(WX);X=lambda y:k*y;lo,hi=sorted((X(B0),X(B1)));ops=[];cut=[]
    G=[]                                                              # openings: (kind, x, w, z0, z1/spring)
    if k>0:
        G.append(('blind',X(c[0]),1.9,.95,2.2));G+=[('arch',X(q),1.9,.95,2.2) for q in c[1:]]
        G+=[('win',X(q),2.6,4.5,5.85) for q in c[1:]]+[('win',X(ar),1.9,4.5,5.85),('open',X(ar),2.0,.15,2.2)]
    else:                                                             # south side: not photographed; large upper windows are seen from inside the room
        G+=[('win',X(q),1.6,1.5,2.95) for q in c[1:]]+[('win',X(q),2.6,4.5,5.85) for q in c[1:]]+[('win',X(ar),1.9,4.5,5.85),('open',X(ar),2.0,.15,2.2)]
        if N0:G.append(('louvre',X(1.5),1.2,1.0,2.6))
    for q in G:
        a,e=q[1]-q[2]/2,q[1]+q[2]/2;o=rect(a,e,q[3],q[4]) if q[0] in('win','louvre') else arch(a,e,q[3],q[4],n);ops.append(o);cut.append(o)
    b.fill([(x,0,z) for x,z in rect(lo,hi,0,zt)],BK,[[(x,0,z) for x,z in o] for o in cut])
    for q,o in zip(G,ops):
        rev=dict(win=.22,louvre=.06,arch=.34,blind=.12,open=.40)[q[0]]
        for i in range(len(o)):p,s=o[i],o[(i+1)%len(o)];b.face([(p[0],0,p[1]),(s[0],0,s[1]),(s[0],rev,s[1]),(p[0],rev,p[1])],BK)
        if q[0]=='win':
            lwin(b,q[1],q[2],q[3],q[4],rev,(.12,.44,.44) if q[2]>2 else (.5,.5))
            if N0:b.box(q[1]-q[2]/2-.04,q[1]+q[2]/2+.04,-.05,.02,q[3]-.07,q[3],'seat_granite','n')
        elif q[0]=='blind':b.fill([(x,rev,z) for x,z in o],BK)
        elif q[0]=='arch':
            if N0:window(b,o,rev-.07,'xj_frame',2 if LV==0 else 3,3,.06,.035,.06,'glass',{2});b.box(q[1]-.99,q[1]+.99,-.05,.02,q[3]-.07,q[3],'seat_granite','n')
            else:b.fill([(x,rev,z) for x,z in o],'glass')
        elif q[0]=='louvre':
            a,e=q[1]-q[2]/2,q[1]+q[2]/2;b.face([(a,rev,q[3]),(e,rev,q[3]),(e,rev,q[4]),(a,rev,q[4])],'xj_louvre')
            if N1:
                for i in range(14):z=q[3]+.06+i*(q[4]-q[3]-.1)/14;b.box(a,e,.0,rev-.01,z,z+.05,'y1_steel','newb')
        if q[0] in('blind','arch','open') and N1:
            with b.at(0,-.022,0):ring(b,q[1],q[4],q[2]/2,q[2]/2+.23,0,46 if LV>1 else 40)
            with b.at(0,0,0):barrel(b,q[1],q[4],q[2]/2+.23,-.022,0,n,BK,False)
    for l,r in segs(lo,hi,[(q[1]-q[2]/2,q[1]+q[2]/2) for q in G if q[0]=='open']):b.box(l,r,-.04,.0,0,.84,'seat_granite','nb')
    b.box(X(ar)-1,X(ar)+1,-.03,0,0,.15,'seat_granite','nb');b.face([(X(ar)-1,0,.15),(X(ar)+1,0,.15),(X(ar)+1,.4,.15),(X(ar)-1,.4,.15)],'seat_granite')
    return ar
def lecture():
    b=B('west_hall');b.at(O[0],O[1],0,O[2]);b.at(8.99,0,0,0);n={2:44,1:36,0:18}.get(LV,8)
    # --- roof
    cl={2:.36,1:.36,0:.8}.get(LV,3.2)
    for at in((8.99,.30,0,90),(-8.99,L-.30,0,-90)):
        with b.at(*at):
            slope(b,0,L-.6,8.99,6.30,SL,0,0,cl=cl)
            if N1:tilelip(b,.1,L-.7,0,6.30,tan=SL,p=.30)
    if N0:ridgeline(b,(0,.40,10.36),(0,L-.40,10.36),.17,step=.42 if N1 else 2.,posts=False)
    verge(b,0,1);verge(b,L,-1)
    for k in(-1,1):                                                   # long eaves: same pale board, soffit, dark beam
        q=[(8.69,5.72),(8.99,6.36),(8.62,6.30),(8.40,soff(8.40))];q=[(k*x,z) for x,z in q];b.xz(q if k>0 else q[::-1],.30,L-.30,'xj_fas2')
        a=[(WX-.05,.30,soff(WX-.05)),(8.42,.30,soff(8.42)),(8.42,L-.30,soff(8.42)),(WX-.05,L-.30,soff(WX-.05))];a=[(k*x,y,z) for x,y,z in a];b.face(a[::-1] if k>0 else a,'xj_soffit')
    def soffit(y0,y1,xm):
        for k in(-1,1):q=[(0,y0,soff(0)),(k*xm,y0,soff(xm)),(k*xm,y1,soff(xm)),(0,y1,soff(0))];b.face(q[::-1] if k>0 else q,'xj_soffit')
    soffit(.10,WY,8.42);soffit(WY,2.35,4.05);soffit(L-WY,L-.10,8.42)
    gy=lambda x:2.19 if abs(x)<=2.778 else 2.19-(abs(x)-2.778)*(.95/.927) if abs(x)<3.705 else 1.22
    if N0:
        for i in range(-8,9):
            x=1.04*i;y1=gy(x)-.02 if abs(x)<4.05 else WY;s=soff(x);b.box(x-.075,x+.075,.40,y1,s-.35,s+.04 if i else s,'xj_timber','tn')
            if abs(x)<8.4:b.box(x-.075,x+.075,L-WY,L-.40,s-.35,s+.04 if i else s,'xj_timber','ts')
    # --- the glass front: middle plane, two canted fields, two narrow fields at the jambs
    H=[(1.994,.05),(2.99,.215),(4.158,.05),(5.258,.05),(6.348,.05),(7.422,.05),(8.62,.05)];Hs=[(1.994,.05),(3.09,.07)]+H[2:6]
    Z=[(0,3.05,'low'),(3.05,3.43,'xj_glass'),(3.43,4.60,'xj_frost'),(4.60,12,'xj_glass')];ZL=Z[:3]+[(4.60,8.62,'xj_glass'),(8.62,12,'xj_louvre')];A,B_,C,D=(-2.778,2.19),(-.883,2.19),(0,2.19),(.883,2.19)
    pane(b,A,B_,.85,H[:6],Z);pane(b,D,(2.778,2.19),.85,H[:6],Z)
    pane(b,B_,C,2.884,H,ZL,(),ends=(1,0));pane(b,C,D,2.884,H,ZL,(),ends=(0,1))
    for s in(-1,1):
        P,Q,W_=(s*2.778,2.19),(s*3.705,1.24),(s*4.05,1.22)
        if s<0:pane(b,W_,Q,.85,Hs,Z);pane(b,Q,P,.85,Hs,Z,(),'xj_glassin',1)
        else:pane(b,P,Q,.85,Hs,Z,(),'xj_glassin',1);pane(b,Q,W_,.85,Hs,Z)
        for p,q in((W_,Q),(Q,P)) if s<0 else((P,Q),(Q,W_)):           # stone upstand below, pale beam above
            d=math.hypot(q[0]-p[0],q[1]-p[1])
            with b.at(p[0],p[1],0,math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))):
                b.box(0,d,-.05,.05,.50,.85,'seat_granite','nb');b.xz([(0,head(p[0])),(d,head(q[0])),(d,soff(q[0])+.02),(0,soff(p[0])+.02)],-.10,.05,'xj_soffit')
        l,r=sorted((s*.883,s*2.778));b.box(l,r,2.14,2.24,.50,.85,'seat_granite','nb')
        q=[(0,head(0)),(s*2.778,head(2.778)),(s*2.778,soff(2.778)+.02),(0,soff(0)+.02)];b.xz(q if s>0 else q[::-1],2.09,2.24,'xj_soffit')
        if N0:
            b.box(s*.53-.03,s*.53+.03,2.165,2.24,3.09,4.14,'xj_frame','nbt')
            # door leaf
            l,r=sorted((s*.012,s*.883));f='xj_frame'
            for a,c in((l,l+.075),(r-.075,r)):b.box(a,c,2.15,2.22,.54,2.884,f,'nb')
            b.box(l+.075,r-.075,2.15,2.22,.54,.68,f,'newb');b.box(l+.075,r-.075,2.15,2.22,2.80,2.884,f,'newt')
        l,r=sorted((0,s*.883));b.box(l,r,2.215,2.22,.54,2.884,'xj_glass','btewn');b.box(l+.08,r-.08,2.205,2.215,1.64,1.80,'xj_purple','nb')
        if N1:slogan(b,(l+r)/2,1.72,2.204,.56);b.box(s*1.33-.26,s*1.33+.26,2.228,2.239,2.18,2.38,'xj_plaque','n')
    if N1:
        for i in range(9):
            z=8.66+.095*i;h=(9.38-z)/SF
            if h>.1:w=min(.85,h);b.box(-w,w,2.17,2.235,z,z+.035,'xj_louvre','n')
        b.box(-.16,.16,2.20,2.235,3.22,3.36,'xj_exit','n');b.lathe([(0,2.93),(.07,2.95),(.075,2.99),(0,2.99)],'globe',10,0,2.08)
    # --- brick flanks, jambs
    for s in(-1,1):
        q=[(s*4.05,WY,.0),(s*WX,WY,0),(s*WX,WY,soff(WX)+.02),(s*4.05,WY,soff(4.05)+.02)];b.face(q if s>0 else q[::-1],BK);j=[(s*4.05,WY,.5),(s*4.05,1.27,.5),(s*4.05,1.27,soff(4.05)+.02),(s*4.05,WY,soff(4.05)+.02)];b.face(j[::-1] if s>0 else j,BK)
        l,r=sorted((s*4.05,s*(WX+.04)));b.box(l,r,WY-.04,WY,0,.84,'seat_granite','nb')
        l,r=sorted((s*4.02,s*4.05));b.box(l,r,WY,1.2,.5,.85,'seat_granite','nb')
    # --- free arch
    r0,rm,r1=1.653,1.775,1.967;zs=6.46;ya,yb,yc=1.04,1.095,2.16
    for s in(-1,1):
        l,r=sorted((s*rm,s*r1));b.box(l,r,ya,yc,.53,zs,BK,'tbn'+('w' if s>0 else 'e'))
        q=[(s*rm,ya,.53),(s*rm,yb,.53),(s*rm,yb,zs),(s*rm,ya,zs)];b.face(q if s<0 else q[::-1],BK)
        l,r=sorted((s*r0,s*rm));b.face([(l,yb,.53),(r,yb,.53),(r,yb,zs),(l,yb,zs)],BK);q=[(s*r0,yb,.53),(s*r0,yc,.53),(s*r0,yc,zs),(s*r0,yb,zs)];b.face(q if s<0 else q[::-1],BK)
    k=74 if N1 else n;ring(b,0,zs,rm,r1,ya,k);ring(b,0,zs,r0,rm,yb,k);barrel(b,0,zs,rm,ya,yb,n);barrel(b,0,zs,r0,yb,yc,n);barrel(b,0,zs,r1,ya,yc,n,BK,False)
    # --- granite steps on three sides, mat, joints
    S=[(.54,-.586,4.31),(.39,-.89,4.73),(.275,-1.345,5.09),(.133,-1.77,5.45)]
    for i,(z,y,w) in enumerate(S):
        z0=S[i+1][0] if i<3 else 0;yb_=2.3 if i==0 else WY;b.box(-w if i else -w,w,y,WY,z0,z,'seat_granite','nb')
        if N0:b.box(-w-.02,w+.02,y-.022,WY,z-.05,z+.001,'seat_granite','n')
        if N1:
            m_=5+i
            for j in range(-m_,m_+1):
                x=(j+.5*(i%2))*2*w/(2*m_+1)
                if abs(x)<w-.2:b.box(x-.003,x+.003,y-.0235,y+(.30 if i else 1.2),z-.05,z+.0022,'y1_step','nb')
    b.box(-4.05,4.05,WY-.01,2.30,.3,.54,'seat_granite','nbs')
    if N0:b.box(-.95,.95,-.30,2.1,.54,.548,'xj_carpet','b')
    # --- long sides
    with b.at(WX,0,0,90):ar=side(b,1)
    with b.at(-WX,0,0,-90):side(b,-1)
    # --- west end: arcade under the projecting upper room, patterned brick above (from the architect's description, no photograph)
    with b.at(0,L-WY,0,180):
        ax=[(-1.5+i)*3.75 for i in range(4)];nn={2:18,1:14,0:8}.get(LV,4);op=[arch(x-1.3,x+1.3,.15,1.95,nn) for x in ax]
        b.fill([(x,0,z) for x,z in[(-WX,0),(WX,0),(WX,soff(WX)+.02),(0,soff(0)+.02),(-WX,soff(WX)+.02)]],BK,[[(x,0,z) for x,z in o] for o in op])
        for x,o in zip(ax,op):
            for i in range(len(o)):p,s=o[i],o[(i+1)%len(o)];b.face([(p[0],0,p[1]),(s[0],0,s[1]),(s[0],.4,s[1]),(p[0],.4,p[1])],BK)
            if N1:
                with b.at(0,-.022,0):ring(b,x,1.95,1.3,1.53,0,50);barrel(b,x,1.95,1.53,0,.022,nn,BK,False)
        for l,r in segs(-WX-.04,WX+.04,[(x-1.3,x+1.3) for x in ax]):b.box(l,r,-.04,0,0,.84,'seat_granite','nb')
        q=[(x,.4,z) for x,z in rect(-WX+.4,WX-.4,.15,3.5)];b.fill(q[::-1],BK,[[(x,.4,z) for x,z in o] for o in op])            # inner side of the arcade wall
        b.box(-WX,WX,-.03,0,0,.15,'seat_granite','nb');b.face([(-WX,0,.15),(WX,0,.15),(WX,3.,.15),(-WX,3.,.15)],'seat_granite')
        b.face([(-WX,3.,3.5),(WX,3.,3.5),(WX,0,3.5),(-WX,0,3.5)],'xj_soffit');rq(b,-WX,WX,.15,3.5,3.0,BK)
        for s in(-1,1):                                               # inner faces of the two side arches
            o=[(s*(WX-.4),1.6+x,z) for x,z in arch(-1.0,1.0,.15,2.2,nn)];w=[(s*(WX-.4),0,.15),(s*(WX-.4),3.,.15),(s*(WX-.4),3.,3.5),(s*(WX-.4),0,3.5)];b.fill(w if s<0 else w[::-1],BK,[o])
        if N0:
            for x in(-4.4,-2.2,2.6):b.box(x-.45,x+.45,2.95,3.0,.15,2.25,'xj_frame','nb');b.box(x-.36,x+.36,2.94,2.95,.3,2.15,'y1_steel','nb')
            for x in(.2,4.6):b.box(x-.6,x+.6,2.96,3.0,1.9,2.6,'xj_frame','n');b.box(x-.53,x+.53,2.955,2.96,1.97,2.53,'glass','n')
            for z in(3.62,):b.box(-WX-.03,WX+.03,-.03,0,z,z+.23,BK,'n')
        if N1:                                                        # headers standing proud in a diagonal grid
            for r in range(27):
                z=4.10+r*.20;m_=(soff(0)-.35-z)/SF
                w=min(WX-.5,m_)
                if w<.3:continue
                for i in range(-15,16):
                    x=(i+.5*(r%2))*.48
                    if abs(x)<w:b.box(x-.057,x+.057,-.045,0,z,z+.065,BK,'n')
    if N1:                                                            # rain pipes at the corners of the long sides
        for s in(-1,1):
            for y in(L-3.7,):
                x=s*(WX+.07);b.tube((x,y,.1),(x,y,soff(WX)-.1),.05,'y1_steel',8)
    # --- row of brick piers towards 科学馆, and the one beside the wall
    for x,y in[(-12.49-.753*i,3.4) for i in range(5)]+[(-9.2,3.0)]:
        b.box(x-.25,x+.25,y-.25,y+.25,.35,2.31,BK,'b');b.box(x-.27,x+.27,y-.27,y+.27,0,.35,'seat_granite','b')
        if N1:b.box(x-.262,x+.262,y-.262,y+.262,2.08,2.312,BK,'')
    # --- ivy as in 2024: a thick hanging relief that swallows the jambs, the corners and the roof tips; loose leaves lie on the same relief
    P=[]
    step=lambda x:next((z for z,_,w in S if abs(x)<w+.03),0)+.03 if abs(x)<5.48 else .03
    for s,xi,th in((-1,3.86,.34),(1,3.66,.62)):
        xo=WX+th;l,r=sorted((s*xi,s*xo));T_=lambda x:.27+.07*math.sin(1.3*x);tp=lambda x:soff(x)-.04
        g=relief(5+s,T_,l,r)
        with b.at(0,WY,0,0):drape(b,l,r,tp,g,step,5+s,(.10,.20) if s>0 else (.20,.08))
        for i in range(5):
            u,v=l+.03+i*(r-l-.06)/5,l+.03+(i+1)*(r-l-.06)/5;P.append((hw(u,WY),hw(v,WY),step((u+v)/2),min(tp(u),tp(v)),lambda d,z,u=u,g=g:g(u+d,z)))
        with b.at(s*WX,0,0,90*s):
            y0,y1=WY-.22,WY+4.3;l,r=sorted((s*y0,s*y1));T2=lambda x,th=th:.16+(th-.16)*max(0,1-max(0,abs(x)-1.2)/2.8);g2=relief(9+s,T2,l,r);tq=lambda x:soff(WX+T2(x))-.05-.9*max(0,(abs(x)-3.)/1.7)**1.5;bq=lambda x:.03+1.7*max(0,(abs(x)-3.2)/1.4)**2
            drape(b,l,r,tq,g2,bq,9+s,(.05,.3) if s>0 else (.3,.05))
            a_,c_=(hw(s*WX,l*s),hw(s*WX,(r-.9)*s)) if s>0 else (hw(s*WX,-(l+.9)),hw(s*WX,-r));P.append((a_,c_,.05,soff(WX+th)-.35,lambda d,z,o=l if s>0 else l+.9,g=g2:g(o+d,z)))
    if N1:signs(b)
    if N0:
        kerb(b,PX.XJ_BED,.12,.14,'seat_granite')                             # kerb of the bed at the north flank
        for x,y in PX.XJ_PITS:
            for u0,u1,v0,v1 in((-.8,.8,-.8,-.64),(-.8,.8,.64,.8),(-.8,-.64,-.64,.64),(.64,.8,-.64,.64)):b.box(x+u0,x+u1,y+v0,y+v1,-.02,.05,'seat_granite','b')
            b.box(x-.64,x+.64,y-.64,y+.64,-.02,.02,'xj_mat','bsenw')
        c=math.radians(O[2]);loc=lambda p:((p[0]-O[0])*math.cos(c)+(p[1]-O[1])*math.sin(c)-8.99,-(p[0]-O[0])*math.sin(c)+(p[1]-O[1])*math.cos(c))
        for p,q in PX.XJ_WALLS_W:                                      # low walls of grey slabs to the north-west
            p,q=loc(p),loc(q);d=math.dist(p,q)
            with b.at(p[0],p[1],0,math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))):
                b.box(0,d,-.16,.16,0,.46,'xj_slate','bt');b.box(-.03,d+.03,-.19,.19,.46,.54,'xj_slate','')
                if N1:
                    for i in range(1,int(d/.62)+1):b.box(i*.62-.006,i*.62+.006,-.163,.163,.02,.44,'y1_gjoint','tb')
    b.build();out=[]
    if N1:
        import plants
        o=plants.ivy([dict(a=p,b=q,z0=z0,z1=z,holes=[],density=.95) for p,q,z0,z,_ in P],31,{2:320000,1:260000}[LV]);o.name='ivy_xijie';prune(o,{2:.40,1:.085}[LV],.62);raise_(o,P);out.append(o)
    out.append(kexue());return out
def raise_(o,P):
    """lift the loose leaves of plants.ivy from the flat wall onto the relief of the mat"""
    import numpy as np
    n=len(o.data.vertices);v=np.empty(n*3);o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);done=np.zeros(n,bool)
    for a,c,z0,z1,g in P:
        a,c=np.array(a),np.array(c);d=np.hypot(*(c-a));t=(c-a)/d;m=np.array([t[1],-t[0]]);q=v[:,:2]-a;s=q@t;h=q@m
        for i in np.where(~done&(s>-.12)&(s<d+.12)&(h>-.2)&(h<.35)&(v[:,2]>z0-.3)&(v[:,2]<z1+.3))[0]:w=max(g(s[i],v[i,2])-.02,0);v[i,0]+=m[0]*w;v[i,1]+=m[1]*w;done[i]=1
    o.data.vertices.foreach_set('co',v.ravel());o.data.update()
def relief(seed,th,x0,x1):
    """offset of the creeper from the wall: long hanging folds, th(x) thick on average"""
    import random;R=random.Random(seed);F=[(R.uniform(1.6,3.2) if i<3 else R.uniform(5,11),R.uniform(0,6),R.uniform(-.25,.25),R.uniform(.25,.8)) for i in range(7)]
    def g(x,z):
        n=sum((abs(math.sin(.5*(f[0]*x+f[1]+f[2]*z)+.35*math.sin(z*f[3]+f[1])))**.7-.62)*(.55 if i<3 else .30) for i,f in enumerate(F));e=max(0,min(x-x0,x1-x,.4))/.4
        return max(.03,th(x)*(1+.62*n)*(.30+.70*e**.6))
    return g
def drape(b,x0,x1,top,g,bot=lambda x:.04,seed=0,edge=(.1,.1),holes=(),c=None,m='xj_ivy'):
    """mat of creeper on a wall (y=0): relief g(x,z), ragged foot and sides; closed at the edges"""
    import random;R=random.Random(seed);c=c or {2:.13,1:.18,0:.7}.get(LV,9);nx=max(1,round((x1-x0)/c));nz=max(1,round(6.2/c));rag=[R.uniform(0,.30)*(R.random()<.8) for _ in range(nx+1)] if N0 else [0]*(nx+1);w=[[R.uniform(-1,1) for _ in range(nz+1)] for _ in(0,1)];G={}
    sm=lambda q,j:(q[max(j-1,0)]+q[j]*1.5+q[min(j+1,nz)])/3.5 if N0 else 0
    def pt(i,j):
        if (i,j) in G:return G[i,j]
        x=x0+(x1-x0)*i/nx
        if i==0:x+=edge[0]*sm(w[0],j)
        if i==nx:x+=edge[1]*sm(w[1],j)
        zb=bot(min(max(x,x0),x1))+rag[i];zt=top(x);z=zb+(zt-zb)*j/nz;o=g(x,z) if N0 else .2
        if j==nz:o*=.55
        if N0 and 0<j<nz:z+=R.uniform(-.04,.04)
        G[i,j]=(x,-o,z);return G[i,j]
    keep=lambda i,j:not any(h[0]<(pt(i,j)[0]+pt(i+1,j)[0])/2<h[1] and h[2]<(pt(i,j)[2]+pt(i,j+1)[2])/2<h[3] for h in holes) if 0<=i<nx and 0<=j<nz else False
    uv=lambda p:(p[0]/3.2+seed*.37,p[2]/3.2+seed*.21);W=lambda p:(p[0],0,p[2])
    for i in range(nx):
        for j in range(nz):
            if not keep(i,j):continue
            q=[pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)];b.face(q,m,[uv(p) for p in q],N1)
            for ok,p,r in((keep(i-1,j),3,0),(keep(i+1,j),1,2),(keep(i,j-1),0,1),(keep(i,j+1),2,3)):
                if not ok:f=[W(q[p]),W(q[r]),q[r],q[p]];b.face(f,m,[uv(f[0]),uv(f[1]),(uv(q[r])[0]+.05,uv(q[r])[1]+.05),(uv(q[p])[0]+.05,uv(q[p])[1]+.05)])
def kexue():
    """creeper over the whole north wall of 科学馆 and over its eave, the green wall left of the hall in xijie_vr2024.jpg (2021 and 2019 as well); the wall itself is science.py: PLACE -43.6,-97.4,94, scale .91"""
    k=.91;b=B('ivy_kexue');b.at(-43.6,-97.4,0,94);b.at(32.4*k,0,0,90);D=10.85*k;c={2:.24,1:.32,0:1.1}.get(LV,9);h=[(x-.55,x+.55,a,e) for x in(-6.62,-4.85) for a,e in((5.2,7.45),(9.35,11.6))] if N0 else []
    g=relief(21,lambda x:.24,-D,D);drape(b,-D+.25,D+.1,lambda x:11.75,g,lambda x:2.2+.9*math.sin(1.1*x)*math.sin(.37*x+1),21,(.3,.1),h,c)
    if N0:                                                            # curtain hanging from the gutter, rolled over the tiles
        import random;R=random.Random(4);K=[R.uniform(0,1)**1.6 for _ in range(60)];hang=lambda x:11.45-1.15*sum(K[int((x+12)*q)%60]*(1-(x+12)*q%1)+K[(int((x+12)*q)+1)%60]*((x+12)*q%1) for q in(.7,2.6))/1.25
        g2=relief(22,lambda x:.20,-D,D);y=-1.06
        with b.at(0,y,0,0):drape(b,-D+.5,D+1.0,lambda x:12.62+.10*math.sin(1.9*x),g2,hang,22,(.2,.2),(),c)
        n=round(2*D/c);T=[(-D+.5+(2*D+.5)*i/n) for i in range(n+1)];z=lambda x:12.62+.10*math.sin(1.9*x)
        for p,q in zip(T,T[1:]):f=[(p,y-.10,z(p)),(q,y-.10,z(q)),(q,y+.55,z(q)+.22),(p,y+.55,z(p)+.22)];b.face(f,'xj_ivy',None,N1);f=[(p,y,z(p)-.02),(q,y,z(q)-.02),(q,y+.55,z(q)+.22),(p,y+.55,z(p)+.22)];b.face(f[::-1],'xj_ivy')
    return b.build()
def prune(o,keep,k_=1.):
    """keep a share of the leaves, scaled by k_; leaves are runs of faces with vertices of their own"""
    import bmesh,random;R=random.Random(1);bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();mx=-1;k=True;D=[]
    for f in bm.faces:
        v=[q.index for q in f.verts]
        if min(v)>mx:k=R.random()<keep and not(k_!=1 and len(v)==4 and len(f.verts[0].link_faces)==1 and all(len(e.link_faces)==1 for e in f.edges))        # single kites = the dark under-layer, not needed over the mat
        mx=max(mx,max(v))
        if not k:D.append(f)
    bmesh.ops.delete(bm,geom=D,context='FACES');seen=set()
    if k_!=1:
        for v in bm.verts:
            if v in seen or not v.link_faces:continue
            isl=[v];seen.add(v)
            for q in isl:
                for e in q.link_edges:
                    w=e.other_vert(q)
                    if w not in seen:seen.add(w);isl.append(w)
            if len(isl)>24:continue                                   # stems
            c=sum((q.co for q in isl),v.co*0)/len(isl)
            for q in isl:q.co=c+(q.co-c)*k_
    bm.to_mesh(o.data);bm.free()
def kerb(b,poly,w,h,m,cap=0):
    """stone edge round a bed, inside its outline (counter-clockwise or not), top at h"""
    A=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(poly,poly[1:]+poly[:1]));P=poly if A>0 else poly[::-1]
    b.sweep(P,[(0,0),(0,h),(-w,h),(-w,0)] if not cap else [(-.03,0),(-.03,h-cap),(0,h-cap),(0,h),(-w,h),(-w,0)],m,True)
def signs(b):
    """blue toilet sign and camera pole in front of the hall (2024)"""
    def at(wx,wy):
        a=math.radians(O[2]);x,y=wx-O[0],wy-O[1];return x*math.cos(a)+y*math.sin(a)-8.99,-x*math.sin(a)+y*math.cos(a)
    x,y=at(-29.0,-60.1);b.lathe([(0,0),(.22,0),(.20,.05),(.04,.10),(.03,.12),(.03,1.02)],'y1_steel',12,x,y);b.box(x-.36,x+.36,y-.03,y+.03,1.02,1.50,'xj_blue','');text(b,'公共卫生间',KAI,.1,x,1.36,y-.032,'xj_white',0,1,.52,.10,0);text(b,'PUBLIC TOILET',KAI,.05,x,1.24,y-.032,'xj_white',0,1,.42,.045,0)
    for s in(-1,1):b.box(x+s*.09-.05,x+s*.09+.05,y-.032,y-.03,1.07,1.19,'xj_white','n')
    x,y=at(-31.8,-42.1);b.tube((x,y,0),(x,y,4.3),.075,'y1_steel',10);b.tube((x,y,4.15),(x-1.2,y,4.15),.035,'y1_steel',8);b.box(x-.32,x+.32,y-.14,y+.14,2.75,3.35,'y1_steel','');b.lathe([(0,3.93),(.07,3.95),(.09,4.02),(.09,4.12),(0,4.12)],'globe',10,x-1.15,y)
    x,y=-1.24,1.62                                                    # stand beside the door: teaching rooms, no visits
    b.box(x-.13,x+.13,y-.10,y+.10,.54,.56,'xj_gold','b');b.lathe([(.011,.56),(.011,1.50)],'xj_gold',6,x,y);b.box(x-.23,x+.23,y-.02,y+.02,1.50,1.87,'xj_gold','');b.box(x-.21,x+.21,y-.024,y-.02,1.52,1.85,'xj_red','n')
    for q,z in(('教学场所',1.755),('谢绝参观',1.615)):text(b,q,KAI,.09,x,z,y-.025,'xj_white',0,1,.36,.10,0)
    x,y=-7.62,-1.5                                                    # folding board: no parking
    for s in(-1,1):
        for d,o in((s,.02),(-s,.008)):b.fill([(x-.23,y+s*o,.66),(x+.23,y+s*o,.66),(x+.23,y+s*(o+.18),0),(x-.23,y+s*(o+.18),0)][::d],'xj_white')      # both sides of both boards
    f=lambda u,z:(x+u,y-.0235-.18*(.66-z)/.66,z);R0=[f(.095*math.cos(2*math.pi*k/16),.47+.095*math.sin(2*math.pi*k/16)) for k in range(16)];R1=[f(.070*math.cos(2*math.pi*k/16),.47+.070*math.sin(2*math.pi*k/16)) for k in range(16)]
    for k in range(16):j=(k+1)%16;b.face([R1[k],R0[k],R0[j],R1[j]],'flagred')
    b.face([f(-.06,.52),f(-.045,.535),f(.06,.42),f(.045,.405)][::-1],'flagred')
    for u0,u1,z0,z1 in((-.03,-.012,.42,.525),(-.012,.03,.507,.525),(.014,.03,.475,.507),(-.012,.03,.465,.482),(-.12,.12,.27,.32)):b.face([f(u0,z0),f(u1,z0),f(u1,z1),f(u0,z1)],'ink')
    x,y=-7.9,-5.9;b.box(x-.17,x+.17,y-.17,y+.17,0,.03,'ink','b');Z=[.03+.075*i for i in range(8)];rr=lambda z:.125-.165*(z-.03)          # striped cone
    for i,(p,q) in enumerate(zip(Z,Z[1:])):b.lathe([(rr(p),p),(rr(q),q)]+([(0,q+.001)] if i==6 else []),'yellow' if i%2 else 'ink',10,x,y)
# ------------------------------------------------------------------ 第一教学楼
def teach1():
    T=importlib.import_module('teach');b=B('teach1');b.at(-19.31,-278.68,0,92.47);OV=1.2;A=(OV,59.57-OV,OV,15.98-OV);P=1.68;m='y1_wall';zs,zt=13.05,13.46;S_=T.sides(*A)
    F=[(1.706,4.335),(5.849,8.567),(10.21,12.874)];STR=(4.863,9.222);R=.48;import random;rnd=random.Random(3)
    def win(x,w,f,cols,cut=0):
        """timber-coloured window deep in its reveal; cols = widths of the lights"""
        z0,z1=F[f];z1-=cut;x0,x1=x-w/2,x+w/2;bot=z0 if f==0 else STR[f-1]+.31;fr='y1_frame'
        if not N0:b.face([(x0,-.01,z0),(x1,-.01,z0),(x1,-.01,z1),(x0,-.01,z1)],'y1_glass');return
        for q in([(x1,0,z0),(x1,0,z1),(x1,R,z1),(x1,R,z0)],[(x1,0,z1),(x0,0,z1),(x0,R,z1),(x1,R,z1)],[(x0,0,z1),(x0,0,z0),(x0,R,z0),(x0,R,z1)]):b.face(q,m)
        b.face([(x0,.05 if f else 0,z0),(x1,.05 if f else 0,z0),(x1,R,z0+.02),(x0,R,z0+.02)],m)
        if f:                                                         # shallow apron under the sill
            b.face([(x0,.05,bot),(x1,.05,bot),(x1,.05,z0),(x0,.05,z0)],m);b.face([(x0,0,bot),(x1,0,bot),(x1,.05,bot),(x0,.05,bot)],m)
            for s,xx in((1,x0),(-1,x1)):q=[(xx,0,z0),(xx,0,bot),(xx,.05,bot),(xx,.05,z0)];b.face(q if s>0 else q[::-1],m)
        H=z1-z0;tr=(.5,) if f==0 else (.435,.87);zz=[z0]+[z1-H*t for t in tr[::-1]]+[z1];X=[x0]
        for c in cols:X.append(X[-1]+w*c/sum(cols))
        y=R-.07;fw=.06;cu=rnd.random()<.72 and N1;cs=rnd.randrange(len(cols))
        for i in range(len(cols)):b.face([(X[i],R-.02,z0),(X[i+1],R-.02,z0),(X[i+1],R-.02,z1),(X[i],R-.02,z1)],'y1_curt' if cu and i==cs else 'y1_glass')
        for i,xx in enumerate(X):
            l,r=(xx,xx+fw) if i==0 else (xx-fw,xx) if i==len(X)-1 else (xx-.032,xx+.032);b.box(l,r,y,R-.02,z0,z1,fr,'nbt')
        for i,z in enumerate(zz):
            l,r=(z,z+fw) if i==0 else (z-fw,z) if i==len(zz)-1 else (z-.032,z+.032);b.box(x0+fw,x1-fw,y+.004,R-.02,l,r,fr,'new')
        if LV>1:
            for i in range(len(cols)):b.box(X[i]+.05,X[i]+.075,y+.012,R-.02,z0+.06,z1-.06,fr,'nbt')
    def lines(zz,a,c,cuts,h,mm,y=-.004,base=0):
        for z in zz:
            for l,r in segs(a,c,[(o[0],o[1]) for o in cuts if o[2]-.01<z<o[3]+.01]):b.face([(l,y,z-h/2),(r,y,z-h/2),(r,y,z+h/2),(l,y,z+h/2)],mm)
    def front(k,ax,ends=False,doors=(),big=()):
        """ax: axes of the bays; doors: axes without a ground-floor window; ends: raised door in the middle"""
        at,a,c=S_[k];cuts=[]
        with b.at(*at):
            holes=[];W=[]
            for x in ax:
                for f in range(3):
                    mid=ends and abs(x-(a+c)/2)<.1
                    if f==0 and (mid or any(abs(x-d)<.1 for d in doors)):continue
                    w=2.5 if mid else 1.82;W.append((x,w,f,(.75,1.15,1.15,.75) if mid else (1,1,1) if f or ends else (1,1.25,1)))
                    z0,z1=F[f];bot=z0 if f==0 else STR[f-1]+.31;holes.append(rect(x-w/2,x+w/2,bot,z1))
            if ends:x=(a+c)/2;holes.append(rect(x-.92,x+.92,P,3.55))
            for d in doors:holes.append(rect(d-1.1,d+1.1,P,4.42))
            cuts=[(o[0][0],o[1][0],o[0][1],o[2][1]) for o in holes]
            b.fill([(x,0,z) for x,z in rect(a,c,P,zs)],m,[[(x,0,z) for x,z in o] for o in holes] if N0 else [])
            for w in W:win(*w)
            # plinth of large pale granite blocks
            pc=[(d-1.1,d+1.1) for d in doors];pl=segs(a-.05,c+.05,pc)
            for l,r in pl:b.box(l,r,-.05,0,0,P,'y1_gran','nb')
            if N0:
                for z in STR:b.box(a-.035,c+.035,-.035,0,z,z+.05,m,'n');b.box(a-.02,c+.02,-.02,0,z-.03,z,'y1_line','n')
                b.box(a-.03,c+.03,-.03,0,zs-.13,zs,m,'nt')
            if N1:
                lines([P+.78*i for i in(1,2,3)]+[STR[0]+.05+.80*i for i in(1,2,3,4)]+[STR[1]+.05+.80*i for i in(1,2,3,4)],a,c,cuts,.014,'y1_joint')
                for x in(a+1.0,c-1.0):b.box(x-.02,x+.02,-.006,-.002,P,zs-.13,'y1_joint','nbt')
                for z in(.38,1.06):
                    for l,r in pl:b.box(l,r,-.0535,-.049,z-.008,z+.008,'y1_gjoint','n')
                for j,(z0,z1) in enumerate(((0,.38),(.38,1.06),(1.06,P))):
                    n=round((c-a)/1.18)
                    for i in range(n+1):
                        x=a+(c-a)*(i+.5*(j%2))/n
                        if any(l+.05<x<r-.05 for l,r in pl):b.box(x-.007,x+.007,-.0535,-.049,z0,z1,'y1_gjoint','nbt')
        return at,a,c
    c0=(A[0]+A[1])/2;ax=[c0+3.998*(i-6.5) for i in range(14)]
    # --- long east front with the entrance: bays 7 and 8 are tall glazed doors behind three low steps
    at,a,c=front('f',ax,doors=(ax[6],ax[7]))
    with b.at(*at):
        fl=.45
        for d in(ax[6],ax[7]):
            x0,x1=d-1.1,d+1.1
            for q in([(x1,0,fl),(x1,0,4.42),(x1,.55,4.42),(x1,.55,fl)],[(x1,0,4.42),(x0,0,4.42),(x0,.55,4.42),(x1,.55,4.42)],[(x0,0,4.42),(x0,0,fl),(x0,.55,fl),(x0,.55,4.42)]):b.face(q,m)
            for s,xx in((-1,x0),(1,x1)):l,r=sorted((xx,xx-s*.03));b.box(l,r,-.05,.55,0,P,'y1_gran','nb')
            b.face([(x0,.53,fl),(x1,.53,fl),(x1,.53,4.42),(x0,.53,4.42)],'y1_glass')
            if not N0:b.face([(x0,-.01,P),(x1,-.01,P),(x1,-.01,4.42),(x0,-.01,4.42)],'y1_glass')
            if N0:
                f='y1_frame'
                for l,r in((x0+.03,x0+.11),(x1-.11,x1-.03),(d-.05,d+.05),(d-.80,d-.73),(d+.73,d+.80)):b.box(l,r,.46,.53,fl,4.36,f,'nb')
                for l,r in((4.32,4.42),(3.62,3.72),(3.30,3.38),(fl,fl+.12)):b.box(x0+.03,x1-.03,.465,.53,l,r,f,'n')
                for s in(-1,1):b.box(d+s*.39-.34,d+s*.39+.34,.522,.53,1.62,1.78,'xj_purple','n');b.box(d+s*.035-.012,d+s*.035+.012,.42,.44,1.3,1.9,'steel','');[b.box(d+s*.035-.01,d+s*.035+.01,.43,.462,z,z+.02,'steel','n') for z in(1.33,1.85)]
                if N1:
                    for s in(-1,1):slogan(b,d+s*.39,1.70,.521,.56)
        x=c0;b.box(x-4.95,x+4.95,-1.35,0,4.64,4.80,m,'n');b.box(x-5.0,x+5.0,-1.40,0,4.80,4.88,'y1_corner','n')
        b.box(x-3.4,x+3.4,-1.5,.56,0,fl,'y1_step','nb')
        if N0:
            for i in(1,2):b.box(x-3.4,x+3.4,-1.5-.34*i,-1.5-.34*(i-1),0,fl-.15*i,'y1_step','nb')
            for s in(-1,1):
                l,r=sorted((x+s*3.4,x+s*4.9));b.box(l,r,-2.3,-.05,0,.50,'seat_granitepink','nb');b.box(l-.03,r+.03,-2.33,-.05,.50,.60,'seat_granitepink','nb')
                T.wall_lamp(b,x+s*4.15,3.05)
            b.box(x-4.70,x-3.78,-.05,0,2.02,2.74,'y1_board','n')
            b.box(x+3.45,x+4.0,-.05,0,1.75,2.55,'xj_white','n')
            if N1:b.box(x+3.5,x+3.95,-.054,-.05,2.36,2.5,'xj_blue','n')
        if N1:                                                        # blue parking board among the bicycles [V]
            b.tube((x+7.0,-2.2,0),(x+7.0,-2.2,.55),.025,'y1_steel',6);b.box(x+6.73,x+7.27,-2.22,-2.18,.52,1.32,'xj_blue','');text(b,'P',KAI,.34,x+7.0,.98,-2.222,'xj_white',0,1,.30,.36,0)
        if N1:                                                        # steel rails for bicycles before the plinth
            for i in range(9):
                for z0,x_ in((0,x+5.2+i*1.0),):b.tube((x_,-.9,0),(x_,-.9,.80),.02,'y1_steel',6);b.tube((x_+.55,-.9,0),(x_+.55,-.9,.80),.02,'y1_steel',6);b.tube((x_,-.9,.80),(x_+.55,-.9,.80),.02,'y1_steel',6)
    # --- both ends: raised door behind a double flight
    for k in'lr':
        at,a,c=S_[k];xc=(a+c)/2;front(k,[xc-4.31,xc,xc+4.31],True)
        with b.at(*at):
            x0,x1=xc-.92,xc+.92;r=.45;f='y1_door';b.face([(x0,r,P-.13),(x1,r,P-.13),(x1,r,3.55),(x0,r,3.55)],f)
            if N0:
                for q in([(x1,0,P-.13),(x1,0,3.55),(x1,r,3.55),(x1,r,P-.13)],[(x1,0,3.55),(x0,0,3.55),(x0,r,3.55),(x1,r,3.55)],[(x0,0,3.55),(x0,0,P-.13),(x0,r,P-.13),(x0,r,3.55)]):b.face(q,m)
                for l,q in((x0,x0+.09),(x1-.09,x1)):b.box(l,q,r-.09,r,P-.13,3.55,f,'nb')
                b.box(x0+.09,x1-.09,r-.09,r,3.46,3.55,f,'new')
                for s in(-1,1):
                    l,q=sorted((xc+s*.012,xc+s*.82));b.box(l,q,r-.04,r,P-.13,3.46,f,'nbt');w=(l+q)/2
                    b.box(w-.21,w+.21,r-.052,r-.04,2.78,3.24,'y1_frame','n');b.box(w-.15,w+.15,r-.056,r-.052,2.84,3.18,'y1_curt','n');b.box(w-.27,w+.27,r-.05,r-.04,1.75,2.55,'y1_frame','n');b.box(xc+s*.10-.02,xc+s*.10+.02,r-.075,r-.038,2.4,2.66,'steel','n')
                    T.wall_lamp(b,xc+s*1.32,3.42)
            # perron: landing, two flights of ten risers, granite blocks, parapet of washed concrete
            Lz=1.554;w=1.22;D_=1.75;t=.335;kz=Lz/10;g='y1_step';b.box(xc-w,xc+w,-D_,0,0,Lz,g,'nb')
            for s in(-1,1):
                for i in range(1,10):l,q=sorted((xc+s*(w+t*(i-1)),xc+s*(w+t*i)));b.box(l,q,-D_,0,0,Lz-kz*i,g,'nb'+('w' if s>0 else 'e'))
            y=-D_-.05;e=w+t*10;q=[(xc-e+.3,0),(xc+e-.3,0),(xc+w,Lz-.32),(xc-w,Lz-.32)];b.xz(q,y,-D_+.02,'y1_gran')
            b.xz([(xc-e,0),(xc-e+.3,0),(xc-w,Lz-.32),(xc+w,Lz-.32),(xc+e-.3,0),(xc+e,0),(xc+w,Lz),(xc-w,Lz)],y-.03,-D_+.03,'y1_perron')
            if N1:
                for z,h in((.62,.0),):
                    v=w+(e-.3-w)*(1-z/(Lz-.32));b.box(xc-v,xc+v,y-.004,y,z-.007,z+.007,'y1_gjoint','n')
                for j,(z0,z1) in enumerate(((0,.62),(.62,Lz-.32))):
                    v=w+(e-.3-w)*(1-z1/(Lz-.32));n=int(v/.8)+1
                    for i in range(-n,n+1):
                        x=xc+(i+.5*(j%2))*.80
                        if abs(x-xc)<v:b.box(x-.007,x+.007,y-.004,y,z0,z1,'y1_gjoint','n')
            if N0:
                yr=-D_+.02;T.slabrail(b,(xc-w,yr,Lz),(xc+w,yr,Lz),m='y1_perron',n=2)
                for s in(-1,1):T.slabrail(b,(xc+s*w,yr,Lz),(xc+s*(w+3.36),yr,.02),m='y1_perron',n=3)
            if N1 and k=='l':b.tube((a+.95,-.07,.1),(a+.95,-.07,zs-.05),.055,'y1_corner',8)
    # --- west front; the annex covers most of it
    front('k',[-x for x in ax])
    if N0:eave1(b,*A,OV,zs,12.72,zt)
    else:b.box(A[0]-OV,A[1]+OV,A[2]-OV,A[3]+OV,12.72,zt,'y1_fascia','t')
    hiproof(b,A[0]-OV,A[1]+OV,A[2]-OV,A[3]+OV,zt,.5)
    if N0:
        kerb(b,PX.Y1_PLANTER,.30,.44,'y1_gran')
        for q in PX.Y1_BEDS:kerb(b,q,.36,.42,'seat_granite',.09)                # raised lawns before the east front
    # annex: three storeys (its strings run on from the house in yijiao_n.jpeg), flat roof under the eave (satellite); windows not photographed
    x0,x1,y0,y1=13.57,44.07,A[3]-.02,A[3]+4.21;S2=T.sides(x0,x1,y0,y1);top=12.60
    b.sweep([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[(.05,0),(.05,P),(0,P)],'y1_gran',True);b.face([(x0,y0,top-.02),(x1,y0,top-.02),(x1,y1,top-.02),(x0,y1,top-.02)],'yf_conc')
    for k in'rkl':
        at,a,c=S2[k];q=[a+(c-a)*(i+.5)/8 for i in range(8)] if k=='k' else []
        with b.at(*at):
            H=[rect(x-.91,x+.91,F[f][0] if f==0 else STR[f-1]+.31,F[f][1]-(.6 if f==2 else 0)) for x in q for f in range(3)];b.fill([(x,0,z) for x,z in rect(a,c,P,top)],m,[[(x,0,z) for x,z in o] for o in H] if N0 else [])
            for x in q:
                for f in range(3):win(x,1.82,f,(1,1,1),.6 if f==2 else 0)
            b.box(a,c,-.05,.2,top,top+.08,'y1_corner','' if N0 else 'b')
            if N0:
                for z in STR:b.box(a-.035,c+.035,-.035,0,z,z+.05,m,'n');b.box(a-.02,c+.02,-.02,0,z-.03,z,'y1_line','n')
    if N0:
        with b.at(x1,0,0,90):b.box(y1-1.9,y1-.5,-1.0,-.05,.25,1.95,'xj_white','');b.box(y1-1.95,y1-.45,-1.05,-.05,0,.25,'y1_step','b')
        # iron fence at the north-west corner, grey garden wall at the south-west one
        X=A[1]
        for i in range(20):y=A[3]+.12+i*.12;b.box(X-.009,X+.009,y-.009,y+.009,.08,1.72+(.0 if i%2 else .06),'iron','b')
        for z in(.12,.75,1.55):b.box(X-.015,X+.015,A[3]+.06,A[3]+2.45,z,z+.035,'iron','')
        for y in(A[3]+.9,A[3]+2.45):b.box(X-.04,X+.04,y-.04,y+.04,0,1.85,'iron','b')
        b.box(A[0]+2.5,A[0]+2.75,A[3],A[3]+4.2,0,2.3,'y1_step','b');b.box(A[0]+2.45,A[0]+2.8,A[3],A[3]+4.2,2.3,2.4,'seat_granite','')
    return b.build()
def eave1(b,x0,x1,y0,y1,ov,zs,zb,zt):
    """plain pale soffit behind a high dark-red board that hangs below it; no rafters (yijiao_n, yijiao_site, tb01)"""
    X0,X1,Y0,Y1=x0-ov,x1+ov,y0-ov,y1+ov
    for a,c,d,e in((X0,X1,Y0,y0),(X0,X1,y1,Y1),(X0,x0,y0,y1),(x1,X1,y0,y1)):b.face([(a,e,zs),(c,e,zs),(c,d,zs),(a,d,zs)],'y1_soffit')
    b.sweep([(X0+.04,Y0+.04),(X1-.04,Y0+.04),(X1-.04,Y1-.04),(X0+.04,Y1-.04)],[(-.05,zs+.02),(-.05,zb),(.0,zb),(.04,zt-.01),(-.45,zt-.01)],'y1_fascia',True)
def hiproof(b,x0,x1,y0,y1,z,tan):
    T=importlib.import_module('teach')
    if N1:return T.hiproof(b,x0,x1,y0,y1,z,tan)
    run=(y1-y0)/2;cl=.8 if N0 else 4
    for k,(at,a,c) in T.sides(x0,x1,y0,y1).items():
        with b.at(*at):slope(b,a,c,run,z,tan,1,1,0,cl=cl)
    if N0:
        H=z+run*tan+.03;ym=(y0+y1)/2;p,q=(x0+run,ym,H),(x1-run,ym,H);ridgeline(b,p,q,.14,2.,posts=False)
        for c,t in(((x0,y0),p),((x0,y1),p),((x1,y0),q),((x1,y1),q)):ridgeline(b,(*c,z+.05),(t[0],t[1],H+.02),.12,2.,posts=False)
def build():return [*lecture(),teach1()]
