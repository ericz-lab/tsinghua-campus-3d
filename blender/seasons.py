"""Leaf atlases of the four seasons. venv-python blender/seasons.py [name ...] -> tex/season/leaf_<name>_<sp|au|wi>.png  (summer = tex/leaf_<name>.png)
Atlas = 2 x 2 cells; a sprig grows from the bottom middle of its cell. Autumn recolours the leaves, spring lightens them or puts blossom on them,
winter draws bare twigs. What each species does: research/trees.md, Beijing phenology (mid-April / July / early November / January)."""
import sys,os,math,glob,colorsys
import numpy as np
from PIL import Image,ImageDraw
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));OUT=R+'/tex/season/';os.makedirs(OUT,exist_ok=True)
h=lambda s:np.array([int(s[i:i+2],16)/255 for i in(0,2,4)],'f4')
EVER='arborvitae bamboo cedar hedge_box hedge_juniper juniper lacebark redpine shrub_ball juniper_spread juniper_ball juniper_low cypress_cone'.split()      # stay green
# autumn: leaf colours (mixed leaf by leaf), share of leaves already down
AU=dict(ash=('d9a828','c78f22','a99a35',.12),ashtree=('d9a828','c78f22','a99a35',.12),crabapple=('b0682a','8f7a2c','a34a26',.3),elm=('cfa52e','b98f2a','9a8f34',.25),eucommia=('8b8f3a','a8973a','6f7d34',.1),
 forsythia=('8c7a2e','7d5a33','6d7a34',.15),ginkgo=('f0bd1c','e6ac14','f4cb3a',.05),goldenrain=('d99a24','c67a1e','b89a34',.2),horsechestnut=('b5622a','9a4f24','c48a30',.25),lilac=('8f8a3a','7d6a34','6d7a34',.2),
 magnolia=('b98a34','96702c','a59a3e',.3),maple=('c93a1c','d9641e','a8281a',.08),metasequoia=('a8542a','8e4524','b86a34',.05),oak=('a5662c','8a5226','b5863a',.05),paulownia=('8f8f42','7d7a3a','a3984a',.35),
 peach=('b5702c','a0562a','8f8a3a',.35),plane=('b57a34','9a6428','a8953c',.1),poplar=('d8b030','c49a28','a8a03a',.25),poplar_ca=('d2ab34','bb932c','a39c3a',.3),redbud=('d0a030','b58a2c','9a9238',.25),
 robinia=('c9b040','a89f3e','8a9038',.3),rose=('6d6a30','7a4f2a','55602c',.2),sophora=('97953a','7f8a36','b09c38',.18),willow=('8f9640','a39a3c','78883a',.1),willow_hk=('8f9640','a39a3c','78883a',.1),
 wisteria=('c2a838','a8963a','8a8a3a',.3),wisteria_vine=('c2a838','a8963a','8a8a3a',.3),hedge=('8a3f2a','7a5a30','5f6a30',.05),shrub=('8a3f2a','9a6a30','6f6a30',.15),reed=('c2a468','b0925a','cdb47c',0),lotus=('8a7440','75602f','9a8650',0))
# spring: blossom (colour, colour, petals per cell, petal size px of 512, share of leaves kept) or None = young leaves
FL=dict(crabapple=('eeaac2','f9dbe5',520,15,.30),peach=('ea86b2','f5b6d0',560,14,.05),magnolia=('f7eef0','e6bcd0',46,52,0),redbud=('d0509a','c03f8c',560,13,.04),forsythia=('f2c91e','f7da3c',480,17,.03),
 lilac=('b48ccc','cdaee0',420,15,.55),paulownia=('bfa3d6','d3bde4',150,28,0),wisteria=('a98bd0','c3abe2',520,17,.4),wisteria_vine=('a98bd0','c3abe2',420,14,.45))
YOUNG=dict(maple=.75,plane=.45,poplar=.8,poplar_ca=.8,ash=.5,ashtree=.5,ginkgo=.7,sophora=.45,robinia=.45,goldenrain=.6,oak=.5,horsechestnut=.85,elm=.85,eucommia=.65,metasequoia=.7,willow=1.,willow_hk=1.,rose=.8,shrub=.9,hedge=.9,reed=.45,lotus=0.)
BARK=dict(poplar='8f8d80',poplar_ca='77705f',plane='8b8573',magnolia='857d70',ginkgo='6f665a',willow='75694a',willow_hk='675d44',crabapple='5a4a40',peach='5c3a34',redbud='5f554c')
def leafmask(a):
    r,g,b=a[...,0],a[...,1],a[...,2];return (a[...,3]>.02)&(g>r*.93)&(g>b*1.12)
def patches(H,W,r,cell):
    """a random value per leaf-sized patch (jittered cells)"""
    n=max(2,H//cell);P=r.random((n+2,n+2,2));V=r.random((n+2,n+2)).astype('f4');y,x=np.mgrid[0:H,0:W].astype('f4')/H*n;iy,ix=y.astype(int),x.astype(int);best=np.full((H,W),9.,'f4');val=np.zeros((H,W),'f4')
    for dy in(-1,0,1):
        for dx in(-1,0,1):
            j,i=np.clip(iy+dy,0,n+1),np.clip(ix+dx,0,n+1);d=(iy+dy+P[j,i,0]-y)**2+(ix+dx+P[j,i,1]-x)**2;k=d<best;best[k]=d[k];val[k]=V[j,i][k]
    return val
def recolour(a,cols,r,cell,down=0):
    H,W=a.shape[:2];m=leafmask(a);l=a[...,:3]@np.array([.3,.59,.11],'f4');q=np.median(l[m]) if m.any() else .3;v=patches(H,W,r,cell);C=np.stack([h(c) for c in cols]);k=np.clip((v*3).astype(int),0,2);t=(v*3)%1
    c=C[k]*(.86+.28*t[...,None])*np.clip(l/q,.35,1.7)[...,None]**.8;o=a.copy();o[...,:3]=np.where(m[...,None],np.clip(c,0,1),a[...,:3])
    if down:o[...,3]=np.where(m&(patches(H,W,r,max(8,cell//2))<down),0,a[...,3])
    return o
def twigs(S,r,bark,willow=False):
    """four bare sprigs, drawn at double size"""
    s=S//2;K=2;im=Image.new('RGBA',(S*K,S*K),(0,0,0,0));d=ImageDraw.Draw(im);b=h(bark)
    def line(p,q,w,sh):
        c=np.clip(b*sh,0,1)*255;d.line([p,q],fill=(*c.astype(int).tolist(),255),width=max(2,int(w)));
        if w>4:d.ellipse((q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2),fill=(*c.astype(int).tolist(),255))
    for cy in(0,1):
        for cx in(0,1):
            x0,y0=(cx+.5)*s*K,(cy+1)*s*K-2;U=s*K;lo,hi=(cx*U+4,cy*U+4),((cx+1)*U-4,(cy+1)*U-4)
            def grow(x,y,a,L,w,n):
                k=5
                for i in range(k):
                    a+=r.normal(0,.10);nx,ny=x+math.sin(a)*L/k,y-math.cos(a)*L/k
                    if not(lo[0]<nx<hi[0] and lo[1]<ny<hi[1]):return
                    line((x,y),(nx,ny),w*(1-.45*i/k),r.uniform(.8,1.15));x,y=nx,ny
                    if n and i>0 and r.random()<.92:grow(x,y,a+r.choice([-1,1])*r.uniform(.45,.85),L*r.uniform(.50,.72),w*.62,n-1)
                if n:grow(x,y,a+r.normal(0,.2),L*.62,w*.62,n-1)
            grow(x0,y0,r.normal(0,.05),U*.40,U*.021,3)
    im=im.resize((S,S),Image.LANCZOS);return np.asarray(im).astype('f4')/255
def hang(a,r,bark):
    """bare willow: the hanging twigs of the summer picture without their leaves"""
    H,W=a.shape[:2];o=np.zeros_like(a);im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);al=a[...,3]>.3
    for half in range(1):
        for x in range(8,W-8,19):
            col=al[:,max(0,x-6):x+6].any(1);ys=np.nonzero(col)[0]
            if len(ys)<60:continue
            y0,y1=ys.min(),ys.max();y1=int(y0+(y1-y0)*r.uniform(.75,1));c=(h(bark)*r.uniform(.85,1.2)*255).clip(0,255).astype(int).tolist();p=float(x);pts=[]
            for y in range(y0,y1,24):p+=r.normal(0,.8);pts.append((p,y))
            if len(pts)>1:d.line(pts,fill=(*c,255),width=4)
    return np.asarray(im).astype('f4')/255
def bloom(a,tw,f,r):
    c0,c1,n,z,keep=f;H,W=a.shape[:2];o=tw.copy()
    if keep:
        y=young(a,.9,r);k=patches(H,W,r,26)<keep;m=k&(y[...,3]>.4);o[m]=y[m]
    k=H/1024;im=Image.fromarray((o*255).clip(0,255).astype('u1'));d=ImageDraw.Draw(im);ys,xs=np.nonzero(a[...,3]>.6);hy=H//2
    for cy in(0,1):
        for cx in(0,1):
            s=(ys//hy==cy)&(xs//hy==cx);Y,X=ys[s],xs[s]
            if not len(Y):continue
            for i in r.integers(0,len(Y),n):
                x,y=float(X[i]),float(Y[i]);R_=z*k*r.uniform(.7,1.15)/2*(2 if z<40 else 1);c=h(c0)*(t:=r.random())+h(c1)*(1-t);sh=r.uniform(.80,1.06);a0=r.random()*6.28;np_=5 if z<40 else 7
                R_=min(R_,x-cx*hy-2,(cx+1)*hy-x-2,y-cy*hy-2,(cy+1)*hy-y-2)
                if R_<3:continue
                for j in range(np_):
                    t=a0+j*6.283/np_;e=(1. if z<40 else (.55+.45*abs(math.sin(t))));px,py=x+math.cos(t)*R_*.55,y+math.sin(t)*R_*.55*e;q=R_*.46;cc=np.clip(c*sh*r.uniform(.9,1.06),0,1)*255;d.ellipse((px-q,py-q,px+q,py+q),fill=(*cc.astype(int).tolist(),255))
                q=R_*.16;d.ellipse((x-q,y-q,x+q,y+q),fill=(*(np.clip(c*.72,0,1)*255).astype(int).tolist(),255))
    return np.asarray(im).astype('f4')/255
def young(a,keep,r):
    o=recolour(a,('86a046','9ab158','728f3c'),r,40);H,W=a.shape[:2]
    if keep<1:o[...,3]=np.where(leafmask(a)&(patches(H,W,r,22)>keep),0,o[...,3])
    return o
def bleed(o):
    """colour under transparent pixels, so mip levels do not darken the edges"""
    from PIL import ImageFilter
    a=o[...,3:];im=Image.fromarray(((np.concatenate([o[...,:3]*a,a],2))*255).clip(0,255).astype('u1'));acc=np.zeros(o.shape,'f4')
    for q in(2,8,32):b=np.asarray(im.filter(ImageFilter.GaussianBlur(q))).astype('f4')/255;acc=np.where(acc[...,3:]>.02,acc,b)
    c=acc[...,:3]/np.maximum(acc[...,3:],1e-3);return np.where(a>.5,o,np.concatenate([c.clip(0,1),a],2))
def do(f):
    n=os.path.basename(f)[5:-4];base=n.replace('_far','').rstrip('1');r=np.random.default_rng(sum(map(ord,n)))
    if base in EVER or base in('grass',):return n,'evergreen'
    im=Image.open(f).convert('RGBA');im=im.resize((1024,1024),Image.LANCZOS) if im.width>1024 else im;a=np.asarray(im).astype('f4')/255;S=a.shape[0]
    au=AU.get(base,('a88a34','96702c','8f8f3a',.2));A=recolour(a,au[:3],r,max(14,S//30),au[3])
    if base=='lotus':
        W=recolour(a,('6a5636','55442a','7a6540'),r,30);g=a.copy();g[...,:3]=np.where((a[...,0]>a[...,1])[...,None],h('5a4630')*a[...,0:1],W[...,:3]);W=g;A=g.copy() ;P=young(a,1.,r)
    elif base=='reed':W=recolour(a,('c9b283','b79c6b','d6c496'),r,30);P=recolour(a,('9aa552','b0a468','86a044'),r,30)
    else:
        W=hang(a,r,BARK['willow']) if base=='willow' else twigs(S,r,BARK.get(base,'6a6055'))
        P=bloom(a,W,FL[base],r) if base in FL else young(a,YOUNG.get(base,.7),r)
    for k,o in(('sp',P),('au',A),('wi',W)):Image.fromarray((bleed(o)*255).clip(0,255).astype('u1')).save(f'{OUT}leaf_{n}_{k}.png')
    return n,'done'
if __name__=='__main__':
    from multiprocessing import Pool
    F=[f for f in sorted(glob.glob(R+'/tex/leaf_*.png')) if not sys.argv[1:] or os.path.basename(f)[5:-4] in sys.argv[1:]]
    with Pool(5) as p:print(p.map(do,F,1))
