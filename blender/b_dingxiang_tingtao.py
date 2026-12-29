"""听涛园餐厅 (OSM 80342046), 丁香园餐厅 (80342091), 宁斋 = former 闻馨园餐厅 (84652150).  Facts, photo list and what is inferred: research/b_dingxiang_tingtao.md.
Most fronts were measured on elevations rectified from street-view panoramas (research/bpano.py): positions good to about .2 m, heights to .15 m; the present state (2024-26 photos) is laid over them.
Every part is written in its own local frame, placed with loc(s, world x, y, angle)."""
from zkit import *
import glob as _g
def hx(h):return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in(0,2,4)])
PLAIN.update(dt_white=(hx('CFCDC4'),.75,0),dt_sold=(hx('8A4132'),.8,0),dt_joint=(hx('33201B'),.95,0),dt_brown=(hx('2E211C'),.45,.1),dt_post=(hx('D8D6CE'),.75,0),dt_gold=(hx('B08A48'),.4,.55),dt_plinth=(hx('A8A59B'),.85,0),dt_dkstep=(hx('4B4A49'),.7,0),dt_black=(hx('1C1C1E'),.3,.1),
  dt_cream=(hx('CDBB8F'),.8,0),dt_cap=(hx('4A4038'),.8,0),dt_corr=(hx('9AA0A0'),.5,.2),dt_dkroof=(hx('45454A'),.7,0),dt_glroof=(hx('5F7A74'),.15,0),dt_duct=(hx('A9AEB1'),.4,.45),dt_awn=(hx('C9CDCB'),.7,0),dt_awnd=(hx('7D8790'),.7,0),dt_warm=(hx('8C7B62'),.5,0),dt_soff=(hx('C9C3B3'),.8,0),dt_blue=(hx('2F6FA8'),.45,.1),dt_steeld=(hx('35302D'),.45,.2),
  dt_rend=(hx('8F8D85'),.9,0),dt_rendd=(hx('78756E'),.9,0),dt_cone=(hx('62615D'),.7,.05),dt_canop=(hx('CBD0C6'),.35,0),dt_canopu=(hx('B5BAB0'),.5,0),dt_pvc=(hx('E4E6E6'),.4,0),dt_red=(hx('A51C2A'),.5,0),dt_letr=(hx('C8553D'),.5,0),dt_strip=(hx('4A3A33'),.6,.1),dt_far=(hx('545D5F'),.35,0),dt_box=(hx('241B18'),.6,0),dt_rust=(hx('7A4326'),.85,.1),dt_seam=(hx('74777A'),.55,.15),dt_seaml=(hx('8D9194'),.5,.2),dt_vault=(hx('A99C7E'),.35,0),dt_step=(hx('918A7E'),.9,0),dt_vaultg=(hx('8A7450'),.45,0),dt_postb=(hx('6F8299'),.5,.2),dt_shed=(hx('B9BDB6'),.4,0),dt_inox=(hx('7F7E7A'),.35,.6),dt_plate=(hx('8E948F'),.5,.1),dt_brd=(hx('6B655C'),.7,0),dt_tileb=(hx('A98F78'),.8,0),dt_sign=(hx('B98E4E'),.45,.4),dt_tile=(hx('C3BFB5'),.45,0),dt_tile1=(hx('AFA99D'),.6,0),dt_tile2=(hx('B3A48C'),.6,0),dt_tankt=(hx('6FA8A4'),.5,0),dt_pipeg=(hx('3C4A40'),.6,.1),dt_tilej=(hx('A9A599'),.7,0),dt_louv=(hx('9A9C9A'),.5,.2),
  dt_panj=(hx('5B554B'),.95,0),dt_fas=(hx('A4A19B'),.85,0),dt_under=(hx('9C9284'),.9,0),dt_alu=(hx('2C3238'),.45,.2),dt_trav=(hx('CDC6B7'),.7,0),dt_film=(hx('80202C'),.35,0),dt_film1=(hx('87434C'),.3,0),dt_film2=(hx('7A6469'),.25,0),dt_hcream=(hx('BE9D7C'),.85,0),dt_lat=(hx('AFA695'),.9,0),dt_lat0=(hx('837B6D'),.9,0),dt_board=(hx('1F7A52'),.5,0),dt_brickb=(hx('8E6E56'),.9,0),dt_gate=(hx('3A3D3F'),.6,.2),dt_bluer=(hx('3E6F9E'),.5,.1))
HEI='/System/Library/Fonts/STHeiti Medium.ttc';HEB='/System/Library/Fonts/Hiragino Sans GB.ttc'
XK=(_g.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Xingkai.ttc')+['/System/Library/Fonts/Supplemental/Songti.ttc'])[0]
# ================================================================== helpers (those of z_dorms, which imports this file)
def loc(s,x,y,deg=0):
    p=to_frame(s.id,[(x,y),(x+1,y)])[0];return s.b.at(p[0],p[1],0,deg-s.A)
def quad(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def flat(b,x0,x1,y0,y1,z,m):b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m)
def op(x0,x1,z0,z1,f=None,far='glass'):return dict(x0=x0,x1=x1,z0=z0,z1=z1,f=f,far=far)
def seg(b,L,z0,z1,m,ops=(),x0=0):
    """wall (x0..L, z0..z1) facing -y, cut exactly round the openings"""
    if L-x0<1e-3 or z1-z0<1e-3:return
    ops=[o for o in ops if o['x1']>x0+.01 and o['x0']<L-.01]
    if LV<0:
        quad(b,x0,L,z0,z1,0,m)
        for o in ops:quad(b,o['x0'],o['x1'],o['z0'],o['z1'],-.05,o['far'])
        return
    Z=sorted({z0,z1}|{min(max(o[k],z0),z1) for o in ops for k in('z0','z1')});rows=[]
    for a,c in zip(Z,Z[1:]):
        if c-a<1e-4:continue
        mid=(a+c)/2;h=sorted((max(o['x0'],x0),min(o['x1'],L)) for o in ops if o['z0']<mid<o['z1']);x=x0;r=[]
        for p,q in h:
            if p>x+1e-4:r.append((x,p))
            x=max(x,q)
        if x<L-1e-4:r.append((x,L))
        if rows and rows[-1][2]==r:rows[-1][1]=c
        else:rows.append([a,c,r])
    for a,c,r in rows:
        for p,q in r:quad(b,p,q,a,c,0,m)
    for o in ops:
        if o['f']:o['f'](b,o)
def reveal(b,o,d,m,sill=None):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    b.face([(x0,0,z0),(x0,d,z0),(x0,d,z1),(x0,0,z1)],m);b.face([(x1,0,z1),(x1,d,z1),(x1,d,z0),(x1,0,z0)],m);b.face([(x0,0,z1),(x0,d,z1),(x1,d,z1),(x1,0,z1)],m);b.face([(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],sill or m)
def glaz(nx,nz,fr='dt_brown',d=.2,rm='tt_brick',glass='glass_b',bar=.03,pan=None,sill=None):
    """frame with nx columns and nz rows (int or list of fractions); pan {(i,j):material}"""
    def f(b,o):
        reveal(b,o,d,rm,sill);x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
        X=[x0+(x1-x0)*i/nx for i in range(nx+1)] if isinstance(nx,int) else [x0+(x1-x0)*t for t in nx];Z=[z0+(z1-z0)*i/nz for i in range(nz+1)] if isinstance(nz,int) else [z0+(z1-z0)*t for t in nz]
        if pan:
            for i,(a,c) in enumerate(zip(X,X[1:])):
                for j,(e,g) in enumerate(zip(Z,Z[1:])):quad(b,a,c,e,g,d,pan.get((i,j),glass))
        else:quad(b,x0,x1,z0,z1,d,glass)
        for i,x in enumerate(X):
            a,c=max(x0,x-bar),min(x1,x+bar)
            if LV>1:b.box(a,c,d-.07,d,z0,z1,fr,'nbt')
            else:quad(b,a,c,z0,z1,d-.012,fr)
        for z in Z:
            a,c=max(z0,z-bar),min(z1,z+bar)
            if LV>1:b.box(x0,x1,d-.06,d,a,c,fr,'nwe')
            else:quad(b,x0,x1,a,c,d-.014,fr)
    return f
def hole(m='dt_black',d=.5,rm=None):
    def f(b,o):reveal(b,o,d,rm or m);quad(b,o['x0'],o['x1'],o['z0'],o['z1'],d,m)
    return f
def body(b,x0,x1,y0,y1,z1,m,ops={},cop='dt_white',ph=.35,roof='roof_mid',z0=0,skip='',ch=.2,pr=.06):
    """rectangular block: walls with openings per side (measured along the wall, seen from outside from its left end), coping, roof ph below the top"""
    for k,p,q in(('s',(x0,y0),(x1,y0)),('e',(x1,y0),(x1,y1)),('n',(x1,y1),(x0,y1)),('w',(x0,y1),(x0,y0))):
        if k in skip:continue
        with edge(b,p,q):seg(b,math.dist(p,q),z0,z1,m,ops.get(k,()))
    if cop:
        t=.3;pf=[(0,z1-.02),(pr,z1-.02),(pr,z1+ch),(-t,z1+ch),(-t,z1-ph)] if LV>=0 else [(0,z1),(0,z1+ch),(-t,z1+ch),(-t,z1-ph)];b.sweep(R(x0,x1,y0,y1),pf,cop,True)
    flat(b,x0+(.3 if cop else 0),x1-(.3 if cop else 0),y0+(.3 if cop else 0),y1-(.3 if cop else 0),z1-(ph if cop else 0),roof)
def acu(b,x,z,y=0,w=.85,h=.6,d=.32):
    b.box(x-w/2,x+w/2,y-d,y,z,z+h,'acbox','n');quad(b,x-w/2+.05,x+w/2-.22,z+.05,z+h-.05,y-d-.006,'grille')
def solars(b,x0,x1,y0,y1,z,n,m='solar',zr=None):
    """rows of collectors facing south, one behind the other"""
    w=(y1-y0)/n
    for i in range(n):
        a=y0+w*i+.1;c=a+w*.72;zl,zh=z+.3,z+1.15
        b.face([(x0,a,zl),(x1,a,zl),(x1,c,zh),(x0,c,zh)],m);b.face([(x0,c,zh-.08),(x1,c,zh-.08),(x1,a,zl-.08),(x0,a,zl-.08)],'steel');b.face([(x0,a,zl-.08),(x1,a,zl-.08),(x1,a,zl),(x0,a,zl)],'steel');b.face([(x1,c,zh-.08),(x0,c,zh-.08),(x0,c,zh),(x1,c,zh)],'steel')
        for x,q in((x0,0),(x1,1)):f=[(x,a,zl),(x,c,zh),(x,c,zh-.08),(x,a,zl-.08)];b.face(f[::-1] if q else f,'steel')
        for y,h in((a,zl),(c,zh)):
            for x in(x0+.1,(x0+x1)/2,x1-.1):b.box(x-.03,x+.03,y-.03,y+.03,z if zr is None else zr,h-.05,'steel','bt')
        if LV>0:
            for j in range(1,int((x1-x0)/1.0)):x=x0+(x1-x0)*j/int((x1-x0)/1.0);b.face([(x-.02,a,zl+.01),(x+.02,a,zl+.01),(x+.02,c,zh+.01),(x-.02,c,zh+.01)],'steel')
def tank(b,x,y,z,r=.55,h=1.5,m='dt_corr'):
    b.box(x-r*.8,x+r*.8,y-r*.8,y+r*.8,z,z+.5,'steel','bt');b.lathe([(0,z+.5),(r,z+.5),(r,z+h),(r*.3,z+h+.2),(0,z+h+.2)],m,10,x,y,smooth=False)
def vents(b,L,z):
    """small roof machines: [(x,y,w,d,h)]"""
    for x,y,w,d,h in L:
        b.box(x-w/2,x+w/2,y-d/2,y+d/2,z,z+h,'dt_duct','b')
        if LV>0:quad(b,x-w/2+.08,x+w/2-.08,z+.12,z+h-.12,y-d/2-.01,'grille')
# red film on the glass of 宁斋: red at the foot, fading out upwards in thin bands
FILM={}
for l_,n_ in((1,6),(2,12)):FILM[l_]=[(.52+1.15*i/n_,.52+1.15*(i+1)/n_) for i in range(n_)]
def _film(n):
    r,g=(.27,.016,.030),(.05,.065,.075)
    for i in range(n):t=min(1,max(0,(i/(n-1)-.12)/.95))**1.1;PLAIN['dt_filmg%d'%i]=(tuple(p+(q-p)*t for p,q in zip(r,g)),.3,0)
_film(12)
RB='tt_brick';SIZE.update(tt_brick=2,nz_panel=2,d_buff=2)      # drawn by b_dingxiang_tingtao_tex.py
def soldier(b,x0,x1,z,h=.2):
    """course of standing bricks over an opening"""
    if LV<1:return
    quad(b,x0,x1,z,z+h,-.006,'dt_sold')
    if LV>1:
        n=max(1,round((x1-x0)/.082))
        for i in range(1,n):x=x0+(x1-x0)*i/n;quad(b,x-.005,x+.005,z,z+h,-.009,'dt_white' if 0 else 'dt_joint')
def smallwin(x,z0,z1,w,n=2):return op(x-w/2,x+w/2,z0,z1,glaz(n,(0,.68,1),'dt_brown',.16,RB,'glass'))
def steeldoor(x,w,h,m='dt_steeld',lights=True):
    def f(b,o):
        reveal(b,o,.18,RB);x0,x1=o['x0'],o['x1'];quad(b,x0,x1,o['z0'],o['z1'],.18,m);c=(x0+x1)/2
        if LV>0:
            b.box(c-.02,c+.02,.15,.18,o['z0'],o['z1'],'dt_black','nb')
            for a,e in((x0+.1,c-.1),(c+.1,x1-.1)):
                if lights:quad(b,a,e,o['z0']+h*.5,o['z1']-.15,.165,'glass')
                b.box(a,a+.03,.12,.18,o['z0']+1.0,o['z0']+1.2,'steel','n') if LV>1 else 0
    return op(x-w/2,x+w/2,.1,.1+h,f,m)
# ================================================================== 听涛园
def tingtao(s):
    """South front u = metres along the front; wall, porches, bays and heights read off the rectified elevation (2013, unchanged in 2020 and 2025 photos); east side likewise; rotunda after the canteen office's own photo + satellite."""
    b=s.b
    with loc(s,196.9,284.9,4.05):
        _tt_hall(b);_tt_wings(b);_tt_north(b)
JO=[(5.8,7.0),(11.9,12.95),(17.75,18.85),(23.75,24.85),(29.9,31.0),(35.95,37.1),(41.95,41.95)]            # movement joints, in pairs beside every brick pier
BAY=[(.95,5.75,2.1,4.6),(12.98,17.72,13.95,16.55),(18.88,23.72,20.0,22.6),(24.88,29.87,26.05,28.6),(37.13,41.92,38.1,40.65)]
PO=[(6.5,12.3),(30.6,36.4)];HL,HD,HT=43.,16.5,7.45
def _tt_hall(b):
    w=RB;ops=[]
    for x0,x1,p,q in BAY:
        for a,c in((x0,p-.15),(p+.15,q-.15),(q+.15,x1)):
            big=c-a>1.8;ops+=[op(a,c,1.3,3.8,glaz(1,1 if big else (0,.0,1),'dt_brown',.24,w,'glass',.045)),op(a,c,4.28,5.4,glaz(2 if big else 1,1,'dt_brown',.24,w,'glass',.045))]
    seg(b,HL,0,HT,w,ops)
    for x0,x1,p,q in BAY:
        if LV<0:continue
        for x in(p,q):
            for z0,z1 in((1.3,3.8),(4.28,5.4)):b.box(x-.15,x+.15,-.03,.24,z0,z1,'dt_post','nbt')
        soldier(b,x0,x1,3.8);soldier(b,x0,x1,5.4,.22)
        if LV>0:                                                # the windows on the other side of the hall show through the black panes, in pairs, just under the head
            for a,c in((p+.32,p+.6),(p+.64,p+.92),(p+1.2,p+1.5),(q-1.2,q-.78),(q-.74,q-.32),(x0+.2,x0+.45),(x0+.49,x0+.74),(q+.3,q+.6),(q+.64,q+.92)):
                if c<(p-.2 if a<p else q-.2 if a<q else x1-.05):quad(b,a,c,3.2,3.52,.234,'dt_far')
    X=[0]+[v for a,c in PO for v in(a,c)]+[HL]
    for a,c in zip(X[::2],X[1::2]):
        b.box(a,c,-.03,0,4.0,4.28,'dt_white','n' if LV>=0 else 'nbwe');b.box(a,c,-.05,0,0,.32,'dt_plinth','nb') if LV>=0 else 0
    if LV>0:
        for a,c in JO:
            for x in {a,c}:
                for z0,z1 in((.32,4.0),(4.28,HT)):
                    if any(p<x<q for p,q in PO):z0=max(z0,5.5)
                    if z1>z0:quad(b,x-.018,x+.018,z0,z1,-.008,'dt_joint')
        for ch,x in zip('听涛园',(15.25,21.3,27.45)):text(b,ch,x,0,6.08,1.75 if ch!='园' else 1.4,'dt_gold',XK,.07)
        for x in(12.55,30.35):                                 # white rain pipes with hopper heads beside the porches
            b.box(x-.06,x+.06,-.18,-.05,.1,6.0,'dt_white','');b.box(x-.12,x+.12,-.24,-.0,6.0,6.35,'dt_white','')
        b.box(14.85,15.6,-.06,.0,.55,1.05,'dt_black','n')   # stone with the history of the name
        for x in(18.3,24.35):b.box(x-.47,x+.47,-.62,-.22,.1,1.45,'acbox','b');[b.fill([(x+.27*math.cos(math.pi*i/6),-.63,z+.27*math.sin(math.pi*i/6)) for i in range(12)],'grille') for z in(.48,1.08)]
    # gently arched roof between two brick gables; coping follows the arch
    K=16 if LV>0 else 8 if LV==0 else 4;A=lambda t:HT+.05+1.75*(1-abs(2*min(1,max(0,t/HD))-1)**1.55)
    P=[(HD*i/K,A(HD*i/K)) for i in range(K+1)]
    for x,y,rot,east in((HL,0,90,1),(0,HD,-90,0)):
        with b.at(x,y,0,rot):
            Y=P if east else [(HD-t,z) for t,z in P[::-1]];g=[]
            if east:g=[op(a,c,4.45,5.4,glaz(1,1,'dt_brown',.2,w)) for a,c in((1.0,1.95),(2.25,4.3),(4.6,5.5))]+[op(7.4,8.9,7.85,8.3,hole('dt_black',.25,w),'dt_black')]
            z=HT;lo=[o for o in g if o['z1']<z];seg(b,HD,0,z,w,lo)
            H=[[(o['x0'],0,o['z0']),(o['x1'],0,o['z0']),(o['x1'],0,o['z1']),(o['x0'],0,o['z1'])] for o in g if o['z0']>z] if LV>=0 else []
            b.fill([(0,0,z),(HD,0,z)]+[(t,0,h) for t,h in Y[::-1]],w,H)
            for o in g:
                if o['z0']>z and LV>=0:o['f'](b,o)
            if east and LV>=0:
                for x_ in(2.1,4.45):b.box(x_-.14,x_+.14,-.03,.2,4.45,5.4,'dt_post','nbt')
            for (t0,z0),(t1,z1) in zip(Y,Y[1:]):
                b.face([(t0,-.07,z0),(t1,-.07,z1),(t1,-.07,z1+.2),(t0,-.07,z0+.2)],'dt_white');b.face([(t0,-.07,z0+.2),(t1,-.07,z1+.2),(t1,.3,z1+.2),(t0,.3,z0+.2)],'dt_white');b.face([(t0,.3,z0+.2),(t1,.3,z1+.2),(t1,.3,z1-.35),(t0,.3,z0-.35)],'dt_white');b.face([(t0,0,z0),(t1,0,z1),(t1,-.07,z1),(t0,-.07,z0)],'dt_white')
            if LV>0:
                if east:b.box(.32,.46,-.17,-.03,.1,7.0,'dt_white','b');b.box(HD-.5,HD-.36,-.17,-.03,4.9,7.0,'dt_white','b')
                else:b.box(HD-.45,HD-.31,-.17,-.03,.1,7.0,'dt_white','b')
    b.box(-.07,HL+.07,-.07,.3,HT,HT+.2,'dt_white','')
    with b.at(HL,HD,0,180):seg(b,HL,0,HT,w,[op(1.5+6*i,3.6+6*i,5.6,6.8,glaz(3,1,'dt_brown',.16,w)) for i in range(7)]);b.box(0,HL,-.1,.1,HT-.2,HT+.1,'dt_white','')
    for (t0,z0),(t1,z1) in zip(P,P[1:]):b.face([(.3,t0,z0-.12),(HL-.3,t0,z0-.12),(HL-.3,t1,z1-.12),(.3,t1,z1-.12)],'roof_mid' if t0<HD/2 else 'roof_dark')
    if LV>0:
        for x in(3.6,8.6,14.6,20.6,26.6,32.6,38.6):
            y=9.6;b.box(x-.3,x+.3,y-.3,y+.3,A(y)-.2,A(y)+.45,'dt_corr','b')
    # two flat porches: brick, white band, seven ladders of white concrete before the opening, glass doors on the sides
    D=3.6;PT=5.3
    for k,(a,c) in enumerate(PO):
        W=c-a
        with b.at(a,-D,0):
            o=op(.43,W-.43,.78,3.68,hole('dt_warm',1.2,w),'dt_white');seg(b,W,0,PT,w,[o]);soldier(b,.43,W-.43,3.68)
            if LV>=0:
                for i in range(7):
                    x=.43+.12+(W-.86-.24-.46)*i/6
                    for e in(0,.42):b.box(x+e-.05,x+e+.05,-.03,.24,.70,3.68,'dt_post','nt')
                    for j in range(7):
                        if LV>0:b.box(x+.06,x+.36,.02,.18,.98+.4*j,1.09+.4*j,'dt_post','we' if LV<2 else '')
                quad(b,.43,W-.43,.8,3.66,1.15,'glass')
        for sd in(1,0):                                         # east side: the way in; west side the same with the glass closed
            with (b.at(c,-D,0,90) if sd else b.at(a,0,0,-90)):
                x0,x1=(.55,3.15);dr=glaz((0,.17,.5,.83,1),(0,.66,1),'dt_alu',.2,w,'glass',.035)
                seg(b,D,0,PT,w,[op(x0,x1,.32,3.6,dr)]);soldier(b,x0,x1,3.6)
                if sd and LV>=0:
                    for i,t in enumerate((1.05,.72,.39)):b.box(x0-.25,x1+.25,-t,0,.105*i,.105*(i+1),'dt_dkstep','n' if i else 'nb')
                    if LV>0:b.box((x0+x1)/2-.45,(x0+x1)/2+.45,-.10,.2,3.05,3.3,'dt_board','n')
        q=R(a,c,-D,-.05);pt=[(a,-.05),(a,-D),(c,-D),(c,-.05)]
        b.sweep(pt,[(0,3.95),(.04,3.95),(.04,4.22),(0,4.22)],'dt_white') if LV>=0 else quad(b,a,c,3.95,4.22,-D-.03,'dt_white')
        b.sweep(pt,[(0,PT),(.06,PT),(.06,PT+.2),(-.3,PT+.2),(-.3,PT-.05)],'dt_white');flat(b,a+.25,c-.25,-D+.25,0,PT-.0,'roof_mid')
        if LV>=0:b.sweep(pt,[(.05,0),(.05,.2),(0,.2)],'dt_plinth')
def _tt_wings(b):
    w=RB
    # single-storey wing east of the hall, plain towards the south; higher where the lean-to on the street stands before it
    body(b,HL,48.6,.15,9.,4.0,w,{'e':[smallwin(4.4,1.1,2.4,1.1)]},skip='w',roof='roof_mid')
    body(b,HL,47.6,9.,27.3,5.18,w,{},skip='w',roof='roof_mid')
    with b.at(HL,27.3,0,-90):seg(b,27.3-HD,0,5.18,w)
    # street wing with a lean-to roof of dark corrugated sheet; windows, doors and the grille as in 2013. Heights: brick courses of 65 mm + triangulated from four camera places
    X,Y0,Y1,ZE,ZB=51.9,9.05,30.2,3.72,4.72;ob=[(1.7,1.0,2.28,1.15),(4.75,1.0,2.28,1.15),(14.3,.95,2.2,1.1),(17.6,.95,2.2,1.1),(20.2,1.35,2.7,1.15)]
    def louvdoor(b,o):                                          # two leaves: bright steel below, louvres above
        reveal(b,o,.18,RB);x0,x1,z1=o['x0'],o['x1'],o['z1'];c=(x0+x1)/2;quad(b,x0,x1,o['z0'],z1,.18,'dt_inox')
        if LV<1:quad(b,x0+.1,x1-.1,1.15,z1-.12,.17,'dt_black');return
        for p,q in((x0+.08,c-.05),(c+.05,x1-.08)):
            quad(b,p,q,1.15,z1-.1,.17,'dt_black')
            for i in range(6):z=1.2+(z1-1.35)*i/5.6;b.box(p,q,.13,.17,z,z+.05,'dt_louv','n')
        b.box(c-.02,c+.02,.14,.18,o['z0'],z1,'dt_black','nb')
    o=[smallwin(*q) for q in ob]+[op(9.1,10.9,.1,2.25,louvdoor,'dt_louv')]
    with b.at(X,Y0,0,90):
        seg(b,Y1-Y0,0,ZE,w,o);b.box(-.05,Y1-Y0,-.16,.12,ZE,ZE+.16,'dt_cap','')
        if LV>0:
            for a,z0,z1,ww in ob:
                soldier(b,a-ww/2,a+ww/2,z1,.2)
                for i in range(6):q=a-ww/2+ww*(i+.5)/6;quad(b,q-.012,q+.012,z0,z1,-.02,'dt_brown') if LV>1 else 0
            soldier(b,9.1,10.9,2.25,.2);b.box(-.05,.08,-.13,-.02,.1,ZE-.1,'dt_white','b')
    for y,rot in((Y0,0),(Y1,180)):
        f=[(47.6,y,0),(X,y,0),(X,y,ZE+.12),(47.6,y,ZB+.12)];b.face(f if rot==0 else f[::-1],w)
        g=[(47.6,y+(-.03 if rot==0 else .03),ZB-.1),(X+.14,y+(-.03 if rot==0 else .03),ZE-.02),(X+.14,y+(-.03 if rot==0 else .03),ZE+.18),(47.6,y+(-.03 if rot==0 else .03),ZB+.16)];b.face(g if rot==0 else g[::-1],'dt_cap')
    b.face([(47.6,Y0,ZB+.12),(X+.14,Y0,ZE+.17),(X+.14,Y1,ZE+.17),(47.6,Y1,ZB+.12)],'dt_dkroof')
    if LV>0:
        for i in range(1,24):y=Y0+(Y1-Y0)*i/24;b.face([(47.6,y-.03,ZB+.15),(X+.12,y-.03,ZE+.2),(X+.12,y+.03,ZE+.2),(47.6,y+.03,ZB+.15)],'dt_corr')
        b.box(47.7,48.6,22.4,24.8,ZB-.2,ZB+.42,'dt_white','b')                                                                       # small white hood on the roof edge
    # lower piece with the boarded opening, light coping; then the long north-east hall 1 m further back
    TP=4.03;YP=27.3
    with b.at(X,30.2,0,90):seg(b,7.8,0,TP,w,[op(1.05,2.5,.05,2.2,hole('dt_steeld',.25,w),'dt_steeld')])
    with b.at(X,38.0,0,180):seg(b,X-HL,0,TP,w)
    with b.at(HL,38.0,0,-90):seg(b,38.-YP,0,TP,w)
    b.face([(47.6,Y1,TP-.4),(47.6,YP,TP-.4),(47.6,YP,ZB+.12),(47.6,Y1,ZB+.12)],w)
    b.fill([(HL,YP,TP-.35),(47.6,YP,TP-.35),(47.6,Y1,TP-.35),(X,Y1,TP-.35),(X,38.,TP-.35),(HL,38.,TP-.35)],'roof_mid')
    b.sweep([(X,Y1),(X,38.),(HL,38.),(HL,YP)],[(0,TP-.02),(.08,TP-.02),(.08,TP+.2),(-.3,TP+.2),(-.3,TP-.35)],'dt_white')
    if LV>0:
        with b.at(X,30.2,0,90):b.box(7.3,7.75,-.32,.02,2.3,4.08,'dt_duct','');soldier(b,1.05,2.5,2.2,.2)
    E=50.9;NW=39.;Yn=58.2;o=[op(4.3,5.65,.92,2.25,glaz(2,1,'dt_brown',.14,w,'glass',sill='dt_white')),steeldoor(7.35,1.2,2.1,'dt_gate')]
    body(b,NW,E,38.02,Yn,4.0,w,{'e':o,'n':[smallwin(2.5+3.2*i,1.1,2.4,1.3) for i in range(3)]},skip='w',ph=.1,cop='dt_cap')
    c=(NW+E)/2+.3
    for x0,x1,z0,z1,m in((NW,c,4.25,5.0,'roof_pale'),(c,E-.4,5.0,4.25,'roof_dark')):b.face([(x0,38.4,z0),(x1,38.4,z1),(x1,Yn-.4,z1),(x0,Yn-.4,z0)],m)
    for y,r in((38.4,0),(Yn-.4,1)):f=[(NW,y,3.9),(E-.4,y,3.9),(E-.4,y,4.25),(c,y,5.0),(NW,y,4.25)];b.face(f[::-1] if r else f,w)
    if LV>0:
        with b.at(E,38.02,0,90):
            acu(b,1.65,2.35);b.box(6.6,8.1,-1.2,0,0,.12,'conc','nb');quad(b,10.08,10.13,.2,4.0,-.008,'dt_joint');soldier(b,4.3,5.65,2.25,.2);soldier(b,6.75,7.95,2.2,.2);b.box(4.2,5.75,-.05,.0,.85,.92,'dt_white','n')
            b.box(0,10.1,-.04,0,0,.25,'dt_plinth','nb')
    if LV>=0:                                                  # raised beds between the wall and the pavement, brown brick edges .4 m high (same places in patch_dingxiang_tingtao.py)
        for c0,c1 in((9.,17.5),(20.,30.8),(34.4,44.4),(46.2,64.)):
            for q in((X+.02 if c1<35 else E+.06 if c0>45 else X+.02,57.4,c0,c0+.24),(X+.02 if c1<35 else E+.06,57.4,c1-.24,c1),(57.16,57.4,c0+.24,c1-.24)):
                b.box(*q,0,.45,RB,'b')
        b.box(E+.06,E+.3,Yn+.1,63.76,0,.45,RB,'b')
    # sheet-metal air ducts standing on the low roof, seen over the wall from the street
    if LV>=0:
        b.box(42.6,44.8,27.9,30.6,TP-.35,6.9,'dt_duct','b');b.box(42.4,44.8,27.7,29.9,6.9,8.0,'dt_duct','')
        if LV>0:
            quad(b,42.55,44.65,7.05,7.85,27.69,'grille')
            for i in range(9):b.box(42.6+.25*i,42.64+.25*i,27.64,27.69,7.05,7.85,'dt_duct','n')
        vents(b,[(45.3,14,1.4,1.0,1.0),(45.4,18.5,1.0,1.4,.8)],4.83);vents(b,[(45.6,5,1.2,.9,.8)],3.65)
RC,RR=(6.3,57.9),12.5                                          # rotunda: centre and radius in the frame of the hall
def _tt_north(b):
    w=RB;T=9.0;ZC=5.55;TE=10.2;XD=13.6                       # tops of the rotunda part and of the eastern part (chimneys)
    # tall block: east face with two half-round windows over a white course, slits in pairs, four cream chimneys
    X0,X1,Y0,Y1=9.8,36.2,35.0,58.3;L=Y1-Y0;C=[(3.6,1.8),(9.75,1.8)];S=[1.05,6.2,6.93,12.92,15.1,15.88,18.13,18.83,21.08,21.8];ZA=6.45
    with b.at(X1,Y0,0,90):
        arc=lambda x,r,n=12:[(x-r,ZA+.45),(x+r,ZA+.45)]+[(x+r*math.cos(math.pi*i/n),ZA+.75+r*.92*math.sin(math.pi*i/n)) for i in range(n+1)]
        seg(b,L,0,ZA+.25,w)
        if LV<0:quad(b,0,L,ZA+.25,TE,0,w);[b.fill([(x,-.05,z) for x,z in arc(*c,6)],'glass') for c in C]
        else:
            H=[arc(*c) for c in C]+[[(x-.13,ZA+.35),(x+.13,ZA+.35),(x+.13,ZA+1.5),(x-.13,ZA+1.5)] for x in S];b.fill([(0,0,ZA+.25),(L,0,ZA+.25),(L,0,TE),(0,0,TE)],w,[[(x,0,z) for x,z in h] for h in H])
            for h in H:
                b.fill([(x,.25,z) for x,z in h],'glass')
                for (a,z0),(c,z1) in zip(h,h[1:]+h[:1]):b.face([(a,0,z0),(c,0,z1),(c,.25,z1),(a,.25,z0)],w)
            for (x,r) in C:
                if LV>0:
                    for e in(-.55,.55):b.box(x+e-.04,x+e+.04,.17,.25,ZA+.45,ZA+.75+r*.86,'dt_brown','nb')
                    b.box(x-r,x+r,.18,.25,ZA+.72,ZA+.80,'dt_brown','nwe')
                    n=14;P=[(x-(r+.1)*math.cos(math.pi*i/n),ZA+.75+(r+.1)*.92*math.sin(math.pi*i/n)) for i in range(n+1)];Q=[(x-(r-.0)*math.cos(math.pi*i/n),ZA+.75+r*.92*math.sin(math.pi*i/n)) for i in range(n+1)]
                    for i in range(n):b.face([(P[i][0],-.02,P[i][1]),(Q[i][0],-.02,Q[i][1]),(Q[i+1][0],-.02,Q[i+1][1]),(P[i+1][0],-.02,P[i+1][1])],'dt_white')
            x,r=C[1];n=18 if LV>0 else 1                       # striped awning over the northern one
            for i in range(n):
                a,c=x-r-.1+(2*r+.2)*i/n,x-r-.1+(2*r+.2)*(i+1)/n;z=ZA+1.75;b.face([(a,-.75,z),(c,-.75,z),(c,-.02,z+.75),(a,-.02,z+.75)],'dt_awn' if i%2 else 'dt_awnd');b.face([(a,-.02,z+.72),(c,-.02,z+.72),(c,-.75,z-.03),(a,-.75,z-.03)],'dt_awn')
                quad(b,a,c,z-.22,z,-.75,'dt_awn' if i%2 else 'dt_awnd')
        if LV>0:
            b.box(.42,.54,-.16,-.04,4.6,TE-.75,'dt_black','b');b.box(.34,.62,-.24,-.0,TE-.75,TE-.5,'dt_black','');b.box(12.2,12.25,-.06,-.01,4.6,TE-.1,'dt_black','b');b.box(16.6,16.64,-.05,-.01,4.6,TE,'dt_awn','b')
            for x,r in C:b.box(x-r-.1,x+r+.1,-.06,0,ZA+.37,ZA+.45,'dt_white','n')
            for x in S:b.box(x-.16,x+.16,-.04,0,ZA+.29,ZA+.35,'dt_white','n')
    wn=lambda x,z,ww,h,n:op(x,x+ww,z,z+h,glaz(n,(0,.65,1),'dt_brown',.16,w))
    with b.at(X0,Y0,0,0):seg(b,XD-X0,0,T,w);seg(b,X1-X0,0,TE,w,[wn(5.2+4.4*i,6.6,1.6,1.5,2) for i in range(5)],XD-X0)
    with b.at(X1,Y1,0,180):
        l=X1-RC[0];d=X1-XD;seg(b,d,0,TE,w,[wn(1.6+4.3*i,z,2.0,1.6,3) for i in range(5) for z in(1.2,6.7)]);seg(b,l,0,T,w,[wn(d+2.6,z,2.0,1.6,3) for z in(1.2,6.0)],d)
    b.face([(XD,Y1,T-.4),(XD,Y0,T-.4),(XD,Y0,TE),(XD,Y1,TE)],w)
    # west block: plain brick, course, slits in pairs, one half-round window, the entrance in a deep recess next to the rotunda
    a1=math.radians(240);YE=RC[1]+RR*math.sin(a1);XE=RC[0]+RR*math.cos(a1);YS=24.5;l=YE-YS     # end of the arc = start of the flat wall
    with b.at(XE,YE,0,-90):
        o=op(.75,5.6,.45,ZC-.02,None);z0=ZC+.25;seg(b,l,0,z0,w,[o]);x0,x1=.75,5.6;d=2.6
        if LV>=0:
            reveal(b,o,d,w,'conc')
            with b.at(0,d,0):
                seg(b,x1,.45,ZC-.02,w,[op(1.0,5.35,.45,4.3,glaz((0,.2,.5,.8,1),(0,.64,1),'dt_alu',.12,w,'glass',.045))],x0)
                if LV>0:
                    quad(b,1.05,5.3,1.42,1.5,.10,'dt_bluer')
                    for q in(1.95,3.16,3.19,4.40):b.box(q-.02,q+.02,.02,.08,.5,3.0,'steel','n')
            if LV>0:
                for i in range(1,12):b.box(x0,x1,d*i/12-.02,d*i/12+.02,ZC-.07,ZC-.02,'dt_warm','twe')
            for i in range(3):b.box(-1.2,x1+.3,-.75-.36*(2-i),0,.15*i,.15*(i+1),'conc','nb')
        r=1.55;xc=12.3;n=12;H=[[(x-.13,z0+.35),(x+.13,z0+.35),(x+.13,z0+1.9),(x-.13,z0+1.9)] for x in(1.1,1.75,3.9,4.55,6.9)]+[[(xc-r,z0+.2),(xc+r,z0+.2)]+[(xc+r*math.cos(math.pi*i/n),z0+.5+r*.95*math.sin(math.pi*i/n)) for i in range(n+1)]]
        if LV<0:quad(b,0,l,z0,T,0,w);b.fill([(x,-.05,z) for x,z in H[-1]],'glass')
        else:
            b.fill([(0,0,z0),(l,0,z0),(l,0,T),(0,0,T)],w,[[(x,0,z) for x,z in h] for h in H])
            for h in H:
                b.fill([(x,.25,z) for x,z in h],'glass')
                for (a,e),(c,g) in zip(h,h[1:]+h[:1]):b.face([(a,0,e),(c,0,g),(c,.25,g),(a,.25,e)],w)
            for e in(-.5,.5):b.box(xc+e-.04,xc+e+.04,.17,.25,z0+.2,z0+.5+r*.9,'dt_brown','nb') if LV>0 else 0
        b.box(0,l,-.05,0,ZC,z0,'dt_white','n')
        if LV>0:b.box(8.6,8.74,-.2,-.05,.1,T-.3,'dt_white','b')
    with b.at(XE,YS,0,0):seg(b,X0-XE,0,T,w)
    with b.at(X0,YS,0,90):seg(b,Y0-YS,0,T,w)
    # the rotunda: brick piers with up-and-down lamps, tall white windows, open gallery above, brick parapet; the last bay holds the stair
    def pol(a,r=RR):a=math.radians(a);return RC[0]+r*math.cos(a),RC[1]+r*math.sin(a)
    A0=180.;n=4;pw=5.4;bw=(60.-pw/2-pw*.5)/n                    # 4 bays between the north wall (180 deg) and the entrance (240 deg)
    cen=[A0+pw/2+bw*(i) for i in range(n+1)];G0=ZC-.3;k=1 if LV<1 else 2
    ZG,ZP=7.75,T+.25
    for i,a in enumerate(cen):
        with edge(b,pol(a-pw/2),pol(a+pw/2)):
            L_=math.dist(pol(a-pw/2),pol(a+pw/2));seg(b,L_,0,ZC-.05,w)
            if LV>=0:b.box(L_/2-.17,L_/2+.17,.05,.42,ZC+.25,ZG,'dt_white','bt')
            if LV>0:b.box(L_/2-.09,L_/2+.09,-.24,0,3.35,3.75,'dt_black','n')
    for i in range(n):
        a,c=cen[i]+pw/2,cen[i+1]-pw/2;p,q=pol(a),pol(c)
        with edge(b,p,q):
            L_=math.dist(p,q);o=op(0,L_,.45,4.15,None);seg(b,L_,0,ZC-.05,w,[o])
            if LV>=0:
                if i<n-1:
                    reveal(b,o,.55,'dt_white');b.box(0,.14,-.03,.0,.45,4.15,'dt_white','n');b.box(L_-.14,L_,-.03,0,.45,4.15,'dt_white','n');b.box(0,L_,-.03,0,4.15,4.45,'dt_white','n')
                    with b.at(0,.35,0):glaz((0,.33,.67,1),(0,.22,.5,.78,1),'frame_white',.12,'dt_white','glass_c' if i%2 else 'glass_b',.045)(b,op(0,L_,.45,4.15))
                    b.box(0,L_,.33,.47,.45,1.05,'dt_white','nwe')
                else:
                    reveal(b,o,2.4,w,'conc');quad(b,0,L_,.45,4.15,2.4,'dt_warm');m=12   # flight behind the opening, rising to the south: white string, dark treads, steel rail on posts
                    g=(L_-.05)/m;r_=3.3/m
                    for j in range(m):x=.02+g*j;b.face([(x,.98,.45+r_*j),(x,2.38,.45+r_*j),(x,2.38,.45+r_*(j+1)),(x,.98,.45+r_*(j+1))][::-1],'granite');b.face([(x,.98,.45+r_*(j+1)),(x+g,.98,.45+r_*(j+1)),(x+g,2.38,.45+r_*(j+1)),(x,2.38,.45+r_*(j+1))],'granite')
                    b.face([(L_-.01,.98,.45),(L_-.01,2.4,.45),(L_-.01,2.4,3.76),(L_-.01,.98,3.76)],w);b.face([(.32,.97,.45),(L_-.01,.97,.45),(L_-.01,.97,3.42)],'dt_warm');f=[(.02,.45),(.32,.45),(L_-.02,3.42),(L_-.02,3.78),(.02,.80)];b.xz(f,.84,.98,'dt_white')
                    if LV>0:
                        b.tube((.0,.91,1.55),(L_-.02,.91,4.12),.03,'steel',6)
                        for j in range(9):x=.08+(L_-.2)*j/8;zz=.80+(x-.02)*2.98/(L_-.04);b.box(x-.012,x+.012,.9,.924,zz-.05,min(4.14,zz+.76),'dt_white','bt')
            elif i<n:quad(b,.2,L_-.2,.6,4.1,-.05,'glass')
    ang=lambda K:[A0+60*j/K for j in range(K+1)];K=15 if LV>0 else 8 if LV==0 else 4
    def ring(prof,m):b.lathe(prof,m,K,*RC,A0,240,smooth=False)
    ring([(RR+.0,ZC-.05),(RR+.08,ZC-.05),(RR+.08,ZC+.22),(RR-2.6,ZC+.22)],'dt_white')
    ri=RR-2.6
    if LV>=0:
        ring([(ri,ZC+.22),(ri,ZG)],'dt_soff');ring([(ri,ZG-.02),(RR,ZG-.02)],'dt_soff') if 0 else 0
        for a0_,a1_ in zip(ang(K),ang(K)[1:]):                  # soffit of the gallery looks down
            p,q,r_,s_=pol(a0_,ri),pol(a1_,ri),pol(a1_,RR+.05),pol(a0_,RR+.05);b.face([(*p,ZG),(*q,ZG),(*r_,ZG),(*s_,ZG)],'dt_soff')
        ring([(RR+.05,ZG),(RR+.05,ZG+.28)],'dt_white')
        for i in range(n):                                      # gallery: glazed doors behind, boxes of plants and a thin rail in front
            a,c=cen[i]+2,cen[i+1]-2;p,q=pol(a,ri+.02),pol(c,ri+.02)
            with edge(b,p,q):
                L_=math.dist(p,q);quad(b,.1,L_-.1,ZC+.35,ZG-.35,-.03,'glass_c')
                if LV>0:
                    for x in(.1,L_*.37,L_*.63,L_-.1):b.box(x-.035,x+.035,-.09,-.03,ZC+.25,ZG-.3,'frame_white','n')
                    for z in(ZC+.9,ZG-.75,ZG-.35):b.box(.1,L_-.1,-.08,-.03,z-.03,z+.03,'frame_white','nwe')
            p,q=pol(cen[i]+1,RR-.12),pol(cen[i+1]-1,RR-.12)
            with edge(b,p,q):
                L_=math.dist(p,q);b.box(L_*.18,L_*.82,-.12,.2,ZC+.5,ZC+.95,'dt_box','')
                for z in(ZC+.45,ZC+1.15):b.box(-.12,L_+.12,-.02,.02,z-.02,z+.02,'dt_black','')
                if LV>0:
                    for x in(L_*.2,L_*.8):b.box(x-.02,x+.02,.0,.04,ZC+.22,ZC+.5,'dt_black','')
            a=cen[i]+.0                                         # beams from the columns back to the wall
            with b.at(*pol(a,0),0,a+90):b.box(-.13,.13,-RR+.35,-ri,ZG-.32,ZG,'dt_white','ns' if 0 else 't')
        if LV>0:
            with edge(b,pol(cen[2]-1.4),pol(cen[2]+pw/2+2.6)):text(b,'清青牛拉',.55 if 0 else math.dist(pol(cen[2]-1.4),pol(cen[2]+pw/2+2.6))/2-.6,-.0,4.5,.52,'dt_white',XK,.09,1.25)
    ring([(RR+.02,ZG+(.28 if LV>=0 else 0)),(RR+.02,ZP-.02)] if LV>=0 else [(RR,ZC+.2),(RR,ZG),(RR,ZP)],w);ring([(RR+.02,ZP-.02),(RR+.09,ZP-.02),(RR+.09,ZP+.14),(RR-.28,ZP+.14),(RR-.28,T-.35)],'dt_white')
    for a,sg in((180.3,1),(239.7,-1)):                          # the gallery and the parapet are closed at both ends
        p,q=pol(a,ri),pol(a,RR+.05);f=[(*p,ZC+.2),(*q,ZC+.2),(*q,ZG),(*p,ZG)];b.face(f[::-1] if sg>0 else f,'dt_soff' if sg>0 else w);b.face(f,'dt_soff') if sg>0 else b.face(f[::-1],w)
        p,q=pol(180 if sg>0 else 240,RR-.28),pol(180 if sg>0 else 240,RR+.09);f=[(*p,ZG),(*q,ZG),(*q,ZP+.14),(*p,ZP+.14)];b.face(f,w);b.face(f[::-1],w)
    with edge(b,(RC[0],Y1),pol(180)):seg(b,math.dist((RC[0],Y1),pol(180)),0,T,w)
    # roof of the whole block, inside parapets
    arcp=[pol(a,RR-.25) for a in ang(K)];poly=arcp+[(XE+.0,YS),(X0,YS),(X0,Y0),(XD,Y0),(XD,Y1),(RC[0],Y1)]
    b.fill([(x,y,T-.35) for x,y in poly],'roof_mid')
    cp=lambda T:[(0,T-.02),(.06,T-.02),(.06,T+.2),(-.3,T+.2),(-.3,T-.35)]
    for p in([(XE,YE),(XE,YS),(X0,YS),(X0,Y0),(XD,Y0)],[(XD,Y1),(RC[0],Y1),pol(180)]):b.sweep(p,cp(T),'dt_white')
    b.sweep([(XD,Y0),(X1,Y0),(X1,Y1),(XD,Y1)],cp(TE),'dt_white',True);flat(b,XD+.3,X1-.3,Y0+.3,Y1-.3,TE-.35,'roof_mid')
    if LV>=0:
        for y in(41.0,44.7,49.1,53.6):
            b.box(34.3,35.15,y-.42,y+.42,TE-.35,TE+2.35,'dt_cream','b');b.box(34.2,35.25,y-.52,y+.52,TE+2.6,TE+2.72,'dt_strip','')
            for p,q in((34.3,y-.42),(35.05,y-.42),(34.3,y+.32),(35.05,y+.32)):b.box(p,p+.1,q,q+.1,TE+2.35,TE+2.6,'dt_cream','bt')
        c=31.9                                                  # white tank house, blue eaves, low gable towards the street
        b.box(30.2,33.6,43.,46.3,TE-.35,TE+2.2,'dt_white','bt')
        for x,r in((33.6,0),(30.2,1)):f=[(x,43.,TE+2.2),(x,46.3,TE+2.2),(x,44.65,TE+2.65)];b.face(f[::-1] if r else f,'dt_white')
        for p,q in((42.75,44.65),(46.55,44.65)):
            zl,zh=TE+2.13,TE+2.67;f=[(30.,p,zl),(33.8,p,zl),(33.8,q,zh),(30.,q,zh)];g=[(x,y,z_+.08) for x,y,z_ in f];lo=p<q
            b.face(g if lo else g[::-1],'dt_bluer');b.face(f[::-1] if lo else f,'dt_bluer');k_=[f[0],f[1],g[1],g[0]];b.face(k_ if lo else k_[::-1],'dt_bluer')
            for x,e in((33.8,1),(30.,0)):h=[(x,p,zl),(x,q,zh),(x,q,zh+.08),(x,p,zl+.08)];b.face(h if (e==1)==lo else h[::-1],'dt_bluer')
        if LV>0:
            for y in(43.8,44.65,45.5):quad_=[(33.61,y-.012,TE-.3),(33.61,y+.012,TE-.3),(33.61,y+.012,TE+2.2),(33.61,y-.012,TE+2.2)];b.face(quad_,'dt_plinth')
        solars(b,14.5,26.,46.5,57.,TE-.35,5);solars(b,24.5,33.,36.8,41.,TE-.35,2);vents(b,[(4,31,1.6,1.2,1.1),(6,38,1.2,1.6,.9)],T-.35);vents(b,[(17,38,2.2,1.4,1.3),(21,40,1.4,1.4,1.0)],TE-.35)
        if LV>0:                                               # three curved steps
            for i in range(3):b.lathe([(RR+1.75-.36*i,.15*i),(RR+1.75-.36*i,.15*(i+1)),(RR-.0,.15*(i+1))],'conc',K,*RC,186,240,smooth=False)
    # glazed strip between this block and the street hall
    z0,z1=5.7,4.5;b.face([(X1,38.0,z0),(39.,38.0,z1),(39.,Yn_,z1),(X1,Yn_,z0)],'dt_glroof')
    for y,r in((38.0,0),(Yn_,1)):f=[(X1,y,0),(39.,y,0),(39.,y,z1),(X1,y,z0)];b.face(f[::-1] if r else f,w)
    b.box(39.0,39.12,38.02,Yn_,4.0,4.56,w,'b')
    if LV>0:
        for i in range(15):y=38.2+(Yn_-38.4)*i/14;b.face([(X1,y-.04,z0+.03),(39.,y-.04,z1+.03),(39.,y+.04,z1+.03),(X1,y+.04,z0+.03)],'steel')
    # kitchens between: low flat roofs and one gabled hall along the street side
    body(b,.4,HL,HD,24.5,4.4,w,{'w':[smallwin(2,1.1,2.5,1.3),steeldoor(5.4,1.5,2.4)]},skip='s',roof='roof_dark')
    body(b,X0,HL,24.5,35.0,4.4,w,{},skip='sw',roof='roof_mid',cop='dt_white')
    xa,xb,ya,yb,zs,zn=23.6,38.4,22.3,29.3,7.0,8.9              # high kitchen hall: one slope rising to the north, concrete eaves, tall band of windows under the high edge
    with b.at(xa,ya,0):seg(b,xb-xa,4.0,zs,w)
    with b.at(xb,yb,0,180):seg(b,xb-xa,4.0,zn,w,[op(.7+2.8*i,2.9+2.8*i,6.6,zn-.5,glaz(3,1,'dt_brown',.12,w)) for i in range(5)])
    for x,r in((xa,1),(xb,0)):f=[(x,ya,4.0),(x,yb,4.0),(x,yb,zn),(x,ya,zs)];b.face(f[::-1] if r else f,w)
    e=.4;dz=(zn-zs)/(yb-ya);p0,p1=(ya-e,zs-dz*e),(yb+e,zn+dz*e);h0,h1=.3,.75
    A_=[(p0[0],p0[1]),(p1[0],p1[1]-.35),(p1[0],p1[1]+h1-.35),(p0[0],p0[1]+h0)]
    for x,r in((xa-e,1),(xb+e,0)):f=[(x,y,z_) for y,z_ in A_];b.face(f[::-1] if r else f,'dt_fas')
    for (y0,z0),(y1,z1),m in((A_[0],A_[1],'dt_under'),(A_[1],A_[2],'dt_fas'),(A_[2],A_[3],'roof_mid'),(A_[3],A_[0],'dt_fas')):b.face([(xa-e,y0,z0),(xa-e,y1,z1),(xb+e,y1,z1),(xb+e,y0,z0)],m)
    if LV>=0:b.box(36.4,37.6,32.0,33.2,4.0,7.9,'dt_tileb','b');b.box(36.25,37.75,31.85,33.35,7.9,8.15,'dt_cream','')
    if LV>=0:vents(b,[(4,20,2.0,1.2,1.2),(9,19.5,1.2,1.2,.9),(14.5,21,2.6,1.3,1.4),(20,19.6,1.4,1.0,1.0),(27,19.4,2.2,1.0,1.1),(35,19.4,1.2,1.2,.9)],4.05);[b.box(x0,x1,18.0,18.6,4.7,5.3,'dt_duct','') or [b.box(x-.05,x+.05,18.1,18.5,4.05,4.72,'steel','bt') for x in(x0+.6,x1-.6)] for x0,x1 in((3,15),(24,38))]
Yn_=58.2
# ================================================================== 丁香园
def dingxiang(s):
    """Round hall (centre and radius from the map outline), porch as photographed in 2024/25 with its axis at -40 deg, kitchen front on the south lane from the rectified elevation, the rest from the satellite."""
    b=s.b;m='dt_rend';r,zt=17.2,4.25;n=30;ea=-40.
    with loc(s,213.,514.4):
        P=lambda a,q=r:(q*math.cos(math.radians(a)),q*math.sin(math.radians(a)))
        for i in range(n):
            a=ea+360/n*(i-.5);p,q=P(a),P(a+360/n);mid=(a+180/n-ea+180)%360-180;wd=(a+180/n)%360
            with edge(b,p,q):
                L=math.dist(p,q);blind=165<wd<255 or abs(mid)<11
                seg(b,L,0,zt,m,[] if blind else [op(L/2-1.0,L/2+1.0,1.25,3.0,glaz((0,.5,1),(0,.68,1),'dt_alu',.2,m,'glass_b',.045))])
                if not blind and LV>0:b.box(L/2-1.1,L/2+1.1,-.07,0,1.13,1.25,'dt_rendd','n')
                if LV>=0:b.box(-.2,.2,-.16,0,0,zt,m,'nbt')
        K=60 if LV>0 else 30 if LV==0 else 15
        b.lathe([(r-.2,zt),(r+.12,zt),(r+.12,zt+.22),(r-.3,zt+.22),(r-.3,zt-.15),(15.4,zt-.05),(15.4,zt+.75),(15.0,zt+.75),(14.8,zt+.55),(1.3,zt+2.75),(1.3,zt+3.05),(0,zt+3.3)] if LV>=0 else [(r,zt),(r,zt+.2),(15.4,zt+.2),(15.4,zt+.75),(0,zt+2.95)],'dt_cone',K,smooth=False)
        if LV>=0:                                               # six triangular rooflights: glazed gable towards the centre, ridge running out into the slope
            z=lambda q:zt+.55+(14.8-q)*(2.2/13.5)
            for i in range(6):
                with b.at(0,0,0,60*i+30):                       # x points outwards
                    q0,q1,h,w=4.6,8.6,1.55,1.5;c,e,t,f=(q0,-w,z(q0)-.02),(q0,w,z(q0)-.02),(q0,0,z(q0)+h),(q1,0,z(q1)-.02)
                    b.face([e,c,t],'glass_c');b.face([c,f,t],'dt_dkroof');b.face([f,e,t],'dt_dkroof')
                    if LV>0:
                        for u,v in((c,t),(e,t),(c,e)):b.tube((u[0]-.02,u[1],u[2]+.03),(v[0]-.02,v[1],v[2]),.05,'dt_white',4)
                        b.tube((q0-.02,0,z(q0)),(q0-.02,0,z(q0)+h),.03,'dt_white',4)
            for a,h in((205,1.6),(228,1.3)):x,y=P(a,16.2);b.box(x-.5,x+.5,y-.5,y+.5,zt-.1,zt+h,'dt_duct','b')
            if LV>0:
                for i in range(48):
                    a=7.5*i+3.75;d=lambda q,h,e:(q*math.cos(math.radians(a))-e*math.sin(math.radians(a)),q*math.sin(math.radians(a))+e*math.cos(math.radians(a)),h);qa=5.2 if i%2 else 1.4;b.face([d(14.8,zt+.60,-.035),d(14.8,zt+.60,.035),d(qa,z(qa)+.05,.035),d(qa,z(qa)+.05,-.035)],'dt_seaml')
            with b.at(*P(-31.,16.),0,-31+90):b.box(-.36,.36,-.36,.36,zt-.15,zt+2.75,'dt_seam','b');b.box(-.40,.40,-.40,.40,zt+2.65,zt+2.8,'dt_seam','')
            with b.at(*P(-24.6,16.),0,-24.6+90):b.box(-1.0,1.0,-.5,.5,zt+.1,zt+1.05,'dt_rust','b');b.box(-1.05,1.05,-.55,.55,zt+1.0,zt+1.1,'dt_rust','')
        with b.at(0,0,0,ea+90):_dx_porch(b,m)
    with loc(s,172.,481.0,2.73):_dx_lane(b)
def _dx_porch(b,m):
    F=-20.8;Bk=-15.9;C=2.05;W=4.65;ZW,ZS,ZA=4.5,4.95,5.6            # front, back, half widths, tops of wings / shoulder / apex
    win=lambda:glaz(1,1,'dt_alu',.16,m,'glass_b',.07)
    for sg in(-1,1):
        x0,x1=(-W,-C) if sg<0 else (C,W)
        with b.at(0,F+.18,0):seg(b,x1,0,ZW,m,[op((x0+x1)/2-.86,(x0+x1)/2+.86,1.3,3.45,win())],x0)
        x=sg*W
        with (b.at(x,F+.18,0,90) if sg>0 else b.at(x,Bk,0,-90)):seg(b,Bk-F-.18,0,ZW,m,[op(1.4,2.7,1.3,3.3,glaz(1,(0,.68,1),'dt_alu',.16,m,'glass_b',.05))]);b.box(1.1,1.7,-.3,0,.6,1.1,'acbox','n') if sg>0 and LV>0 else 0
        flat(b,x0,x1,F+.18,Bk,ZW,'dt_cone')
        with (b.at(sg*C,F,0,90) if sg>0 else b.at(sg*C,Bk,0,-90)):seg(b,Bk-F,0,ZS,m)
    b.fill([(-C,F,0),(C,F,0),(C,F,ZS),(0,F,ZA),(-C,F,ZS)],m);b.fill([(C,Bk,3.),(-C,Bk,3.),(-C,Bk,ZS),(0,Bk,ZA),(C,Bk,ZS)],m)
    b.face([(-C,F,ZS),(0,F,ZA),(0,Bk,ZA),(-C,Bk,ZS)],'dt_cone');b.face([(0,F,ZA),(C,F,ZS),(C,Bk,ZS),(0,Bk,ZA)],'dt_cone')
    # vestibule of white PVC on two granite steps
    V0=F-1.55;vw=1.5;zb,zv=.3,3.22;fr='dt_pvc'
    b.box(-3.75,3.75,V0-.95,F+.18,0,.15,'granite','nb');b.box(-3.35,3.35,V0-.5,F+.18,.15,.30,'granite','nb')
    if LV<0:b.box(-vw,vw,V0,F,zb,zv,'glass_c','nb');b.box(-2.2,2.2,V0-.3,F,3.6,3.8,'dt_canop','n');return
    def side(L,X,doors=None):
        quad(b,0,L,zb,1.25,0,fr);quad(b,0,L,1.25,zv-.05,.03,'glass_b')
        for x in X:b.box(x-.05,x+.05,-.04,.03,zb,zv,fr,'nb')
        for z in(zb+.05,1.27,2.43,3.16):b.box(0,L,-.03,.03,z-.05,z+.05,fr,'nwe')
        if LV>1:
            for x in range(1,int(L/.1)):quad(b,x*.1-.004,x*.1+.004,zb+.12,1.2,-.003,'dt_tilej')
    with b.at(-vw,V0,0):
        side(2*vw,(.05,.68,2*vw-.68,2*vw-.05))
        if LV>0:
            for x0,x1 in((.75,vw-.015),(vw+.015,2*vw-.75)):       # two leaves, glass above, white panel below
                b.box(x0,x1,-.03,.0,zb+.06,1.22,fr,'n');b.box(x0,x1,-.05,.0,zb+.06,zb+.18,fr,'n');b.box(x0,x1,-.05,.0,1.14,1.26,fr,'n');b.box(x0,x1,-.05,.0,2.28,2.38,fr,'n')
                for e in(x0,x1-.1):b.box(e,e+.1,-.05,.0,zb+.06,2.38,fr,'n')
            b.box(vw-.012,vw+.012,-.02,0,zb+.05,2.38,'dt_black','n');b.box(vw+.03,vw+.07,-.11,-.05,1.12,1.2,'dt_inox','n')
            b.box(0,2*vw,-.075,-.045,2.62,2.65,'dt_inox','')
            [text(b,'丁香园',vw+o_,-.0,2.70,.40,'dt_letr',HEB,.04,1.2) for o_ in(-.012,.012)];[text(b,ch,2*vw-.36+o_,-.0,z,.36,'dt_letr',HEB,.03) for ch,z in(('入',2.0),('口',1.52)) for o_ in(-.012,.012)]
            b.box(.12,.60,-.035,.03,1.55,2.25,'dt_red','n');text(b,'营业时间',.36,-.035,2.04,.085,'dt_white',HEB,.006)
            for z in(1.93,1.84,1.75):quad(b,.18,.26,z,z+.045,-.04,'dt_white');quad(b,.28,.54,z,z+.035,-.04,'dt_white')
        else:b.box(vw-.05,vw+.05,-.04,.03,zb,2.42,fr,'nb')
    for sg in(1,-1):
        with (b.at(vw,V0,0,90) if sg>0 else b.at(-vw,F,0,-90)):side(F-V0,(.05,F-V0-.05))
    b.box(-vw-.06,vw+.06,V0-.06,F,zv,zv+.06,fr,'n');b.box(-1.95,1.95,V0-.22,F,zv+.06,zv+.10,'dt_plate','n')     # flat sheet over the vestibule, wider than it
    # name board under the curved canopy
    N=14;cw=2.35;zc=lambda t,y:4.32-.70*t*t-.10*(F-y)             # height at t=-1..1 and depth y
    D=-1.85;y1=F+D
    P=[(-1.95,3.32),(1.95,3.32)]+[(1.95*t,zc(1.95*t/cw,F)-.06) for t in(1,.75,.5,.25,0,-.25,-.5,-.75,-1)];b.xz(P,F-.06,F-.0,'dt_brd')
    if LV>0:
        text(b,'丁香园',0,F-.06,3.62,.46,'dt_sign',XK,.03,1.9)
        for i in range(1,26):x=-1.95+.15*i;quad(b,x-.008,x+.008,3.32,zc(x/cw,F)-.08,F-.063,'dt_strip')
    for i in range(N):
        t0,t1=-1+2*i/N,-1+2*(i+1)/N;p=[(t0*cw,y1,zc(t0,y1)),(t1*cw,y1,zc(t1,y1)),(t1*cw,F,zc(t1,F)),(t0*cw,F,zc(t0,F))];b.face(p,'dt_canop');b.face([(x,y,z-.03) for x,y,z in p[::-1]],'dt_canopu')
        for y in(y1,F-.05):
            q=[(t0*cw,y,zc(t0,y)-.05),(t1*cw,y,zc(t1,y)-.05)];b.tube(*q,.035,'dt_white',5) if LV>0 else quad(b,t0*cw,t1*cw,zc(t0,y)-.08,zc(t0,y),y,'dt_white')
    if LV>0:
        for i in range(7):t=-1+2*i/6;b.tube((t*cw,F,zc(t,F)-.05),(t*cw,y1,zc(t,y1)-.05),.028,'dt_white',5)
        for x in(-1.0,1.0):b.xz([(x-.0,0)]*0 or [(x-.06,3.3),(x+.06,3.3),(x+.06,zc(x/cw,F)-.05),(x-.06,zc(x/cw,F)-.05)],F-.12,F-.0,'dt_white');b.tube((x,F-.1,3.42),(x,y1+.5,zc(x/cw,y1+.5)-.06),.05,'dt_white',6)
        for x,y,z in((-2.0,F-.0,3.5),(2.0,F-.0,3.42),(.0,V0-.0,3.12)):b.box(x-.14,x+.14,y-.22,y-.06,z-.1,z+.12,'dt_black','');b.box(x-.03,x+.03,y-.08,y+.0,z-.02,z+.04,'dt_black','n')
        b.box(-1.86,-1.7,F-.2,F-.06,2.35,2.75,'dt_black','');b.box(-1.8,-1.76,F-.13,F,2.75,3.0,'dt_black','n')       # wall lantern
        b.box(3.25,4.05,F+.12,F+.18,.55,1.15,'dt_black','n')                                                     # stone with the history
        b.face([(3.75,F-1.9,.02),(4.9,F-1.9,.02),(4.9,F-.6,.02),(3.75,F-.6,.16)],'dt_dkstep')                     # ramp plate
    for i in range(2):
        with b.at(5.9+i*30,F+.9,0):b.lathe([(0,.02),(.45,.02),(.78,.38),(.78,.45),(.68,.45),(.0,.40)],'conc',14 if LV>0 else 8,smooth=False) if i==0 else 0
def _dx_lane(b):
    t='dt_tile';W='frame_white'
    def sash(n,dz=.64):                                         # one wide light on top, n sliding sashes below
        g=glaz(1,(0,dz,1),W,.12,t,'glass',.05)
        def f(b,o):
            g(b,o);x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
            for i in range(1,n):x=x0+(x1-x0)*i/n;b.box(x-.04,x+.04,.05,.12,z0,z0+(z1-z0)*dz,W,'nbt') if LV>1 else quad(b,x-.04,x+.04,z0,z0+(z1-z0)*dz,.108,W)
        return f
    wn=lambda x0,x1,n=2:op(x0,x1,1.55,3.1,sash(n))
    def door(x0,x1):
        def f(b,o):
            reveal(b,o,.12,t);quad(b,x0,x1,o['z0'],o['z1'],.12,'dt_steeld');c=(x0+x1)/2
            if LV>0:
                b.box(c-.03,c+.03,.08,.12,.1,2.55,'dt_black','nb');b.box(x0,x1,.08,.12,2.5,2.6,'dt_black','nwe');[(quad(b,a,e,1.15,2.4,.105,'glass'),quad(b,a,e,.16,1.05,.105,'dt_inox'),b.box(h_-.02,h_+.02,.04,.08,1.0,1.6,'dt_inox','n')) for a,e,h_ in((x0+.14,c-.12,c-.09),(c+.12,x1-.14,c+.09))]
                b.lathe([(0,0),(.26,0),(.26,.03),(0,.03)],'dt_red',12) if 0 else b.fill([(c+.21*math.cos(math.pi*i/8),.10,2.9+.21*math.sin(math.pi*i/8)) for i in range(16)],'dt_red')
        return op(x0,x1,.06,3.25,f,'dt_steeld')
    # annex with the blue-edged lean-to roof: door, three windows, door, wide window, louvre
    x0,x1,D=20.7,41.4,5.6
    with b.at(x0,0,0):
        L=x1-x0;ops=[door(.9,2.6),wn(3.9,5.3),wn(6.4,7.8),wn(8.9,10.25),door(11.5,13.),wn(14.3,16.2,3),op(18.2,18.95,2.35,3.0,hole('dt_louv',.06,t),'dt_louv')];seg(b,L,0,3.5,t,ops)
        if LV>=0:
            for p,q in((0,.9),(2.6,11.5),(13.,L)):quad(b,p,q,0,1.0,-.003,'dt_tile1')                      # grey lower course of panels
            for p,q in((.7,2.8),(11.3,13.2)):b.box(p,q,-1.5,-.004,0,.06,'dt_tile1','nb')                  # ramps
        if LV>0:
            for x in(3.3,5.85,8.35,10.9,13.65,17.0):quad(b,x-.01,x+.01,0,3.5,-.004,'dt_tilej')
            for z in(1.0,2.25):[quad(b,p,q,z-.006,z+.006,-.004,'dt_tilej') for p,q in((0,.9),(2.6,3.9),(5.3,6.4),(7.8,8.9),(10.25,11.5),(13,14.3),(16.2,18.2),(18.95,L))]
            for o in ops[1:4]+[ops[5]]:b.box(o['x0']-.06,o['x1']+.06,-.05,0,1.52,1.6,t,'n')
            for j in range(4):quad(b,18.2,18.95,2.42+.15*j,2.46+.15*j,.03,'dt_alu')
            for x in(12.2-3.4,14.0,17.2):b.lathe([(.06,0),(.06,.8),(0,.8)],'dt_black',6,x,-1.6);b.lathe([(.064,.45),(.064,.6)],'dt_awn',6,x,-1.6)       # bollards
    for x,r in((x0,1),(x1,0)):f=[(x,0,0),(x,D,0),(x,D,4.15),(x,0,3.5)];b.face(f[::-1] if r else f,t)
    h=lambda y:3.55+.65*y/D
    b.face([(x0-.3,-.35,h(-.35)),(x1+.3,-.35,h(-.35)),(x1+.3,D,h(D)),(x0-.3,D,h(D))],'roof_pale');b.face([(x0-.3,D,h(D)-.07),(x1+.3,D,h(D)-.07),(x1+.3,-.35,h(-.35)-.07),(x0-.3,-.35,h(-.35)-.07)],'dt_white');b.box(x0-.3,x1+.3,-.37,-.35,h(-.35)-.09,h(-.35)+.03,'dt_blue','')
    for x,r in((x0-.3,1),(x1+.3,0)):f=[(x,-.35,h(-.35)-.09),(x,D,h(D)-.09),(x,D,h(D)+.02),(x,-.35,h(-.35)+.02)];b.face(f[::-1] if r else f,'dt_blue')
    if LV>0:
        for i in range(1,52):x=x0+(x1-x0)*i/52;b.face([(x-.04,-.35,h(-.35)+.03),(x+.04,-.35,h(-.35)+.03),(x+.04,D,h(D)+.03),(x-.04,D,h(D)+.03)],'dt_awn')
    # strip behind it; on it and on its neighbour the long row of solar collectors, one plane on a steel frame, ladders between the fields
    body(b,x0,x1,D,11.,4.35,t,{'e':[wn(1.6,3.4)]},cop='dt_white',roof='roof_mid',ch=.1)
    if LV>=0:
        S0,S1,ya,yb,za,zb_,k=14.8,24.7,7.1,10.4,5.75,7.9,3
        for i in range(k):
            p,q=S0+(S1-S0)*i/k+.12,S0+(S1-S0)*(i+1)/k-.12
            b.face([(p,ya,za),(q,ya,za),(q,yb,zb_),(p,yb,zb_)],'solar');b.face([(p,yb,zb_-.1),(q,yb,zb_-.1),(q,ya,za-.1),(p,ya,za-.1)],'steel');quad(b,p,q,za-.1,za,ya,'steel');b.face([(q,yb,zb_-.1),(p,yb,zb_-.1),(p,yb,zb_),(q,yb,zb_)],'steel')
            for x,r in((p,1),(q,0)):f=[(x,ya,za),(x,ya,za-.1),(x,yb,zb_-.1),(x,yb,zb_)];b.face(f if r else f[::-1],'steel') if 0 else b.face(f[::-1] if r else f,'steel')
            for x in(p+.1,q-.1):
                zr=4.0
                b.box(x-.035,x+.035,yb-.12,yb-.05,zr,zb_-.12,'steel','bt');b.box(x-.035,x+.035,ya+.05,ya+.12,zr,za-.05,'steel','bt')
                if LV>0:b.tube((x,yb-.1,zr+.1),(x,ya+.1,za-.1),.025,'steel',4)
            if LV>0 and i<k-1:
                for j in range(9):b.box(q,q+.24,ya+(yb-ya)*(j+.5)/9-.02,ya+(yb-ya)*(j+.5)/9+.02,za+(zb_-za)*(j+.5)/9-.05,za+(zb_-za)*(j+.5)/9-.01,'dt_awn','we')   # ladder between the fields
            if LV>0:
                g=lambda x_,w_,u0,u1,m,d_=.012:b.face([(x_-w_,ya+(yb-ya)*u0,za+(zb_-za)*u0+d_),(x_+w_,ya+(yb-ya)*u0,za+(zb_-za)*u0+d_),(x_+w_,ya+(yb-ya)*u1,za+(zb_-za)*u1+d_),(x_-w_,ya+(yb-ya)*u1,za+(zb_-za)*u1+d_)],m)
                for j in range(1,4):g(p+(q-p)*j/4,.05 if j==2 else .02,0,1,'dt_awn')
                g((p+q)/2,(q-p)/2,.49,.51,'dt_awn')
    # panelled kitchen wall further back, small barred windows
    P=[(8.5,10.25,1.5,3.15),(11.8,13.4,1.5,3.15),(14.6,15.7,2.05,3.2),(16.95,18.65,1.5,3.3)];XW=5.0;ZT=5.05
    with b.at(0,4.4,0):
        seg(b,x0,0,ZT,t,[op(a,c,z0,z1,glaz(2,(0,.7,1),W,.12,t,'glass',.04)) for a,c,z0,z1 in P],XW)
        if LV>0:
            for x in(6.6,7.9,11.05,14.0,16.3,19.4):quad(b,x-.01,x+.01,0,ZT,-.004,'dt_tilej')
            for z in(1.25,3.4):[quad(b,p,q,z-.006,z+.006,-.004,'dt_tilej') for p,q in(((XW,8.5),(10.25,11.8),(13.4,14.6),(15.7,16.95),(18.65,x0)) if z<2 else((XW,x0),))]
            for q0,q1 in(((16.6,-.12,1.9),(16.6,-.12,3.62)),((16.6,-.12,3.62),(19.0,-.12,3.62)),((19.0,-.12,3.62),(19.0,-.12,2.6)),((16.75,-.12,3.5),(18.85,-.12,3.5))):b.tube(q0,q1,.035,'dt_black',5)         # gas pipes round the last window
            for x,z in((16.6,2.2),(16.75,3.45),(19.0,2.8),(18.85,3.45)):b.box(x-.03,x+.03,-.12,0,z,z+.08,'dt_black','n')
            acu(b,20.1,3.35);b.tube((5.95,-.14,1.9),(5.95,-.14,4.45),.1,'dt_pipeg',8);b.tube((5.95,-.14,4.35),(5.95,-.14,4.7),.13,'dt_pipeg',8)
            for x in(5.5,5.68):b.tube((x,-.1,0),(x,-.1,3.0),.07,'dt_black',6)
        if LV>=0:quad(b,XW,x0,0,1.25,-.003,'dt_tile2')
        if LV>1:
            for a,c,z0,z1 in P:
                k=int((c-a)/.17)
                for i in range(k+1):x=a+(c-a)*i/k;quad(b,x-.008,x+.008,z0,z1,-.03,'frame_white');quad(b,x+.008,x-.008,z0,z1,-.03,'frame_white') if 0 else 0
                for i in range(int((z1-z0)/.17)+1):z=z0+.17*i;quad(b,a,c,z-.008,z+.008,-.031,'frame_white')
    with b.at(XW,10.,0,-90):seg(b,5.6,0,ZT,t)
    b.sweep([(XW,10.),(XW,4.4),(x0,4.4)],[(0,ZT-.02),(.03,ZT-.02),(.03,ZT+.1),(-.25,ZT+.1),(-.25,ZT-.4)],'dt_tile');flat(b,XW+.2,x0,4.65,10.,ZT-.4,'roof_mid')
    b.box(x0-.25,x0,4.4,10.,3.4,ZT+.1,t,'b')
    # low annex at the west corner: mono-pitch with a blue edge, two dark doors to the west
    xa,ya,yb,zl,zh=2.6,4.55,10.,2.75,3.15
    with b.at(xa,yb,0,-90):seg(b,yb-ya,0,zl,t,[op(1.0,1.75,.05,2.0,hole('dt_steeld',.1,t),'dt_steeld'),op(4.1,4.85,.05,2.0,hole('dt_steeld',.1,t),'dt_steeld')])
    b.face([(xa,ya,0),(XW,ya,0),(XW,ya,zh),(xa,ya,zl)],t)
    b.face([(xa-.35,ya-.25,zl),(XW,ya-.25,zh+.06),(XW,yb,zh+.06),(xa-.35,yb,zl)],'dt_bluer');b.face([(xa-.35,yb,zl-.12),(XW,yb,zh-.06),(XW,ya-.25,zh-.06),(xa-.35,ya-.25,zl-.12)],'dt_white');b.face([(xa-.35,ya-.25,zl-.12),(XW,ya-.25,zh-.06),(XW,ya-.25,zh+.06),(xa-.35,ya-.25,zl)],'dt_blue');b.face([(xa-.35,yb,zl-.12),(xa-.35,ya-.25,zl-.12),(xa-.35,ya-.25,zl),(xa-.35,yb,zl)],'dt_blue')
    # two gabled bicycle sheds side by side: translucent sheet on grey-blue posts [L]
    if LV>=0:
        y0,y1=-3.1,4.1
        for a,c in((6.7,10.55),(10.65,14.7)):
            m_=(a+c)/2;e0,e1=2.45,3.15
            for (p,z0),(q,z1) in(((a,e0),(m_,e1)),((m_,e1),(c,e0))):
                b.face([(p,y0-.2,z0),(q,y0-.2,z1),(q,y1,z1),(p,y1,z0)],'dt_shed');b.face([(p,y1,z0-.03),(q,y1,z1-.03),(q,y0-.2,z1-.03),(p,y0-.2,z0-.03)],'dt_shed')
                x,z_=(p,z0) if p==a else (q,z1);f=[(x,y0-.2,z_-.03),(x,y1,z_-.03),(x,y1,z_),(x,y0-.2,z_)];b.face(f if x==c else f[::-1],'dt_shed')
                n_=4 if LV>0 else 2
                for i in range(n_+1):y=y0+(y1-.1-y0)*i/n_;b.tube((p,y,z0-.08),(q,y,z1-.08),.03,'dt_postb',5) if LV>0 else 0
                if LV>0:
                    for u in(.03,.5,.97):x,zz=p+(q-p)*u,z0+(z1-z0)*u-.06;b.tube((x,y0-.2,zz),(x,y1,zz),.022,'dt_postb',4)
                for f,m2 in(([(p,y0-.2,z0-.12),(q,y0-.2,z1-.12),(q,y0-.2,z1+.01),(p,y0-.2,z0+.01)],'dt_postb'),([(q,y1,z1-.12),(p,y1,z0-.12),(p,y1,z0+.01),(q,y1,z1+.01)],'dt_postb')):b.face(f,m2);e_=.03 if f[0][1]<0 else -.03;b.face([(x,y+e_,z_) for x,y,z_ in f[::-1]],m2)
        for x in(6.75,10.6,14.65):
            for y in(y0+.15,.6,y1-.25):b.box(x-.05,x+.05,y-.05,y+.05,0,1.1,'dt_postb','bt');b.box(x-.05,x+.05,y-.05,y+.05,1.1,2.42,'dt_awn','b')
    # blocks behind, from the satellite: pale vault, high flat block, equipment roof, long shed up to the hall
    K=style(bay=3.6,w=1.7,h=1.3,sill=1.2)
    o=lambda L:[op(1.2+3.6*i,2.9+3.6*i,1.3,2.8,glaz(2,(0,.66,1),W,.12,t,'glass',.04)) for i in range(int((L-1.2)/3.6))]
    # courtyard roof west of the kitchen: barrel vault of tan translucent sheet, axis east-west, its ribbed gable to the west [L]; plain wall below, a row of lights under the south eave
    n=12 if LV>1 else 8 if LV>0 else 4;va,vb,zs,zc_,U1=10.,22.2,4.1,6.3,11.9;q=[(va+(vb-va)*(.5-.5*math.cos(math.pi*i/n)),zs+(zc_-zs)*math.sin(math.pi*i/n)**.85) for i in range(n+1)]
    body(b,2.6,U1,va,vb,3.2,t,{'w':[op(1.2,2.1,.05,2.1,hole('dt_steeld',.1,t),'dt_steeld'),op(7.,9.,1.3,2.5,hole('dt_black',.1,t),'dt_black')],'s':[]},cop=None,roof='roof_mid')
    for (a,e),(c,g) in zip(q,q[1:]):
        b.face([(2.6,a,e),(U1+.1,a,e),(U1+.1,c,g),(2.6,c,g)][::1],'dt_vault')
        if LV>0:
            for i in range(8):x=2.5+(U1-2.5)*i/7;b.face([(x-.035,a,e+.03),(x+.035,a,e+.03),(x+.035,c,g+.03),(x-.035,c,g+.03)],'dt_postb')
    for x,r in((2.62,1),(U1,0)):f=[(x,va,3.15),(x,vb,3.15)]+[(x,y,z_) for y,z_ in q[::-1]];b.face(f[::-1] if r else f,'dt_vaultg')
    quad(b,2.62,U1,3.15,zs,va,'glass_b');b.face([(U1,vb,3.15),(2.62,vb,3.15),(2.62,vb,zs),(U1,vb,zs)],'glass_b')
    if LV>0:
        for i in range(1,12):
            y=va+(vb-va)*i/12;zt=next(e+(g-e)*(y-a)/(c-a) for (a,e),(c,g) in zip(q,q[1:]) if a<=y<=c+1e-6);b.box(2.56,2.62,y-.03,y+.03,3.15,zt,'dt_postb','eb')
        b.box(2.56,2.62,va,vb,zs-.04,zs+.04,'dt_postb','e')
        for i in range(12):x=2.62+(U1-2.62)*i/11;b.box(x-.03,x+.03,va-.05,va,3.15,zs,'dt_postb','n')
    body(b,12.5,23.6,10.,22.5,7.0,t,{'s':[],'e':[]},roof='roof_dark');body(b,0,11.5,22.4,30.4,4.3,t,{'w':o(8)},roof='roof_mid')
    body(b,0,25.4,30.4,36.4,4.2,t,{'w':o(6),'n':o(24)},roof='roof_dark');body(b,11.5,25.,22.5,30.4,3.5,t,{},roof='roof_dark',cop=None)
    body(b,23.6,33.6,11.,20.,3.4,t,{'e':o(9)},roof='roof_mid',cop='dt_white')
    if LV>=0:
        b.box(14.7,16.0,11.5,17.6,6.5,9.3,'redbrick','b');b.box(14.0,16.9,10.9,18.2,9.3,9.6,'dt_fas','')                     # brick lantern over the kitchen, wide concrete eaves on brackets [L]
        if LV>0:
            for i in range(5):
                y=11.75+1.4*i
                for x,k in((16.0,1),(14.7,-1)):b.xz([(x,8.75),(x+.75*k,9.15),(x+.75*k,9.3),(x,9.3)][::k],y-.08,y+.08,'dt_fas')
                if i<4:
                    for x,sk in((16.0,'w'),(14.66,'e')):b.box(x,x+.04,y+.25,y+1.15,8.1,9.0,'dt_black',sk)
        b.box(29.4,33.3,11.4,14.2,3.05,6.7,t,'b');b.lathe([(.43,6.7),(.43,7.75),(.36,7.95),(.2,8.02),(.2,8.15),(0,8.17)],'dt_tankt',14 if LV>0 else 8,30.7,12.7)   # teal water drum [L]
        vents(b,[(2,25,2.2,1.6,1.4),(5.2,27,1.6,1.6,1.1),(8.6,25.4,2.4,1.2,1.5),(8.4,28.6,1.4,1.0,.9),(3,28.8,1.2,1.2,1.0)],3.95);vents(b,[(26,13.6,1.8,1.2,1.3),(29.5,16.4,1.4,1.6,1.0),(31.6,13,1.0,1.0,.8)],3.05)
        b.box(1.5,10.5,26.6,27.1,4.6,5.2,'dt_duct','');[b.box(x-.05,x+.05,26.7,27.,3.95,4.62,'steel','bt') for x in(2.,10.)]
# ================================================================== 宁斋 (until 2025 闻馨园)
def ningzhai(s):
    """West front as photographed in 2026 (window division, characters, doors), dimensions from the rectified 2013 elevation; stair, yard wall and moon gates from the 2013 street view and 聞馨園.jpg."""
    b=s.b
    with loc(s,346.7,337.1,2.45):_wx_main(b);_wx_stair(b);_wx_yard(b);_wx_east(b)
D1,ZF,Z2,Z3=14.7,4.85,5.95,9.95                               # depth of the west front; underside and top of the gallery parapet; soffit
def _wx_jo(b,L,z0,z1,ops,step=2.45,zs=(1.1,3.55)):
    """panel joints, left out over the openings"""
    if LV<1:return
    for k in range(1,int(L/step)+1):
        x=k*step
        if x>L-.1:break
        z=z0;
        for o in sorted((o for o in ops if o['x0']-.02<x<o['x1']+.02),key=lambda o:o['z0']):
            if o['z0']>z:quad(b,x-.009,x+.009,z,o['z0'],-.004,'dt_panj')
            z=max(z,o['z1'])
        if z1>z:quad(b,x-.009,x+.009,z,z1,-.004,'dt_panj')
    for z in zs:
        if not z0<z<z1:continue
        x=0
        for o in sorted((o for o in ops if o['z0']-.02<z<o['z1']+.02),key=lambda o:o['x0']):
            if o['x0']>x:quad(b,x,o['x0'],z-.009,z+.009,-.004,'dt_panj')
            x=max(x,o['x1'])
        if L>x:quad(b,x,L,z-.009,z+.009,-.004,'dt_panj')
def _wx_main(b):
    p='nz_panel';W0=22.5;A='dt_alu'
    big=lambda x0,x1,z0=5.0,z1=9.7:op(x0,x1,z0,z1,glaz((0,.17,.83,1),(0,.28,.55,.79,1),A,.35,p,'glass_b',.045))
    # west: glass entrance with the red film, two window bays, three upper bays with four piers
    lo=[op(.75,4.6,.46,4.25,glaz((0,.22,.42,.71,1),(0,.60,1),A,.32,p,'glass_b',.045)),*[op(a,c,1.55,3.95,glaz((0,.17,.74,1),(0,.74,1),A,.32,p,'glass_b',.045)) for a,c in((5.9,9.1),(10.5,13.7))]]
    up=[big(.55,4.95),op(7.55,9.65,5.0,9.7,glaz((0,.68,1),(0,.28,.55,.79,1),A,.35,p,'glass_b',.045)),big(10.4,14.1)]
    PI=[(0,.62),(4.95,5.6),(9.65,10.4),(14.08,14.7)]
    with b.at(0,D1,0,-90):
        seg(b,D1,0,ZF,p,lo);seg(b,D1,ZF,Z3,p,up);_wx_jo(b,D1,0,ZF,lo,2.45,(1.15,2.6,3.95 if 0 else 4.4))
        if LV>=0:
            for a,c in PI:b.box(a,c,-.5,0,Z2-.98,Z3,p,'nbt')
            for a,c in((0,.55),(4.75,5.7),(14.1,14.7)):b.box(a,c,-.14,0,0,ZF,p,'nbt')
            b.box(5.6,7.5,-.22,0,Z2-.98,Z3-.0,'dt_trav','nbt')
        else:quad(b,5.6,7.5,Z2,Z3,-.05,'dt_trav')
        if LV>0:
            for z,ch in((8.25,'宁'),(6.95,'斋')):text(b,ch,6.5,-.22,z,1.02,'dt_gold',XK,.07)
            for a,c in((.80,1.62),(1.62,2.40),(2.42,3.48),(3.50,4.56)):[quad(b,a,c,*z,.30,'dt_filmg%d'%(i*(12//len(FILM[LV]))) ) for i,z in enumerate(FILM[LV])]
            b.box(2.33,2.36,.24,.29,1.3,1.6,'steel','n');acu(b,13.95-.0,0,-.14) if 0 else 0
            for x in(.62,4.7):b.box(x-.07,x+.07,-.22,-.14 if x<1 else -.14,2.25,2.42,'dt_black','n')
            for z in(6.6,8.2):[quad(b,a,c,z-.009,z+.009,-.504,'dt_panj') for a,c in PI]
        if LV>=0:                                               # three steps before the doors, planter with a kerb before the windows
            for i in range(3):b.box(-.3 if i else -.65,5.3,-1.9-.36*(2-i),0,.153*i,.153*(i+1),'granite','nb')
            b.box(5.3,14.7,-1.35,-1.2,0,.5,p,'b');b.box(14.55,14.7,-1.2,0,0,.5,p,'b');flat(b,5.3,14.55,-1.2,0,.42,'soil')
    # north: door of the upper floor beside the corner, then window bays with standing concrete fins
    nx=lambda x:W0-x                                            # wall coordinate of the north face runs from east to west
    no=[op(nx(3.3),nx(.95),4.98,8.6,glaz((0,.27,.5,.73,1),(0,.66,1),A,.35,p,'glass_b',.045))];nl=[]
    for i in range(4):x0=3.95+4.72*i;no.append(op(nx(x0+4.0),nx(x0),6.0,9.4,glaz((0,.14,.86,1),(0,.35,.68,1),A,.3,p,'glass_b',.045)));nl.append(op(nx(x0+3.6),nx(x0+.5),1.4,3.8,glaz(3,(0,.72,1),A,.25,p,'glass_b',.045)))
    with b.at(W0,D1,0,180):
        seg(b,W0,0,ZF,p,nl);seg(b,W0,ZF,Z3,p,no);_wx_jo(b,W0,0,ZF,nl);_wx_jo(b,W0,ZF,Z3,no,2.36,(5.6,))
        if LV>=0:
            for x in(0,3.3,8.02,12.74,17.46,22.18):b.box(max(0,nx(x+.62)),nx(x),-.45,0,ZF if x>2.3 else Z2-.98,Z3,p,'nt' if x>2.3 else 'nbt')
            for i in range(4):
                for e in(.62,3.38):x=nx(3.95+4.72*i+e);b.box(x-.07,x+.07,-.42,.0,5.7,9.55,'dt_white','n')
    # south: the outer 4.7 m like the west front, then a plain volume standing forward
    so=[op(.7,4.2,5.0,9.7,glaz((0,.2,.8,1),(0,.28,.55,.79,1),A,.35,p,'glass_b',.045)),op(.9,3.9,1.55,3.95,glaz(3,(0,.74,1),A,.32,p,'glass_b',.045))]
    seg(b,4.7,0,Z3,p,so);_wx_jo(b,4.7,0,Z3,so);S=-6.2;L=W0-4.7
    if LV>=0:b.box(0,.62,-.5,0,Z2-.98,Z3,p,'nbt')
    with b.at(4.7,0,0,-90):seg(b,-S,0,Z3,p);_wx_jo(b,-S,0,Z3,[],2.07,(1.15,2.6,4.4,6.6,8.2))
    o2=[op(.75+4.45*i,4.05+4.45*i,z0,z1,glaz((0,.15,.85,1),(0,.33,.67,1),A,.3,p,'glass_b',.045)) for i in range(4) for z0,z1 in((5.6,9.3),(1.4,3.9))]
    with b.at(4.7,S,0):
        seg(b,L,0,Z3,p,o2);_wx_jo(b,L,0,Z3,o2,2.225,(4.4,))
        if LV>=0:
            for i in range(5):x=4.45*i;b.box(max(0,x-.3),min(L,x+.35),-.4,0,0,Z3,p,'nbt')
            for i in range(4):
                for e in(1.27,3.53):x=4.45*i+e;b.box(x-.07,x+.07,-.38,.0,5.4,9.5,'dt_white','n')
    with b.at(W0,S,0,90):seg(b,D1-S,0,Z3,p)
    if LV>0:
        with b.at(4.7,0,0,-90):acu(b,1.6,.95,0,.95,.75);b.box(3.6,5.9,-1.3,-.1,0,1.55,'dt_rend','b')
    # gallery parapet round the west front, turning both corners; white rail
    g=[(2.2,D1+.9),(-.9,D1+.9),(-.9,-.9),(4.7,-.9)] if LV>=0 else [(-.5,D1+.9),(-.9,D1+.9),(-.9,-.9),(4.7,-.9)]
    b.sweep(g,[(-.88,ZF),(0,ZF),(0,Z2),(-.14,Z2),(-.14,ZF+.12),(-.9,ZF+.12)],p)
    if LV>0:
        b.sweep(g,[(-.10,Z2+.22),(-.04,Z2+.22),(-.04,Z2+.28),(-.10,Z2+.28),(-.10,Z2+.22)],'dt_white')
        for q0,q1 in(((-.9,D1+.9),(-.9,-.9)),((-.9,-.9),(4.7,-.9))):
            with edge(b,q0,q1):
                l=math.dist(q0,q1);k=round(l/2.6)
                for i in range(k+1):x=.15+(l-.3)*i/k;b.box(x-.025,x+.025,.03,.09,Z2-.02,Z2+.24,'dt_white','bt')
                k=round(l/1.95);[quad(b,l*i/k-.009,l*i/k+.009,ZF,Z2,-.004,'dt_panj') for i in range(1,k)]
    # deep fascia roof
    q=[(0,0),(4.7,0),(4.7,S),(W0,S),(W0,D1),(0,D1)];b.sweep(q,[(0,Z3),(1.5,Z3+.02)],'dt_under',True);b.sweep(q,[(1.5,Z3+.02),(1.5,Z3+.95),(-.3,Z3+.97),(-.3,Z3+.55)],p,True)
    b.fill([(x,y,Z3+.6) for x,y in q],'roof_dark')
    if LV>0:
        O=[(-1.5,-1.5),(3.2,-1.5),(3.2,S-1.5),(W0+1.5,S-1.5),(W0+1.5,D1+1.5),(-1.5,D1+1.5)]
        for a,c in zip(O,O[1:]+O[:1]):
            with edge(b,a,c):l=math.dist(a,c);k=round(l/2.1);[quad(b,l*i/k-.01,l*i/k+.01,Z3+.03,Z3+.95,-.004,'dt_panj') for i in range(1,k)]
    if LV>=0:b.box(17.5,20.,9,11.5,Z3+.6,Z3+2.0,p,'b');vents(b,[(7,4,1.6,1.2,1.1),(11,9,1.2,1.2,.8),(14,-2,2.0,1.2,1.2)],Z3+.6)
def _wx_stair(b):
    """lower flight towards the south-east, landing on a column, upper flight along the yard wall to the gallery"""
    p='nz_panel';F0,F1=(-4.1,22.4),(-2.95,24.3);K0,K1=(0.,19.85),(1.2,21.8);I=(2.2,21.2);U0,U1=(-.1,D1+.9),(2.2,D1+.9);zl,zt=2.45,ZF+.12;n,m=15,16
    def flight(a0,a1,c0,c1,z0,z1,k):
        """steps between the lines a0-c0 and a1-c1"""
        L=lambda u,v,t:(u[0]+(v[0]-u[0])*t,u[1]+(v[1]-u[1])*t)
        if LV<0:q=[(*a0,z0),(*c0,z1),(*c1,z1),(*a1,z0)];b.face(q,'dt_step');b.face([(x,y,max(0,z-.3)) for x,y,z in q[::-1]],'dt_step');return
        h=(z1-z0)/k
        for i in range(k):
            p0,p1,q0,q1=L(a0,c0,i/k),L(a1,c1,i/k),L(a0,c0,(i+1)/k),L(a1,c1,(i+1)/k);z=z0+h*i;b.face([(*p1,z),(*p0,z),(*p0,z+h),(*p1,z+h)],'dt_step');b.face([(*p0,z+h),(*q0,z+h),(*q1,z+h),(*p1,z+h)],'dt_step')
        b.face([(*c0,z1),(*a0,z0),(*a1,z0),(*c1,z1)][::1] and [(a1[0],a1[1],z0-.02),(c1[0],c1[1],z1-.35),(c0[0],c0[1],z1-.35),(a0[0],a0[1],z0-.02)],'dt_under');b.face([(*c0,z1-.35),(*c1,z1-.35),(*c1,z1),(*c0,z1)],'dt_step')
    def wall(a,c,z0,z1,side,low=0):
        """solid parapet .14 thick from a to c on the given side, floor heights z0,z1; white rail on short posts"""
        d=math.dist(a,c);u=((c[0]-a[0])/d,(c[1]-a[1])/d);w=(-u[1]*side*.14,u[0]*side*.14);P=lambda q,z,o:(q[0]+w[0]*o,q[1]+w[1]*o,z)
        lo=(max(0,z0-.32),z1-.36);hi=(z0+.92,z1+.92);q=[[P(a,lo[0],o),P(c,lo[1],o),P(c,hi[1],o),P(a,hi[0],o)] for o in(0,1)]
        A,B_=(q[0],q[1]) if side<0 else (q[1],q[0])            # outer, inner by the hand of travel
        b.face(q[1] if side<0 else q[1][::-1],p) if 0 else 0
        for f in(q[0],q[1][::-1]):
            f=f if side>0 else f[::-1];b.face(f,p)
        for i in range(4):
            e=[q[0][i],q[1][i],q[1][(i+1)%4],q[0][(i+1)%4]];b.face(e if side>0 else e[::-1],p)
        if LV>0:
            r=lambda q,z:P(q,z,.5);b.tube(r(a,hi[0]+.2),r(c,hi[1]+.2),.045,'dt_white',6);k=3
            for i in range(k+1):t=(i+.25)/(k+.5);x,y=a[0]+(c[0]-a[0])*t+w[0]*.5,a[1]+(c[1]-a[1])*t+w[1]*.5;z=hi[0]+(hi[1]-hi[0])*t;b.box(x-.02,x+.02,y-.02,y+.02,z-.03,z+.2,'dt_white','bt')
    flight(F0,F1,K0,K1,0,zl,n);flight(K0,I,U0,U1,zl,zt,m)
    land=[K0,I,K1];b.face([(*q,zl) for q in land],'dt_step');b.face([(*q,zl-.35) for q in land[::-1]],'dt_under');b.face([(*I,zl-.35),(*K1,zl-.35),(*K1,zl),(*I,zl)],'dt_step')
    wall(F0,K0,0,zl,-1);wall(K0,U0,zl,zt,-1);wall(F1,K1,0,zl,1);wall(K1,I,zl,zl,1);wall(I,U1,zl,zt,1)
    if LV>=0:b.box(.1,.42,19.95,20.27,0,zl-.33,p,'bt');b.box(1.5,1.82,20.6,20.92,0,zl-.33,p,'bt');flat(b,-.1,2.2,D1,D1+.9,zt,'dt_step');b.face([(-.1,D1+.9,ZF),(2.2,D1+.9,ZF),(2.2,D1,ZF),(-.1,D1,ZF)],'dt_under')
YW,HW=34.4,3.15                                                # yard wall: north line and height
def _wx_yard(b):
    p='nz_panel';XW=2.35;xe=36.5
    def moon(xc,zc=1.32,r=1.15):return [(xc+r*math.cos(2*math.pi*i/24-math.pi/2),zc+r*math.sin(2*math.pi*i/24-math.pi/2)) for i in range(24)]
    def run(P,Q,lat,moons,gates=(),t=.24):
        with edge(b,P,Q):
            L=math.dist(P,Q)
            if LV<0:b.box(0,L,0,t,0,HW,p,'b');return
            H=[[(a,.62),(c,.62),(c,2.62),(a,2.62)] for a,c in lat]+[moon(x) for x in moons];X=[0]+[v for g in gates for v in g]+[L]
            for a,c in zip(X[::2],X[1::2]):
                h=[q for q in H if a<sum(x for x,_ in q)/len(q)<c];b.xz([(a,0),(c,0),(c,HW-.12),(a,HW-.12)],0,t,p,h)
            for a,c in gates:b.box(a,c,0,t,2.8,HW-.12,p,'we');[b.box(u,v,.08,.14,.05,2.8,'dt_gate','b') for u,v in((a,a+(c-a)*.32),(c-(c-a)*.36,c))]
            b.box(-.05,L+.05,-.06,t+.06,HW-.12,HW,'dt_fas','')
            for a,c in lat:                                     # breeze blocks: squares set in octagons
                if LV<1:quad(b,a,c,.62,2.62,.12,'dt_lat0');b.face([(c,.13,.62),(a,.13,.62),(a,.13,2.62),(c,.13,2.62)],'dt_lat0');continue
                nx,nz=round((c-a)/.33),7;w,h=(c-a)/nx,2.0/nz;y0,y1=(.05,.19) if LV>1 else (.10,.14)
                for i in range(nx+1):x=a+w*i;b.box(max(a,x-.024),min(c,x+.024),y0,y1,.62,2.62,'dt_lat','bt')
                for j in range(nz+1):z=.62+h*j;b.box(a,c,y0,y1,max(.62,z-.024),min(2.62,z+.024),'dt_lat','we')
                u,v=w*.5,h*.5;k,g=.36,.075                      # leg of the cut corner, width of the bar
                for i in range(nx):
                    for j in range(nz):
                        x,z=a+w*(i+.5),.62+h*(j+.5)
                        for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1)):
                            q=[(x+sx*u,z+sz*(v-k*h)),(x+sx*u,z+sz*(v-k*h-g)),(x+sx*(u-k*w-g),z+sz*v),(x+sx*(u-k*w),z+sz*v)];f=[(p_[0],y0+.01,p_[1]) for p_ in q];f=f if sx*sz<0 else f[::-1]
                            b.face(f,'dt_lat');b.face([(p_[0],y1-.01,p_[2]) for p_ in f[::-1]],'dt_lat')
                            if 1:
                                for m_,n_ in((0,3),(2,1)):o0,o1=f[m_] if sx*sz<0 else f[3-m_],f[n_] if sx*sz<0 else f[3-n_];s_=[o0,o1,(o1[0],y1-.01,o1[2]),(o0[0],y1-.01,o0[2])];b.face(s_ if sx*sz<0 else s_[::-1],'dt_lat')
            for x in moons:                                     # ring and iron gate
                n=24;r=1.15
                for i in range(n):
                    q=[]
                    for a in(i,i+1):t_=2*math.pi*a/n-math.pi/2;q.append((math.cos(t_),math.sin(t_)))
                    (c0,s0),(c1,s1)=q;R0,R1=r,r+.13;b.face([(x+R0*c0,-.04,1.32+R0*s0),(x+R1*c0,-.04,1.32+R1*s0),(x+R1*c1,-.04,1.32+R1*s1),(x+R0*c1,-.04,1.32+R0*s1)],'dt_fas') if LV>0 else 0
                if LV>0:
                    for i in range(-8,9):e=i*.13;h=math.sqrt(max(0,r*r-e*e));b.box(x+e-.011,x+e+.011,.1,.122,max(.2,1.32-h),1.32+h,'dt_black','bt') if h>.1 else 0
                    for z in(.75,1.9):h=math.sqrt(r*r-(z-1.32)**2);b.box(x-h,x+h,.095,.127,z-.02,z+.02,'dt_black','we')
            if LV>0:
                k=round(L/2.6)
                for i in range(1,k):
                    x=L*i/k
                    if any(a-.05<x<c+.05 for a,c in(*lat,*gates,*((m-1.3,m+1.3) for m in moons))):continue
                    quad(b,x-.009,x+.009,0,HW-.12,-.004,'dt_panj')
                S_=sorted([*lat,*gates,*((m-1.3,m+1.3) for m in moons)]);X=[0]+[v for g in S_ for v in g]+[L]
                for z in(.95,1.95):[quad(b,a,c,z-.009,z+.009,-.004,'dt_panj') for a,c in zip(X[::2],X[1::2]) if c-a>.1]
    run((XW,YW),(XW,D1+.5),[(2.0,5.3),(6.0,9.1)],[16.4])
    run((xe,YW),(XW,YW),[(17.4,20.8),(25.6,28.9)],[23.2],[(5.8,9.1)]) if 1 else 0
    # low service rooms closing the yard towards the east: panel walls, small windows, sheet awning
    g=lambda x:op(x-.55,x+.55,1.75,2.55,glaz(2,1,'frame_white',.14,p,'glass',.03))
    body(b,43.5,47.5,30.4,YW+.0,3.95,p,{},cop='dt_fas',z0=3.2,roof='roof_mid');body(b,xe,47.5,24.,YW,3.35,p,{'n':[g(2),g(5.6)],'e':[g(2.),g(4.6),op(6.4,7.5,.05,2.2,hole('dt_gate',.12,p),'dt_gate'),g(9.)],'w':[]},cop='dt_fas',roof='roof_mid')
    if LV>=0:
        with b.at(47.5,24.,0,90):b.face([(5.6,-1.1,2.45),(8.6,-1.1,2.45),(8.6,0,2.75),(5.6,0,2.75)],'dt_bluer');b.face([(5.6,0,2.7),(8.6,0,2.7),(8.6,-1.1,2.4),(5.6,-1.1,2.4)],'dt_awnd');quad(b,5.6,8.6,2.4,2.45,-1.1,'dt_bluer');[b.face(f if q else f[::-1],'dt_bluer') for x,q in((5.6,0),(8.6,1)) for f in[[(x,-1.1,2.4),(x,0,2.7),(x,0,2.75),(x,-1.1,2.45)]]]
        tank(b,39.5,31.5,3.0,.5,1.1,'dt_bluer')
        x0,x1,y0,y1=25.,36.4,D1+.0,24.;b.face([(x0,y1,2.9),(x0,y0,3.5),(x1,y0,3.5),(x1,y1,2.9)],'dt_bluer');b.face([(x1,y1,2.86),(x1,y0,3.46),(x0,y0,3.46),(x0,y1,2.86)],'dt_awn');b.box(x0,x1,y1-.03,y1,2.8,2.9,'dt_bluer','');[b.face(f if q_ else f[::-1],'dt_bluer') for x,q_ in((x0,0),(x1,1)) for f in[[(x,y0,3.46),(x,y1,2.86),(x,y1,2.9),(x,y0,3.5)]]]      # blue sheet roof in the yard
        for x in(x0+.1,(x0+x1)/2,x1-.1):b.box(x-.05,x+.05,y1-.15,y1-.05,0,2.9,'steel','bt')
def _wx_east(b):
    """middle part and east block: brick above, panels below (seen only through the trees; bays inferred)"""
    p,q='nz_panel','d_buff';W0=22.5;w2=lambda x,z,w=1.7:op(x-w/2,x+w/2,z,z+1.6,glaz(3 if w>1.4 else 2,(0,.68,1),'frame_white',.14,q,'glass_b',.035))
    def blk(x0,x1,y0,y1,T,n,skip=''):
        for k,P,Q in(('s',(x0,y0),(x1,y0)),('e',(x1,y0),(x1,y1)),('n',(x1,y1),(x0,y1)),('w',(x0,y1),(x0,y0))):
            if k in skip:continue
            with edge(b,P,Q):
                L=math.dist(P,Q);c=max(1,round(L/3.4));X=[L*(i+.5)/c for i in range(c)] if k in n else [];seg(b,L,0,4.3,p,[w2(x,1.3) for x in X]);seg(b,L,4.3,T,q,[w2(x,5.5) for x in X]);b.box(0,L,-.05,0,4.2,4.4,'dt_fas','n') if LV>=0 else 0
        r=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];b.sweep(r,[(0,T),(.35,T),(.35,T+.3),(-.2,T+.3),(-.2,T+.1)],'dt_fas',True);b.fill([(x,y,T+.12) for x,y in r],'roof_dark')
    blk(W0,35.,0,D1-1.,8.6,'sn');blk(35.,47.5,-4.,21.5,8.9,'esnw' if 0 else 'esn')
    if LV>=0:vents(b,[(28,6,1.4,1.2,1.0),(41,4,1.6,1.2,1.1),(39,14,1.2,1.2,.8)],8.72);b.box(43,45.4,12,15,9.0,11.0,q,'b');b.box(42.8,45.6,11.8,15.2,11.0,11.2,'dt_fas','')
SPEC={80342046:tingtao,80342091:dingxiang,84652150:ningzhai}
build=zone(SPEC)
