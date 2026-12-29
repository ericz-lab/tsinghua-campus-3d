"""综合体育馆 (OSM 83799756): rebuilt from two photos of the south front, one of the north side and street panoramas on all four sides (cameras solved together). Evidence, measures, faults of the old model: research/b_gym.md.
gym(s) replaces the function of that name in z_sports.py. Local frame: origin (676.9,80.3), turned 2.5 deg, x east along the two arches, y north, z = 0 on the forecourt.
Ground round the building, trees, cars: patch_gym.py."""
import math
from zkit import *
from contextlib import contextmanager
def H(h,r=.7,m=0,k=1.0):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple(min(1,k*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)) for v in c),r,m
PLAIN.update(gy_arch=H('B4B8BA',.7),gy_conc=H('B2B4B3',.8),gy_conc2=H('9A9C9B',.85),gy_soff=H('C2C2BD',.7),gy_fin=H('979B9F',.5,.15),gy_finj=H('4A4C4E',.6),gy_shell=H('989085',.55,.15),gy_valley=H('625C53',.7,.1),gy_seam=H('ADA699',.6),
  gy_roof=H('403F3D',.95),gy_alu=H('C3C7C9',.4,.3),gy_vent=H('9B9C98',.7),gy_louv=H('9E907C',.6),gy_louvd=H('82755F',.7),gy_tile=H('BDB0A2',.6),gy_tile2=H('A6988A',.65),gy_joint=H('83776B',.8),gy_beam=H('8E8F8D',.8),
  gy_deck=H('C6C5BF',.8),gy_strip=H('757472',.85),gy_apron=H('4C5154',.25),gy_rail=H('DDDFDD',.4),gy_wall=H('9A8E83',.85),gy_wall2=H('857870',.85),gy_wjoint=H('625850',.9),gy_plinth=H('9F9990',.95),gy_plinth2=H('969088',.95),
  gy_band=H('A29D96',.85),gy_par=H('BBB7AD',.8),gy_wedge=H('8D8884',.85),gy_wedgej=H('4F4B48',.9),gy_course=H('95897A',.9),gy_courser=H('817567',.92),gy_dark=H('38322B',.95),gy_stair=H('9C907F',.9),gy_stairr=H('7B7062',.92),
  gy_slab=H('C2BCAD',.8),gy_slabj=H('87827A',.9),gy_panel=H('B1B0AA',.8),gy_pj=H('6E6E6B',.9),gy_low=H('B4AEA1',.85),gy_glass=H('485D62',.06,.1),gy_glass2=H('26343A',.05,.1),gy_rglass=H('41494D',.07,.1),gy_blind=H('5D6365',.35),gy_tglass=H('43525D',.08,.1),gy_dglass=H('2B2E2D',.08,.1),gy_steel=H('9A9B97',.3,.4),gy_letter=H('7D7A71',.45,.3),gy_course2=H('8A7E6E',.92),gy_pframe=H('BCCEC7',.4),gy_riser=H('6B655C',.92),gy_gbox=H('7E9895',.08,.1),gy_gbox2=H('A9BDB9',.2),gy_gfr=H('B9CCC4',.35,.2),
  gy_seat=H('BAB0A7',.85),gy_seatr=H('AA9F96',.88),gy_white=H('CFD0CC',.7),gy_led=H('17181A',.55),gy_ledf=H('2B2D30',.5),gy_spot=H('26282A',.5),gy_soil=H('5A5140',.95),gy_hedge=H('4C5C33',.95),gy_iron=H('2A2A2B',.5,.3),
  gy_bronze=H('6A5238',.42,.55),gy_pave=H('A9A39A',.85),gy_teal=H('2F7F86',.4),gy_in=H('51493F',.9),gy_ink=H('3A3936',.6),gy_navy=H('22304A',.5),gy_cgl=H('7C8D88',.1,.1),gy_truss=H('7E8283',.6),gy_skyl=H('7FA3A6',.12,.1))
HEI='/System/Library/Fonts/STHeiti Medium.ttc';SONG='/System/Library/Fonts/Supplemental/Songti.ttc'
import glob as _gl
KAIT=(_gl.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Kaiti.ttc')+[SONG])[0]
# ------------------------------------------------------------------ helpers, copied from z_sports.py (that module imports this one)
@contextmanager
def loc(s,x,y,deg):
    M=Matrix.Rotation(-math.radians(s.A),4,'Z')@Matrix.Translation((x-s.cx,y-s.cy,0))@Matrix.Rotation(math.radians(deg),4,'Z')
    s.b.push(M);yield s.b;s.b.pop()
def Q(b,pts,m,n,smooth=False):
    """face turned towards direction n"""
    P=[V(p) for p in pts];c=V((0,0,0))
    for i in range(len(P)):
        a,d=P[i],P[(i+1)%len(P)];c+=(a-P[0]).cross(d-P[0])
    b.face(P if c.dot(V(n))>=0 else P[::-1],m,None,smooth)
def bar(b,p,q,r,m,caps=False):
    """square tube"""
    p,q=V(p),V(q);d=q-p
    if d.length<1e-4:return
    t=d.cross(V((0,0,1)));t=(t if t.length>1e-4 else d.cross(V((1,0,0)))).normalized()*r;u=d.cross(t).normalized()*r;k=[t+u,t-u,-t-u,-t+u]
    for i in range(4):
        a,c=k[i],k[(i+1)%4];Q(b,[p+a,p+c,q+c,q+a],m,a+c)
    if caps:Q(b,[p+a for a in k],m,-d);Q(b,[q+a for a in k],m,d)
def pipe(b,p,q,r,m='gy_rail'):
    """round rail: six sides near, four at the middle distance"""
    if LV<1:return bar(b,p,q,r,m)
    p,q=V(p),V(q);d=q-p;t=d.cross(V((0,0,1)));t=(t if t.length>1e-4 else d.cross(V((1,0,0)))).normalized();u=d.cross(t).normalized();n=8 if LV>1 else 6
    k=[(t*math.cos(2*math.pi*i/n)+u*math.sin(2*math.pi*i/n))*r for i in range(n)]
    for i in range(n):a,c=k[i],k[(i+1)%n];Q(b,[p+a,p+c,q+c,q+a],m,a+c,True)
    Q(b,[p+a for a in k],m,-d);Q(b,[q+a for a in k],m,d)
def rail(b,p,q,zs=(.28,.52),r=.055,step=2.0,m='gy_rail'):
    """the building's railing: two thick white tubes low over the parapet, short posts"""
    if LV<0:return
    p,q=V(p),V(q);L=(q-p).length
    for z in zs:h=V((0,0,z));pipe(b,p+h,q+h,r,m)
    if LV>0:
        k=max(1,round(L/step))
        for i in range(k+1):a=p+(q-p)*((i*(1-.16/L*2)+.16/L*k)/k if L>1 else i/k);bar(b,a,a+V((0,0,zs[-1])),.022,m)
def steps(b,x0,x1,yb,yt,z0,z1):
    """worn granite flight: dark joint under a lighter nosing"""
    if LV<0:Q(b,[(x0,yb,z0),(x1,yb,z0),(x1,yt,z1),(x0,yt,z1)],'gy_stairr',(0,-1,1))
    n=round((z1-z0)/.152)
    if LV==0:n//=2
    for i in range(n if LV>=0 else 0):
        y,ya=yb+(yt-yb)*i/n,yb+(yt-yb)*(i+1)/n;z,za=z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n;k=za-.06
        if LV>0:
            b.face([(x0,y+.035,z),(x1,y+.035,z),(x1,y+.035,k),(x0,y+.035,k)],'gy_stairr' if i%4 else 'gy_riser');b.face([(x0,y,k),(x1,y,k),(x1,y,za),(x0,y,za)],'gy_stair');b.face([(x0,y+.035,k),(x1,y+.035,k),(x1,y,k),(x0,y,k)],'gy_dark')
            b.face([(x0,y,za),(x1,y,za),(x1,ya+.035,za),(x0,ya+.035,za)],'gy_stair')
        else:b.face([(x0,y,z),(x1,y,z),(x1,y,za),(x0,y,za)],'gy_stairr');b.face([(x0,y,za),(x1,y,za),(x1,ya,za),(x0,ya,za)],'gy_stair')
    for x,e in((x0,-1),(x1,1)):
        if z0==0:Q(b,[(x,yb,0),(x,yt,0),(x,yt,z1)],'gy_stairr',(e,0,0))
def grid(b,x0,x1,z0,z1,m,xs,zs,j,y=0,t=.016,wall=True):
    """flat wall facing -y with joint lines at xs, zs"""
    if wall:b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
    if LV<1:return
    for x in xs:
        if x0+t<x<x1-t:b.face([(x-t,y-.006,z0),(x+t,y-.006,z0),(x+t,y-.006,z1),(x-t,y-.006,z1)],j)
    for z in zs:
        if z0+t<z<z1-t:b.face([(x0,y-.007,z-t),(x1,y-.007,z-t),(x1,y-.007,z+t),(x0,y-.007,z+t)],j)
rng=lambda a,b_,st:[a+st*i for i in range(1,max(1,math.ceil((b_-a)/st-.02)))]
# ------------------------------------------------------------------ measures
P=5.0                                                        # terrace
A,Bq,N=44.4,34.9,78                                          # eave line of the ring, number of bays
WO,WI=3.6,1.3                                                # wall below / ribbon windows behind the eave line
R_,TOP=75.,30.2
zt=lambda x:TOP-(R_-math.sqrt(R_*R_-x*x))                    # crown line of the arches
dv=lambda x:1.95+4.05*(x/49.6)**4                            # their vertical depth
zbot=lambda x:max(0,zt(x)-dv(x))
zs=lambda x:26.6-(64-math.sqrt(64**2-x*x))                   # upper edge of the shells
YA,HW=9.1,1.0                                                # centre lines and half width of the arches
X0=35.25;ZB=15.85
XW,YS,YN=48.9,-44.3,43.0                                     # side walls of the base, south and north edge of the terrace
XE=49.55                                                     # its rim
_n=2000;_L=[0.]
for _i in range(1,_n+1):
    _a,_c=2*math.pi*(_i-1)/_n,2*math.pi*_i/_n;_L.append(_L[-1]+math.hypot(A*(math.cos(_c)-math.cos(_a)),Bq*(math.sin(_c)-math.sin(_a))))
def T(k):
    """bay coordinate -> angle; k=0 is the middle of the south side, k grows to the east"""
    t=((k/N+.75)%1)*_L[-1];lo,hi=0,_n
    while hi-lo>1:
        m=(lo+hi)//2
        if _L[m]<=t:lo=m
        else:hi=m
    return 2*math.pi*(lo+(t-_L[lo])/(_L[hi]-_L[lo]))/_n
_cs={}
def E(o,k,z):
    k%=N
    if k not in _cs:t=T(k);_cs[k]=(math.cos(t),math.sin(t))
    c,q=_cs[k];return ((A-o)*c,(Bq-o)*q,z)
near=lambda k,c:abs((k-c+N/2)%N-N/2)
def glazed(k):
    """bay k..k+1: glass wall on the terrace (south and north five column bays, and one bay before every arch)"""
    c=k+.5;q=min(near(c,0),near(c,N/2));return q<7.5 or 13.5<q<16.5
def radial(b,k,prof,w,m,dk=0):
    """prof (o,z) polygon in the radial plane, thickness w"""
    c=V(E(0,k,0));d=V((c.x/A**2,c.y/Bq**2,0)).normalized();t=V((-d.y,d.x,0))*w/2;P3=[c-d*o+V((0,0,z)) for o,z in prof]
    PQ=list(zip(P3,P3[1:]+P3[:1]));w_=1 if sum((q-p).cross(t).dot(p-P3[0]) for p,q in PQ)>0 else -1;Q(b,[p+t for p in P3],m,t);Q(b,[p-t for p in P3],m,-t)
    for p,q in PQ:Q(b,[p-t,q-t,q+t,p+t],m,(q-p).cross(t)*w_)
def fin(b,k):
    """aluminium-clad blade between two windows: lens-shaped plan, four sheets one above the other, thin front edge between two dark grooves"""
    z0,z1=12.45,16.13;c=V(E(0,k,0));d=V((c.x/A**2,c.y/Bq**2,0)).normalized();t=V((-d.y,d.x,0));pt=lambda o,h,z:c-d*o+t*h+V((0,0,z))
    S=[(-.42,.055),(-.40,.10),(-.15,.165),(.2,.205),(.65,.215),(1.28,.20)] if LV>1 else [(-.42,.085),(-.1,.18),(.5,.215),(1.28,.20)] if LV>0 else [(-.42,.10),(1.28,.21)]
    for sg in(-1,1):
        for (o,h),(o1,h1) in zip(S,S[1:]):
            m='gy_finj' if LV>1 and o==-.42 else 'gy_fin';Q(b,[pt(o,sg*h,z0),pt(o1,sg*h1,z0),pt(o1,sg*h1,z1),pt(o,sg*h,z1)],m,t*sg+d*.01,LV>0 and m=='gy_fin')
            if LV>0 and o>-.41 or LV==1:
                for i in(1,2,3):z=z0+(z1-z0)*i/4;Q(b,[pt(o,sg*(h+.006),z-.02),pt(o1,sg*(h1+.006),z-.02),pt(o1,sg*(h1+.006),z+.02),pt(o,sg*(h+.006),z+.02)],'gy_finj',t*sg)
    o,h=S[0];Q(b,[pt(o,-h,z0),pt(o,h,z0),pt(o,h,z1),pt(o,-h,z1)],'gy_fin',d)
    for z,n in((z0,-1),(z1,1)):Q(b,[pt(o,h,z) for o,h in S]+[pt(o,-h,z) for o,h in S[::-1]],'gy_fin',(0,0,n))
    if LV>0:radial(b,k,[(.05,12.0),(-.08,12.0),(-.40,12.46),(.05,12.46)],.30,'gy_conc')
# ------------------------------------------------------------------ ring, shells, arches
def ring(b):
    NN=N if LV>=0 else 18;dk=N/NN;K=[dk*i+.5 for i in range(NN)]
    def band(o0,z0,o1,z1,m,ks=None,smooth=True):
        for k in ks if ks is not None else K:b.face([E(o0,k,z0),E(o0,k+dk,z0),E(o1,k+dk,z1),E(o1,k,z1)],m,None,smooth and abs(z1-z0)>.6)
    gl=[k for k in K if glazed(k)];ti=[k for k in K if not glazed(k)];mid=[k for k in gl if min(near(k+.5,0),near(k+.5,N/2))<4.5];rest=[k for k in K if k not in mid]
    if LV<0:                                                    # far away: wall, glass, parapet, ribbon of windows behind the fins, roof
        band(WO,P,WO,12.05,'gy_tile',ti);band(WO,P,WO,8.5,'gy_glass',gl);band(WO,8.5,WO,12.05,'gy_tile',gl);band(WO,12.05,0,12.0,'gy_soff',None,False);band(0,12.0,.1,12.86,'gy_conc');band(.1,12.86,WI,12.86,'gy_conc2',None,False);band(WI,12.86,WI,15.45,'gy_rglass');band(WI,15.45,.02,15.45,'gy_soff',None,False);band(.02,15.45,.02,16.08,'gy_conc')
        for k in K:b.face([E(.02,k,16.08),E(.02,k+dk,16.08),(0,0,16.08)],'gy_roof')
        for i in range(1,N,6):
            k=i+.5;c,d=E(.4,k,0),E(-.42,k,0);l=math.dist(c,d);t=(-(d[1]-c[1])*.24/l,(d[0]-c[0])*.24/l)
            Q(b,[(d[0]-t[0],d[1]-t[1],12.45),(d[0]+t[0],d[1]+t[1],12.45),(d[0]+t[0],d[1]+t[1],16.1),(d[0]-t[0],d[1]-t[1],16.1)],'gy_fin',(d[0]-c[0],d[1]-c[1],0))
        return
    # storey on the terrace
    band(WO,9.2,WO,12.1,'gy_tile',rest);band(WO-.03,9.2,WO-.03,10.25,'gy_beam',mid);band(WO,10.25,WO,12.1,'gy_tile',mid);band(WO-.03,10.25,WO,10.25,'gy_beam',mid,False)
    band(WO,P,WO,8.5,'gy_tile',ti);band(WO+.05,8.5,WO+.05,9.2,'gy_louv',gl);band(WO,8.5,WO,9.2,'gy_tile2',ti);band(WO+.14,P+.28,WO+.14,8.5,'gy_glass',gl);band(WO-.06,P,WO-.06,P+.28,'gy_conc2',gl,False);band(WO-.06,P+.28,WO+.14,P+.28,'gy_conc2',gl,False)
    band(WO+.05,9.2,WO,9.2,'gy_tile',gl,False);band(WO+.14,8.5,WO+.05,8.5,'gy_louvd',gl,False)
    if LV>=0:
        ln=lambda o,k0,k1,za,zb,m:b.face([E(o,k0,za),E(o,k1,za),E(o,k1,zb),E(o,k0,zb)],m)
        for k in K:
            g=k in gl
            if LV>0:
                for z in(10.05,11.05):ln(WO-.012,k,k+1,z-.012,z+.012,'gy_joint') if not(k in mid and z<10.3) else None
                for i in range(6 if LV>1 else 5) if g else ():z=8.56+i*(.115 if LV>1 else .14);ln(WO+.035,k,k+1,z,z+(.05 if LV>1 else .06),'gy_louvd')
                if g:[ln(WO+.03,q-.012,q+.012,8.53,9.2,'gy_louv') for q in(k+.012,k+.5)]
                else:[ln(WO-.012,k,k+1,z-.012,z+.012,'gy_joint') for z in(8.5,9.2)]
                if not g:
                    for z in(P+1.05,P+1.95,P+2.22):ln(WO-.012,k,k+1,z-.012,z+.012,'gy_joint')
                    ln(WO-.009,k,k+1,P+1.95,P+2.22,'gy_tile2');ln(WO-.03,k,k+1,P,P+.12,'gy_conc2')
                nt=9 if (int(k)%2) else 9
                for i in range(nt):
                    if i%2 and 0:continue
                    q=k+i/ (nt/2.) 
                    if q>=k+1:break
                    ln(WO-.013,q-.0035,q+.0035,9.2 if k not in mid else 10.25,12.1,'gy_joint')
                    if not g:ln(WO-.013,q-.0035,q+.0035,P,9.2,'gy_joint')
                if g:
                    for q in(0,.5):
                        c,e=E(WO+.14,k+q,0),E(WO+.02,k+q,0);bar(b,((c[0]+e[0])/2,(c[1]+e[1])/2,P+.28),((c[0]+e[0])/2,(c[1]+e[1])/2,8.5),.032,'gy_iron')
                    ln(WO+.0,k,k+1,8.45,8.53,'gy_alu')
            elif g:ln(WO+.12,k-.015,k+.015,P+.28,8.5,'gy_iron')
    # gallery: soffit, beam, parapet, ribbon windows, eave
    band(WO,12.1,.12,12.0,'gy_soff',None,False);band(.12,12.0,0,11.9,'gy_conc',None,False);band(0,11.9,0,12.62,'gy_conc');band(0,12.62,.42,12.62,'gy_conc',None,False);band(.42,12.62,.42,12.86,'gy_conc2',None,False);band(.42,12.86,WI,12.86,'gy_conc2',None,False)
    band(WI,12.86,WI,14.55,'gy_rglass');band(WI,14.55,WI,15.45,'gy_blind');band(WI,15.45,.02,15.45,'gy_soff',None,False);band(.02,15.45,.02,16.08,'gy_conc');band(.02,16.08,.45,16.08,'gy_conc',None,False);band(.45,16.08,.45,15.8,'gy_conc2',None,False)
    for k in K:b.face([E(.45,k,15.8),E(.45,k+dk,15.8),(0,0,15.8)],'gy_roof')
    if LV>=0:
        for i in range(N):
            k=i+.5;fin(b,k)
            if i%3==1:
                radial(b,k,[(WO+.1,P),(WO-1.2,P),(WO-1.15,P+1.0),(WO-.62,8.6),(WO-.55,11.5),(WO+.1,11.5)],.62,'gy_conc')
                if LV>0:radial(b,k,[(WO+.1,P),(WO-1.25,P),(WO-1.2,P+1.02),(WO+.1,P+1.02)],.70,'gy_soff')
                radial(b,k,[(WO+.1,11.45),(WO-.6,11.45),(.1,11.8),(.1,12.06),(WO+.1,12.16)],.42,'gy_conc')
            if LV>0:
                a,c=.10,.90                                      # windows: two mullions, transom at rail height
                for q in(.30,.72):bar(b,E(WI-.05,k+q,12.86),E(WI-.05,k+q,15.45),.035,'gy_alu')
                bar(b,E(WI-.05,k+.08,13.72),E(WI-.05,k+.92,13.72),.035,'gy_alu')
                for z in((12.92,13.13,13.34,13.55,13.78) if LV>1 else (13.0,13.25,13.5,13.78)):bar(b,E(.42,k+a,z),E(.42,k+c,z),.018 if z<13.7 else .028,'gy_alu')
                for q in(a,c):bar(b,E(.42,k+q,12.86),E(.42,k+q,13.8),.024,'gy_alu')
                p=E(.22,k+.42,12.62);b.push(Matrix.Translation(p)@Matrix.Rotation(math.atan2(p[1]*A/Bq,p[0]*Bq/A)+math.pi/2,4,'Z'));b.box(-.17,.17,-.12,.1,.08,.26,'gy_soff','');b.box(-.03,.03,-.03,.03,0,.08,'gy_spot','bt');b.pop()
                if LV>1:p=E(1.6,k+.5,0);b.face([(p[0]+.09*math.cos(j*math.pi/3),p[1]+.09*math.sin(j*math.pi/3),12.03) for j in range(6)][::-1],'gy_spot')
            elif LV==0:bar(b,E(.42,k+.1,13.75),E(.42,k+.9,13.75),.04,'gy_alu');b.face([E(WI-.02,k+.48,12.86),E(WI-.02,k+.52,12.86),E(WI-.02,k+.52,15.45),E(WI-.02,k+.48,15.45)],'gy_alu')
            big=i in(0,N-2,N-4);south_=near(k+.5,0)<17
            if LV>0 and (big or i%2 and not south_):             # floodlights along the edge of the roof: three large ones on the south, small ones elsewhere
                p=E(1.0,k+.5,15.8);b.push(Matrix.Translation(p)@Matrix.Rotation(math.atan2(p[1]*A/Bq,p[0]*Bq/A)+math.pi/2,4,'Z'));(b.box(-.25,.25,-.1,.14,.62,1.1,'gy_spot',''),b.box(-.03,.03,-.03,.03,0,.62,'gy_spot','bt')) if big else (b.box(-.17,.17,-.1,.1,.42,.68,'gy_spot',''),b.box(-.03,.03,-.03,.03,0,.42,'gy_spot','bt'));b.pop()
        if LV>0:
            for k,h in((.35,1.5),(-9.2,1.2),(-10.4,1.3)):p=V(E(1.2,k,15.8));bar(b,p,p+V((0,0,h)),.03,'gy_alu',True);bar(b,p+V((-.35,0,h*.8)),p+V((.35,0,h*.8)),.04,'gy_soff',True)      # aerials
            for kk in(46.95,43.0,31.0):
              p=E(.28,kk,12.62);b.push(Matrix.Translation(p)@Matrix.Rotation(math.atan2(p[1]*A/Bq,p[0]*Bq/A)+math.pi/2,4,'Z'));b.box(-.42,.42,-.16,.16,.05,.62,'gy_soff','');b.pop()           # air conditioners on the north side
            for k in(-4.92,4.92,N/2-4.92,N/2+4.92):p=E(WO-.22,k,0);bar(b,(p[0],p[1],P),(p[0],p[1],12.05),.075,'gy_conc2')      # downpipes beside the columns at the ends of the canopies
def shells(b):
    def S(u,v,sg,h=0):
        xa=X0*u;x=xa*(1+.045*v*(1-u*u));ye=max(YA,32.1*math.sqrt(max(0,1-(x/36.75)**2)));z=zs(xa)
        return (x+u*h*.4,sg*(YA+(ye-YA)*v+h*v*.8),ZB+(z-ZB)*math.cos(v**1.1*math.pi/2)**.80+h*(1-.7*v))
    nr={2:124,1:124,0:30,-1:8}[LV];nv={2:12,1:7,0:6,-1:3}[LV]
    for sg in(-1,1):
        U=[]                                                    # broad ridges with a narrow groove between them
        for i in range(nr):
            a,c=-1+2*i/nr,-1+2*(i+1)/nr;d=(c-a)
            U+=[(a,0,'gy_valley'),(a+d*.13,0,'gy_valley'),(a+d*.20,.11,'gy_shell'),(a+d*.93,.11,'gy_shell')] if LV>0 else [(a,0,'gy_shell')]
        U.append((1,0,''))
        for (a,h0,m),(c,h1,_) in zip(U,U[1:]):
            for j in range(nv):
                p,q=j/nv,(j+1)/nv;b.face([S(a,p,sg,h0),S(c,p,sg,h1),S(c,q,sg,h1),S(a,q,sg,h0)][::sg],m,None,LV<1)
        for i in range(10):                                     # weathered joints over the trusses
            u=(i-4.5)*7.05/X0;w=(.13 if LV>0 else .22)/X0
            for j in range(nv):p,q=j/nv,(j+1)/nv;Q(b,[S(u-w,p,sg,.15),S(u+w,p,sg,.15),S(u+w,q,sg,.15),S(u-w,q,sg,.15)],'gy_seam',(0,sg*(p+q)*.6,1)) if LV>=0 else None
def arches(b):
    na={2:64,1:56,0:32,-1:6}[LV];ex=56.3;XX=[-ex+2*ex*i/na for i in range(na+1)]
    for sg in(-1,1):
        yc=sg*YA;ys=(yc-HW,yc+HW)
        for x,x1 in zip(XX,XX[1:]):
            t=[(x,zt(x)),(x1,zt(x1))];d=[(x,zbot(x)),(x1,zbot(x1))]
            b.face([(x,ys[0],t[0][1]),(x1,ys[0],t[1][1]),(x1,ys[1],t[1][1]),(x,ys[1],t[0][1])],'gy_arch',None,True)
            if max(d[0][1],d[1][1])>0:Q(b,[(x,ys[0],d[0][1]),(x1,ys[0],d[1][1]),(x1,ys[1],d[1][1]),(x,ys[1],d[0][1])],'gy_arch',(0,0,-1),True)
            for y,n in zip(ys,(-1,1)):Q(b,[(*d[0][:1],y,d[0][1]),(x1,y,d[1][1]),(x1,y,t[1][1]),(x,y,t[0][1])],'gy_arch',(0,n,0))
        if LV>1:                                                # lightning conductor on the crown edges
            for y in ys:
                for x,x1 in zip(XX,XX[1:]):bar(b,(x,y,zt(x)+.12),(x1,y,zt(x1)+.12),.012,'gy_conc2')
        # granite wedge over each foot
        for e in(-1,1):
            ct=4.8;tri=[(60.0,0),(56.3,ct),(50.6,0)];w=HW+.38;y0,y1=yc-w,yc+w;p=[(e*x,z) for x,z in tri]
            for y,n in((y0,-1),(y1,1)):Q(b,[(x,y,z) for x,z in p],'gy_wedge',(0,n,0))
            Q(b,[(p[0][0],y0,0),(p[0][0],y1,0),(p[1][0],y1,ct),(p[1][0],y0,ct)],'gy_wedge',(e,0,1));Q(b,[(p[2][0],y0,0),(p[2][0],y1,0),(p[1][0],y1,ct),(p[1][0],y0,ct)],'gy_wedge',(-e,0,1))
            if LV>0:
                n=7;o=.012;J='gy_wedgej';la=lambda f,a,c:(a[0]+(c[0]-a[0])*f,a[1]+(c[1]-a[1])*f)
                q1,q2=V((4.7,4.15))/math.hypot(4.7,4.15),0
                for i in range(1,n):                            # joints across the back and diagonal joints on both cheeks
                    a=la(i/n,tri[0],tri[1]);c=la((i+.014)/n,tri[0],tri[1]);Q(b,[(e*(a[0]+o),y0,a[1]+o),(e*(a[0]+o),y1,a[1]+o),(e*(c[0]+o),y1,c[1]+o),(e*(c[0]+o),y0,c[1]+o)],J,(e,0,1))
                    f=la(i/n,tri[0],tri[2]);f1=(f[0]+.05,0);c=la(i/n,tri[0],tri[1]);c1=(c[0]+.035,c[1]-.035)
                    g=la(i/n,tri[1],tri[2]);g1=(g[0]-.0,g[1]);h=la(1-i/n,tri[0],tri[2]) if 0 else la(i/n,tri[1],tri[0]) if 0 else None
                    # first family runs parallel to the inner edge, second parallel to the back
                    a2=la(i/n,tri[2],tri[0]);b2=la(i/n,tri[1],tri[0]);a3=la(i/n,tri[0],tri[2]);b3=la(i/n,tri[1],tri[2])
                    for y,s_ in((y0,-1),(y1,1)):
                        Q(b,[(e*a2[0],y+s_*o,a2[1]),(e*(a2[0]+.024),y+s_*o,a2[1]),(e*(b2[0]+.024),y+s_*o,max(0,b2[1]-.024)),(e*b2[0],y+s_*o,b2[1])],J,(0,s_,0))
                        Q(b,[(e*a3[0],y+s_*o,a3[1]),(e*(a3[0]-.024),y+s_*o,a3[1]),(e*(b3[0]-.045 if 0 else b3[0]),y+s_*o,max(0,b3[1]-.024)),(e*b3[0],y+s_*o,b3[1])],J,(0,s_,0))
                x=lambda i,off:(e*(la(i,tri[0],tri[1])[0]+o),yc+off,la(i,tri[0],tri[1])[1]+o);Q(b,[x(0,-.02),x(0,.02),x(1,.02),x(1,-.02)],J,(e,0,1))
        # truss between arch and shell: every third field closed by a panel, the others glazed; N-shaped bracing in front
        nc=33 if LV>=0 else 5;w=77.55/nc;xs=[-38.775+w*i for i in range(nc+1)]
        for i,(x,x1) in enumerate(zip(xs,xs[1:])):
            lo=lambda q:max(15.8,zs(q)-.1) if abs(q)<X0+3 else 15.8;hi=lambda q:zbot(q)+.05;op=(i-16)%3==0 and LV>=0
            y=yc+sg*.15
            Q(b,[(x,y,lo(x)),(x1,y,lo(x1)),(x1,y,hi(x1)),(x,y,hi(x))],'gy_vent' if op else 'gy_tglass',(0,sg,0));lw=lambda q:max(15.7,zs(q)-1.25) if abs(q)<X0+3 else 15.7;Q(b,[(x,yc-sg*.3,lw(x)),(x1,yc-sg*.3,lw(x1)),(x1,yc-sg*.3,hi(x1)),(x,yc-sg*.3,hi(x))],'gy_glass2',(0,-sg,0))
            if LV>0:
                y=yc+sg*.42;L=lambda q:(q,y,lo(q)+.16);U=lambda q:(q,y,hi(q)-.02);xm=(x+x1)/2;r=.07
                if hi(xm)-lo(xm)>.5:
                    for q in(x,x1):bar(b,L(q),(xm,y,hi(xm)-.02),r,'gy_truss') if hi(q)-lo(q)>.2 else None
                    bar(b,L(x),U(x),r*.8,'gy_truss') if hi(x)-lo(x)>.3 else None
                    bar(b,L(x),L(x1),.10,'gy_truss')
                    if op and LV>1:
                        for g in(.25,.5,.75):q=lambda t:lo(t)+(hi(t)-lo(t))*g;Q(b,[(x,yc+sg*.16,q(x)),(x1,yc+sg*.16,q(x1)),(x1,yc+sg*.16,q(x1)+.03),(x,yc+sg*.16,q(x)+.03)],'gy_conc2',(0,sg,0))
            elif LV==0 and not op:y=yc+sg*.3;xm=(x+x1)/2;[bar(b,(q,y,lo(q)+.1),(xm,y,hi(xm)),.10,'gy_truss') for q in(x,x1) if hi(xm)-lo(xm)>.8]
    # strip between the arches: glazed skylight low between two dark roofs, 12 concrete beams, three crosses
    ns={2:33,1:33,0:16,-1:4}[LV];xs=[-X0+2*X0*i/ns for i in range(ns+1)];zk=lambda x,s_:max(15.82,zs(x)-(.35 if s_ else .85))
    for x,x1 in zip(xs,xs[1:]):
        for y,y1,s_ in((-8.82,-3.4,0),(-3.4,3.4,1),(3.4,8.82,0)):b.face([(x,y,zk(x,s_)),(x1,y,zk(x1,s_)),(x1,y1,zk(x1,s_)),(x,y1,zk(x,s_))],'gy_skyl' if s_ else 'gy_roof')
        for y in(-3.4,3.4):Q(b,[(x,y,zk(x,0)),(x1,y,zk(x1,0)),(x1,y,zk(x1,1)),(x,y,zk(x,1))],'gy_conc2',(0,y,0))
        if LV>0:bar(b,(x,-3.4,zk(x,1)+.03),(x,3.4,zk(x,1)+.03),.05,'gy_alu')
    cx=[-38.775+7.05*i for i in range(12)];yb=YA-HW+.05
    for x in cx if LV>=0 else cx[::2]:z=zt(x)-.25;b.box(x-.45,x+.45,-yb,yb,z-1.15,z,'gy_arch','ns')
    if LV>=0:
        for i in(1,5,9):
            x,x1=cx[i]+.4,cx[i+1]-.4;z,z1=zt(x)-.55,zt(x1)-.55;zm=(z+z1)/2;xm=(x+x1)/2
            for y,y1 in((-yb,0),(0,yb)):bar(b,(x,y,z),(x1,y1,z1),.10,'gy_arch');bar(b,(x,y1,z),(x1,y,z1),.10,'gy_arch')
        if LV>0:                                                # struts under the beams that carry the skylight
            for x in cx[1:-1]:
                zb=zt(x)-1.4
                for y in(-5.4,5.4):
                    for d in(-1,1):bar(b,(x,y,zb),(x,y+d*1.9,zk(x,abs(y+d*1.9)<3.4)),.075,'gy_arch')
def canopy(b,south):
    """steel and glass canopy over the doors, hung from the wall by thin rods"""
    yw=lambda x:-(Bq-WO)*math.sqrt(1-(x/(A-WO))**2);yf=-35.0;x0=15.0;zf=lambda y:9.95+.0*y;top=10.16
    for z,n in((top,1),(top-.03,-1)):
        n_=10 if LV>=0 else 2
        for i in range(n_):x,x1=-x0+2*x0*i/n_,-x0+2*x0*(i+1)/n_;Q(b,[(x,yf-.35,z),(x1,yf-.35,z),(x1,yw(x1)+.5,z+.1),(x,yw(x)+.5,z+.1)],'gy_cgl',(0,0,n))
    if LV<0:return
    Q(b,[(-x0,yf-.35,top-.03),(x0,yf-.35,top-.03),(x0,yf-.35,top),(-x0,yf-.35,top)],'gy_cgl',(0,-1,0));bar(b,(-x0,yf,9.93),(x0,yf,9.93),.085,'gy_rail',True);bar(b,(-x0+.05,(yf-31.6)/2-.1,9.72),(x0-.05,(yf-31.6)/2-.1,9.72),.05,'gy_rail',True)
    for i in range(21):
        x=-x0+.12+(2*x0-.24)*i/20;y1=yw(x);d=.62 if i%2==0 else .26
        if LV<1 and i%2:continue
        for e in(-.03,.03):Q(b,[(x+e,yf,9.86),(x+e,yf,10.0),(x+e,y1,10.05),(x+e,y1,10.05-d)],'gy_rail',(e,0,0))
        Q(b,[(x-.03,yf,9.86),(x+.03,yf,9.86),(x+.03,y1,10.05-d),(x-.03,y1,10.05-d)],'gy_rail',(0,0,-1))
        if LV>0:
            bar(b,(x,yf,9.98),(x,yf,10.16),.03,'gy_rail')
            if i%2==0:
                bar(b,(x,yf+.9,10.12),(x,y1,11.65),.014,'gy_alu')
                y2=(yf-31.6)/2-.1
                for e in(-.12,.12):b.box(x+e-.05,x+e+.05,y2-.12,y2+.02,9.40,9.675,'gy_spot','')
    # glazed porch: silver frame, five double-width leaves, sign over them
    y=-(Bq-WO);f,zt_=y-1.0,7.65
    b.box(-2.7,2.7,f,y+.3,P,zt_,'gy_soff','bn');b.box(-2.45,2.45,f-.02,f,P+.02,7.05,'gy_glass2','bn')
    for i in range(6):x=-2.45+4.9*i/5;b.box(x-.06,x+.06,f-.08,f-.02,P,7.05,'gy_alu','bn')
    if LV>0:
        for i in range(5):
            for e in(-.12,.12):x=-1.96+.98*i+e*(1 if i%2 else 1);bar(b,(x,f-.045,P+.5),(x,f-.045,P+1.7),.026,'gy_alu',True)
        b.box(-.52,-.16,f-.05,f,7.15,7.5,'gy_navy','n');text(b,'S' if south else 'N',-.34,f-.05,7.2,.28,'gy_rail',HEI,.012);text(b,'南区' if south else '北区',.28,f-.004,7.2,.26,'gy_ink',HEI,.012)
def lamps(b,x,y):
    bar(b,(x,y,P),(x,y,P+1.0),.085,'gy_iron');bar(b,(x,y,P+1.0),(x,y,P+3.3),.085,'gy_par',True)
# ------------------------------------------------------------------ terrace and base
WELL=[-18.6,-9.8,-1.0,7.8,16.6]
def terrace(b):
    out=[(-XE,YS),(XE,YS),(XE,YN),(18.4,YN),(16.8,45.5),(-16.8,45.5),(-18.4,YN),(-XE,YN)]
    ho=[[(x-1.55,37.6),(x+1.55,37.6),(x+1.55,40.7),(x-1.55,40.7)] for x in WELL] if LV>=0 else []
    b.fill([(x,y,P) for x,y in out],'gy_deck',[[(x,y,P) for x,y in h] for h in ho])
    if LV>=0:                                                   # grey strips, broken by the round wall
        a_,b_=A-WO+.02,Bq-WO+.02
        for i in range(-15,16):
            x=i*3.1
            y_=b_*math.sqrt(max(0,1-(x/a_)**2)) if abs(x)<a_ else 0;yn=(YN if abs(x)>16.9 else 45.0)-.45
            for c,d in((YS+.05,-y_),(y_,yn)):
                if d-c<.6:continue
                S=[(c,d)]
                for w in WELL:
                    if abs(w-x)<2.3 and d>40 and c<37:S=[(c,37.1),(41.2,d)]
                for p,q in S:b.face([(x-.13,p,P+.012),(x+.13,p,P+.012),(x+.13,q,P+.012),(x-.13,q,P+.012)],'gy_strip')
        for x in WELL:                                          # light wells over the north arcade
            for u0,u1,v0,v1 in((-1.95,1.95,37.2,37.6),(-1.95,1.95,40.7,41.1),(-1.95,-1.55,37.6,40.7),(1.55,1.95,37.6,40.7)):b.box(x+u0,x+u1,v0,v1,P,P+.42,'gy_low','b')
            for q,n in(([(x-1.55,37.6),(x+1.55,37.6)],(0,1,0)),([(x-1.55,40.7),(x+1.55,40.7)],(0,-1,0)),([(x-1.55,37.6),(x-1.55,40.7)],(1,0,0)),([(x+1.55,37.6),(x+1.55,40.7)],(-1,0,0))):Q(b,[(*q[0],4.2),(*q[1],4.2),(*q[1],P),(*q[0],P)],'gy_low',n)
        for e in(-1,1):                                         # polished dark slabs in the corners between ring and terrace, south
            a_,b_=A-WO+.03,Bq-WO+.03;arc=[(a_*math.sin(t),-b_*math.cos(t)) for t in [math.asin(20.9/a_)+(math.asin(34.6/a_)-math.asin(20.9/a_))*i/8 for i in range(9)]]
            pl=[(34.6,-27.0)]+arc[::-1];pl=pl if e>0 else [(-x,y) for x,y in pl][::-1];b.prism(pl,P,P+.16,'gy_low',True,False,'gy_apron')
            for i in range(4):lamps(b,e*46.6,-24.6+5.2*i);lamps(b,e*46.6,24.6-5.2*i)
            for i in range(3):lamps(b,e*46.6,-5.2+5.0*i)
SIDE_N=[('w',24.6),('w',20.4),('w',16.2),('w',12.6)];SIDE_S=[('w',-12.7-4.13*i) for i in range(7)]
def hole_wall(b,L,x0,x1,ops):
    """granite wall of the base, outside is -y: rough plinth blocks, large slabs, a narrow darker course; ops (kind,x centre)"""
    Z=(.15,1.1,1.65,2.2,2.75,3.0,3.62);W=dict(w=(1.75,1.28,2.75),d=(1.7,.12,2.75),g=(1.9,1.65,2.75),p=(2.45,.45,2.75))
    O=sorted((x-W[k][0]/2,x+W[k][0]/2,W[k][1],W[k][2],k) for k,x in ops)
    if LV<0:
        b.face([(x0,0,0),(x1,0,0),(x1,0,3.62),(x0,0,3.62)],'gy_wall')
        for a,c,z0,z1,k in O[::2]:b.face([(a,-.02,z0),(c,-.02,z0),(c,-.02,z1),(a,-.02,z1)],'glass')
        return
    b.fill([(x0,0,0),(x1,0,0),(x1,0,3.62),(x0,0,3.62)],'gy_wall',[[(a,0,z0),(c,0,z0),(c,0,z1),(a,0,z1)] for a,c,z0,z1,k in O])
    fr=lambda p,q:[(max(p,a),min(q,c)) for a,c in zip([x0]+[o[1] for o in O],[o[0] for o in O]+[x1]) if min(q,c)-max(p,a)>.03]
    dr=[o for o in O if o[4] in'dp'];pl=[(a,c) for a,c in zip([x0]+[o[1]+.17 for o in dr],[o[0]-.17 for o in dr]+[x1])]
    b.face([(x0,-.012,2.75),(x1,-.012,2.75),(x1,-.012,3.0),(x0,-.012,3.0)],'gy_wall2')
    for a,c in pl:
        b.box(a,c,-.10,0,0,.15,'gy_plinth2','bn');n=max(1,round((c-a)/.62));b.box(a,c,-.055,0,.15,1.1,'gy_plinth','bn')
        if LV>0:
            r=random.Random(int(a*10)+77)
            for i in range(n):
                p,q=a+(c-a)*i/n,a+(c-a)*(i+1)/n;d=r.uniform(.008,.032);p+=.018;q-=.018
                if LV>1:                                        # split face: raised middle
                    m=[(p,-.056,.17),(q,-.056,.17),(q,-.056,1.08),(p,-.056,1.08)];z_=r.uniform(.45,.8);u_=r.uniform(.35,.65);o=(p+(q-p)*u_,-.056-d,z_)
                    for j in range(4):b.face([m[j],m[(j+1)%4],o],'gy_plinth' if (i+j)%3 else 'gy_plinth2')
                elif r.random()<.4:b.face([(p,-.062,.17),(q,-.062,.17),(q,-.062,1.08),(p,-.062,1.08)],'gy_plinth2')
                b.face([(q,-.06,.15),(q+.036,-.06,.15),(q+.036,-.06,1.1),(q,-.06,1.1)],'gy_wjoint') if i<n-1 else None
    if LV>0:
        for z in Z[1:-1]:
            for a,c in (fr(x0,x1) if z<2.74 else [(x0,x1)]):b.face([(a,-.014,z-.011),(c,-.014,z-.011),(c,-.014,z+.011),(a,-.014,z+.011)],'gy_wjoint')
        for x in rng(x0,x1,1.18):
            hit=[o for o in O if o[0]-.2<x<o[1]+.2]
            for z0,z1 in(((1.1,3.62),) if not hit else ((3.0,3.62),)):b.face([(x-.009,-.016,z0),(x+.009,-.016,z0),(x+.009,-.016,z1),(x-.009,-.016,z1)],'gy_wjoint')
    for a,c,z0,z1,k in O:
        d=.32;b.face([(a,0,z0),(a,d,z0),(a,d,z1),(a,0,z1)],'gy_wall2');b.face([(c,0,z1),(c,d,z1),(c,d,z0),(c,0,z0)],'gy_wall2');b.face([(a,0,z1),(a,d,z1),(c,d,z1),(c,0,z1)],'gy_wall2');b.face([(a,0,z0),(c,0,z0),(c,d,z0),(a,d,z0)],'gy_wall2')
        if LV>0:                                                # stone surround
            f=.16;z_=max(0,z0-f) if k in'wg' else 0
            for q in((a-f,a,z_,z1+f),(c,c+f,z_,z1+f)):b.box(q[0],q[1],-.03,0,q[2],q[3],'gy_wall2','bn')
            b.box(a,c,-.03,0,z1,z1+f,'gy_wall2','nwe');b.box(a,c,-.03,0,z_,z0,'gy_wall2','nweb') if k in'wg' else None
        F=lambda p,q,r,t,m,y=d-.05:b.box(p,q,y,d,r,t,m,'n')
        if k=='g':
            b.face([(a,d,z0),(c,d,z0),(c,d,z1),(a,d,z1)],'gy_louvd')
            if LV>0:
                for i in range(8):z=z0+(z1-z0)*(i+.3)/8;b.face([(a,d-.09,z),(c,d-.09,z),(c,d-.02,z+.09),(a,d-.02,z+.09)],'gy_vent')
        elif k=='w':
            b.face([(a,d-.02,z0),(c,d-.02,z0),(c,d-.02,z1),(a,d-.02,z1)],'glass')
            t=.05;m=a+(c-a)*.30
            if LV>0:
                for q in((a,a+t,z0,z1),(c-t,c,z0,z1),(m-t/2,m+t/2,z0,z1)):F(q[0],q[1],q[2],q[3],'gy_alu')
                for z in(z0,z1-t):F(a+t,c-t,z,z+t,'gy_alu')
                F(a+t,m-t/2,(z0+z1)/2-t/2,(z0+z1)/2+t/2,'gy_alu')
        else:
            nl=2 if k=='d' else 4;b.face([(a,d-.02,z0),(c,d-.02,z0),(c,d-.02,2.42),(a,d-.02,2.42)],'gy_glass2');b.face([(a,d-.03,2.42),(c,d-.03,2.42),(c,d-.03,z1),(a,d-.03,z1)],'gy_soff')
            for i in range(nl+1):x=a+(c-a)*i/nl;F(max(a,x-.05),min(c,x+.05),z0,2.42,'gy_alu',d-.08)
            if LV>0:
                F(a,c,2.38,2.46,'gy_alu',d-.09);F(a,c,z0,z0+.1,'gy_alu',d-.07)
                for i in range(nl):x=a+(c-a)*(i+(.84 if i%2==0 else .16))/nl;bar(b,(x,d-.045,z0+.35),(x,d-.045,z0+1.95),.026,'gy_alu',True)
            b.box(a-.3,c+.3,-.75,0,0,z0,'gy_low','bn') if k=='d' else None
def fascia(b,L,br=True):
    """edge of the terrace: weathered granite band, cream parapet set back a little, double rail on brackets; runs along x from 0 to L, outside is -y"""
    b.box(0,L,-.65,0,3.62,4.2,'gy_band','nt');b.face([(0,-.65,4.2),(L,-.65,4.2),(L,-.42,4.2),(0,-.42,4.2)],'gy_band');b.box(0,L,-.42,-.12,4.2,5.42,'gy_par','bn');b.face([(L,-.12,P),(0,-.12,P),(0,-.12,5.42),(L,-.12,5.42)],'gy_par')
    if LV>0:
        for x in rng(0,L,1.18):b.face([(x-.011,-.656,3.62),(x+.011,-.656,3.62),(x+.011,-.656,4.2),(x-.011,-.656,4.2)],'gy_wjoint')
        n=max(1,round(L/7.9))
        for i in range(1,n):x=L*i/n;b.face([(x-.02,-.426,4.2),(x+.02,-.426,4.2),(x+.02,-.426,5.42),(x-.02,-.426,5.42)],'gy_wjoint');b.box(x-.07,x+.07,-.58,-.42,4.35,4.62,'gy_conc2','n');bar(b,(x,-.52,4.6),(x,-.52,6.0),.035,'gy_rail')
    rail(b,(0,-.34,5.42),(L,-.34,5.42),(.17,.42),.06,3.9)
def base(b):
    C=(-43.7,-41.1)                                            # covered passage from the lawns to the lower entrance
    for e in(-1,1):
        with b.at(e*XW,0,0,90*e):                              # x along the wall: north for the east side, south for the west side
            f=lambda y:y*e;side=lambda y0,y1,ops:hole_wall(b,0,*sorted((f(y0),f(y1))),[(k,f(y)) for k,y in ops])
            c=8.15+.0
            mid=[('p',-1.55),('p',1.55),('w',5.35),('w',-5.35)]
            side(-41.1,37.6,SIDE_S+mid+(SIDE_N[1:] if e>0 else SIDE_N[2:])+([('d',29.6),('w',25.0)] if e>0 else [('g',31.4),('g',26.6),('w',21.)]))
            with b.at(f(YS) if e>0 else f(YN),0,0,0):fascia(b,YN-YS)
            b.face([(f(p),y,3.62) for p,y in(((YS,-.65),(YS,0),(YN,0),(YN,-.65)) if e>0 else ((YN,-.65),(YN,0),(YS,0),(YS,-.65)))],'gy_conc2')
            if LV>0:
                for y,z in((-13.9,.12),(-30.6,.12),(17.6,.12)):x=f(y);b.box(x-.45,x+.45,-.62,-.26,z,z+.72,'acbox','');b.face([(x-.12+.25*math.cos(j*math.pi/5),-.625,z+.36+.25*math.sin(j*math.pi/5)) for j in range(10)],'grille')
                x=f(-7.0);b.box(x-.42,x+.42,-.05,0,.62,1.42,'gy_alu','n');b.face([(x-.36,-.055,.68),(x+.36,-.055,.68),(x+.36,-.055,1.36),(x-.36,-.055,1.36)],'grille')      # vent beside the doors
                for y in(3.85,-3.85):x=f(y);b.box(x-.45,x+.45,-.045,0,1.55,1.95,'gy_alu','n');b.box(x-.45,x+.45,-.045,0,2.05,2.5,'gy_bronze','n')             # plates beside the doors (text not legible)
            # raised platform between the two feet with three steps
            ys=(-(YA-HW-.38),YA-HW-.38);b.box(ys[0],ys[1],-8.5,0,0,.45,'gy_riser','bnt');b.face([(ys[0],-8.54,.45),(ys[1],-8.54,.45),(ys[1],0,.45),(ys[0],0,.45)],'gy_stair');b.face([(ys[0],-8.54,.40),(ys[1],-8.54,.40),(ys[1],-8.54,.45),(ys[0],-8.54,.45)],'gy_stair')
            for i in range(2):
                y0,z0=-8.86-.36*i,.30-.15*i;b.box(ys[0],ys[1],y0,y0+.36,0,z0,'gy_riser','bnt');b.face([(ys[0],y0-.04,z0),(ys[1],y0-.04,z0),(ys[1],y0+.36,z0),(ys[0],y0+.36,z0)],'gy_stair');b.face([(ys[0],y0-.04,z0-.05),(ys[1],y0-.04,z0-.05),(ys[1],y0-.04,z0),(ys[0],y0-.04,z0)],'gy_stair')
            if LV>0:
                for i in range(1,12):y=-8.5*i/12;b.face([(ys[0],y-.01,.456),(ys[1],y-.01,.456),(ys[1],y+.01,.456),(ys[0],y+.01,.456)],'gy_slabj')
                for x in rng(ys[0],ys[1],.95):b.face([(x-.01,-8.5,.457),(x+.01,-8.5,.457),(x+.01,-.1,.457),(x-.01,-.1,.457)],'gy_slabj')
        # south passage: walls, ceiling, end at the lower entrance hall
        xs=sorted((e*XW,e*4.25));w=[(xs[0],C[1]),(xs[1],C[1])]
        Q(b,[(xs[0],C[1],0),(xs[1],C[1],0),(xs[1],C[1],3.62),(xs[0],C[1],3.62)],'gy_wall',(0,-1,0));Q(b,[(xs[0],C[0],0),(xs[1],C[0],0),(xs[1],C[0],3.62),(xs[0],C[0],3.62)],'gy_wall',(0,1,0));Q(b,[(xs[0],C[0],3.62),(xs[1],C[0],3.62),(xs[1],C[1],3.62),(xs[0],C[1],3.62)],'gy_conc2',(0,0,-1))
        x=sorted((e*XW,e*XE));b.box(*x,YS,C[0],0,3.62,'gy_band','bt')
# ------------------------------------------------------------------ south: lower entrance, flights, granite courses, planters, ramps
F=-57.3;HF=-49.0
def south(b):
    hh,hw=4.25,.50;ho=hh+hw;zb,zf,z1=2.5,3.87,5.80;W=-41.1                    # solved on south_2019.jpg: cheeks half a metre wide end against the hood, whose slope runs over the full width
    PR=[(F,.80),(-53.35,2.42),(-52.75,2.42),(HF,zf)]                         # upper edge of a cheek: slope, short level piece, slope
    if LV<0:PR=[PR[0],PR[3]]
    zc=lambda y:next(z+(z2-z)*(y-y0)/(y2-y0) for (y0,z),(y2,z2) in zip(PR,PR[1:]) if y<=y2+1e-6)
    for e in(-1,1):
        for x,q in((e*hh,-e),(e*ho,e)):Q(b,[(x,F,0),(x,HF,0)]+[(x,y,z) for y,z in PR[::-1]],'gy_slab',(q,0,0))
        for (y,z),(y2,z2) in zip(PR,PR[1:]):Q(b,[(e*hh,y,z),(e*ho,y,z),(e*ho,y2,z2),(e*hh,y2,z2)],'gy_slab',(0,-1,2))
        Q(b,[(e*hh,F,0),(e*ho,F,0),(e*ho,F,.80),(e*hh,F,.80)],'gy_slab',(0,-1,0))
        Q(b,[(e*ho,HF,0),(e*ho,YS,0),(e*ho,YS,z1),(e*ho,HF,zf)],'gy_slab',(e,0,0))                       # side of the hood above the flight
        Q(b,[(e*hh,HF,0),(e*hh,-43.7,0),(e*hh,-43.7,zb),(e*hh,HF,zb)],'gy_in',(-e,0,0))                  # wall under the hood; behind it the passage opens
        if LV>0:
            for i in range(1,9):
                y=F+(HF-F)*i/9;Q(b,[(e*(hh-.006),y-.012,0),(e*(hh-.006),y+.012,0),(e*(hh-.006),y+.012,zc(y)),(e*(hh-.006),y-.012,zc(y))],'gy_slabj',(-e,0,0));Q(b,[(e*hh,y-.012,zc(y)+.006),(e*ho,y-.012,zc(y)+.006),(e*ho,y+.012,zc(y)+.012),(e*hh,y+.012,zc(y)+.012)],'gy_slabj',(0,-1,2))
            for z,y0 in((.62,F),(1.25,-56.2),(1.88,-54.65),(2.5,-52.5),(3.2,-50.7)):Q(b,[(e*(hh-.007),y0,z-.012),(e*(hh-.007),HF,z-.012),(e*(hh-.007),HF,z+.012),(e*(hh-.007),y0,z+.012)],'gy_slabj',(-e,0,0))
            x=e*(hh+.27);T_=[(F+.3,zc(F+.3)+.45),(-53.45,zc(-53.45)+.5),(-52.8,zc(-52.8)+.42),(HF-.1,zc(HF-.1)+.6)]
            for (y,z),(y2,z2) in zip(T_,T_[1:]):pipe(b,(x,y,z),(x,y2,z2),.034)
            for y,z in T_+[((T_[0][0]*2+T_[1][0])/3,(T_[0][1]*2+T_[1][1])/3),((T_[0][0]+T_[1][0]*2)/3,(T_[0][1]+T_[1][1]*2)/3),((T_[2][0]+T_[3][0])/2,(T_[2][1]+T_[3][1])/2)]:bar(b,(x,y,zc(y)-.02),(x,y,z),.022,'gy_rail')
    # hood: vertical front with the name of the donor, sloping back with the name of the centre
    b.face([(-ho,HF,zb),(ho,HF,zb),(ho,HF,zf),(-ho,HF,zf)],'gy_slab');Q(b,[(-hh,HF,zb),(hh,HF,zb),(hh,W,zb),(-hh,W,zb)],'gy_conc2',(0,0,-1));Q(b,[(-ho,HF,zf),(ho,HF,zf),(ho,YS,z1),(-ho,YS,z1)],'gy_slab',(0,-1,2));b.box(-ho,ho,YS,YS+.4,P,z1,'gy_slab','bs')
    sp=lambda x,t,o=0:(x,HF+(YS-HF)*t,zf+(z1-zf)*t+o);sl=math.hypot(YS-HF,z1-zf)
    if LV>0:
        for i in range(-5,5):x=(i+.5)*1.014;b.face([(x-.014,HF-.008,zb),(x+.014,HF-.008,zb),(x+.014,HF-.008,zf),(x-.014,HF-.008,zf)],'gy_slabj') if abs(x)<hh else None
        for x in range(-4,5):Q(b,[sp(x-.014,0,.01),sp(x+.014,0,.01),sp(x+.014,1,.01),sp(x-.014,1,.01)],'gy_slabj',(0,-1,2))
        b.face([(-hh,HF-.009,3.19),(hh,HF-.009,3.19),(hh,HF-.009,3.214),(-hh,HF-.009,3.214)],'gy_slabj')
        for t in(.18,.385,.60,.805):Q(b,[sp(-ho,t,.011),sp(ho,t,.011),sp(ho,t+.006,.011),sp(-ho,t+.006,.011)],'gy_slabj',(0,-1,2))
        with b.at(0,HF,zf):
            b.push(Matrix.Rotation(-math.atan2(YS-HF,z1-zf),4,'X'));fy=0 if LV>1 else -.02;text(b,'清华大学综合体育中心',0,fy,sl*.655,.50,'gy_letter',SONG,.05 if LV>1 else 0,1.12);text(b,'THE GYMNASIUM OF TSINGHUA UNIVERSITY',0,fy,sl*.505,.20,'gy_letter','/System/Library/Fonts/Supplemental/Arial.ttf',.03 if LV>1 else 0,1.52);b.pop()
        text(b,'曹光彪馆',0,HF-(0 if LV>1 else .015),3.23,.53,'gy_ink',KAIT,.06 if LV>1 else 0,1.12)
    rail(b,(-ho-.0,YS+.2,z1),(ho+.0,YS+.2,z1),(.24,.49),.07,2.35)
    if LV>=0:
        for h in(.38,.66):pipe(b,(-ho+.05,HF+.12,zf+h),(ho-.05,HF+.12,zf+h),.036)
        if LV>0:[bar(b,(x,HF+.12,zf),(x,HF+.12,zf+.66),.022,'gy_rail') for x in(-4.5,-2.25,0,2.25,4.5)]
    # back wall of the entrance = north wall of the passage: brown slabs, steel doors with full-height handles
    b.face([(-hh,W,0),(hh,W,0),(hh,W,zb),(-hh,W,zb)],'gy_in')
    if LV>=0:
        b.box(-2.55,2.45,W-.10,W,0,2.46,'gy_steel','nb')
        for i,(x,x1) in enumerate(((-2.42,-1.46),(-1.20,-.20),(.12,1.06),(1.26,2.22))):
            b.box(x,x1,W-.12,W-.10,.08,2.36,'gy_ledf' if i==3 else 'gy_dglass','nb')
            if LV>0:
                for h in(x+.05,x1-.05) if i==1 else (x1-.05,) if i==0 else (x+.05,x1-.05):bar(b,(h,W-.152,.3),(h,W-.152,2.2),.022,'gy_alu',True)
                b.face([(x,W-.125,1.0),(x1,W-.125,1.0),(x1,W-.125,1.05),(x,W-.125,1.05)],'gy_steel') if i<3 else None
        if LV>0:
            for x in(-3.6,-3.05,3.05,3.6):b.face([(x-.008,W-.008,0),(x+.008,W-.008,0),(x+.008,W-.008,zb),(x-.008,W-.008,zb)],'gy_wjoint')
            for a,c in((-hh,-2.55),(2.45,hh)):
                for z in(1.0,1.75):b.face([(a,W-.009,z-.008),(c,W-.009,z-.008),(c,W-.009,z+.008),(a,W-.009,z+.008)],'gy_wjoint')
            for x in(-4.62,4.62):b.box(x-.32,x+.32,W-.03,W,1.34,1.92,'gy_ledf','n');b.box(x-.26,x+.26,W-.035,W-.03,1.55,1.86,'gy_soff','n')          # signs beside the entrance (no bicycles)
    # terrace front between the flights, seen in the slots beside planters
    for e in(-1,1):
        f=lambda a,c:(a,c) if e>0 else (-c,-a)
        steps(b,*f(ho,11.2),F,YS,0,P)
        for x in(10.75,):
            m=F+(YS-F)*.53
            for a,c in((F+.35,m),(m+.55,YS+.1)):
                g=lambda y:P*(y-F)/(YS-F)+.08;pipe(b,(e*x,a,g(a)+.88),(e*x,c,g(c)+.88),.035) if LV>=0 else None
                if LV>0:[bar(b,(e*x,y,g(y)-.1),(e*x,y,g(y)+.88),.022,'gy_rail') for y in [a+(c-a)*i/3 for i in range(4)]]
        # eight high courses of rough dark granite
        n=8 if LV>=0 else 2;hs=3.6/n;td=9.6/n;x0,x1=f(11.2,26.4)
        for i in range(n):
            z,zz=hs*i,hs*(i+1);y=F+td*i;y1=y+td if i<n-1 else -47.0
            b.face([(x0,y+.05,z),(x1,y+.05,z),(x1,y+.05,zz-.12),(x0,y+.05,zz-.12)],'gy_courser');b.face([(x0,y,zz-.12),(x1,y,zz-.12),(x1,y,zz),(x0,y,zz)],'gy_course');b.face([(x0,y+.05,zz-.12),(x1,y+.05,zz-.12),(x1,y,zz-.12),(x0,y,zz-.12)],'gy_dark');b.face([(x0,y,zz),(x1,y,zz),(x1,y1+.05,zz),(x0,y1+.05,zz)],'gy_course')
            for x,q in((x0,-1),(x1,1)):Q(b,[(x,y+.05,z),(x,-47.0,z),(x,-47.0,zz),(x,y+.05,zz)],'gy_courser',(q,0,0));Q(b,[(x,y,zz-.12),(x,y+.05,zz-.12),(x,y+.05,zz),(x,y,zz)],'gy_course',(q,0,0))
            if LV>0:
                r=random.Random(i*7+e)
                b.face([(x0,y+.048,z),(x1,y+.048,z),(x1,y+.048,z+.05),(x0,y+.048,z+.05)],'gy_dark')
                for j in range(1,14):x=x0+(x1-x0)*(j+(.5 if i%2 else 0))/14;b.face([(x-.012,y+.046,z),(x+.012,y+.046,z),(x+.012,y+.046,zz-.12),(x-.012,y+.046,zz-.12)],'gy_dark') if x<x1-.1 else None
                for j in range(5):x=x0+(x1-x0)*r.random()*.92;b.face([(x,y+.047,z+.06),(x+1.08,y+.047,z+.06),(x+1.08,y+.047,zz-.13),(x,y+.047,zz-.13)],'gy_course2')
                if i:                                           # small blocks: the courses end in steps beside the flight
                    xx=f(10.95+.0,11.2);b.box(xx[0],xx[1],y-.35,y+td*.5,z-.02,z+.34,'gy_course','b')
        # planter above them: low wall with a rail, soil, high back wall with the double rail, sloping cheeks
        x0,x1=f(11.6,25.6);xi,xa=f(11.6,12.1),f(25.1,25.6)
        b.box(x0,x1,-47.2,-46.9,3.6,4.42,'gy_low','bn');b.box(x0,x1,-44.7,-44.35,3.6,5.76,'gy_panel','b');b.face([(x0,-46.9,4.1),(x1,-46.9,4.1),(x1,-44.7,4.1),(x0,-44.7,4.1)],'gy_soil');b.face([(x1,-46.9,4.1),(x0,-46.9,4.1),(x0,-46.9,4.42),(x1,-46.9,4.42)],'gy_low')
        for (a,c),q in((xi,-1),(xa,1)):
            for x,s_ in((a,-1),(c,1)):Q(b,[(x,-47.2,3.6),(x,-44.35,3.6),(x,-44.35,5.76),(x,-44.7,5.76),(x,-47.2,4.42)],'gy_slab',(s_,0,0))
            Q(b,[(a,-47.2,4.425),(c,-47.2,4.425),(c,-44.7,5.765),(a,-44.7,5.765)],'gy_slab',(0,-1,2))
        Q(b,[(x0,-47.2,3.6),(x1,-47.2,3.6),(x1,-44.35,3.6),(x0,-44.35,3.6)],'gy_low',(0,0,-1)) if 0 else None
        if LV>0:
            grid(b,x0,x1,4.1,5.76,'gy_panel',rng(x0,x1,1.05),(4.62,5.18),'gy_pj',-44.7,.016,False);grid(b,x0,x1,3.6,4.42,'gy_low',rng(x0,x1,1.05),(),'gy_pj',-47.2,.012,False)
            pipe(b,(x0+.25,-47.05,4.72),(x1-.25,-47.05,4.72),.032);[bar(b,(x0+.25+(x1-x0-.5)*i/7,-47.05,4.42),(x0+.25+(x1-x0-.5)*i/7,-47.05,4.72),.018,'gy_rail') for i in range(8)]
        rail(b,(x0,-44.52,5.76),(x1,-44.52,5.76),(.25,.5),.065,2.0)
        for a,c in((11.2,11.6),(25.6,26.4)):p=f(a,c);b.box(*p,-47.0,YS,3.4,P,'gy_low','bn')
        # outer flight: three parts with two landings; the cheek is open at the landings, where the ramp arrives
        sg=3.63;ld=1.055;p=f(32.9,33.6);H3=P/3
        for j in range(3):
            y0=F+j*(sg+ld);y1=y0+sg;z,zz=H3*j,H3*(j+1);q=f(26.4,32.9);yy=y1+ld if j<2 else YS
            steps(b,*q,y0,y1,z,zz)
            if j<2:b.face([(q[0],y1+.03,zz),(q[1],y1+.03,zz),(q[1],yy+.04,zz),(q[0],yy+.04,zz)],'gy_stair')
            for x,w in((q[0],-1),(q[1],1)):
                Q(b,[(x,y0,0),(x,yy,0),(x,yy,zz),(x,y1,zz),(x,y0,z)],'gy_stairr',(w,0,0))
            for x,w in((p[0],-1),(p[1],1)):Q(b,[(x,y0-.25,0),(x,y1,0),(x,y1,zz+.95),(x,y0-.25,z+.95)],'gy_slab',(w,0,0))
            Q(b,[(p[0],y0-.25,z+.95),(p[1],y0-.25,z+.95),(p[1],y1,zz+.95),(p[0],y1,zz+.95)],'gy_slab',(0,-1,2));Q(b,[(p[0],y0-.25,0),(p[1],y0-.25,0),(p[1],y0-.25,z+.95),(p[0],y0-.25,z+.95)],'gy_slab',(0,-1,0));Q(b,[(p[0],y1,0),(p[1],y1,0),(p[1],y1,zz+.95),(p[0],y1,zz+.95)],'gy_slab',(0,1,0))
            if j<2:b.face([(p[0],y1,zz),(p[1],y1,zz),(p[1],yy-.25,zz),(p[0],yy-.25,zz)],'gy_low')
            if LV>=0:
                x=e*33.25;pipe(b,(x,y0,z+1.32),(x,y1-.1,zz+1.29),.035)
                if LV>0:[bar(b,(x,y0+.1+(sg-.3)*i/2,z+H3*(.1+(sg-.3)*i/2)/sg+.95),(x,y0+.1+(sg-.3)*i/2,z+H3*(.1+(sg-.3)*i/2)/sg+1.3),.02,'gy_rail') for i in range(3)]
        if LV>=0:
            g=lambda y:P*(y-F)/(YS-F)+.08
            pipe(b,(e*27.0,F+.4,g(F+.4)+.88),(e*27.0,YS,g(YS)+.88),.035)
            if LV>0:[bar(b,(e*27.0,y,g(y)-.3),(e*27.0,y,g(y)+.88),.022,'gy_rail') for y in [F+.4+(YS-F-.4)*i/7 for i in range(8)]]
        # switchback ramp: six runs one behind the other, each with a panelled parapet and white rails; runs 2 and 4 end at the landings
        pt=1.62;Y=lambda i:F+.55+i*pt;xi,xo=33.6,XE-.2;xl,xm=xi+1.5,xo-1.5
        if LV<0:
            for j in range(3):b.box(*f(xi,XE),Y(2*j),YS,P*j/3,P*(j+1)/3+(.6 if j<2 else 0),'gy_panel','bn')
        for i in range(6) if LV>=0 else ():
            y,y1=Y(i),Y(i+1);z,zz=P*i/6,P*(i+1)/6;a,c=(xl,xm) if i%2==0 else (xm,xl);h=.85;ax,cx=e*a,e*c;ea,ec=e*(xi if i%2==0 else xo),e*(xo if i%2==0 else xi)
            Q(b,[(ax,y+.25,z+.01),(cx,y+.25,zz),(cx,y1,zz),(ax,y1,z+.01)],'gy_low',(0,0,1))
            O=[(ea,z),(ax,z),(cx,zz),(ec,zz)];lo=[(ea,y,0)]+[(ec,y,0)]+[(x,y,q+h) for x,q in O[::-1]]
            if i==0:lo=[(ax,y,0),(ec,y,0)]+[(x,y,q+h) for x,q in O[:0:-1]];O=O[1:]
            Q(b,lo,'gy_panel',(0,-1,0));Q(b,[(x,y+.25,q) for x,_,q in lo],'gy_panel',(0,1,0))
            for (x,q),(x1,q1) in zip(O,O[1:]):Q(b,[(x,y,q+h),(x1,y,q1+h),(x1,y+.25,q1+h),(x,y+.25,q+h)],'gy_low',(0,0,1))
            for x,w,q in((O[0][0],-1 if (cx>ax) else 1,z),(ec,1 if cx>ax else -1,zz)):Q(b,[(x,y,0),(x,y+.25,0),(x,y+.25,q+h),(x,y,q+h)],'gy_panel',(w,0,0))
            yq=min(Y(i+2),Y(6));Q(b,[(cx,y+.25,zz),(ec,y+.25,zz),(ec,yq,zz),(cx,yq,zz)],'gy_low',(0,0,1))                     # landing for this run and the next
            if i==0:Q(b,[(ea,y,.012),(ax,y,.012),(ax,y1,.012),(ea,y1,.012)],'gy_low',(0,0,1))
            if LV>=0:
                for r_,q_ in((.045,.27),(.03,.11)) if LV>0 else ((.045,.27),):
                    for (x,q),(x1,q1) in zip(O,O[1:]):pipe(b,(x,y+.12,q+h+q_),(x1,y+.12,q1+h+q_),r_)
            if LV>0:
                n=15
                for k in range(1,n):
                    x=O[0][0]+(ec-O[0][0])*k/n;t=min(1,max(0,(x-ax)/(cx-ax)));q=z+(zz-z)*t+h
                    lowz=0 if i==0 else max(0,z-.9);b.face([(x-.014,y-.007,lowz),(x+.014,y-.007,lowz),(x+.014,y-.007,q),(x-.014,y-.007,q)],'gy_pj')
                    if k%2:bar(b,(x,y+.12,q),(x,y+.12,q+.27),.018,'gy_rail')
        yb=Y(6);p=f(xi,xo);y=yb
        for y_,y2,t in((F+3.3,F+5.2,P/3),(F+7.9,Y(5),P*2/3),(Y(5),YS,P)):Q(b,[(e*xi,y_,0),(e*xi,y2,0),(e*xi,y2,t),(e*xi,y_,t)],'gy_panel',(-e,0,0))
        b.face([(p[0],yb,P),(p[1],yb,P),(p[1],YS,P),(p[0],YS,P)],'gy_deck')
        q=f(xl,xo);b.box(*q,yb-.02,yb+.25,P-.9,P+.7,'gy_panel','b');rail(b,(q[0],yb+.12,P+.7),(q[1],yb+.12,P+.7),(.22,.46),.06,2.2)
        # outer end wall steps down with the landings
        p=f(xo,XE+.1)
        for i,(a,c,t) in enumerate(() if LV<0 else ((Y(0),Y(2),P/6),(Y(2),Y(4),P/2),(Y(4),YS,P*5/6 if 0 else P))):b.box(*p,a,c,0,t+.85,'gy_panel','b')
        if LV>0:
            for k in range(1,12):y=Y(0)+(YS-Y(0))*k/12;t=(P/6 if y<Y(2) else P/2 if y<Y(4) else P)+.85;x=e*(XE+.107);Q(b,[(x,y-.014,0),(x,y+.014,0),(x,y+.014,t),(x,y-.014,t)],'gy_pj',(e,0,0))
        if LV>0:                                                # sign for the ramp
            y=Y(0)-.03;x=e*(xl+1.1);b.box(x-.36,x+.36,y,y+.02,.35,1.12,'gy_navy','n');[bar(b,(x+dx*.1,y-.012,.62+dz),(x+ex*.1,y-.012,.62+ez),.022,'gy_rail') for dx,dz,ex,ez in((-.6,.36,-.5,.12),(-.5,.14,.9,.14),(.9,.14,1.4,-.14),(-1.5,-.02,-.6,-.16),(-.6,-.16,.8,-.12))]
# ------------------------------------------------------------------ north: arcade under the terrace, two banks of seats towards the track, screen, glass stair houses
def north(b):
    G0=37.6;ce=3.9
    # back wall of the arcade, seen from the track
    with b.at(XW,G0,0,180):hole_wall(b,0,0,2*XW,[('p',XW+6.6),('p',XW-8.0),('w',XW+2.2),('w',XW-3.6),('w',XW+11.6),('w',XW-13.0),('d',XW+24.0),('d',XW-24.0),('w',XW+30.5),('w',XW-30.5),('w',XW+37.0),('w',XW-37.0)])
    b.face([(XW,G0,3.62),(-XW,G0,3.62),(-XW,G0,ce),(XW,G0,ce)],'gy_wall')
    b.fill([(-XW,G0,ce),(XW,G0,ce),(XW,YN,ce),(-XW,YN,ce)][::-1],'gy_conc2',[[(x-1.55,37.65),(x-1.55,40.7),(x+1.55,40.7),(x+1.55,37.65)] and [(x-1.55,37.65,ce),(x-1.55,40.7,ce),(x+1.55,40.7,ce),(x+1.55,37.65,ce)] for x in WELL] if LV>=0 else ())
    if LV>=0:
        for x in WELL:
            for q,n in(([(x-1.55,37.65),(x+1.55,37.65)],(0,1,0)),([(x-1.55,40.7),(x+1.55,40.7)],(0,-1,0)),([(x-1.55,37.65),(x-1.55,40.7)],(1,0,0)),([(x+1.55,37.65),(x+1.55,40.7)],(-1,0,0))):Q(b,[(*q[0],ce),(*q[1],ce),(*q[1],4.2),(*q[0],4.2)],'gy_low',n)
    Q(b,[(-19.4,YN,ce),(19.4,YN,ce),(16.8,45.74,ce),(-16.8,45.74,ce)],'gy_conc2',(0,0,-1))
    with b.at(16.8,45.1,0,180):fascia(b,33.6)
    if LV>=0:
        for e in(-1,1):Q(b,[(e*XW,G0,3.62),(e*XW,YN,3.62),(e*XW,YN,ce),(e*XW,G0,ce)],'gy_conc2',(-e,0,0))
    if LV>=0:Q(b,[(-16.8,45.08,3.62),(16.8,45.08,3.62),(16.8,45.75,3.62),(-16.8,45.75,3.62)],'gy_conc2',(0,0,-1));Q(b,[(-16.8,45.08,3.62),(16.8,45.08,3.62),(16.8,45.08,ce),(-16.8,45.08,ce)],'gy_conc2',(0,-1,0))
    for e in(-1,1):
        p,q=((16.8,45.1),(18.4,YN)) if e>0 else ((-18.4,YN),(-16.8,45.1));a=(q[0],q[1]) if 0 else None
        for z0,z1,m,o in((3.62,4.2,'gy_band',.65),(4.2,5.42,'gy_par',.42)):Q(b,[(e*16.8,45.1+o,z0),(e*19.4,YN+.0,z0),(e*19.4,YN+.0,z1),(e*16.8,45.1+o,z1)],m,(e,1,0))
        Q(b,[(e*16.8,45.75,4.2),(e*19.4,YN,4.2),(e*16.8,YN,4.2)],'gy_band',(0,0,1));Q(b,[(e*16.8,45.52,5.42),(e*19.4,YN,5.42),(e*16.8,YN,5.42)],'gy_par',(0,0,1));Q(b,[(e*16.8,45.75,3.62),(e*19.4,YN,3.62),(e*16.8,YN,3.62)],'gy_conc2',(0,0,-1))
    if LV>=0:
        for x in(-20.2,-11.7,-3.2,5.2,13.7,22.2):                    # piers of coursed stone
            b.box(x-.5,x+.5,43.5,44.7,0,ce,'gy_wall','bt')
            if LV>0:
                for z in(.95,1.6,2.25,2.5,3.2):
                    for v_ in((x-.506,x+.506,44.706),):b.face([(v_[1],v_[2],z-.012),(v_[0],v_[2],z-.012),(v_[0],v_[2],z+.012),(v_[1],v_[2],z+.012)],'gy_wjoint')
                    for sx in(-1,1):Q(b,[(x+sx*.506,43.5,z-.012),(x+sx*.506,44.7,z-.012),(x+sx*.506,44.7,z+.012),(x+sx*.506,43.5,z+.012)],'gy_wjoint',(sx,0,0))
                b.box(x-.14,x+.14,44.7,44.88,2.05,2.25,'gy_spot','n')
        # bowed low wall between arcade and track
        n=10;pts=[(19.0-33.0*i/n,48.0+1.7*math.sin(math.pi*(i/n*.8+.1))) for i in range(n+1)]
        for (x,y),(x1,y1) in zip(pts,pts[1:]):
            Q(b,[(x,y,0),(x1,y1,0),(x1,y1,1.25),(x,y,1.25)],'gy_white',(0,1,0));Q(b,[(x,y-.35,0),(x1,y1-.35,0),(x1,y1-.35,1.25),(x,y-.35,1.25)],'gy_wall',(0,-1,0));Q(b,[(x,y,1.25),(x1,y1,1.25),(x1,y1-.35,1.25),(x,y-.35,1.25)],'gy_white',(0,0,1))
            if LV>0:
                Q(b,[(x,y+.05,0),(x1,y1+.05,0),(x1,y1+.05,.45),(x,y+.05,.45)],'gy_plinth',(0,1,0));Q(b,[(x,y+.05,.45),(x1,y1+.05,.45),(x1,y1,.45),(x,y,.45)],'gy_plinth',(0,0,1))
                for f in(0,.33,.67):u,w=x+(x1-x)*f,y+(y1-y)*f;Q(b,[(u-.012,w+.056,0),(u+.012,w+.056,0),(u+.012,w+.056,.45),(u-.012,w+.056,.45)],'gy_wjoint',(0,1,0));Q(b,[(u-.012,w+.006,.45),(u+.012,w+.006,.45),(u+.012,w+.006,1.25),(u-.012,w+.006,1.25)],'gy_pj',(0,1,0))
        for (x,y),w in((pts[0],1),(pts[-1],-1)):Q(b,[(x,y+.05,0),(x,y-.35,0),(x,y-.35,1.25),(x,y+.05,1.25)],'gy_white',(w,0,0))
        x0,y0=pts[-1]
        if LV>0:                                                # iron gate between that wall and the seats
            for i in range(20):x=x0-.15-.2*i;bar(b,(x,y0-.15,.1),(x,y0-.15,1.75),.012,'gy_iron')
            for z in(.12,.9,1.72):bar(b,(x0,y0-.15,z),(x0-4.0,y0-.15,z),.02,'gy_iron')
    # banks of seats: eight rows down from the terrace; both ends are staggered boxes that jut out over the wall below; three stairs of half steps
    nr=8;dy=1.0;dz=.44;I=lambda i:19.2+1.97*i;xo=48.35
    for e in(-1,1) if LV<0 else ():
        f=lambda a,c:(a,c) if e>0 else (-c,-a);x0,x1=f(I(3),XE);y=YN+8.3;Q(b,[(x0,YN,P),(x1,YN,P),(x1,y,1.9),(x0,y,1.9)],'gy_seat',(0,1,3));Q(b,[(x0,y,0),(x1,y,0),(x1,y,1.9),(x0,y,1.9)],'gy_white',(0,1,0))
        for x,w in((x0,-1),(x1,1)):Q(b,[(x,YN,0),(x,y,0),(x,y,1.9),(x,YN,P)],'gy_white',(w,0,0))
    for e in(-1,1) if LV>=0 else ():
        f=lambda a,c:(a,c) if e>0 else (-c,-a)
        for i in range(nr):
            z=P-dz*(i+1);y=YN+i*dy;xi=I(i);x0,x1=f(xi,xo)
            Q(b,[(x0,y,z),(x1,y,z),(x1,y+dy,z),(x0,y+dy,z)],'gy_seat',(0,0,1));Q(b,[(x0,y,z),(x1,y,z),(x1,y,z+dz-.07),(x0,y,z+dz-.07)],'gy_seatr',(0,1,0));Q(b,[(x0,y+.03,z+dz-.07),(x1,y+.03,z+dz-.07),(x1,y+.03,z+dz),(x0,y+.03,z+dz)],'gy_white',(0,1,0))
            Q(b,[(x0,y,z+dz),(x1,y,z+dz),(x1,y+.03,z+dz),(x0,y+.03,z+dz)],'gy_white',(0,0,1));Q(b,[(x0,y,z+dz-.07),(x1,y,z+dz-.07),(x1,y+.03,z+dz-.07),(x0,y+.03,z+dz-.07)],'gy_white',(0,0,-1))
            if LV>0:
                for x in rng(x0,x1,1.0):b.face([(x+.01,y+.006,z),(x-.01,y+.006,z),(x-.01,y+.006,z+dz-.07),(x+.01,y+.006,z+dz-.07)],'gy_pj')
            zb=z-.75;q=f(xi+.12,xo)
            for u,w,m in((xi-1.15,xi+.12,1),(xo,XE+.05,0)):
                g=f(u,w);b.box(*g,y,y+dy+.35,zb,z+dz+.05,'gy_white','')
                if LV>0:
                    for x in(g[0]+.42,g[0]+.84):b.face([(x+.01,y+dy+.356,zb),(x-.01,y+dy+.356,zb),(x-.01,y+dy+.356,z+dz+.05),(x+.01,y+dy+.356,z+dz+.05)],'gy_pj')
            Q(b,[(q[0],y,zb),(q[1],y,zb),(q[1],y+dy,zb),(q[0],y+dy,zb)],'gy_conc2',(0,0,-1))
            if i<nr-1:g=f(xi+.12,I(i+1)-1.15);Q(b,[(g[0],y+dy,zb),(g[1],y+dy,zb),(g[1],y+dy,z+.02),(g[0],y+dy,z+.02)],'gy_white',(0,1,0))      # front between two boxes
            if i<nr-1:                                          # side walls under the bank
                y2=y+dy if i<nr-2 else y+.5
                for x in(I(min(i,5))+.3,xo-.1):
                    Q(b,[(e*x,y,0),(e*x,y2,0),(e*x,y2,zb),(e*x,y,zb)],'gy_white',(-e if x<40 else e,0,0))
                if i<nr-3:x,x_=f(xi+.3,I(i+1)+.3);Q(b,[(x,y+dy,0),(x_,y+dy,0),(x_,y+dy,zb),(x,y+dy,zb)],'gy_white',(0,1,0))
            if i:Q(b,[(q[0],y,zb),(q[1],y,zb),(q[1],y,zb+dz),(q[0],y,zb+dz)],'gy_conc2',(0,-1,0))
        q=f(I(0)+.3,xo-.1);Q(b,[(q[0],YN,0),(q[1],YN,0),(q[1],YN,ce),(q[0],YN,ce)],'gy_wall',(0,-1,0));Q(b,[(q[0],YN,3.7),(q[1],YN,3.7),(q[1],YN,ce),(q[0],YN,ce)],'gy_conc2',(0,1,0))
        ye=YN+nr*dy;zl=P-dz*nr;x0,x1=f(I(nr-1)-.2,XE+.05)
        b.box(x0,x1,ye-.02,ye+.36,zl-.77,zl+.5,'gy_white','');q=f(48.75,XE+.05);b.box(*q,ye-.4,ye+.355,0,zl-.76,'gy_white','b')
        Q(b,[(x0,ye-1.6,zl-.75),(x1,ye-1.6,zl-.75),(x1,ye,zl-.75),(x0,ye,zl-.75)],'gy_conc2',(0,0,-1)) if 0 else None
        yw=ye-1.5;q=f(I(5)+.3,xo-.1);Q(b,[(q[0],yw,0),(q[1],yw,0),(q[1],yw,zl-.28),(q[0],yw,zl-.28)],'gy_white',(0,1,0))
        c=f(I(5)+.3,I(6)-1.0);Q(b,[(c[0],yw,zl-.28),(c[1],yw,zl-.28),(c[1],yw,zl+.13),(c[0],yw,zl+.13)],'gy_white',(0,1,0));x=e*(I(5)+.3);Q(b,[(x,yw-.5,zl-.35),(x,yw,zl-.35),(x,yw,zl+.13),(x,yw-.5,zl+.13)],'gy_white',(-e,0,0))
        if LV>0:
            for x in rng(x0,x1,1.15):b.face([(x+.011,ye+.366,zl-.77),(x-.011,ye+.366,zl-.77),(x-.011,ye+.366,zl+.5),(x+.011,ye+.366,zl+.5)],'gy_pj')
            for x in rng(q[0],q[1],1.2):b.face([(x+.011,yw+.006,0),(x-.011,yw+.006,0),(x-.011,yw+.006,zl-.75),(x+.011,yw+.006,zl-.75)],'gy_pj')
        if LV>=0:
            for xs in(22.6,34.9,47.5):
                for i in range(nr):
                    if xs-.6<I(i)+.1:continue
                    z=P-dz*(i+1);y=YN+i*dy;b.box(*f(xs-.6,xs+.6),y+.02,y+.5,z,z+dz/2,'gy_conc','bs')
        if LV>0:rail(b,(e*19.3,YN+.06,P),(e*48.3,YN+.06,P),(.35,.7,1.0),.022,2.4,'gy_conc2');rail(b,(e*(I(nr-1)+.4),ye+.17,zl+.5),(e*47.4,ye+.17,zl+.5),(.42,),.025,2.6,'gy_conc2')
    # glass stair houses near both corners: clear glass (one looks right through them), so only what can be seen is built: pale posts inside, dark joints
    # between the panes, pale beams, the glass roof, inside the parapet round the stair. The green field north of them on the satellite picture is their shadow.
    for e in(-1,1):
        x0,x1=sorted((e*41.2,e*48.4));y0,y1=31.3,37.9;H_=11.7;K=P+.42;ZZ=(K+.06,7.5,9.6,H_-.1)
        if LV>=0:b.box(x0-.15,x1+.15,y0-.15,y1+.15,P,K,'gy_low','b')
        b.box(x0,x1,y0,y1,H_,H_+.05,'gy_gbox2','b');Q(b,[(x0,y0,H_),(x1,y0,H_),(x1,y1,H_),(x0,y1,H_)],'gy_gbox2',(0,0,-1))
        c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        for p,q,l in edges(c):
            with edge(b,p,q):
                n=3 if LV>=0 else 1
                for i in range(n):x=.28+(l-.56)*i/n;bar(b,(x,.28,K),(x,.28,H_),.062 if LV>=0 else .12,'gy_pframe')
                for z in ZZ if LV>=0 else ():bar(b,(.28,.28,z),(l-.28,.28,z),.05 if LV>=0 else .1,'gy_pframe')
                if LV>0:
                    for i in range(4):x=min(max(l*i/3,.02),l-.02);bar(b,(x,.01,K),(x,.01,H_),.016,'gy_gfr')
                    for z in ZZ[1:3]:
                        bar(b,(0,.01,z),(l,.01,z),.016,'gy_finj')
                        for i in range(1,3):bar(b,(l*i/3,.01,z),(l*i/3,.28,z),.03,'gy_steel')
                    for i in range(3):x=l*(i+.5)/3;bar(b,(x,.02,K),(x,.02,H_),.008,'gy_gbox')
        if LV>=0:
            for i in(1,2):
                x=x0+(x1-x0)*i/3;y=y0+(y1-y0)*i/3;bar(b,(x,y0+.28,H_-.1),(x,y1-.28,H_-.1),.05,'gy_pframe');bar(b,(x0+.28,y,H_-.1),(x1-.28,y,H_-.1),.05,'gy_pframe')
            b.box(x0+1.5,x1-1.2,y0+1.2,y0+4.6,K,K+1.15,'gy_ledf','b')
    # LED wall in front of the north doors on a white portal frame with loudspeakers, solved on north_2021.jpg, compared with the pictures of 2025 and 2026
    y=43.6;L0,L1=-8.15,12.35
    for x,h in((-12.45,13.1),(16.65,13.1))+(((L0+.25,12.9),(L1-.25,12.9)) if LV>=0 else ()):b.box(x-.36,x+.36,y-.45,y+.35,P,h,'gy_white','b')
    for a,c in((-12.45,L0+.25),(L1-.25,16.65)):
        for z in(8.62,12.32):b.box(a+.36,c-.36,y-.35,y+.25,z,z+.6,'gy_white','we')
    if LV>=0:
        for x in(-12.45,16.65):b.box(x-.55,x+.55,y-.6,y+.5,P,P+.75,'gy_white','b')
    b.box(L0,L1,y-.55,y+.95,6.45,15.0,'gy_ledf','n');b.face([(L1-.12,y+.955,6.55),(L0+.12,y+.955,6.55),(L0+.12,y+.955,14.9),(L1-.12,y+.955,14.9)],'gy_led');b.face([(L1,y+.95,6.45),(L0,y+.95,6.45),(L0,y+.95,15.0),(L1,y+.95,15.0)],'gy_ledf')
    if LV>=0:
        for i in range(7):x=L0+1.0+(L1-L0-2.0)*i/6;b.box(x-.32,x+.32,y-.2,y+.4,P,6.45,'gy_white','bt')
    if LV>0:
        for z in(11.9,12.85,13.8):b.box(L0-.03,L0,y+.15,y+.75,z,z+.55,'gy_rail','e')
        for x in(-10.3,14.6):
            for i in range(7):b.box(x-.45,x+.45,y-.1+.03*abs(3-i),y+.5+.03*abs(3-i),9.15+.45*i,9.6+.45*i,'gy_spot','')
            b.box(x-.05,x+.05,y,y+.1,12.25,12.4,'gy_spot','bt')
        # square white downpipe over the edge of the terrace, led off to the seats
        b.box(-7.68,-7.42,45.62,45.88,3.05,5.55,'gy_white','');b.box(-7.68,-7.42,45.2,45.62,5.42,5.62,'gy_white','');bar(b,(-7.6,45.75,3.15),(-16.9,45.55,2.98),.09,'gy_white',True)
def gym(s):
    with loc(s,676.9,80.3,2.5) as b:
        terrace(b);ring(b);shells(b);arches(b)
        canopy(b,True)
        with b.at(0,0,0,180):canopy(b,False)
        base(b);south(b);north(b)
        if LV>=0:                                               # seven steel flagpoles in a row on the grass west of the forecourt (bd_s0_x644.jpg; camera solved, feet on one line 2.4 m apart)
            for i in range(7):x,y=-49.35,-59.2-2.38*i;b.lathe([(.16,0),(.16,.16),(.075,.18),(.07,5),(.045,10.3),(.075,10.34),(.075,10.44),(0,10.5)],'gy_steel',10 if LV>0 else 5,x,y)
    if LV>=0:                                                    # low wall under the pergola towards the track (bd_n0_x624.jpg, north_2021.jpg); the pergola itself is in z_sports.extra
        with loc(s,600,115.4,1.5) as b:
            b.box(5.85,24.2,12.38,12.62,0,.5,'gy_white','b')
            for z in(0,):b.box(5.85,24.2,12.3,12.7,.5,.58,'gy_white','')
