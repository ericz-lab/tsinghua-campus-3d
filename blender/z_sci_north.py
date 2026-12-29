"""Zone "sci_north": 化学馆 (1933), 何添楼, 新化学馆, 生物医学馆 A/B, 观畴园, 平斋 善斋 明斋, 十四-十八宿舍 and the laboratory / plant sheds west of them.
Walls are written edge by edge: wl() cuts openings into one wall plane, fac() lays storeys and bays out. Brick textures sn_* are made by `python blender/z_sci_north.py tex` (numpy + PIL)."""
import sys,os
if __name__=='__main__' and 'tex' in sys.argv:
    import numpy as np
    from PIL import Image,ImageFilter
    T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex');N=1024;ONLY=sys.argv[sys.argv.index('tex')+1:]
    hx=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
    def noise(r,k,n=N):
        a=np.zeros((n,n));w=1
        for o in range(4):
            q=k*2**o;g=r.random((q,q));g=np.pad(g,1,mode='wrap');im=Image.fromarray((g*255).astype('uint8')).resize((int(n*(q+2)/q),)*2,3);d=int(n/q);a+=w*np.asarray(im,float)[d:d+n,d:d+n]/255;w*=.55
        return (a-a.min())/(a.max()-a.min())
    def save(name,c,h,rough):
        gx=(np.roll(h,-1,1)-np.roll(h,1,1));gy=(np.roll(h,-1,0)-np.roll(h,1,0));n=np.dstack([-gx*2.6,gy*2.6,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
        Image.fromarray(np.clip(c,0,255).astype('uint8')).save(f'{T}/{name}_c.jpg',quality=88);Image.fromarray(((n*.5+.5)*255).astype('uint8')).save(f'{T}/{name}_n.png');Image.fromarray(np.clip(rough*255,0,255).astype('uint8')).save(f'{T}/{name}_r.jpg',quality=85);print(name,c.mean((0,1)).round())
    def brick(name,pal,mort,seed,nx=8,ny=32,j=.011,var=9,head=0,stack=0,wear=.0,flat=.1):
        """nx stretchers and ny courses in 2 m; pal [(hex,weight)]"""
        if ONLY and name not in ONLY:return
        r=np.random.default_rng(seed);y,x=np.mgrid[0:N,0:N]/N*2;ch=2/ny;cw=2/nx;row=(y/ch).astype(int);sh=0 if stack else (row%2)*.5
        u=(x/cw+sh);col=np.floor(u).astype(int)%nx;fu=u-np.floor(u);fv=y/ch-row
        if head: # every second course headers (English/Flemish mix of the 1930s walls)
            hd=(row%2==1);u2=x/(cw/2)+.25;col=np.where(hd,np.floor(u2).astype(int)%(2*nx)+100,col);fu=np.where(hd,u2-np.floor(u2),fu);wd=np.where(hd,cw/2,cw)
        else:wd=cw
        d=np.minimum(np.minimum(fu,1-fu)*wd,np.minimum(fv,1-fv)*ch);e=noise(r,24)*.004;m=np.clip((d+e-.002-j/2)/.004,0,1)
        P=np.array([hx(h) for h,_ in pal]);w=np.array([w for _,w in pal],float);k=r.choice(len(P),(ny,200+nx*2),p=w/w.sum());v=r.normal(0,var,(ny,200+nx*2));C=P[k[row,col]]+v[row,col][...,None]*[1,.8,.7]
        big=noise(r,3)[...,None];fine=noise(r,96)[...,None];C=C*(.90+.2*big)*(.90+.2*fine)
        if wear:s=(noise(r,14)>.66)[...,None]*wear;C=C*(1-s)+hx('d8c4b4')*s
        M=hx(mort)*(.9+.2*fine);c=M*(1-m[...,None])+C*m[...,None];save(name,c,m*1.0+noise(r,128)*flat*2,.80+.12*noise(r,40)+.05*(1-m))
    brick('sn_pink',[('c08064',5),('b8745a',4),('c98f74',3),('ad6750',2),('9a5a48',1)],'b7a797',1,var=7,wear=.16)
    brick('sn_buff',[('c39a78',4),('bb8464',4),('cba888',3),('b0694c',2),('a98a70',2)],'b9aea0',2,var=7,wear=.12)
    brick('sn_red',[('ae6549',5),('a75f45',4),('b87054',4),('9c553e',2)],'7f6256',3,ny=36,j=.007,var=5)
    brick('sn_red2',[('b26549',5),('aa5e43',4),('bb7052',4),('a1573d',2)],'846454',13,ny=36,j=.006,var=4)
    brick('sn_tile',[('9f9484',5),('978c7c',4),('a99e8e',4),('8c8172',2)],'5f574c',21,nx=9,ny=10,j=.014,var=5,flat=.2)
    brick('sn_tan',[('b27a58',5),('aa7050',4),('bc8663',3),('a0664a',2)],'6f625a',4,ny=30,j=.012,var=6)
    brick('sn_brn',[('8f6450',4),('855a48',3),('9b705a',3),('74503f',2),('a37c68',1)],'8a7c70',5,var=6,wear=.08)
    brick('sn_vert',[('b07159',5),('a76850',4),('ba7e65',3),('9d5f49',2)],'8a6152',6,nx=24,ny=8,j=.007,var=7,stack=1) # 80 x 250 mm tiles on end
    brick('d_buff',[('b98f68',5),('b0855e',4),('c49c76',3),('a5785a',2),('9a6f55',1)],'a8957c',31,var=7,wear=.08) # 1-4 hao lou
    brick('d_buffp',[('b98a70',5),('b08066',4),('c49a82',3),('a57460',2),('976a58',1)],'ab9a8a',32,var=7,wear=.08)
    brick('d_greyb',[('83847f',5),('797b78',4),('8f8f89',3),('6c6f6e',3),('999891',1)],'908d85',33,ny=30,j=.012,var=6,wear=.05) # 苏世民书院
    if ONLY:sys.exit()
    # herringbone panels under the windows of 平斋: chevron courses
    r=np.random.default_rng(7);y,x=np.mgrid[0:N,0:N]/N*2;p=.5;t=np.abs((x/p)%1-.5)*p;yy=y+t*.9;ch=2/30;row=np.floor(yy/ch).astype(int)%30;fv=yy/ch-np.floor(yy/ch);a=np.floor(x/(p/2)).astype(int);fx=(x/(p/2))%1;d=np.minimum(np.minimum(fv,1-fv)*ch,np.minimum(fx,1-fx)*p/2+.004);m=np.clip((d-.005)/.004,0,1);C=np.array([hx(h) for h in('b06a50','bb775b','a7614a','c4856a')])[r.integers(0,4,(30,9))[row,a%9]]
    c=hx('a8968a')*(1-m[...,None])+C*m[...,None]*(.9+.2*noise(r,90)[...,None]);save('sn_zig',c,m,np.full((N,N),.85))
    sys.exit()
from zkit import *
import glob as _g
_l=lambda h:tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(1,3,5)))
SIZE.update(sn_pink=2,sn_buff=2,sn_red=2,sn_red2=2,sn_tile=2.2,sn_tan=2,sn_brn=2,sn_vert=2,sn_zig=2)
PLAIN.update(sn_stone=(_l('#BDAF98'),.85,0),sn_stoned=(_l('#A4977F'),.88,0),sn_wash=(_l('#A3A19A'),.88,0),sn_washd=(_l('#8D8B84'),.9,0),sn_plq=(_l('#DAD8D2'),.6,0),sn_white=(_l('#DEDCD5'),.6,0),sn_cop=(_l('#D8D3C6'),.75,0),sn_conc=(_l('#BEB8AC'),.85,0),
  sn_fr=((.055,.022,.018),.45,0),sn_frk=((.020,.021,.023),.4,.3),sn_frg=((.09,.095,.10),.4,.4),sn_door=((.040,.017,.018),.4,0),sn_ming=(_l('#ABA297'),.88,0),sn_mingl=(_l('#B8AFA4'),.88,0),sn_gl1=((.045,.065,.075),.05,0),sn_gl2=((.13,.17,.20),.08,0),sn_gls=((.22,.29,.34),.10,0),sn_curt=((.36,.37,.35),.5,0),
  sn_louv=((.055,.058,.06),.5,.3),sn_brass=((.50,.36,.12),.3,.75),sn_bsteel=((.10,.11,.13),.3,.6),sn_ivy1=((.045,.105,.018),.7,0),sn_ivy2=((.075,.155,.028),.7,0),sn_ivy3=((.022,.052,.012),.85,0),sn_red_roof=(_l('#A4654C'),.7,.05),sn_red_roofd=(_l('#935842'),.7,.05),
  sn_gran=(_l('#A09C94'),.8,0),sn_grand=(_l('#8C8881'),.85,0),sn_roof=(_l('#77746B'),.92,0),sn_roofd=(_l('#5C5B56'),.92,0),sn_roofl=(_l('#B3AC9D'),.9,0),sn_patch=(_l('#8B867A'),.8,0),sn_bronze=((.16,.12,.055),.4,.6),sn_duct=((.55,.57,.58),.35,.6),sn_terr=(_l('#C9B79B'),.85,0),sn_mem=(_l('#C9C6BE'),.6,0),sn_joint=((.17,.15,.13),.9,0),sn_sky=((.30,.36,.40),.12,.1))
_ft=lambda *n:next((p for k in n for p in _g.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/'+k)),'/System/Library/Fonts/Supplemental/Songti.ttc')
KT,WB,XK=_ft('BiauKai.ttc','Kaiti.ttc'),_ft('WeibeiTC-Bold.otf','WeibeiSC-Bold.otf'),_ft('Xingkai.ttc')
GL=(('glass',5),('sn_gl1',4),('sn_gl2',1),('sn_curt',1))
# ------------------------------------------------------------------ walls: x along the wall, -y outside
def sty(**k):
    """cv/rh: main bars (fractions), ex: thin bars (kind,t,u0,u1), sill/lint materials, sold: soldier course of the wall brick above the opening, ac: chance of a split unit"""
    d=dict(cv=(.5,),rh=(.68,),ex=(),fr='sn_fr',fw=.055,bar=.045,rev=.18,sill='sn_stone',lint=None,sold=0,ac=0,g=GL,sh=.10,so=.07);d.update(k);return d
STEEL=dict(cv=(),rh=(.655,),ex=(('v',.25,0,1),('v',.75,0,1),('v',.5,.655,1),('h',.165,0,1),('h',.33,0,1),('h',.495,0,1),('h',.83,0,1),('V',.5,0,.655)))   # 1930s steel casement: 4 x 4 panes under a 4 x 2 transom
def pick(rng,g):
    t=rng.random()*sum(w for _,w in g)
    for n,w in g:
        t-=w
        if t<=0:return n
    return g[0][0]
def Q(b,x0,x1,z0,z1,y,m,uv=None):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m,uv)
def pn(b,x0,x1,z0,z1,y,S,lv,rng):
    f=S['fw'];fm=S['fr'];G=pick(rng,S['g'])
    if lv<0:Q(b,x0,x1,z0,z1,y,G);return
    a,c,e,g=x0+f,x1-f,z0+f,z1-f;d=.05 if lv>1 else 0;o=[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)];i=[(a,y,e),(c,y,e),(c,y,g),(a,y,g)]
    for k in range(4):b.face([o[k],o[(k+1)%4],i[(k+1)%4],i[k]],fm)
    if lv>1:
        for k in range(4):p,q=i[k],i[(k+1)%4];b.face([p,q,(q[0],y+d,q[2]),(p[0],y+d,p[2])],fm)
    Q(b,a,c,e,g,y+d,G);h=S['bar']/2
    B_=[('V',t,0,1) for t in S['cv']]+[('H',t,0,1) for t in S['rh']]+(list(S['ex']) if lv>0 else [e_ for e_ in S['ex'] if e_[0] in 'VH'])
    for k,t,u,v in B_:
        w=h if k in 'VH' else h*.42
        q=(a+(c-a)*t-w,a+(c-a)*t+w,e+(g-e)*u,e+(g-e)*v) if k in 'Vv' else (a+(c-a)*u,a+(c-a)*v,e+(g-e)*t-w,e+(g-e)*t+w);s=dict(V=.004,H=.009,v=.018,h=.022)[k]
        if lv>1:b.box(q[0],q[1],y+s,y+d,q[2],q[3],fm,'nbt' if k in 'Vv' else 'nwe')
        else:Q(b,q[0],q[1],q[2],q[3],y+(d if lv>1 else .012)-.012+s*.4-(0 if lv>1 else .014),fm)
def pnb(b,x0,x1,z0,z1,y,d,S,lv,rng):
    """pane standing d proud of the wall behind it, edges closed"""
    pn(b,x0,x1,z0,z1,y,S,lv,rng);fm=S['fr']
    if lv<0:return
    b.face([(x0,y+d,z0),(x0,y,z0),(x0,y,z1),(x0,y+d,z1)],fm);b.face([(x1,y,z0),(x1,y+d,z0),(x1,y+d,z1),(x1,y,z1)],fm);b.face([(x0,y,z1),(x1,y,z1),(x1,y+d,z1),(x0,y+d,z1)],fm);b.face([(x1,y,z0),(x0,y,z0),(x0,y+d,z0),(x1,y+d,z0)],fm)
def wl(b,xa,xb,z0,z1,m,ops=(),lv=LV,rng=random,y=0):
    """wall plane with openings (x0,x1,z0,z1,style | None for a bare hole)"""
    if y:b=b.at(0,y);wl(b,xa,xb,z0,z1,m,ops,lv,rng);b.pop();return
    if lv<0:
        for o in ops:
            if o[4]:pn(b,o[0],o[1],o[2],o[3],-.035,o[4],-1,rng)
        H=[o for o in ops if o[4] is None]
    else:H=ops
    xs=sorted({xa,xb}|{o[k] for o in H for k in(0,1)});runs=[]
    for a,c in zip(xs,xs[1:]):
        if c-a<1e-4 or a<xa-1e-6 or c>xb+1e-6:continue
        k=tuple(sorted({(o[2],o[3]) for o in H if o[0]<(a+c)/2<o[1]}))
        if runs and runs[-1][2]==k:runs[-1][1]=c
        else:runs.append([a,c,k])
    for a,c,k in runs:
        z=z0
        for e,g in k:
            if e>z+1e-4:Q(b,a,c,z,e,0,m)
            z=max(z,g)
        if z<z1-1e-4:Q(b,a,c,z,z1,0,m)
    if lv<0:return
    for x0,x1,e,g,S in ops:
        if S is None:continue
        r=S['rev'];rm=S.get('rm') or m
        b.face([(x0,0,e),(x0,r,e),(x0,r,g),(x0,0,g)],rm);b.face([(x1,0,g),(x1,r,g),(x1,r,e),(x1,0,e)],rm);b.face([(x0,0,g),(x0,r,g),(x1,r,g),(x1,0,g)],rm)
        if S['sill'] and lv>0:b.box(x0-S.get('se',.07),x1+S.get('se',.07),-S['so'],r,e-S['sh'],e,S['sill'],'n')
        else:b.face([(x0,0,e),(x1,0,e),(x1,r,e),(x0,r,e)],S['sill'] or rm)
        pn(b,x0,x1,e,g,r-.05,S,lv,rng)
        if S['lint'] and lv>0:b.box(x0-.13,x1+.13,-.06 if S.get('lo') is None else -S['lo'],0,g,g+S.get('lh',.16),S['lint'],'n')
        if S['sold'] and lv>0:k=SIZE.get(m,1);X0,X1=x0-.1,x1+.1;Q(b,X0,X1,g+.001,g+.25,-.012,m,[((q[1]+.01)/k,q[0]/k) for q in((X0,g),(X1,g),(X1,g+.25),(X0,g+.25))])
        if lv>0 and rng.random()<S['ac']:acu(b,rng.choice((x0+.35,x1-.35)),e-.85)
def acu(b,x,z,y=0):
    """split unit on brackets with its hose"""
    y0=y-.42;b.box(x-.41,x+.41,y0,y0+.3,z,z+.55,'acbox','');b.face([(x-.13+.21*math.cos(t*math.pi/4),y0-.004,z+.28+.21*math.sin(t*math.pi/4)) for t in range(8)],'grille')
    b.box(x-.36,x-.32,y0,y,z-.04,z,'pipe','');b.box(x+.32,x+.36,y0,y,z-.04,z,'pipe','')
    if LV>1:b.tube((x+.38,y0+.2,z+.4),(x+.5,y-.03,z+.9),.03,'white',5)
def bays(L,bay,mg=.9,w=1.4,pair=0):
    """centres of windows in a wall of length L; pair: distance between the two windows of a bay"""
    if L<w+.8:return []
    n=max(1,round((L-2*mg)/bay));p=(L-2*mg)/n;c=[mg+p*(i+.5) for i in range(n)]
    return [(x+e*pair/2,w) for x in c for e in((-1,1) if pair else (0,))]
def grid(cols,rows,skip=()):
    """openings for wl: cols [(centre,width)], rows [(sill,height,style)], skip [(x0,x1,z0,z1)]"""
    return [(x-w/2,x+w/2,z,z+h,S) for z,h,S in rows for x,w in cols if not any(a<x<c and e<z+h/2<g for a,c,e,g in skip)]
def flat(b,q,z,ph=.6,m='sn_roof',cm='sn_cop',ch=.17,cw=.32,o=.06):
    """flat roof at z inside a parapet of height ph (outer wall face is the caller's) with a coping"""
    b.fill([(*p,z) for p in q],m);b.sweep(q,[(0,z+ph-ch),(o,z+ph-ch),(o,z+ph),(-cw,z+ph),(-cw,z)],cm,True)
def eave(b,q,z,o=.55,m='sn_stone',em='wood_eave'):
    b.sweep(q,[(0,z-.5),(.09,z-.45),(.09,z-.3),(.02,z-.26)],m,True)
    b.sweep(q,[(.02,z-.26),(o-.02,z-.16),(o-.02,z-.10),(o+.1,z-.10),(o+.1,z+.03),(o-.02,z+.03),(o-.02,z-.10)],em,True)
def band(b,q,z,h,m,o=.07,closed=True):b.sweep(q,[(0,z),(o,z+.01),(o,z+h-.01),(0,z+h)],m,closed)
def walls(b,q,fn):
    """fn(i,L,b) for every edge of a CCW outline, in the frame of that edge"""
    for i,(p,r,L) in enumerate(edges(q)):
        with edge(b,p,r):fn(i,L,b)
def board(b,xc,z,w,h,y,m='sn_brass',ln=3):
    b.box(xc-w/2,xc+w/2,y-.035,y,z,z+h,m,'n')
    if LV>1:
        for i in range(ln):zz=z+h*(.76-.24*i);k=w*(.36,.30,.22)[i%3];Q(b,xc-k,xc+k,zz-h*.03,zz+h*.03,y-.038,'ink')
def lantern(b,x,y,z):
    """black wrought lantern on a bracket"""
    b.box(x-.07,x+.07,y-.03,y,z-.25,z+.15,'iron','n');b.tube((x,y-.02,z-.1),(x,y-.26,z+.1),.022,'iron',6);b.lathe([(.05,z+.1),(.13,z+.17),(.15,z+.22),(.17,z+.62)],'globe' if LV<2 else 'sn_gls',6,x,y-.28,smooth=False)
    b.lathe([(.23,z+.62),(.20,z+.66),(.06,z+.78),(.03,z+.86),(0,z+.90)],'iron',6,x,y-.28,smooth=False)
    if LV>0:
        for i in range(6):t=math.radians(60*i);c,s=math.cos(t),math.sin(t);b.tube((x+.153*c,y-.28+.153*s,z+.2),(x+.172*c,y-.28+.172*s,z+.63),.012,'iron',4)
def ivy(b,x0,x1,z0,z1,y,rng,dens=.6,holes=(),up=.5,k=1.):
    """creeper on a wall plane: loose kites, thinning towards z1. Fewer and larger leaves at lower detail."""
    n,l={2:(118,.17),1:(24,.36),0:(3.,.95),-1:(.55,2.1)}[LV];n*=k;W,H=x1-x0,z1-z0;P=[(rng.uniform(.25,1.5),rng.uniform(.25,1.1),rng.uniform(0,6.3),rng.uniform(.5,1)) for _ in range(7)];S=sum(p[3] for p in P)
    for _ in range(int(n*W*H)):
        x=rng.uniform(x0,x1);z=rng.uniform(z0,z1);f=sum(p[3]*math.sin(p[0]*x+p[1]*z*.6+p[2]) for p in P)/S
        if f*.9+dens-.5+up*(.5-(z-z0)/H)<rng.uniform(-.04,.08):continue
        g=l*.35
        if any(a-g*.6<x<c+g*.6 and e-g*.4<z<q+g*.8 for a,c,e,q in holes) and (LV<1 or rng.random()>.06):continue
        r=l*rng.uniform(.6,1.15);a=rng.gauss(-1.57,.55);dx,dz=math.cos(a)*r,math.sin(a)*r;o=rng.uniform(.02,.16) if LV>0 else .05+.05*rng.random();t=rng.uniform(.0,.5)*r*.5;m=rng.choice(('sn_ivy1','sn_ivy1','sn_ivy2','sn_ivy3'));o=o*.5 if m=='sn_ivy3' else o
        b.face([(x-dx*.5,y-o,z-dz*.5),(x+dz*.42,y-o-t*.6,z-dx*.42),(x+dx*.5,y-o-t,z+dz*.5),(x-dz*.42,y-o-t*.6,z+dx*.42)],m)
def rail(b,P,h=.95,m='steel',mid=1):
    """tube rail through points (x,y,z)"""
    for (x,y,z),(u,v,w) in zip(P,P[1:]):
        for k in ([1.,.55] if mid else [1.]):b.tube((x,y,z+h*k),(u,v,w+h*k),.025,m,6)
    for x,y,z in P:b.tube((x,y,z),(x,y,z+h),.025,m,6)
def carve(b,x0,x1,z0,z1,y,m='sn_stone',n=0):
    """small carved stone block: raised frame, dark ground and a leaf rosette"""
    b.box(x0,x1,y-.05,y,z0,z1,m,'n')
    if LV<1:return
    w,h=x1-x0,z1-z0;Q(b,x0+w*.12,x1-w*.12,z0+h*.10,z1-h*.10,y-.052,'sn_stoned');cx,cz=(x0+x1)/2,(z0+z1)/2
    if abs(w-h)<.15*h or n:
        for i in range(8):
            t=math.pi*i/4+.39;r=min(w,h)*.40;q=.42*r;c,s=math.cos(t),math.sin(t);b.face([(cx,y-.07,cz),(cx+c*r*.55+s*q*.6,y-.062,cz+s*r*.55-c*q*.6),(cx+c*r,y-.07,cz+s*r),(cx+c*r*.55-s*q*.6,y-.062,cz+s*r*.55+c*q*.6)],m)
    else:
        k=max(2,int(h/w/.8))
        for i in range(k):
            zz=z0+h*(.12+.76*(i+.5)/k);r=w*.16
            for e in(-1,1):b.face([(cx+e*w*.18-r,y-.07,zz),(cx+e*w*.18,y-.07,zz-r*1.3),(cx+e*w*.18+r,y-.07,zz),(cx+e*w*.18,y-.07,zz+r*1.3)],m)
def ducts(b,rng,x0,x1,y0,y1,z,n,ax='y',m='sn_duct'):
    """rows of parallel fume ducts with fans"""
    for i in range(n):
        t=(i+.5)/n;a=x0+(x1-x0)*t if ax=='y' else y0+(y1-y0)*t;w=rng.uniform(.22,.42);h=rng.uniform(.5,1.0);u,v=(y0,y1) if ax=='y' else (x0,x1);L=v-u;p=u+L*rng.uniform(0,.12);q=v-L*rng.uniform(0,.12)
        if ax=='y':b.box(a-w,a+w,p,q,z+h*.4,z+h,m,'b')
        else:b.box(p,q,a-w,a+w,z+h*.4,z+h,m,'b')
        if LV<0:continue
        c=p+(q-p)*rng.uniform(.35,.65);cx,cy=(a,c) if ax=='y' else (c,a);b.cyl(.42,z,z+h+.9,m,cx,cy,8 if LV<2 else 12);b.lathe([(.42,z+h+.9),(.62,z+h+1.05),(.62,z+h+1.12),(0,z+h+1.35)],'acbox',8,cx,cy,smooth=False)
def lamp(b,x,y,z=0,h=3.3):
    b.lathe([(.27,z),(.27,z+.12),(.2,z+.2),(.13,z+.55),(.09,z+.62),(.075,z+h)],'iron',10,x,y);b.lathe([(.08,z+h),(.17,z+h+.12),(.2,z+h+.55)],'globe',6,x,y,smooth=False);b.lathe([(.27,z+h+.55),(.07,z+h+.75),(0,z+h+.88)],'iron',6,x,y,smooth=False)
# ================================================================== 化学馆 (1933)
def chem(s):
    """heights from ref 老化學館.jpg at 44 px/m (door 1.85 m): door sill 2.35, windows 4.75 / 8.1 / 11.5, wing parapet 14.1, pavilion 16.1 and 17.0. x=0 is the axis of the door, y=0 the wing wall"""
    b,lv,rng=s.b,s.lv,s.rng;m='sn_pink';st='sn_stone';H,D=36.3,18.6;zw=14.0
    W=sty(**STEEL,ac=.16,sold=1);Wb=sty(cv=(.25,.5,.75),rh=(.5,),sill=st,g=(('glass',4),('sn_gl1',2)),sold=0);W0=sty(**STEEL,sold=1,ac=0)
    R_=[(1.0,1.15,Wb),(4.75,1.85,W),(8.1,1.85,W),(11.5,1.7,W)]
    with b.at(-5.2,-7.6):
        def wing(L,n,b,pil=1,skip=(),ops=(),z1=zw,R=R_):
            p=L/n;c=[(p*(i+.5)+e*.60,.9) for i in range(n) for e in(-1,1)];O=grid(c,R,skip);wl(b,0,L,0,z1,m,O+list(ops),lv,rng)
            if lv>=0 and pil:
                for i in range(1,n):
                    b.box(p*i-.30,p*i+.30,-.10,0,.75,13.15,m,'nb')
                    if lv>0:b.box(p*i-.33,p*i+.33,-.12,0,13.15,13.27,st,'nb');carve(b,p*i-.13,p*i+.13,12.45,12.95,-.10)
            return O
        # outer walls
        L=H-5;IV=dict(k=1.)
        for e in(-1,1):
            with b.at(-H if e<0 else 5.0,0):
                O=wing(L,9,b)
                if e<0:ivy(b,0,L,.75,14.2,-.04,rng,.60,[o[:4] for o in O],.25);ivy(b,L-9,L,2,14.2,-.05,rng,.75,[o[:4] for o in O],-.2)
                else:ivy(b,0,L,.75,14.2,-.04,rng,.70,[o[:4] for o in O],-.05)
        with b.at(H,0,0,90):O=wing(D,5,b);ivy(b,0,D,.75,13.5,-.04,rng,.5,[o[:4] for o in O],.5)
        with b.at(-H,D,0,-90):O=wing(D,5,b);ivy(b,0,D,.75,13.5,-.04,rng,.6,[o[:4] for o in O],.4)
        for e in(-1,1):
            with b.at(H if e>0 else -5.0,D,0,180):O=wing(L,9,b)
        with b.at(5.0,D+.6,0,180): # rear pavilion with its own gable, assumed plain
            wl(b,0,10,0,15.2,m,grid([(1.9,.9),(3.1,.9),(5,1.1),(6.9,.9),(8.1,.9)],R_,[(4,6,0,3)])+[(4.1,5.9,.45,2.75,sty(cv=(.5,),rh=(.75,),fr='sn_door',sill=st))],lv,rng);b.box(3.6,6.4,-1.3,0,0,.45,st,'nb');b.box(3.7,6.3,-1.2,0,3.0,3.2,st,'n')
        for x in(-5,5):b.face([(x,D,0),(x,D+.6,0),(x,D+.6,15.2),(x,D,15.2)][::(1 if x<0 else -1)][::-1],m)
        q=[(-H,0),(H,0),(H,D),(-H,D)];b.sweep(q,[(0,.0),(.12,.0),(.12,.62),(0,.72)],st,True);b.sweep([(5,0),(H,0),(H,D),(5,D)],[(0,zw-.02),(.1,zw+.02),(.1,zw+.22),(-.42,zw+.25),(-.42,zw-.75)],st);b.sweep([(-5,D),(-H,D),(-H,0),(-5,0)],[(0,zw-.02),(.1,zw+.02),(.1,zw+.22),(-.42,zw+.25),(-.42,zw-.75)],st)
        b.fill([(x,y,zw-.7) for x,y in q],'sn_roofd');b.box(-5.05,5.05,D-.2,D+.65,15.2,15.42,st,'');b.box(-5,5,D-.15,D+.55,13.3,15.2,m,'bt')
        # roof behind the parapet
        T='sn_tile';z=13.55;i=1.25;k=.40;roof(b,[Pitch(R(-H+i,H-i,i,D-i),z,k),Pitch(R(-4.6,4.6,D/2-1,D-.2),z+.5,k,'ghgh'),Pitch(R(-3.4,3.4,2.3,D/2),z+1.1,k,'ghgh')],T,.10);b.face([(4.6,D-.21,z+.4),(-4.6,D-.21,z+.4),(-4.6,D-.21,z+.5),(0,D-.21,z+.5+k*4.6),(4.6,D-.21,z+.5)],m)
        if lv>=0:
            for x in(-22.6,-12.2,11.4,22.6):
                for e in(-1,1): # the paler strips of sheet over the old roof lights
                    f=lambda y:z+.05+k*(y-i if e<0 else D-i-y);ya,yb=(2.0,D/2-1.0) if e<0 else (D-2.0,D/2+1.0);v=[(x-1.45,ya,f(ya)),(x+1.45,ya,f(ya)),(x+1.45,yb,f(yb)),(x-1.45,yb,f(yb))];b.face(v if e<0 else v[::-1],'sn_patch')
            for x,y in((-9.5,D/2+3),(6.2,D/2+2.4),(-3.6,6.3),(4.3,6.0),(16,D/2+3.2),(-17,5)):zz=z+k*min(y-i,D-i-y);b.cyl(.28,zz-.2,zz+.8,'sn_duct',x,y,8);b.lathe([(.28,zz+.8),(.45,zz+.8),(0,zz+1.1)],'sn_duct',8,x,y)
        # ---------------- pavilion
        yp=-.8;Sh=[(e*3.9,1.0) for e in(-1,1)];C3=[(x,.84) for x in(-1.1,0,1.1)]
        O=grid(Sh,[(4.75,1.85,W),(8.1,1.85,sty(**STEEL,sold=1,ac=.9)),(11.5,1.7,sty(**STEEL,sold=1,ac=.9))])+grid(C3,[(8.1,1.85,W0),(11.5,1.65,W0)])+[(-.93,.93,2.35,5.55,None)]
        with b.at(0,yp):
            wl(b,-5,5,0,16.1,m,O,lv,rng);Q(b,-2.95,2.95,16.1,17.0,0,m)
            b.box(-5.0,-2.95,.0,3.2,13.4,16.1,m,'sbt');b.box(2.95,5.0,.0,3.2,13.4,16.1,m,'sbt');b.box(-2.95,2.95,.0,3.2,13.4,17.0,m,'sbt')
            for x in(-5,5):b.face([(x,0,0),(x,.8,0),(x,.8,14.2),(x,0,14.2)][::(-1 if x<0 else 1)],m)
            for x0,x1,zz in((-5.08,-2.95,16.1),(2.95,5.08,16.1),(-3.03,3.03,17.0)):b.box(x0,x1,-.09,3.3,zz,zz+.2,st,'')
            for e in(-1,1): # buttresses
                X=lambda a,c:(min(e*a,e*c),max(e*a,e*c))
                b.box(*X(1.86,2.74),-.36,0,2.4,14.85,m,'nbt');b.box(*X(1.78,2.82),-.42,0,14.85,15.02,st,'n')
                if lv>=0:
                    carve(b,*X(2.02,2.58),14.1,14.68,-.36);b.box(*X(2.74,2.95),-.18,0,2.4,13.6,m,'nb');b.box(*X(1.66,1.86),-.20,0,7.6,13.75,m,'nb');b.box(*X(1.64,1.88),-.22,0,13.75,13.85,st,'n');carve(b,*X(1.68,1.84),12.95,13.45,-.20)
                    b.box(*X(.42,.68),-.12,0,7.6,13.3,m,'nb');carve(b,*X(1.35,2.1),15.72,16.42,0);carve(b,*X(.60,.84),15.75,16.4,-.02);carve(b,*X(3.15,3.36),13.35,13.95,0)
                    b.box(*X(3.45,4.15),-.05,0,13.6,15.55,st,'n');b.box(*X(3.6,4.0),-.09,-.05,13.75,15.4,st,'n')
                    if lv>0:b.box(*X(4.5,4.95),-.1,0,7.6,13.3,m,'nb');carve(b,*X(4.6,4.85),13.3,13.85,0)
            if lv>=0:
                for x in(-1.1,0,1.1): # sunk brick panels between the two rows
                    b.box(x-.33,x+.33,-.05,0,10.12,10.98,m,'n');b.box(x-.33,x+.33,-.04,0,7.62,7.92,m,'n')
                # stone panel, shell and finial
                b.box(-.58,.58,-.14,0,13.45,17.05,st,'nb');b.box(-.26,.26,-.18,-.14,13.7,15.2,st,'n');b.box(-.40,.40,-.20,0,16.75,17.32,st,'n');b.box(-.30,.30,-.10,0,17.2,17.42,st,'nb')
                b.lathe([(0,14.95),(.08,14.98),(.13,15.08),(.10,15.16),(.16,15.22),(.36,15.32),(.52,15.50),(.60,15.72),(.60,15.80),(.64,15.81),(.64,15.90),(0,15.92)],st,16 if lv<2 else 88,0,-.14,180,360,flute=(22,.07) if lv>1 else None);b.box(-.17,.17,-.24,-.14,15.94,16.75,st,'n')
            ivy(b,2.75,5.1,3,16.4,-.03,rng,.86,[o[:4] for o in O],-.35);ivy(b,1.2,2.95,13.4,17.2,-.05,rng,.95,(),-.8);ivy(b,1.86,2.78,8,15.2,-.40,rng,.85,(),-.3);ivy(b,-5.05,-2.95,6,14.5,-.03,rng,.50,[o[:4] for o in O],.1);ivy(b,-2.9,0,16.5,17.25,-.1,rng,.8,(),-.6)
        # ---------------- portal
        zs=2.35;yf=-2.45
        for e in(-1,1):
            X=lambda a,c:(min(e*a,e*c),max(e*a,e*c))
            b.box(*X(2.08,2.68),yf,yp,zs-.6,3.75,st,'nb');b.box(*X(2.12,2.64),yf+.04,yp,3.75,6.35,m,'nbt');b.box(*X(2.08,2.68),yf,yp,6.35,7.12,st,'nb');carve(b,*X(2.14,2.62),6.42,7.02,yf,n=1)
            b.box(*X(.93,2.12),-1.65,yp,zs,5.0,m,'nb');b.box(*X(1.28,2.0),-1.66,-1.6,zs,3.3,'sn_stoned','n');b.box(*X(.93,1.24),-1.78,-1.6,zs,3.4,st,'nb');b.box(*X(.95,1.22),-1.73,-1.6,3.4,5.0,m,'nbt');b.box(*X(1.98,2.12),-1.78,-1.6,zs,3.4,st,'nb')
            carve(b,*X(.93,1.23),5.0,5.62,-1.78);carve(b,*X(1.78,2.04),5.0,5.55,-1.75)
            if lv>=0:
                for j in range(3):
                    mm=[('sn_brass','sn_brass','sn_bsteel'),('sn_bsteel','sn_brass','sn_plq')][e>0][j];board(b,e*1.6,4.52-j*.66,.78,.6,-1.70,mm)
                lantern(b,e*2.38,yf+.04,5.1)
            # brick terraces beside the upper flight, stone caps
            b.box(*X(2.72,5.4),-5.0,yp,0,3.15,m,'nb');b.box(*X(2.68,5.45),-5.06,yp,3.15,3.33,st,'n')
            # sloping cheeks of the lower flight with the lamp blocks
            x0,x1=X(3.95,4.55);L_=[(-5.0,1.75),(-5.9,1.75),(-8.5,.62),(-8.9,.45),(-8.9,0),(-5.0,0)]
            b.fill([(x0,y,zz) for y,zz in L_][::-1],st);b.fill([(x1,y,zz) for y,zz in L_],st)
            for (y,zz),(v,w) in zip(L_,L_[1:5]):b.face([(x0,y,zz),(x0,v,w),(x1,v,w),(x1,y,zz)],st)
            b.box(*X(4.35,5.35),-9.75,-8.55,0,.72,st,'b');lamp(b,e*4.85,-9.15,.72)
        b.box(-2.08,2.08,-1.72,yp,5.6,7.25,st,'n');b.box(-2.2,2.2,-1.86,yp,7.25,7.45,st,'n');b.box(-1.80,1.80,-1.76,-1.72,6.1,7.05,st,'n');b.box(-1.68,1.68,-1.78,-1.70,6.2,6.95,'sn_plq','n')
        b.box(-1.24,1.24,-1.66,yp,5.0,5.6,st,'n');b.box(-.93,.93,-1.0,-.9,zs-.02,zs,st)
        for t,x in(('館',-1.13),('學',0),('化',1.13)):
            if lv>=0:text(b,t,x,-1.78,6.33,.60,'ink',KT,.02)
        b.box(-.93,-.90,-1.7,.1,zs,5.0,'sn_door','nw');b.box(.90,.93,-1.7,.1,zs,5.0,'sn_door','ne') # door reveal
        with b.at(0,.1): # panelled leaves
            Q(b,-.93,.93,zs,5.55,0,'sn_door')
            if lv>=0:
                for e in(-1,1):
                    c=e*.46;b.box(c-.40,c+.40,-.05,0,zs+.05,5.0,'sn_door','n')
                    for u in(-.19,.19):
                        for a,h in((.18,.55),(.82,.62),(1.52,.55)):b.box(c+u-.14,c+u+.14,-.075,-.05,zs+a,zs+a+h,'sn_door','n')
                    Q(b,c-.33,c+.33,4.52,4.94,-.055,'glass')
                    for a,c2 in(((-.33,4.52),(.33,4.94)),((-.33,4.94),(.33,4.52)),((0,4.52),(0,4.94)),((-.33,4.73),(.33,4.73))):b.tube((c+a[0],-.06,a[1]),(c+c2[0],-.06,c2[1]),.012,'sn_fr',4)
                    b.box(e*.06-.02,e*.06+.02,-.10,-.05,zs+1.0,zs+1.3,'gold','n')
        # stairs: 11 risers to the landing, 7 more to the sill
        r=zs/18
        for i in range(11):b.box(-3.95,3.95,-9.2+.33*i,-5.0,r*i,r*(i+1),st,'nb')
        for i in range(7):hw=2.72 if i<5 else 2.1;b.box(-hw,hw,-4.85+.33*i,-1.0,r*(11+i),r*(12+i),st,'nb')
# ================================================================== 何添楼
FH=[.45,4.55,8.3,12.05,15.6]
def slits(b,O,F,lv,rng,m,back=.30,top=None):
    """dark metal strips from the plinth to the top: per storey a window, a louvre field and a blank panel"""
    top=top or F[-1]-.45
    for x0,x1,z0,z1,_ in O:
        if lv<0:Q(b,x0,x1,z0,z1,-.02,'glass');continue
        b.face([(x0,0,z0),(x0,back,z0),(x0,back,z1),(x0,0,z1)],m);b.face([(x1,0,z1),(x1,back,z1),(x1,back,z0),(x1,0,z0)],m);b.face([(x0,0,z1),(x0,back,z1),(x1,back,z1),(x1,0,z1)],m);b.face([(x0,0,z0),(x1,0,z0),(x1,back,z0),(x0,back,z0)],'sn_gran')
        Q(b,x0,x1,z0,z1,back,'sn_frk');w=x1-x0;S=sty(cv=(.5,) if w>1.3 else (),rh=(),fr='sn_frk',sill=None,g=(('glass',4),('sn_gl1',4),('sn_gls',3),('sn_curt',1)))
        for k,f in enumerate(F[:-1]):
            a=f+(1.0 if k else 1.3);c=min(a+2.0,z1-.1);pn(b,x0,x1,a,c,back-.09,S,lv,rng)
            if lv>0:
                n=7 if lv>1 else 4
                for j in range(n):zz=a-.92+.84*j/n;b.face([(x0+.06,back-.05,zz),(x1-.06,back-.05,zz),(x1-.06,back-.028,zz+.10),(x0+.06,back-.028,zz+.10)],'sn_louv')
def tan_wall(b,L,lv,rng,m='sn_tan',F=FH,top=16.1,bay=3.7,skip=(),w=1.0,pl=1.35,mg=.75,pm='sn_gran'):
    """brick wall with pairs of dark slits; granite plinth"""
    c=[] if L<4 else [(x,w) for x,_ in bays(L,bay,mg,w,1.75)];O=[(x-w/2,x+w/2,.85,F[-1]-.45,None) for x,w in c if not any(a<x<e for a,e in skip)]
    wl(b,0,L,0,top,m,O if lv>=0 else (),lv,rng);slits(b,O,F,lv,rng,m)
    if pl and lv>=0:
        xs=[-.05]+[q for o in O for q in(o[0],o[1])]+[L+.05]
        for a,c in zip(xs[::2],xs[1::2]):
            if not any(a<k0+.1 and c>k1-.1 for k0,k1 in skip):b.box(a,c,-.05,0,0,pl,pm,'nb')
        for o in O:b.box(o[0],o[1],-.05,0,0,.85,pm,'nb')
    return O
def hetian(s):
    b,lv,rng=s.b,s.lv,s.rng;m='sn_tan';top=16.1
    P=[(-10,10.8),(-10,-3.2),(-10,-29.7),(16.4,-29.7),(24.4,-21.6),(24.4,27.1),(-10,27.1)]
    q=[(-10,-29.7),(16.4,-29.7),(24.4,-21.6),(24.4,27.1),(-10,27.1),(-10,10.8),(12.4,10.8),(12.4,-3.2),(-10,-3.2)]
    def side(i,L,b):
        if i==1:return corner(b,L)
        tan_wall(b,L,lv,rng,m)
        if lv>=0:
            for z in(5.0,12.5):b.box(0,L,-.02,0,z,z+.10,'sn_conc','n') if 0 else None
    def corner(b,L):
        """the entrance: 45 degree corner, seen in ref 何添樓.jpg. u from its centre"""
        c=L/2;z0=.45;B0=2.55;zb,zt=3.45,4.55;O=[(c+e*3.95-.45,c+e*3.95+.45,.85,FH[-1]-.45,None) for e in(-1,1)]
        wl(b,0,L,0,top,m,(O if lv>=0 else [])+[(c-B0,c+B0,z0,15.0,None)],lv,rng);slits(b,O,FH,lv,rng,m)
        with b.at(c,0):
            for x0,x1 in((-L/2-.04,-4.4),(-3.5,-B0),(B0,3.5),(4.4,L/2+.04)):b.box(x0,x1,-.06,0,0,1.75,'sn_gran','nb')
            for e in(-1,1):b.box(e*3.95-.45,e*3.95+.45,-.05,0,0,.85,'sn_gran','nb')
            for e in(-1,1):b.face([(e*B0,0,z0),(e*B0,1.6,z0),(e*B0,1.6,15.0),(e*B0,0,15.0)][::(1 if e<0 else -1)],m)
            # glass doors in the recess
            curtain(b,-B0,B0,z0,zb,6,1,.9,'glass','sn_frk',.09,.08,lv=lv);b.box(-B0,B0,.82,.9,zb-.85,zb-.72,'sn_frk','n');b.face([(-B0,.9,zb),(B0,.9,zb),(B0,-.2,zb),(-B0,-.2,zb)],'sn_conc')
            if lv>0:
                for x in(-.92,-.08,.08,.92):b.tube((x,.78,1.2),(x,.78,2.4),.022,'steel',6)
            # polygonal bay: concrete band below, dark framed glass above
            g=[(-B0-.35,.0),(-1.75,-.85),(1.75,-.85),(B0+.35,.0)];G=[(-B0,.12),(-1.7,-.62),(1.7,-.62),(B0,.12)]
            for i,(p,r) in enumerate(zip(g,g[1:])):b.face([(*p,zb),(*r,zb),(*r,zt),(*p,zt)],'sn_conc')
            b.fill([(x,y,zt) for x,y in g],'sn_conc');b.fill([(x,y,zb) for x,y in g][::-1],'sn_conc')
            for i,(p,r) in enumerate(zip(G,G[1:])):
                l=math.dist(p,r)
                with edge(b,p,r):
                    Q(b,0,l,zt,15.0,0,'sn_frk')
                    for k in(1,2,3):
                        f=FH[k];X=[0,l*.27,l*.73,l] if i==1 else [0,l]
                        for a,c_ in zip(X,X[1:]):
                            for z,h in((f+.12,.85),(f+1.02,min(2.05,15-f-1.1))):pnb(b,a+.04,c_-.04,z,z+h,-.07,.07,sty(cv=(),rh=(),fr='sn_frk',fw=.05,g=(('sn_gls',5),('sn_gl1',2),('sn_curt',1))),lv,rng)
            b.fill([(x,y,15.0) for x,y in G],'sn_conc')
            for e in(-1,1): # free brick piers in front of the bay
                x=e*2.02;b.box(x-.38,x+.38,-1.42,-.55,z0,1.75,'sn_gran','b');b.box(x-.34,x+.34,-1.38,-.55,1.75,15.55,m,'b');b.box(x-.40,x+.40,-1.44,-.5,15.55,15.75,'sn_conc','')
            b.box(-1.68,1.68,-1.30,-.4,15.1,15.65,'sn_conc','')
            if lv>=0:
                text(b,'何添樓',0,-.85,3.72,.62,'gold',KT,.05,1.7)
                for i,t in enumerate('化學系'):text(b,t,4.98,0,8.1-i*1.3,.86,'ink',XK,.10)
                board(b,4.98,2.5,.85,.62,0,'sn_bsteel');board(b,4.98,1.85,.85,.6,0);board(b,-5.0,3.0,.85,.62,0);board(b,-5.0,2.3,.85,.65,0,'sn_bsteel');board(b,-3.02,2.2,.35,.25,-.0);board(b,-3.02,1.9,.35,.25,-.0,'sn_bsteel')
                for x in(-2.85,2.85):b.cyl(.15,z0,1.15,'sn_bsteel',x,-.25,12)
            # terrace: granite platform with three steps following the corner, ramps with steel rails at both ends
            for i in range(3):
                o=.36*(2-i);b.prism([(-4.1-o,-.0),(-4.1-o,-1.9-o*.8),(-2.6-o*.6,-3.1-o),(2.6+o*.6,-3.1-o),(4.1+o,-1.9-o*.8),(4.1+o,0)],.15*i,.15*(i+1),'sn_gran')
            for e in(-1,1):
                X=lambda a,c_:(min(e*a,e*c_),max(e*a,e*c_));x0,x1=X(4.82,8.2);y0,y1=-2.3,-.95;H=lambda x:.45*max(0,1-(abs(x)-4.82)/3.38)+.02
                b.face([(x0,y0,H(x0)),(x1,y0,H(x1)),(x1,y1,H(x1)),(x0,y1,H(x0))],'sn_gran');b.face([(x0,y0,0),(x1,y0,0),(x1,y0,H(x1)),(x0,y0,H(x0))],'sn_gran');b.face([(x1,y1,0),(x0,y1,0),(x0,y1,H(x0)),(x1,y1,H(x1))],'sn_gran');b.box(*X(4.1,4.83),y0,0,.0,.45,'sn_gran','b')
                if lv>0:
                    for y in(y0+.08,y1-.08):rail(b,[(e*4.9,y,.45),(e*6.5,y,H(6.5)),(e*8.15,y,.02)],.85)
    walls(b,q,side)
    b.sweep(q,[(0,top-.55),(.08,top-.52),(.08,top),(-.35,top),(-.35,top-.8)],'sn_conc',True);b.fill([(x,y,top-.7) for x,y in q],'sn_roof')
    # hips behind the parapet: three wings (satellite), the south strip and the entrance corner stay flat
    z=top-.55;i=1.0;roof(b,[Pitch(R(-10+i,24.4-i,10.8+i,27.1-i),z,.42),Pitch(R(12.4+i,24.4-i,-19.5,27.1-i),z,.42),Pitch(R(-10+i,22,-18.8,-3.2-i),z,.42)],'sn_tile',.10)
    if lv>=0:
        b.box(-7.5,5.5,-22.9,-19.6,top-.7,top+.9,'sn_duct','b');Q2=lambda x0,x1,y0,y1,z,mm:b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],mm);Q2(-7.3,5.3,-22.7,-19.8,top+.92,'sn_sky')
        for k in range(5):s.ac(-1.5+2.0*k,-26.2,top-.7,1);s.ac(-1.5+2.0*k,-27.7,top-.7,1)
        for k in range(8):b.box(-3+2.2*k,-1.9+2.2*k,22.6,23.6,top+.95,top+1.65,'acbox','b')
        b.box(14,15.2,-20.5,-19.3,top-.7,top+1.9,m,'b')
def link(s):
    """two-storey glazed passage between 化学馆 and 何添楼"""
    b,lv,rng=s.b,s.lv,s.rng;x0,x1,y0,y1=-6.8,10.0,-2.6,1.5;S=sty(cv=(.33,.67),rh=(.3,),fr='sn_frg',sill='sn_conc',rev=.15,g=(('glass',3),('sn_gl1',3)))
    q=R(x0,x1,y0,y1)
    def f(i,L,b):
        O=grid(bays(L,2.8,.5,2.1),[(1.2,2.0,S),(5.0,2.0,S)]) if i%2==0 else ();wl(b,0,L,0,7.9,'sn_tan',O,lv,rng)
    walls(b,q,f);flat(b,q,7.4,.55)
# ================================================================== 新化学馆 (no photo: satellite roof, brick of the neighbours)
def newchem(s):
    b,lv,rng=s.b,s.lv,s.rng;m='sn_red';F=[.3,4.6,8.8,13.0];top=17.6;S=sty(cv=(.33,.67),rh=(.72,),fr='sn_frk',sill=None,rev=.12,g=GL)
    q=[(-37.3,-18.1),(-22.5,-18.1),(-22.5,-5.9),(31.2,-5.9),(31.2,13.5),(-24.1,13.5),(-34.3,3.2),(-37.3,1.4)]
    def side(i,L,b):
        n=max(1,round((L-.9)/3.78));p=(L-.9)/n
        if L<4:wl(b,0,L,0,top,m,(),lv,rng);return
        if i==5: # the long bevel to the north-west: glass with a white metal blade on top
            curtain(b,.8,L-.8,.6,top-1.2,round(L/1.5),12,.0,'sn_gl1','sn_frk',.07,.1,'sn_frg',.8,4.2,lv=lv);b.box(0,.8,0,.3,0,top,m,'nb');b.box(L-.8,L,0,.3,0,top,m,'nb');b.box(.8,L-.8,0,.3,0,.6,'sn_gran','nb');b.box(.8,L-.8,-.02,.3,top-1.2,top,'sn_conc','nb');return
        per=i==2 # south front: the top storey steps back under a concrete pergola with one opening per bay
        X=[.9+p*k for k in range(n)];w=p-.9;O=[(x,x+w,.9,(12.5 if per else 16.4),None) for x in X]
        wl(b,0,L,0,12.98 if per else top,m,O if lv>=0 else (),lv,rng)
        for x in X:
            for k,f in enumerate(F):
                if per and k==3:continue
                if lv<0:Q(b,x,x+w,f+1.0,f+3.3,-.02,'glass');continue
                pn(b,x,x+w,f+.95,f+3.35,.24,S,lv,rng);b.box(x,x+w,.16,.26,f+.80,f+.95,'sn_white','n')
            if lv<0:continue
            z1=12.5 if per else 16.4
            b.face([(x,0,.9),(x,.3,.9),(x,.3,z1),(x,0,z1)],m);b.face([(x+w,0,z1),(x+w,.3,z1),(x+w,.3,.9),(x+w,0,.9)],m);b.face([(x,0,z1),(x,.3,z1),(x+w,.3,z1),(x+w,0,z1)],m);b.face([(x,0,.9),(x+w,0,.9),(x+w,.3,.9),(x,.3,.9)],'sn_gran');Q(b,x,x+w,.9,z1,.3,'sn_vert')
        if per:
            y1=2.7;b.face([(0,0,12.98),(L,0,12.98),(L,y1,12.98),(0,y1,12.98)],'sn_terr');curtain(b,.3,L-.3,13.0,16.9,n*2,3,y1-.32,'glass','sn_frk',.06,.08,lv=lv)
            for x in[0]+[a+w for a in X]:b.box(x,x+.9,0,.6,12.98,16.9,m,'bt')
            b.box(0,L,0,.55,16.9,top,'sn_conc','');b.box(0,L,y1-.3,y1,16.6,top,'sn_conc','');b.box(0,.3,.6,y1,12.98,16.9,m,'bt');b.box(L-.3,L-.02,.6,y1,12.98,16.9,m,'bt')
            for x in[0]+[a+w for a in X]:b.box(x,x+.9,.55,y1-.3,17.0,top-.05,'sn_conc','sn')
        if lv>=0:b.box(-.05,L+.05,-.05,0,0,.9,'sn_gran','nb')
    walls(b,q,side)
    q2=[(-37.3,-18.1),(-22.5,-18.1),(-22.5,-3.2),(31.2,-3.2),(31.2,13.5),(-24.1,13.5),(-34.3,3.2),(-37.3,1.4)];z=top-.9;b.fill([(x,y,z) for x,y in q2],'sn_roof')
    b.sweep([(31.2,-3.2),(31.2,13.5),(-24.1,13.5),(-34.3,3.2),(-37.3,1.4),(-37.3,-18.1),(-22.5,-18.1),(-22.5,-3.2)],[(0,top-.55),(.07,top-.52),(.07,top),(-.4,top),(-.4,z)],'sn_conc')
    ducts(b,rng,-16,28,3.8,11.5,z,15);ducts(b,rng,-14,28,-2,2.8,z,16);ducts(b,rng,-33.5,-25,-16.5,-4,z,5)
    if lv>=0:s.clutter(R(-30,-17,-2,9),z,7);b.box(-36.5,-31.5,-4.5,.5,z,z+2.6,m,'b')
    # glazed bridge to 何添楼, first and second floor
    x0,x1,y0,y1=31.2,46.0,1.7,5.7;b.box(x0,x1,y0,y1,4.2,4.6,'sn_conc','we');b.box(x0,x1,y0-.15,y1+.15,11.9,12.35,'sn_conc','we')
    for A,x in((0,x0),(180,x1)):
        with b.at(x,y0 if A==0 else y1,0,A):curtain(b,0,x1-x0,4.6,11.9,10,4,0,'sn_gl1','sn_frg',.07,.08,'sn_frg',.7,3.65,lv=lv)
    b.box(x0+7,x0+7.6,y0+.6,y1-.6,0,4.2,'sn_conc','tb')
# ================================================================== 生物医学馆
BF=[.15,5.0,9.6,14.2];BT=19.6;MOD=7.7;PR=1.45
PAT=(('W0','N1.8','N4.05','W5.15'),('W0','N1.85','S2.75,5.0,1','W5.15'),('W0','S1.2,5.0,-1','W5.15'),('W0','N3.95','W5.15'),('W0','S1.2,3.4,1','W3.5','N5.35'),('W0','N1.75','W5.15'))
def bio_open(b,x,k,pat,lv,rng,w=6.25):
    """one storey of one bay: field of upright tiles set back .3 with slim windows over white sill panels; some fields twist out to the wall plane"""
    f=BF[k];z0,z1=f+.12,f+3.85;e=w/6.25;zs=f+1.12;S=sty(cv=(.55,),rh=(),ex=(('H',.44,.55,1),),fr='sn_frk',sill=None,g=(('sn_gls',5),('sn_gl1',3),('sn_curt',2)));N=sty(cv=(),rh=(.42,),fr='sn_frk',sill=None,g=S['g']);y=.30
    if lv<0:
        for t in pat:
            if t[0]!='S':a=float(t[1:])*e;d=(1.1 if t[0]=='W' else .7)*e;Q(b,x+a,x+a+d,zs,z1,-.02,'glass')
        return
    b.face([(x,0,z0),(x,y,z0),(x,y,z1),(x,0,z1)],'sn_red');b.face([(x+w,0,z1),(x+w,y,z1),(x+w,y,z0),(x+w,0,z0)],'sn_red');b.face([(x,0,z1),(x,y,z1),(x+w,y,z1),(x+w,0,z1)],'sn_red')
    b.box(x-.12,x+w+.12,-.07,y,z0-.14,z0,'sn_white','n');Q(b,x,x+w,z0,z1,y,'sn_vert')
    for t in pat:
        if t[0]=='S':
            a,c,d=t[1:].split(',');a,c=x+float(a)*e,x+float(c)*e;ya,yc=(y,.03) if d=='1' else (.03,y)
            b.face([(a,ya,z0),(c,yc,z0),(c,yc,z1-.02),(a,ya,z1-.02)],'sn_vert')
            if ya<y:b.face([(a,y,z0),(a,ya,z0),(a,ya,z1-.02),(a,y,z1-.02)],'sn_vert')
            else:b.face([(c,yc,z0),(c,y,z0),(c,y,z1-.02),(c,yc,z1-.02)],'sn_vert')
            continue
        a=x+float(t[1:])*e;d=(1.1 if t[0]=='W' else .7)*e;b.box(a,a+d,y-.07,y,z0,zs,'sn_white','nb');pnb(b,a,a+d,zs,z1-.001,y-.09,.09,S if t[0]=='W' else N,lv,rng)
def bio_wall(b,L,lv,rng,n=None,x0=0,ent=None,base='lattice'):
    m='sn_red'
    if L-x0<5.6:wl(b,x0,L,0,BT,m,(),lv,rng);return
    n=n or max(1,round((L-x0-PR)/MOD));M=(L-x0-PR)/n;w=M-PR;X=[x0+PR+M*i for i in range(n)];O=[]
    for i,x in enumerate(X):
        for k in range(4):
            if ent==i and k<2:continue
            O.append((x,x+w,.55,3.95,None) if k==0 else (x,x+w,BF[k]+.12,BF[k]+3.85,None))
    if ent is not None:O.append((X[ent],X[ent]+w,.45,9.55,None))
    wl(b,x0,L,0,BT,m,O if lv>=0 else (),lv,rng)
    for i,x in enumerate(X):
        for k in(1,2,3):
            if not(ent==i and k<2):bio_open(b,x,k,PAT[0] if ent==i and k==2 else PAT[rng.randrange(6)],lv,rng,w)
        if ent==i:continue
        if lv<0:Q(b,x,x+w,.7,3.9,-.02,'glass');continue
        z0,z1=.55,3.95;b.face([(x,0,z0),(x,.55,z0),(x,.55,z1),(x,0,z1)],m);b.face([(x+w,0,z1),(x+w,.55,z1),(x+w,.55,z0),(x+w,0,z0)],m);b.face([(x,0,z1),(x,.55,z1),(x+w,.55,z1),(x+w,0,z1)],m);b.face([(x,0,z0),(x+w,0,z0),(x+w,.55,z0),(x,.55,z0)],'sn_white')
        curtain(b,x,x+w,z0,z1,5,1,.55,'glass','sn_frk',.06,.05,lv=lv);a,c=x+1.25,x+w-1.25
        if lv<1:Q(b,a,c,z0,z1,.2,'sn_vert');continue
        nx,nz=(11,8) if lv>1 else (7,5);px,pz=(c-a)/nx,(z1-z0)/nz # open brickwork screen
        for j in range(nx+1):b.box(a+px*j-.09,a+px*j+.09,.10,.32,z0,z1,m,'nbt' if lv<2 else 'bt')
        for j in range(nz+1):b.box(a,c,.12,.30,max(z0,z0+pz*j-.07),min(z1,z0+pz*j+.07),m,'n' if lv<2 else 'we')
    if lv>=0:
        for a,c in zip([x0-.04]+[x+w for x in X],X+[L+.04]):b.box(a,c,-.05,0,0,.75,'sn_white','nb')
def biomed(s):
    b,lv,rng=s.b,s.lv,s.rng;m='sn_red'
    q=[(-29.4,-46.6),(-2.5,-46.6),(-2.5,-36.7),(40.5,-36.7),(40.5,-10.3),(19.0,-10.3),(19.0,6.4),(34.3,6.4),(34.3,41.2),(5.3,41.2),(5.3,33.0),(-35.3,33.0),(-35.3,7.0),(-14.3,7.0),(-14.3,-10.6),(-29.4,-10.6)]
    def side(i,L,b):
        if i==2:front(b,L)
        elif i==12:
            with b.at(0,0):bio_wall(b,L,lv,rng)
        else:bio_wall(b,L,lv,rng)
    def front(b,L):
        """camera of ref 生物醫學館.jpg: glass link at the west end, then five bays; the entrance is the second"""
        curtain(b,0,4.0,.3,BT-1.0,4,13,.9,'sn_gl1','sn_frk',.07,.1,'sn_frg',.7,4.6,lv=lv);b.box(0,4,.6,.95,0,.3,'sn_white','nb');b.box(0,4,-.0,.95,BT-1.0,BT,'sn_frk','nt');b.face([(0,0,0),(0,.95,0),(0,.95,BT-1),(0,0,BT-1)],m);b.box(4,4.3,0,.95,0,BT,m,'sbt')
        bio_wall(b,L,lv,rng,5,4.0,1);M=(L-4-PR)/5;w=M-PR;x0=4+PR+M;x1=x0+w;c=(x0+x1)/2;zt=9.55;dp=2.2;w_='sn_white';F0=.45
        with b.at(c,0):
            h=w/2
            for e in(-1,1):b.face([(e*h,0,F0),(e*h,dp,F0),(e*h,dp,zt),(e*h,0,zt)][::(1 if e<0 else -1)],m)
            curtain(b,-h,h,F0,zt-.95,7,4,dp,'sn_gl1','sn_frk',.08,.1,lv=lv);b.face([(-h,-.05,zt-.95),(-h,dp,zt-.95),(h,dp,zt-.95),(h,-.05,zt-.95)],w_);Q(b,-h-.05,h+.05,zt-.95,zt+.15,-.05,w_);b.box(-h-.05,h+.05,-.05,.0,zt+.14,zt+.15,w_,'nbs')
            for i in range(1,8):Q(b,-h+w*i/8-.01,-h+w*i/8+.01,zt-.95,zt+.12,-.055,'sn_joint')
            for e in(-1,1): # brick portal standing in the recess
                X=lambda a,d:(min(e*a,e*d),max(e*a,e*d));b.box(*X(2.18,2.82),-.02,.9,F0+.95,6.45,m,'bt');b.box(*X(2.14,2.86),-.06,.94,F0,F0+.95,w_,'b')
            b.box(-2.82,2.82,-.02,.9,6.45,7.75,m,'');b.box(-2.86,2.86,-.06,.94,7.75,7.88,w_,'')
            b.box(-1.62,1.62,-.10,-.02,6.72,7.42,'sn_plq','n')
            if lv>=0:
                for a in(-1.56,1.53):b.box(a,a+.03,-.105,-.1,6.78,7.36,'ink','n')
                for z in(6.78,7.33):b.box(-1.56,1.56,-.105,-.1,z,z+.03,'ink','n')
                text(b,'生物醫學館',0,-.10,6.90,.46,'ink',WB,.02,1.18)
                b.box(-2.0,2.0,-.1,dp,5.05,5.2,'sn_frk','');b.box(-1.9,1.9,.0,dp,5.2,5.23,'sn_gls','b')
                for x in(-1.62,-.81,0,.81,1.62):b.box(x-.03,x+.03,dp-.16,dp-.1,F0,2.95,'sn_frk','n')
                b.box(-2.1,2.1,dp-.16,dp-.1,2.9,3.02,'sn_frk','n')
                for x in(-.16,.16):b.tube((x,dp-.24,1.2),(x,dp-.24,2.2),.022,'steel',6)
                for e in(-1,1): # columns of brass boards on the piers
                    n=3 if e<0 else 4
                    for i in range(n):
                        for j in(-1,1):board(b,e*(h+.78)+j*.36,3.35-i*.66,.68,.58,0)
            # terrace, three steps, stepped planters
            b.box(-5.0,5.0,-4.4,dp,0,F0,'sn_gran','nb')
            for i in range(2):b.box(-5.0,5.0,-4.4-.36*(2-i),-4.4,0,.15*(i+1),'sn_gran','nb')
            for e in(-1,1):
                X=lambda a,d:(min(e*a,e*d),max(e*a,e*d))
                for (a,d),(y0,y1),z in(((3.9,5.4),(-1.9,-.05),1.25),((4.5,6.3),(-3.3,-1.9),1.12),((5.0,7.3),(-5.2,-3.3),.95)):b.box(*X(a,d),y0,y1,0,z,m,'b');b.box(*X(a-.06,d+.06),y0-.06,y1+.06,z,z+.17,w_,'b')
            b.box(-15.3,-8.2,-4.6,-4.3,0,1.05,m,'b');b.box(-15.36,-8.14,-4.66,-4.24,1.05,1.22,w_,'')
    walls(b,q,side);z=BT-.9;flat(b,q,z,.9,'sn_roofl','sn_cop',.16,.35,.05)
    # plant and roof lights (satellite)
    for y0 in(29.6,11.0):
        b.box(-31,-1.5,y0,y0+2.8,z,z+1.5,'sn_conc','bt');b.box(-31,-1.5,y0-.1,y0+2.9,z+1.5,z+1.65,'sn_white','t')
        b.face([(-31,y0-.1,z+1.65),(-1.5,y0-.1,z+1.65),(-1.5,y0+1.4,z+2.35),(-31,y0+1.4,z+2.35)],'sn_gls');b.face([(-1.5,y0+2.9,z+1.65),(-31,y0+2.9,z+1.65),(-31,y0+1.4,z+2.35),(-1.5,y0+1.4,z+2.35)],'sn_gls')
        for x in(-31,-1.5):f=[(x,y0-.1,z+1.65),(x,y0+2.9,z+1.65),(x,y0+1.4,z+2.35)];b.face(f if x>-10 else f[::-1],'sn_frg')
    ducts(b,rng,8,32,30,40,z,6);ducts(b,rng,4,33,10,20,z,9);ducts(b,rng,4,17,-9,6,z,4);ducts(b,rng,5,38,-24,-12,z,9);ducts(b,rng,-27,-5,-28,-12,z,7)
    b.box(-22,-13.5,-34,-25.5,z,z+4.2,m,'b');b.box(-22.1,-13.4,-34.1,-25.4,z+4.2,z+4.4,'sn_cop','')
    if lv>=0:
        s.clutter(R(-28,-4,-45,-36),z,6);s.clutter(R(2,38,-35,-26),z,6);s.clutter(R(-25,3,15,28),z,6)
        for x in(3,10.2,17.4,24.6,33.8):b.box(x-.3,x+.3,-36,-35.6,z,z+2.4,'sn_duct','b')
    # lower lean-to on the west side of the south wing (green roof on the satellite)
    b.box(-33.2,-29.4,-24,-11.5,0,4.0,m,'bte');b.box(-33.3,-29.4,-24.1,-11.4,4.0,4.25,'roof_green','')
def renhuan(s):
    """人环楼 / B座: no photo. Satellite: long bar under a low red-brown roof between white copings, flat grey blocks at the north end and to the south-west"""
    b,lv,rng=s.b,s.lv,s.rng;m='sn_red';F=[.4,4.3,8.0,11.7];top=15.6;S=sty(cv=(.5,),rh=(.3,),fr='sn_frk',sill='sn_white',rev=.2,sh=.16,g=GL)
    rows=[(f+.95,2.2,S) for f in F]
    q=[(-16.3,-34.6),(19.0,-34.6),(19.0,35.8),(-3.6,35.8),(-3.6,-10.6),(3.8,-10.6),(3.8,-18.0),(-16.3,-18.0)]
    def side(i,L,b):
        O=grid(bays(L,3.6,.8,1.9),rows)
        if i==2:O=[o for o in O if not(33.4<(o[0]+o[1])/2<37 and o[2]<3)]+[(33.6,36.6,.4,3.3,None)]
        wl(b,0,L,0,top,m,O,lv,rng)
        if lv>=0:b.box(-.05,L+.05,-.05,0,0,.85,'sn_gran','nb')
        if i==1: # entrance in the middle of the street front (assumed)
            L_=None
    walls(b,q,side);z=top-.7;flat(b,q,z,.7,'sn_roofd','sn_cop',.35,.45,.06)
    x0,x1,y0,y1=4.6,18.3,-33.8,22.5;xm=(x0+x1)/2;h=1.1
    b.face([(x0,y0,z+.1),(xm,y0,z+.1+h),(xm,y1,z+.1+h),(x0,y1,z+.1)],'sn_red_roofd');b.face([(xm,y0,z+.1+h),(x1,y0,z+.1),(x1,y1,z+.1),(xm,y1,z+.1+h)],'sn_red_roof');b.face([(x0,y0,z+.1),(x1,y0,z+.1),(xm,y0,z+.1+h)],m);b.face([(x1,y1,z+.1),(x0,y1,z+.1),(xm,y1,z+.1+h)],m)
    b.box(4.4,18.6,22.5,23.0,z,top+.6,m,'b')
    if lv>=0:
        for y in range(-30,22,2):b.box(x0+.1,x1-.1,y-.04,y+.04,z+.1,z+.1+.02,'sn_red_roofd','') if 0 else None
        for i in range(6):b.box(3.0,4.0,-7+5.6*i,-3.6+5.6*i,0,top-.9,m,'be') if 0 else None
        s.clutter(R(-15,2,-33,-20),z,8);ducts(b,rng,-14,1,-32,-21,z,4);s.clutter(R(-2,17,24,35),z,5)
# ================================================================== 观畴园 (万人食堂)
def canteen(s):
    """The front of ref 萬人食堂_观畴园.jpg is the EAST side towards 学堂路 (camera position in the picture: 24 m south-east of it), the two pylons are the light fins at the ends of the east strip on the satellite.
    Heights from that picture: pylon 16.4, fascia 7.75-11.5; the main roof stays hidden behind the fascia, so under 16, plinth 1.35, terrace .9"""
    b,lv,rng=s.b,s.lv,s.rng;m='sn_red2';w_='sn_cop';X0,X1=-27.8,28.3;Y0,Y1=-23.5,27.6;top=15.9;XF=39.0
    S=sty(cv=(),rh=(.35,),fr='sn_frk',sill=None,rev=.25,g=GL);T=sty(cv=(.25,.5,.75),rh=(.7,),fr='sn_frk',sill='sn_white',rev=.25,g=GL)
    def lines(b,x0,x1,zs,y=0):
        for z in zs:b.box(x0,x1,y-.035,y,z,z+.10,'sn_white','n')
    # main hall, three high storeys round a sunken roof court
    q=R(X0,X1,Y0,Y1)
    def side(i,L,b):
        if i==0:O=grid(bays(L,4.2,1.2,2.8),[(6.3,2.6,T),(11.0,2.6,T)])
        elif i==1:O=[o for o in grid([(1.6+1.1*k,.55) for k in range(3)],[(6.3,3.2,S),(11.0,3.2,S)])]
        elif i==2:O=grid(bays(L,4.2,1.2,2.4),[(1.6,2.3,T),(6.3,2.6,T),(11.0,2.6,T)],[(6,16,0,5)])+[(8.5,12.5,.3,3.6,sty(cv=(.25,.5,.75),rh=(),fr='sn_frg',sill=None,g=(('sn_frg',1),)))]
        else:O=grid(bays(L,5.2,1.2,.9,1.6),[(1.6,2.6,S),(6.3,3.0,S),(11.0,3.0,S)])
        wl(b,0,L,0,top,m,O,lv,rng);lines(b,0,L,(5.4,10.2)) if lv>=0 else None
        if lv>=0:b.box(-.05,L+.05,-.05,0,0,1.35,'sn_gran','nb')
    walls(b,q,side);z=top-.8
    cx0,cx1,cy0,cy1=-11.5,10.5,-11.0,11.5;zc=10.6
    b.fill([(x,y,z) for x,y in q],'sn_roofd',[[(x,y,z) for x,y in R(cx0,cx1,cy0,cy1)][::-1]]);b.sweep(q,[(0,top-.7),(.07,top-.68),(.07,top),(-.4,top),(-.4,z)],w_,True)
    for (p,r_,L) in edges(R(cx0,cx1,cy0,cy1)[::-1]):
        with edge(b,p,r_):Q(b,0,L,zc,z,0,m)
    b.face([(cx0,cy0,zc),(cx1,cy0,zc),(cx1,cy1,zc),(cx0,cy1,zc)],'sn_roofd');b.box(cx0+1,cx1-9,cy0+2,cy0+5,zc,zc+2.6,'sn_roofl','b');b.box(3.5,6.5,2,cy1-1,zc,zc+2.2,'sn_terr','b')
    ducts(b,rng,-8,8,-6,8,zc,6)
    if lv>=0:
        for j,y in enumerate((7.0,1.0,-5.2)): # rows of roof lights / collectors in the west part, white tanks along the south
            for k in range(4):x=-25.5+3.0*k;b.box(x,x+2.7,y,y+3.6,z,z+.7,'sn_duct','b');b.face([(x,y,z+.72),(x+2.7,y,z+.72),(x+2.7,y+3.6,z+1.5),(x,y+3.6,z+1.5)],'sn_sky');b.face([(x+2.7,y+3.6,z+.7),(x,y+3.6,z+.7),(x,y+3.6,z+1.5),(x+2.7,y+3.6,z+1.5)],'sn_duct');b.face([(x,y+3.6,z+.7),(x,y,z+.7),(x,y+3.6,z+1.5)],'sn_duct');b.face([(x+2.7,y,z+.7),(x+2.7,y+3.6,z+.7),(x+2.7,y+3.6,z+1.5)],'sn_duct')
        for x,y,w in((-19.5,-13,4),(-19.5,-17,4),(-11.8,-16,4),(9.8,-15.2,6.5),(17.3,-14.8,4)):b.box(x,x+w,y,y+2.8,z,z+1.7,'acbox','b')
        s.clutter(R(-24,24,14,26),z,10);s.clutter(R(-6,8,-20,-12),z,5)
    # west: low plant blocks
    b.box(-32.6,X0,13.0,26.5,0,6.0,m,'bte');b.box(-32.7,X0,12.9,26.6,6.0,6.2,'sn_cop','e');s.clutter(R(-32,-28,14,26),6.2,8) if lv>=0 else None;b.box(-33.5,X0,-20.0,-9.0,0,5.2,m,'bte');b.box(-33.6,X0,-20.1,-8.9,5.2,5.4,'sn_terr','e')
    # south: low porch with a bowed pale canopy (satellite only)
    b.box(-24,24,Y0-3.2,Y0,0,.45,'sn_gran','nb');O=[(-22+4.4*k+.4,-22+4.4*k+4.0,.5,3.9,sty(cv=(.25,.5,.75),rh=(.72,),fr='sn_frk',sill=None,rev=.2,g=GL)) for k in range(10)]
    if lv>=0:
        for o in O:pnb(b,o[0],o[1],o[2],o[3],Y0-.16,.18,o[4],lv,rng)
    A=[(-20,Y0),(-20,-25.0),(-13,-25.0)]+[(-13+26*k/8,-25.0-2.4*math.sin(math.pi*k/8)) for k in range(1,8)]+[(13,-25.0),(20,-25.0),(20,Y0)];b.fill([(x,y,4.75) for x,y in A],'sn_mem');b.fill([(x,y,4.4) for x,y in A][::-1],'sn_white');b.sweep(A,[(0,4.4),(0,4.75)],'sn_white')
    for x in(-19.3,-13,-4.5,4.5,13,19.3):b.cyl(.24,0,4.4,'sn_conc',x,-24.4,10,False)
    # ---------------- east front
    def pylon(y0,y1):
        for (p,r_,L) in edges(R(X1,XF,y0,y1)):
            with edge(b,p,r_):
                O=[]
                if p[1]==r_[1] and (p[1]<0)==(r_[0]>p[0]):O=[(1.9+(L-3.8 if r_[0]<p[0] else 0),2.6+(L-3.8 if r_[0]<p[0] else 0),z_,z_+3.6,S) for z_ in(1.9,6.3,11.0)]
                wl(b,0,L,1.35,16.4,m,O,lv,rng);Q(b,-.05,L+.05,0,1.35,-.05,'sn_gran');b.box(-.05,L+.05,-.05,0,1.30,1.36,'sn_gran','nb');lines(b,-.035,L+.035,(5.7,11.0,15.3)) if lv>=0 else None
        b.box(X1,XF+.05,y0-.05,y1+.05,15.75,16.42,w_,'b')
    ya,yb,yc,yd=-20.6,-15.7,21.7,26.4;pylon(ya,yb);pylon(yc,yd);zf,zt,z0=7.75,11.5,.9
    with b.at(XF,yb,0,90): # x runs north from the south pylon, -y is towards the street
        L=yc-yb;Q(b,0,L,zf+.12,zt,.25,m);b.box(0,L,.18,.6,zt-.5,zt,w_,'b');b.box(0,L,.2,.9,zf,zf+.14,w_,'')
        b.face([(0,.9,zf+.02),(0,XF-X1,zf+.02),(L,XF-X1,zf+.02),(L,.9,zf+.02)],'white')   # ribbed soffit
        if lv>0:
            for k in range(1,26):y=.9+k*.38;b.box(0,L,y-.012,y+.012,zf-.0,zf+.018,'sn_joint','')
        # glass wall: deep behind the column at the south end, bowing out to the fascia at the north end
        N=26 if lv>0 else 12;G=[(L*k/N,.95+6.6*(1-k/N)**1.35) for k in range(N+1)]
        for (p,r_) in zip(G,G[1:]):
            l=math.dist(p,r_)
            with edge(b,p,r_):
                for e,g in((z0,3.35),(3.35,5.7),(5.7,zf)):Q(b,0,l,e,g,0,'glass' if rng.random()<.7 else 'sn_gl1')
                if lv>=0:
                    b.box(-.02,.02,.0,.25,z0,zf,'sn_gls','nbt') if lv>1 else None
                    for zz in(3.35,5.7):b.box(0,l,-.02,.0,zz-.02,zz+.02,'sn_frk','n')
                    b.box(-.015,.015,-.015,0,z0,zf,'sn_frk','nbt')
                    if lv>1:
                        for zz in(2.2,5.7,7.3):b.ball(.05,0,-.05,zz,'steel',6)
        # doors: two groups of dark metal frames beside the column
        for a,n in((.4,4),(8.4,5)):
            for k in range(n):
                x=a+1.5*k;y=.95+6.6*(1-(x+.7)/L)**1.35-.55
                for u in(0,1.42):b.box(x+u,x+u+.08,y,y+.35,z0,3.3,'sn_frk','bt')
                b.box(x,x+1.5,y,y+.35,3.2,3.36,'sn_frk','');Q(b,x+.08,x+1.42,z0,3.2,y+.12,'glass')
                if lv>0:b.tube((x+.75,y+.05,1.6),(x+.75,y+.05,2.7),.02,'steel',6);b.box(x+.73,x+.77,y+.08,y+.12,z0,3.2,'sn_frk','nb')
        # round column and hung glass canopy
        cx,cy=8.6,1.9;b.lathe([(.78,z0),(.78,z0+.12),(.62,z0+.3),(.54,z0+.9),(.52,zf)],'sn_cop',28 if lv>1 else 14,cx,cy)
        b.box(.05,cx+2.6,.15,3.3,4.25,4.33,'sn_gls','');b.box(.05,cx+2.7,.05,.22,4.15,4.42,'white','');b.box(cx+2.5,cx+2.7,.05,3.4,4.15,4.42,'white','')
        if lv>0:
            for k in range(8):x=.4+1.45*k;b.box(x-.04,x+.04,.2,3.4,4.05,4.25,'white','')
            for y in(1.2,2.2):b.box(.05,cx+2.6,y-.05,y+.05,3.95,4.1,'white','')
            for x in(cx-3.6,cx+2.3):
                b.tube((cx,cy-.5,6.3),(x,.6,4.4),.05,'white',6)
            b.box(cx-.06,cx+.06,cy-.62,cy-.5,5.0,6.5,'white','')
        # terrace with granite steps; planter wall at the north end
        L1=28.5;b.box(-.0,L1,.0,XF-X1,0,z0,'sn_gran','nb');b.box(L1,L,.0,XF-X1,0,z0,'sn_gran','nb')
        for i in range(6):o=.36*(5-i);b.prism([(-3.4-o*.8,-.05),(-3.4-o*.4,-.55-o),(L1+.2,-.55-o),(L1+.2,.0),(0,0)],.15*i,.15*(i+1),'sn_gran')
        b.box(L1+.2,L+.05,-2.6,0,0,1.15,'sn_conc','nb');b.face([(L1+.5,-2.3,1.152),(L-.2,-2.3,1.152),(L-.2,-.1,1.152),(L1+.5,-.1,1.152)],'soil')
        # bronze name on the south pylon
        if lv>=0:
            for i,t in enumerate('观畴园'):text(b,t,-2.35,0,9.25-i*1.55,1.3,'sn_bronze',XK,.16)
            board(b,-1.5,.45,.9,.55,-.05,'ink')
    b.face([(X1,yb,zt-.6),(XF-.5,yb,zt-.6),(XF-.5,yc,zt-.6),(X1,yc,zt-.6)],'sn_terr')
    if lv>0:
        for k in range(1,18):y=yb+(yc-yb)*k/18;b.box(X1,XF-.55,y-.02,y+.02,zt-.6,zt-.585,'sn_joint','b')
# ================================================================== 平斋 善斋 明斋
CS=sty(cv=(.5,),rh=(.70,),ex=(('v',.25,.7,1),('v',.75,.7,1),('h',.35,0,1),('h',.85,0,1)),fr='sn_fr',sill=None,rev=.16,ac=.45,sold=1)
def zz(b,x,w,z0,z1):
    """herringbone panel, 1.5 cm proud"""
    if LV>=0:Q(b,x-w/2,x+w/2,z0,z1,-.014,'sn_zig')
def ping(s):
    b,lv,rng=s.b,s.lv,s.rng;m='sn_pink';top=10.9;c0=1.85;G=[(1.25,2.0),(4.85,1.85),(8.05,1.8)];rows=[(z,h,CS if z>2 else dict(CS,ac=0)) for z,h in G];st='sn_wash'
    def win3(L,cx,skip=()): # the window rhythm of the front, counted from the axis
        o=[3.55]
        while o[-1]+3.3<L/2:o.append(o[-1]+2.62)
        return [(cx+e*x,1.08) for x in o for e in(-1,1) if .7<cx+e*x<L-.7]
    def wall_(L,b,cols,ops=(),skip=()):
        O=grid(cols,rows,skip);wl(b,0,L,0,top,m,O+list(ops),lv,rng)
        if lv>=0:
            for a,d in (((-.03,c0+27-1.8),(c0+27+1.8,L+.03)) if ops else ((-.03,L+.03),)):b.box(a,d,-.03,0,1.12,1.24,st,'n');b.box(a,d,-.05,0,0,.4,st,'nb')
            for x,w in cols:
                for k in(1,2):
                    if not any(a<x<c and e<G[k][0]<g for a,c,e,g in skip):zz(b,x,w+.1,G[k-1][0]+G[k-1][1]+.28,G[k][0]-.12)
                if lv>0:
                    for z,h in G:
                        if not any(a<x<c and e<z+h/2<g for a,c,e,g in skip):b.box(x-w/2-.07,x+w/2+.07,-.05,.02,z-.10,z,m,'n')
    q=[(-27,-15.7),(30.8,-15.7),(30.8,-8.6),(7.2,-8.6),(7.2,6.1),(30.6,6.1),(30.6,13.9),(-26.9,13.9),(-26.9,6.1),(-2.0,6.1),(-2.0,-8.6),(-27,-8.6)]
    def side(i,L,b):
        if i==0:
            cx=c0+27;O=[]
            for z,h in G[1:]:
                for d,w in((-.74,.42),(0,.86),(.74,.42)):O.append((cx+d-w/2,cx+d+w/2,z,z+h,sty(cv=() if w<.5 else (.5,),rh=(.7,),ex=(('h',.35,0,1),('h',.85,0,1)),fr='sn_fr',sill=None,rev=.16)))
            wall_(L,b,win3(L,cx),O+[(cx-1.55,cx+1.55,.18,3.75,None)],[(cx-3.0,cx+3.0,0,4)])
            if lv>0:acu(b,cx,G[2][0]-.75);[zz(b,cx,2.0,G[1][0]+G[1][1]+.28,G[2][0]-.12)]
            with b.at(cx,0):portal(b)
        else:wall_(L,b,[(x,w) for x,w in bays(L,2.75,.8,1.05)])
        if lv>0 and L>20:
            for x in(L*.27,L*.73):b.box(x-.045,x+.045,-.11,-.02,.1,top-.3,'sn_duct','b')
    def portal(b):
        """washed-stone gate of ref 平齋.jpg"""
        dp=1.9;hw=1.55
        for e in(-1,1):
            X=lambda a,d:(min(e*a,e*d),max(e*a,e*d))
            b.box(*X(1.75,2.85),-dp,0,0,5.85,st,'nb');b.box(*X(1.55,1.75),-dp+.12,0,0,5.75,st,'nb');b.box(*X(2.85,2.97),-dp+.12,0,0,5.6,st,'nb') # stepped angles
            b.box(*X(1.70,2.90),-dp-.05,0,5.85,5.97,st,'n');b.box(*X(1.64,2.97),-dp-.11,0,5.97,6.10,st,'n');b.box(*X(1.70,2.90),-dp-.05,0,6.10,6.32,st,'n')
            if lv>=0:b.box(*X(2.10,2.52),-dp-.07,-dp,3.85,4.75,st,'n');b.box(*X(2.18,2.44),-dp-.12,-dp-.07,4.0,4.6,st,'n');b.box(*X(2.20,2.42),-dp-.05,-dp,3.65,3.85,st,'n')
            b.box(*X(.80,1.02),.62,1.05,.18,3.05,'sn_plq','nb')
        b.box(-1.62,1.62,-dp+.18,0,3.75,5.55,st,'n');b.box(-1.62,1.62,-dp+.10,0,5.35,5.55,st,'n');b.box(-1.62,1.62,-dp+.08,-dp+.18,4.78,4.86,'sn_washd','n');b.box(-1.62,1.62,-dp+.08,-dp+.18,5.14,5.2,'sn_washd','n')
        if lv>0:
            for k in range(-5,6):b.box(k*.27-.02,k*.27+.02,-dp+.165,-dp+.18,4.88,5.12,'sn_washd','n')
        if lv>=0:text(b,'齋',-.52,-dp+.18,4.02,.46,'ink',WB,.05);text(b,'平',.52,-dp+.18,4.02,.46,'ink',WB,.05)
        for e in(-1,1):b.face([(e*hw,0,.18),(e*hw,1.05,.18),(e*hw,1.05,3.75),(e*hw,0,3.75)][::(1 if e<0 else -1)],m)
        b.face([(-hw,0,3.75),(-hw,1.05,3.75),(hw,1.05,3.75),(hw,0,3.75)],'render_white');Q(b,-hw,hw,.18,3.75,1.05,m);b.box(-1.02,1.02,.62,1.05,3.05,3.3,'sn_plq','n')
        with b.at(0,.98):leafdoor(b,-.8,.8,.18,3.05,0,'sn_door',2,.5) if lv>=0 else Q(b,-.8,.8,.18,3.05,0,'sn_door')
        b.box(-1.75,1.75,-dp-.35,1.05,0,.18,'sn_gran','nb')
    walls(b,q,side);eave(b,q,top,.5,st)
    k=.50;ov=.5
    roof(b,[Pitch(R(-27,30.8,-15.7,-8.6),top,k,None,ov),Pitch(R(-26.9,30.6,6.1,13.9),top,k,None,ov),Pitch(R(-2.0,7.2,-15.7,13.9),top,k,None,ov)],'sn_tile',.10)
    b.box(c0-2.6,c0+2.6,-15.75,-14.9,top-.1,top+1.0,m,'b');b.box(c0-2.7,c0+2.7,-15.85,-14.8,top+1.0,top+1.15,st,'')
    b.box(-14.5,-2.0,-8.6,-5.4,0,3.4,m,'bs');b.box(-14.7,-2.0,-8.6,-5.2,3.4,3.6,'sn_conc','s') # lean-to in the west court
    if lv>=0:s.chimney(3.2,2.5,top+1,top+3.6,m,.7,.6);s.chimney(-13,-11.2,top+1,top+2.4,m,.7,.6)
def shan(s):
    b,lv,rng=s.b,s.lv,s.rng;m='sn_pink';top=11.5;W=sty(cv=(.5,),rh=(.70,),fr='sn_frk',sill=None,rev=.16,ac=.12,sold=1);rows=[(1.45,1.9,W),(4.95,1.85,W),(8.3,1.8,W)];st='sn_washd';q=R(-24.4,36.5,-5.1,7.5);c=30.45
    def side(i,L,b):
        cols=[(c+d,1.45) for d in(-1.8,1.8)]+[(c+e*(5.8+3.55*k),1.45) for k in range(7) for e in(-1,1)] if i==0 else bays(L,3.55,1.0,1.4)
        O=grid(cols,rows,[(c-5.4,c+5.4,0,4)] if i==0 else ())
        if i==0:O+=[(c-1.0,c+1.0,.45,3.2,None),(c-2.65,c-1.75,1.5,3.15,None),(c+1.75,c+2.65,1.5,3.15,None)]
        wl(b,0,L,0,top,m,O,lv,rng)
        if lv>=0:
            for o in O:
                if o[4] and lv>0:b.box(o[0]-.08,o[1]+.08,-.05,.02,o[2]-.12,o[2],m,'n')
            for a,d in(((-.05,c-3.7),(c+3.7,L+.05)) if i==0 else ((-.05,L+.05),)):b.box(a,d,-.05,0,0,.75,'sn_gran','nb')
        if i==0:
            with b.at(c,0):porch(b)
    def porch(b):
        d=2.0
        for e in(-1,1): # brick piers with a second, set-back pier inside
            X=lambda a,k:(min(e*a,e*k),max(e*a,e*k))
            b.box(*X(3.75,4.75),-d,-.0,.5,3.55,m,'nbt');b.box(*X(3.65,4.85),-d-.1,0,0,.5,'sn_gran','nb');b.box(*X(3.05,3.6),-d+.75,0,.45,3.4,m,'nbt')
            b.box(*X(3.68,4.82),-d-.06,0,3.45,3.62,st,'n')
            if lv>=0:
                board(b,e*4.25,2.45,.72,.5,-d,'sn_bsteel' if e<0 else 'sn_brass');board(b,e*4.25,1.92,.72,.5,-d)
                if e>0:board(b,e*4.25,1.4,.72,.5,-d)
                b.box(*X(1.28,1.45),-.12,0,2.45,2.8,'globe','n')
            Q(b,*X(1.75,2.65),1.5,3.15,.12,'glass')
            if lv>0:
                x0,x1=X(1.75,2.65);x_=(x0+x1)/2
                for (a,z),(f,g) in(((x0,1.5),(x1,2.32)),((x0,2.32),(x1,1.5)),((x0,2.32),(x1,3.15)),((x0,3.15),(x1,2.32)),((x_,1.5),(x_,3.15)),((x0,2.32),(x1,2.32)),((x0,1.52),(x1,1.52)),((x0,3.13),(x1,3.13)),((x0+.02,1.5),(x0+.02,3.15)),((x1-.02,1.5),(x1-.02,3.15))):b.tube((a,.10,z),(f,.10,g),.018,'sn_frk',4)
        b.box(-4.75,4.75,-d-.02,0,3.62,4.32,st,'n');b.box(-5.15,5.15,-d-.45,0,4.32,4.68,'sn_wash','n');b.box(-5.25,5.25,-d-.55,0,4.68,4.80,'sn_wash','n');b.box(-4.95,4.95,-d-.2,0,4.22,4.32,st,'n')
        if lv>=0:text(b,'齋',-.95,-d-.02,3.75,.48,'ink',WB,.05);text(b,'善',.95,-d-.02,3.75,.48,'ink',WB,.05)
        b.box(-3.65,3.65,-d+.15,0,0,.45,'sn_gran','nb')
        for i in range(2):b.box(-3.65,3.65,-d+.15-.34*(2-i),-d+.15,0,.15*(i+1),'sn_gran','nb')
        with b.at(0,.18):
            b.box(-1,1,0,.2,.45,3.2,'sn_door','nb')
            if lv>=0:
                for e in(-1,1):
                    k=e*.5;b.box(k-.46,k+.46,-.045,0,.5,3.12,'sn_door','n')
                    for z in(1.75,2.45):
                        Q(b,k-.26,k+.26,z,z+.52,-.05,'glass')
                        if lv>0:
                            for u,v,f,g in((-.26,0,.26,.52),(-.26,.52,.26,0),(0,0,0,.52),(-.26,.26,.26,.26)):b.tube((k+u,-.055,z+v),(k+f,-.055,z+g),.013,'sn_door',4)
                    for u in(-.2,.2):b.box(k+u-.14,k+u+.14,-.07,-.045,.65,1.5,'sn_door','n')
                    b.box(e*.09-.015,e*.09+.015,-.13,-.06,1.4,1.95,'iron','n')
    walls(b,q,side);b.sweep(q,[(0,top-.5),(.10,top-.46),(.10,top-.34),(0,top-.3)],st,True);flat(b,q,top-.75,.75,'sn_roofd','sn_cop',.16,.32)
    b.box(-1.5,-1.1,-4.8,7.2,top-.75,top+.25,m,'b') # step between the two halves of the roof
    if lv>=0:s.clutter(R(-22,35,-3,6),top-.75,9)
def ming(s):
    b,lv,rng=s.b,s.lv,s.rng;m='sn_buff';top=11.8;st='sn_ming';sp='sn_mingl'
    W=sty(cv=(.5,),rh=(.68,),fr='sn_frk',sill=None,rev=.16,ac=.10,sold=1);N=sty(cv=(),rh=(.62,),fr='sn_frk',sill=None,rev=.16,sold=1);G=[(1.95,2.0),(5.5,2.0),(9.0,1.9)];rows=[(z,h,W) for z,h in G]
    P=[(-40.6,15.5),(-40.4,-7.6),(-25.0,-19.5),(37.4,-19.4),(46.0,-11.3),(45.6,17.2)];wd=11.2
    def off(P,d):
        n=[]
        for p,r_ in zip(P,P[1:]):l=math.dist(p,r_);n.append((-(r_[1]-p[1])/l,(r_[0]-p[0])/l))
        o=[]
        for i,p in enumerate(P):
            a,c=n[max(i-1,0)],n[min(i,len(n)-1)];u=(a[0]+c[0],a[1]+c[1]);k=2/(u[0]**2+u[1]**2);o.append((p[0]+u[0]*k*d,p[1]+u[1]*k*d))
        return o
    I=off(P,wd);q=P+I[::-1]
    def side(i,L,b):
        c=L/2;cols=bays(L,3.35,1.0,1.25)
        if i==2:
            e=[5.0]+[5.0+3.0+3.3*k for k in range(7)];cols=[(c+f*x,1.25 if x>5 else .75) for x in e for f in(-1,1) if x<c-1.2]
            O=[(x-w/2,x+w/2,z,z+h,W if w>1 else N) for x,w in cols for z,h in G];O+=[(c-3.02,c+3.02,.8,4.15,None)]
            wl(b,0,L,0,top,m,O,lv,rng)
            with b.at(c,0):centre(b)
        else:wl(b,0,L,0,top,m,[o for o in grid(cols,rows)],lv,rng);O=grid(cols,rows)
        if lv>=0:
            for a,d in(((-.03,c-3.8),(c+3.8,L+.03)) if i==2 else ((-.03,L+.03),)):b.box(a,d,-.06,0,0,1.7,'sn_ming','nb');b.box(a,d,-.12,0,1.62,1.78,'sn_ming','n')
            if lv>0:
                for o in O:
                    if o[4]:b.box(o[0]-.08,o[1]+.08,-.05,.02,o[2]-.12,o[2],m,'n')
                for x in((c-7,c+7,2,L-2) if i==2 else (L*.5,) if L>15 else ()):b.box(x-.06,x+.06,-.17,-.05,.2,top-.3,'white','b')
    def centre(b):
        """washed-stone middle bay with fluted pilasters and the half-octagon porch of ref 明齋.jpg"""
        for a,d in((-3.75,-3.02),(3.02,3.75)):b.box(a,d,-.18,0,0,4.6,st,'nb')
        b.box(-3.75,3.75,-.14,0,4.15,5.5,st,'n')
        for z0,z1 in((7.5,9.0),(10.9,top-.05)): # fluted spandrels
            b.box(-3.1,3.1,-.10,0,z0,z1,st,'n')
            if lv>0:
                for a,d in((-3.0,-1.75),(-1.1,1.1),(1.75,3.0)):
                    n=int((d-a)/.14)
                    for k in range(n):x=a+(d-a)*(k+.5)/n;b.box(x-.035,x+.035,-.125,-.10,z0+.38 if z0<8 else z0+.1,z1-.12,st,'nbt')
        for z,h in((5.5,2.0),(9.0,1.9)):
            for a,d,cv in((-3.02,-1.72,(.5,)),(-1.10,1.10,(.25,.5,.75)),(1.72,3.02,(.5,))):pnb(b,a,d,z,z+h,-.16,.04,sty(cv=cv,rh=(.62,),fr='sn_frk',g=(('sn_gl1',3),('sn_gls',2),('glass',2))),lv,rng)
        for a,d in((-3.72,-3.02),(-1.72,-1.10),(1.10,1.72),(3.02,3.72)):
            b.box(a,d,-.26,0,4.6,top-.05,st,'nb')
            if lv>=0:
                n=5 if lv>1 else 3
                for k in range(n):x=a+(d-a)*(k+.5)/n;w=(d-a)/n*.30;b.box(x-w,x+w,-.30,-.26,4.8,top-.2,st,'n' if lv>1 else 'nbt')
        b.box(-3.85,3.85,-.36,0,top-.25,top+.25,st,'n')
        # doors
        with b.at(0,.35):
            Q(b,-3.02,3.02,.8,4.15,0,'sn_door');X=[-2.95,-2.0,-1.02,0,1.02,2.0,2.95]
            for a,d in zip(X,X[1:]):
                Q(b,a+.07,d-.07,3.35,4.05,-.01,'glass')
                if lv>=0:
                    Q(b,a+.2,d-.2,1.75,3.0,-.052,'glass');b.box(a+.05,d-.05,-.05,0,.85,3.2,'sn_door','n');b.box(a+.2,d-.2,-.075,-.05,1.05,1.55,'sn_door','n')
                    if lv>0:x=(a+.16) if X.index(a)%2 else d-.16;b.tube((x,-.12,1.55),(x,-.12,2.35),.02,'steel',6)
        for e in(-1,1):b.face([(e*3.02,0,.8),(e*3.02,.35,.8),(e*3.02,.35,4.15),(e*3.02,0,4.15)][::(1 if e<0 else -1)],st)
        b.face([(-3.02,0,4.15),(-3.02,.35,4.15),(3.02,.35,4.15),(3.02,0,4.15)],st)
        # porch: entablature on two octagonal posts
        g=[(-3.45,-.1),(-1.62,-2.0),(1.62,-2.0),(3.45,-.1)]
        for (o,z0,z1) in((.0,4.2,4.62),(.10,4.62,4.80),(.16,4.80,4.92),(-.04,4.92,5.92)):
            gg=[(x*(1+o/3.45),y-o if y<-1 else y) for x,y in g];b.prism(gg,z0,z1,sp if o<0 else st,True,True)
        if lv>0:
            for (p,r_) in zip(g,g[1:]):
                l=math.dist(p,r_)
                with edge(b,p,r_):
                    n=int(l/.17)
                    for k in range(n):x=l*(k+.5)/n;b.box(x-.045,x+.045,-.11,0,4.60,4.74,'sn_stoned','nt')
        b.box(-1.18,1.18,-2.0,-1.96,5.05,5.78,sp,'n') if lv>=0 else None
        if lv>=0:
            for a,d,z0,z1 in((-1.18,1.18,5.78,5.83),(-1.18,1.18,5.02,5.07),(-1.2,-1.15,5.05,5.8),(1.15,1.2,5.05,5.8)):b.box(a,d,-2.03,-1.96,z0,z1,st,'n')
            text(b,'齋',-.45,-2.0,5.2,.44,'ink',WB,.05);text(b,'明',.45,-2.0,5.2,.44,'ink',WB,.05)
        for e in(-1,1):
            f=lambda r,z:[(e*1.62+r*math.cos(math.radians(22.5+45*k)),-1.95+r*math.sin(math.radians(22.5+45*k)),z) for k in range(8)]
            for r0,r1,z0,z1 in((.47,.47,.8,.98),(.42,.40,.98,5.95),(.40,.30,5.95,6.12)):
                A,B_=f(r0,z0),f(r1,z1)
                for k in range(8):b.face([A[k],A[(k+1)%8],B_[(k+1)%8],B_[k]],sp if z0<5.9 else st)
            b.fill(f(.30,6.12),st);b.fill(f(.47,.98),sp)
            if lv>=0:b.ball(.11,e*1.62,-2.42,4.88,'z_or_',10)
        for e in(-1,1):b.box(e*3.55-.28,e*3.55+.28,-.32,0,0,6.0,sp,'nb')
        for i in range(5):o=.34*(4-i);b.prism([(-3.9-o*1.1,0),(-3.9-o*1.1,-.35),(-2.1-o*.7,-2.55-o),(2.1+o*.7,-2.55-o),(3.9+o*1.1,-.35),(3.9+o*1.1,0)],.16*i,.16*(i+1),'sn_gran')
    walls(b,q,side);eave(b,q,top,.6,'sn_ming');n=len(P)-1
    roof(b,[Pitch([P[i],P[i+1],I[i+1],I[i]],top,.46,'h'+('h' if i==n-1 else 'g')+'h'+('h' if i==0 else 'g'),.6,0) for i in range(n)],'sn_tile',.10)
    if lv>=0:s.chimney(-18,-11.6,top+.8,top+3.4,m,.8,.6);s.chimney(25,-11.4,top+.8,top+3.4,m,.8,.6)
PLAIN['z_or_']=((.22,.075,.015),.5,.1)
# ================================================================== 十四 - 十八宿舍 and the sheds
DW=sty(cv=(.5,),rh=(.68,),fr='frame_white',sill='sn_white',lint='sn_white',lh=.14,lo=.13,rev=.14,so=.12,se=.10,sh=.10,g=(('glass',4),('sn_gl1',3),('sn_gls',2),('sn_curt',2)))
def dorm(s,cage=.3):
    """70 m slab of three storeys: ten flat-roofed brick boxes with white parapets step out on the north side, enclosed balconies on the south (ref 十四-十八宿舍.jpg, north side of 16)"""
    b,lv,rng=s.b,s.lv,s.rng;m='sn_brn';X=[p[0] for p in s.fp];Y=[p[1] for p in s.fp];x0,x1,y0,y1=min(X),max(X),min(Y),max(Y);F=[.45,3.4,6.35];ye=9.35;yn=y1-3.3;ys=y0+2.6;L=x1-x0;gap=3.2;pw=(L-gap)/10;bw=4.35;U=[x0+(pw*i if i<5 else pw*i+gap) for i in range(10)]
    rows=[(f+.95,1.55,DW) for f in F]
    # north
    with b.at(x1,y1,0,180):
        for u in U:
            a=x1-u-pw+(pw-bw)/2;c=a+bw
            with b.at(a,0):
                O=grid([(.95,.98),(3.35,.98)],rows);wl(b,0,bw,0,9.45,m,O,lv,rng);b.box(-.06,bw+.06,-.06,3.3,9.45,10.0,'sn_white');b.face([(.25,.25,10.004),(bw-.25,.25,10.004),(bw-.25,3.2,10.004),(.25,3.2,10.004)],'sn_roof')
                for e,x in((0,0),(1,bw)):
                    with b.at(x,3.3 if e==0 else 0,0,-90 if e==0 else 90):wl(b,0,3.3,0,9.45,m,(),lv,rng)
                if lv>0:
                    for f in F[1:]:
                        if rng.random()<cage*.6: # window cage with drying racks
                            xx=rng.choice((.95,3.35))
                            for k in range(7):b.box(xx-.6+.2*k-.012,xx-.6+.2*k+.012,-.5,-.476,f+.7,f+2.1,'sn_frg','')
                            for zz_ in(f+.7,f+1.4,f+2.1):b.box(xx-.62,xx+.62,-.5,-.47,zz_-.012,zz_+.012,'sn_frg','');b.box(xx-.62,xx-.59,-.5,0,zz_-.012,zz_+.012,'sn_frg','n');b.box(xx+.59,xx+.62,-.5,0,zz_-.012,zz_+.012,'sn_frg','n')
                    if rng.random()<.6:acu(b,rng.choice((1.1,3.2)),rng.choice(F[1:])+.05)
        # recessed wall between the boxes: whitened infill, a wider window per floor
        for i in range(11):
            z0_=0
        Lr=L;cols=[];ed=sorted((x1-u-pw+(pw-bw)/2) for u in U);seg=[(0,ed[0])]+[(a+bw,c) for a,c in zip(ed,ed[1:])]+[(ed[-1]+bw,L)]
        for a,c in seg:
            if c-a<.15:continue
            W2=dict(DW,cv=(.33,.67)) if c-a>3 else DW;O=grid([((a+c)/2,min(1.75,c-a-.4))],[(f+.75,1.75,W2) for f in F]) if c-a>1.2 else []
            with b.at(0,3.3):
                wl(b,a,c,0,ye,'render_white',O,lv,rng)
                if lv>0:
                    for f in F:
                        if rng.random()<.75 and c-a>1.6:acu(b,(a+c)/2+rng.uniform(-.3,.3),f-.05)
    # south: balconies glazed in
    with b.at(x0,y0):
        for i,u in enumerate(U):
            a=u-x0+.6;c=a+pw-1.2
            with b.at(a,0):
                w=c-a
                for k,f in enumerate(F):
                    b.box(0,w,0,2.6,f-.12 if k else 0,f+.0,'sn_white','n' if k else 'nb');wl(b,0,w,f,f+1.0,'render_cream' if i%3 else m,(),lv,rng);pn(b,0,w,f+1.0,f+2.83 if k<2 else 9.25,0,dict(DW,cv=(.2,.4,.6,.8),rh=(.7,)),lv,rng)
                    for e,x in((0,0),(1,w)):
                        with b.at(x,2.6 if e==0 else 0,0,-90 if e==0 else 90):wl(b,0,2.6,f,f+2.95,m,(),lv,rng)
                b.box(-.1,w+.1,-.15,2.6,9.25,9.45,'sn_white','n');b.face([(.1,.05,9.454),(w-.1,.05,9.454),(w-.1,2.55,9.454),(.1,2.55,9.454)],'sn_roofl')
                if lv>0 and rng.random()<.7:acu(b,rng.uniform(.6,w-.6),rng.choice(F)+.2)
        with b.at(0,2.6):
            ed=[u-x0+.6 for u in U];seg=[(0,ed[0])]+[(a+pw-1.2,c) for a,c in zip(ed,ed[1:])]+[(ed[-1]+pw-1.2,L)]
            for a,c in seg:wl(b,a,c,0,ye,m,grid([((a+c)/2,1.5)],rows) if c-a>2.5 else (),lv,rng)
    # gable ends and roof
    h=3.0;ym=(ys+yn)/2+.2
    for x,A in((x1,90),(x0,-90)):
        with b.at(x,ys if A==90 else yn,0,A):
            D=yn-ys;wl(b,0,D,0,ye,m,grid([(D/2,1.0)],rows),lv,rng);p=(ym-ys) if A==90 else (yn-ym);b.face([(0,0,ye),(D,0,ye),(p,0,ye+h)],m)
    k0,k1=h/(ym-ys),h/(yn-ym);o=.45;g=.35
    for t,mm in((0,'sn_roofl'),(1,'sn_roof')):
        if t==0:v=[(x0-g,ys-o,ye-o*k0),(x1+g,ys-o,ye-o*k0),(x1+g,ym,ye+h),(x0-g,ym,ye+h)]
        else:v=[(x1+g,yn+o,ye-o*k1),(x0-g,yn+o,ye-o*k1),(x0-g,ym,ye+h),(x1+g,ym,ye+h)]
        b.face([(x,y,z+.14) for x,y,z in v],mm);b.face(v[::-1],'sn_conc')
        for a,c in((v[0],v[1]),(v[1],v[2]),(v[3],v[0])):b.face([a,c,(c[0],c[1],c[2]+.14),(a[0],a[1],a[2]+.14)],'sn_conc')
    ridge(b,(x0-g,ym,ye+h+.14),(x1+g,ym,ye+h+.14),.12,'sn_roofd')
    if lv>=0:
        for u in U:b.box(u+pw/2-.3,u+pw/2+.3,yn+.5,yn+1.0,9.4,10.7,m,'b')
    if s.id==226669863:ivy(b.at(x1,y1,0,180),0,L,0,8.2,-.03,rng,.46,[],1.2,.8);b.pop()
def low(s,st,m,S,rf,h0=.3,ph=.4,doors=()):
    """plain low block on its footprint"""
    b,lv,rng=s.b,s.lv,s.rng;q=ortho(s.fp);top=h0+sum(st)+ph;rows=[];z=h0
    for h in st:rows.append((z+.95,min(1.7,h-1.4),S));z+=h
    def side(i,L,b):
        c=bays(L,3.4,.8,1.5);O=grid(c,rows);D=[]
        if i in doors and c:
            x=c[len(c)//2][0];O=[o for o in O if not(o[0]<x<o[1] and o[2]<st[0])];D=[(x-.8,x+.8,h0,h0+2.4,sty(cv=(.5,),rh=(.78,),fr='frame_green',sill='granite'))]
        wl(b,0,L,0,top,m,O+D,lv,rng)
        for d in D:b.box(d[0]-.4,d[1]+.4,-1.3,0,h0+2.6,h0+2.75,'sn_conc','n');b.box(d[0]-.3,d[1]+.3,-1.2,0,0,h0,'sn_gran','nb')
        if lv>=0:b.box(-.04,L+.04,-.04,0,0,.5,'sn_conc','nb')
    walls(b,q,side);flat(b,q,top-ph,ph,rf,'sn_conc',.14,.25,.10);return q,top-ph
def d14(s):
    q,z=low(s,[3.1,3.0],'sn_brn',DW,'sn_roof',doors=(1,))
def d18(s):
    q,z=low(s,[3.2,3.1],'sn_brn',DW,'sn_roofd',doors=(0,2));s.b.box(-1,.0,0,1,z,z+1.0,'sn_brn','b')
def lab(s):
    """unnamed laboratory annexe of the medical building (satellite: flat roof crowded with ducts, lower west end)"""
    b,lv,rng=s.b,s.lv,s.rng;m='sn_tan';S=sty(cv=(.5,),rh=(.7,),fr='alu_white',sill='sn_conc',ac=.15);x1,y0,y1=60.9,-7.3,6.8;a=-10.6
    for (u,v,w,x),F in(((-29.2,-17.1,-2.8,y1),2),((-17.1,a,y0,y1),2),((a,x1,y0,y1),3)):
        top=.3+3.7*F+.8;q=R(u,v,w,x)
        def side(i,L,b):
            if u<a and i==1 and v!=a:pass
            wl(b,0,L,0,top,m,[] if (i==1 and v<x1) or (i==3 and u>-29) else grid(bays(L,3.6,.8,1.9),[(.3+3.7*k+1.0,1.9,S) for k in range(F)]),lv,rng)
            if lv>=0:b.box(-.04 if i in(0,3) else 0,L,-.04,0,0,.6,'sn_conc','nb')
        walls(b,q,side);flat(b,q,top-.7,.7,'sn_roof','sn_cop')
        if F==3:ducts(b,rng,-8,12,-4.5,5,top-.7,6,'x');ducts(b,rng,14,34,-5,5,top-.7,7,'x');ducts(b,rng,36,55,-2,5.5,top-.7,6);b.box(38,49,-5.5,-1.5,top-.7,top+1.6,m,'b')
def plant(s):
    """walled open cooling plant north of 人环楼: two cells between white walls"""
    b,rng=s.b,s.rng;q=s.fp;b.fill([(x,y,.15) for x,y in q],'sn_conc')
    x0,x1=-4.6,5.0
    for y0,y1 in((-9.0,-1.6),(-1.0,5.4)):
        b.box(x0,x1,y0,y0+.25,0,4.2,'render_white','b');b.box(x0,x1,y1-.25,y1,0,4.2,'render_white','b');b.box(x0,x0+.25,y0+.25,y1-.25,0,4.2,'render_white','bns');b.box(x1-.25,x1,y0+.25,y1-.25,0,4.2,'render_white','bns')
        for k in range(2):
            b.box(x0+1+4*k,x0+4.2+4*k,y0+1.2,y1-1.2,.15,3.4,'sn_duct','b');b.lathe([(1.0,3.4),(1.1,3.9),(1.0,3.92),(0,3.7)],'acbox',12,x0+2.6+4*k,(y0+y1)/2) if LV>=0 else None
def shed(s):low(s,[3.2],'sn_brn',DW,'sn_roofl',doors=(0,))
from b_guanchou import guanchou                       # 观畴园 (万人食堂), rebuilt from photographs: research/b_guanchou.md
SPEC={83801034:chem,85480383:hetian,85480382:link,1337324769:newchem,757329007:biomed,451335316:renhuan,33432033:guanchou,226667023:ping,83810434:shan,83810503:ming,226669858:dorm,226669863:dorm,915707510:d14,915707511:d18,226936293:lab,1526557810:plant,1596164281:shed}
build=zone(SPEC)
if os.environ.get('SN_CHECK'):print('missing',set(json.load(open(ROOT+'/data/zones.json'))['sci_north'])-set(SPEC))
