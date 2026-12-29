"""Long fronts of the slabs 紫荆 18-23 (the wall behind 玉树园 and 芝兰园), measured from the photos of the two canteens with the cameras of research/b_zhilan_yushu.md (B, F, G; both slabs 18 and 21 give the same figures):
twelve storeys of 2.85 m, two of them orange brick; pairs of windows 2.35 m apart every 5.7 m; perforated galleries in front of the wall, steel uprights every 2.85 m; one glazed stair bay 6 m wide, 32.6 m from the south-west corner, dense grey louvres and blue panes in turn.
z_zijing.py imports fac3 and the three storey figures after its own older ones, so its z3() uses these.  North fronts: same rhythm, no photograph, inferred."""
from zkit import *
from b_zhilan_yushu import hx,q,hole
PLAIN.update(zs_brick=(hx('9E5733'),.8,0),zs_lou=(hx('747D83'),.5,.2),zs_loud=(hx('4A5257'),.7,0),zs_pane=(hx('16303F'),.08,.1),zs_pane2=(hx('20425A'),.08,.1),zs_panep=(hx('4E6470'),.1,.1),zs_blade=(hx('D9DDDC'),.5,.1))
Z3B,H3,N3=5.6,2.85,10
BAY=(32.6,38.65)                                                                          # stair bay, from the south-west corner
def stairbay(b,x0,x1,z0,z1,lv,rng):
    """glazed bay flush with the galleries; per storey 1.05 m of dense louvres and 1.8 m of panes behind five thin blades"""
    y=-.62
    if lv<0:q(b,x0,x1,z0,z1,y,'zs_pane');[q(b,x0,x1,Z3B+k*H3+.9,Z3B+k*H3+1.95,y-.03,'zs_lou') for k in range(N3)]
    b.face([(x0,0,z0),(x0,y,z0),(x0,y,z1),(x0,0,z1)],'zj_wall2');b.face([(x1,y,z0),(x1,0,z0),(x1,0,z1),(x1,y,z1)],'zj_wall2');b.face([(x0,0,z0),(x1,0,z0),(x1,y,z0),(x0,y,z0)],'zj_wall2')
    if lv<0:return
    n=4;w=(x1-x0)/n;q(b,x0,x1,z0,z1,y,'zy_frame')
    for k in range(-1,N3):
        z=Z3B+k*H3;a,c=max(z0,z+.9),z+1.95;e=min(z1,z+H3+.9)                                # dense part a..c, panes c..e
        if c>z0:
            q(b,x0,x1,a,c,y-.02,'zs_loud' if lv>0 else 'zs_lou')
            if lv>0:
                m=9 if lv>1 else 7;st=1.05/m;zz=z+.9
                while zz<c-.02:
                    if zz>=z0:b.box(x0,x1,y-.07,y-.02,zz,zz+st*.6,'zs_lou','nwe')
                    zz+=st
        lo=max(z0,c)
        if e-lo<.1:continue
        for i in range(n):
            zm=lo+(e-lo)*.5
            for p,r in((lo,zm),(zm,e)):q(b,x0+w*i+.03,x0+w*(i+1)-.03,p+.02,r-.02,y-.015,rng.choice(('zs_pane','zs_pane','zs_pane','zs_pane2','zs_pane2','zs_panep')) if lv>0 else 'zs_pane')
        if lv>0:
            for j in range(5):
                zz=c+.1+.37*j
                if z0<zz<e-.05:b.box(x0,x1,y-.13,y-.05,zz,zz+.035,'zs_blade','we')
        else:
            for j in range(3):
                zz=c+.2+.6*j
                if z0<zz<e-.05:q(b,x0,x1,zz,zz+.07,y-.03,'zs_blade')
def fac3(b,L,lv,rng,xt=0,entry=None,num=0):
    zt=Z3B+N3*H3;zb=Z3B-.35;S=num>0;x0,x1=BAY
    X=[c+e for c in ([29.2-5.7*k for k in range(6)]+[42.85+5.7*k for k in range(9)] if S else [3.4+5.7*k for k in range(16)]) for e in(-1.17,1.17)];X=sorted(x for x in X if 1.1<x<L-1.1)
    W=[(0,x0-.8),(x1+.8,L)] if S else [(0,L)]                                                # stretches with galleries
    q(b,0,L,zb,Z3B+.95,0,'zj_wall2')
    for k in range(N3):
        z=Z3B+k*H3;hole(b,0,L,z+.95,z+H3+.95 if k<N3-1 else zt+.2,'zj_wall2',[(x-.68,x+.68,z+1.0,z+2.45,2) for x in X],lv,rng,.12)
        for a,c in W:
            if lv<0:q(b,a,c,z-.36,z+.92,-.55,'zyt_perf');continue
            b.box(a,c,-.62,0,z-.1,z+.02,'zyt_perf','n')
            if lv==0:b.box(a,c,-.68,-.62,z-.36,z+.92,'zyt_perf','')
            else:
                for j in range(4):b.box(a,c,-.68,-.62,z-.36+.325*j,z-.36+.325*j+.285,'zyt_perf','')
    if lv>0:
        for a,c in W:
            for j in range(40):
                x=42.85+2.85*(j-15) if S else 3.4+2.85*(j-1)
                if S and x<x0:x=29.2-2.85*(j-20)
                if a+.05<x<c-.05 and (not S or (x<x0)==(c<x0)):b.box(x-.03,x+.03,-.76,-.68,Z3B-.4,zt-.05,'zj_rail','nbt')
        for a,c in W:
            for x in(a+.035,c-.035):b.box(x-.03,x+.03,-.76,-.68,Z3B-.4,zt-.05,'zj_rail','nbt')
    if S:
        for a,c in((x0-.75,x0),(x1,x1+.75)):b.box(a,c,-.5,0,zb,zt+.2,'zj_wall2','nt') if lv>=0 else q(b,a,c,zb,zt+.2,-.5,'zj_wall2')
        stairbay(b,x0,x1,zb,zt+.2,lv,rng)
    b.box(0,L,-.85,0,zt+.2,zt+.95,'zj_wall2','n')
    # two brick storeys with a white ledge between them
    lo=[(x-1.2,x+1.2,.85,2.3,4) for x in (sum(X[i:i+2])/2 for i in range(0,len(X)-1,2))];up=[(x-.68,x+.68,3.45,4.75,2) for x in X]
    hole(b,0,L,0,3.,'zs_brick',lo,lv,rng,.2);hole(b,0,L,3.,zb,'zs_brick',up,lv,rng,.12)
    if lv>=0:b.box(0,L,-.3,0,2.93,3.06,'zj_wall2','n')
