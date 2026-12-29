"""奋进 (footballer): blender -b -P blender/sc_fenjin.py -- only=body | only=head,hl,hr,fl,ball | join (no argument = everything). Joints = (px,py,Y): pixel of fenjin_front.jpg (crop 1130x1146+440+0 scaled .9735) and depth Y; camera of the photo (.5,-8.1,1.62), level, f 2710 px, principal point 502,558
(from the ellipse of the round plate, the corners of the block and the 0.5 m name plate). Asset front (-y) = towards the photographer; the block stands turned by 39 degrees, as in the photo."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sc_agf import *
# helpers taken over from sc_graduation.py (photo camera, folds drawn on the photo, split meshes)
CAM=np.array([.5,-8.1,1.62]);FPX=2710.
def pix(P):d=np.asarray(P,np.float32)-A(*CAM);return 502+FPX*d[:,0]/d[:,1],558-FPX*d[:,2]/d[:,1]
def drawn(P,L,w=30.,seed=0):
    """height 0..1 of the folds drawn on the photo (pixels): broad on one side, steep with a furrow at the foot on the other"""
    X,Y=pix(P);o=np.zeros(len(P),np.float32);v=np.zeros(len(P),np.float32)
    for j,l in enumerate(L):
        l=spline([(a,b,0) for a,b in l],7)[:,:2];b=np.full(len(P),1e9,np.float32);S=np.zeros(len(P),np.float32);T=np.zeros(len(P),np.float32);n=len(l)-1
        for i in range(n):
            ex,ey=l[i+1]-l[i];L2=ex*ex+ey*ey;wx,wy=X-l[i,0],Y-l[i,1];t=np.clip((wx*ex+wy*ey)/L2,0,1);dx,dy=wx-ex*t,wy-ey*t;q=dx*dx+dy*dy;k=q<b;b[k]=q[k];S[k]=np.sign(ex*wy-ey*wx)[k];T[k]=(i+t[k])/n
        u=np.sqrt(b)*S*(1 if (j+seed)%2 else -1)/w;tp=sst(0,.22,T)*(1-.55*sst(.6,1,T))*sst(1.0,.97,T);h=np.where(u>0,np.exp(-(u/.42)**2),np.exp(-(u/.95)**2))*tp;o=np.maximum(o,h);v=np.maximum(v,np.exp(-((u-.80)/.32)**2)*tp)
    return o-.55*v*(1-o)
def split(f,lo,hi,h,B_,gap=.022,only=None):
    """main mesh plus one finer mesh for every ball (centre, radius, mesh width); an earlier ball leaves out the later ones, so that a face lies inside a head"""
    def m(P,i):
        d=f(P)
        if i>=0:d=np.maximum(d,ln(P-A(*B_[i][0]))-B_[i][1])
        for c,r,_ in B_[i+1:]:
            if not far(P,c,r+.05):d=np.maximum(d,r-gap-ln(P-A(*c)))
        return d
    o=[(-1,sculpt(lambda P:m(P,-1),lo,hi,h))] if only is None or -1 in only else []
    for i,(c,r,k) in enumerate(B_):
        c=np.asarray(c,float)
        if only is None or i in only:o.append((i,sculpt(lambda P:m(P,i),c-r,c+r,k)))
    return o
def shoe(P,a,toe,up,s=1.08,boot=False,w=1.):
    """low lace-up shoe with a flat sole: a = ankle joint, toe = direction, up = away from the sole"""
    f=unit(toe);u=unit(np.asarray(up,float)-f*(np.asarray(up,float)@f));x=np.cross(f,u);R=np.stack([x,f,u],1).astype(np.float32);q=((P-A(*a))@R)/s;q=q*A(1/w,1,1)
    d=un([limb(q,(0,-.035,-.045),(0,.040,-.046),(.040,.040)),limb(q,(0,.040,-.052),(0,.150,-.060),(.044,.036)),limb(q,(0,-.020,-.01),(0,.075,-.045),(.040,.034)),limb(q,(0,-.012,.04),(0,-.012,-.02),(.040,.042))],.02);d=smax(d,-.078-q[:,2],.006)
    sole=smax(np.minimum(limb(q,(0,-.035,-.074),(0,.040,-.074),(.044,.043)),limb(q,(0,.04,-.074),(0,.150,-.074),(.048,.040))),np.abs(q[:,2]+.076)-.009,.004);d=smin(d,sole,.003)
    if boot:d=smin(d,limb(q,(0,-.012,.0),(0,-.008,.17),(.046,.056)),.02);d=d-.004*np.sin(q[:,2]*110)*sst(-.02,.02,q[:,2])*(q[:,2]<.17)
    return d*s
def merge(L):
    """one mesh out of several with the same density (fewer parts = a far level that keeps its budget)"""
    o=np.cumsum([0]+[len(m.P) for m in L]);M=Mesh(np.concatenate([m.P for m in L]),np.concatenate([m.F+k for m,k in zip(L,o)]));M.C=np.concatenate([m.C for m in L]);return quota(M,sum(m.q for m in L))
def U(px,py,Y):d=np.array([px-502.,FPX,558.-py]);return CAM+d*((Y+8.1)/FPX)
PART=[];SC=1.42
J=dict(nk=(738,258,.11),sl=(796,266,-.10),sr=(654,266,.15),el=(972,212,.02),wl=(918,76,-.12),er=(598,300,.44),wr=(548,322,.20),pl=(546,500,-.13),pr=(492,452,.09),kl=(302,556,-.16),kr=(440,240,-.02),al=(208,728,.02),ar=(140,356,-.06))
J={k:U(*v) for k,v in J.items()};J.update(tf=(-.42,-.82,.38),pf=(-.52,-.68,.52),kfl=(-.55,-.35,.75),kfr=(-.35,-.15,1.),pall=(-.8,-.5,-.1),palr=(.3,.2,.8))
Bd=Body(J,SC,fem=0.,m=1.7,k=.017,arm=1.22,leg=1.26,gx=1.10,gy=1.06,shz=.015)
def fL(P):
    """bare foot on tiptoe: heel lifted to the right, forefoot and five toes flat on the round plate (its top is z .908)"""
    if far(P,U(180,765,0),.40):return ln(P-A(*U(180,765,0)))-.30
    an,hl,mi,ba=U(203,722,.03),U(232,740,.05),U(176,762,.01),U(163,783,-.01);wd=unit((.30,-.95,.0));f=unit((-.95,-.28,0));d=un([limb(P,an,mi,(.064,.060)),limb(P,mi,ba,(.060,.042)),limb(P,hl,ba,(.056,.044)),limb(P,an,hl,(.050,.054)),limb(P,ba-wd*.052,ba+wd*.050,(.044,.034))],.035)
    for x in(-.03,0,.03):d=smin(d,limb(P,an+f*.055+[0,0,.0],ba+wd*x+f*.02+[0,0,.030],(.006,.007)),.02)
    t=None
    for k,(x,l,r) in enumerate(((-.056,.112,.0235),(-.018,.112,.0175),(.012,.102,.0165),(.040,.088,.0155),(.064,.070,.0150))):
        o=ba+wd*x;p1=o+f*l*.55;p1[2]=.908+r*1.75;p2=o+f*l;p2[2]=.908+r*.85;e=smin(limb(P,o,p1,(r*1.25,r)),limb(P,p1,p2,(r,r*.95)),.006);t=e if t is None else smin(t,e,.004)
    return smax(smin(d,t,.016),.900-P[:,2],.004)
TOE=unit(U(46,404,-.10)-U(150,360,-.06));TUP=unit(np.cross(TOE,(0,1.,0)));TUP=TUP*np.sign(TUP[2])
def fR(P):
    """stretched foot of the kicking leg in a thin smooth boot: heel, waist, ball, toe; the sole is a low welt"""
    c=[U(156,362,-.06),U(120,375,-.075),U(82,389,-.09),U(54,400,-.10)];d=chain(P,c,[.074,.062,.069,.052],.03,flat=(TUP,1.34));d=smin(d,limb(P,J['ar'],U(118,362,-.07),(.058,.046)),.05);d=smin(d,ell(P,U(163,366,-.06),(.060,.055,.052)),.03)
    q=[p-TUP*.030 for p in c];so=chain(P,q,[.066,.052,.070,.054],.02,flat=(TUP,3.2));return smin(d,so,.006)
hL=hand(J['wl'],unit(U(868,48,-.16)-J['wl']),(-.35,-.55,-.75),'L',SC*1.18,curl=(72,88,55),spread=.3,thumb=38);hR=hand(J['wr'],unit([-.35,-.25,-.75]),(.75,.1,-.35),'R',SC*.95,curl=(16,20,14),spread=1.6)
HC=U(720.5,185.,.02);HS=1.75;RH=Rz(-45)@Rx(12.5)@Ry(1.);up=RH@np.array([0,0,1.]);fwd=RH@np.array([0,-1.,0]);BC=U(90,310,-.06);BR=52/2710*8.04
# ---- head: pose, scale and place fitted to 13 landmarks of the photo (eyes, nose, mouth corner, chin, ear, corners of the hairline). mm of a life-size head: a = |x|, w forward, z up from the pupils
def warp(q):
    x,w,z=q.T;x=x+.24*np.maximum(x-20,0);w=w+.14*np.minimum(w+10,0);z=z+.36*np.maximum(z-42,0);x=x*(1+.15*np.exp(-((z-2)/16)**2-((x-30)/20)**2)*sst(45,55,w));x=x/(1+.0*sst(-45,-85,z)-.05*sst(45,10,w)*sst(-70,-45,z));z=z+6.5*np.clip(x/24,0,1.25)**2*np.exp(-((z+66)/15)**2);return np.stack([x,w,z],1)
Hd=head(HC,RH,HS,warp=warp)
def hq(P):q=hframe(P,HC,RH,HS);z=q[:,2];return np.stack([np.abs(q[:,0]),q[:,1],np.where(z<0,z/.915,z)],1).astype(np.float32),q[:,0]
RE=np.stack([unit((.72,-.69,0)),unit((.69,.72,0)),(0,0,1.)],1).astype(np.float32)@Ry(-10)   # ear frame: u backwards and outwards, n out of the ear (towards the photographer), v up
HEL=[(-9,0,-2),(-13,0,9),(-12,1.5,19),(-4,2.5,26.5),(6,2.5,26),(13.5,2,18),(15.5,1.5,6),(13,1,-6),(8,.5,-16),(3,0,-24),(-4,-.5,-27),(-9,-1,-21),(-10,-1,-13)]
def ear(q):return (ln((q-A(62,-12,-12))*A(0,1/15.,1/33.))-1)*15
def EAR(q):
    """a standing ear with rim, inner fold, hollow and lobe"""
    r=(q-A(70,-19.5,-10))@RE;u,n,v=r.T;o=limb(r,(1.2,-2.6,12.5),(-2,-2.6,-18),(15.0,9.5),flat=((0,1,0),3.2));o=smin(o,limb(r,(-6,-12,10),(-6,-13,-14),(9,8)),6.);h=chain(r,HEL,[2.2,2.4,2.7,2.9,3.0,3.0,2.8,2.6,2.8,3.8,4.2,3.0,2.4],1.5);d=smin(o,h,2.);d=smax(d,-ell(r,(-3.5,3.5,-1),(8.0,6.8,11.5)),2.);d=smin(d,chain(r,[(1,1,20),(6.5,1.5,12),(8,1.5,2),(4.5,1.2,-9),(-2,1,-14)],[1.6,2.3,2.4,2.2,2.0],1.),2.);return smin(d,ell(r,(-11,1,-4),(3.2,3.2,5)),2.)
def hair(q):
    """signed (mm, >0 inside) area of the close-cropped hair: straight front line, square corners at the temples, sideburns, free ears"""
    a,w,z=q.T;f=np.maximum(z-67-.0010*a*a,np.interp(z,[-22,-6,10,26,40,56,70],[8,17,21,33,47,62,76]).astype(np.float32)-w);return np.minimum(np.minimum(f,z+38+.5*np.maximum(w+40,0)),ear(q))
def beard(q):
    """signed area of the short full beard with moustache; the lips stay free"""
    a,w,z=q.T;s=np.interp(z,[-70,-58,-46,-34,-18,0],[86,76,64,50,34,20]).astype(np.float32)-w;f=np.maximum(np.minimum(s,2-z),-81-z);f=np.maximum(f,np.minimum(np.minimum(8.5-np.abs(z+52+.010*a*a),33-a),(w-60)));f=np.maximum(f,np.minimum(np.minimum(6-np.abs(a-31),-60-z),w-40));lip=(np.sqrt((a/25.)**2+((z+71+.004*a*a)/10.5)**2)-1)*10;return np.minimum(np.minimum(np.minimum(f,lip),z+128),ear(q))
def HEAD(P):
    q,sx=hq(P);a,w,z=q.T;d=Hd(P)/(.001*HS);fr=sst(45,58,w);G=lambda v,s:np.exp(-(v/s)**2)
    d=smin(d,np.minimum(limb(q,(7,88.5,10),(26,89,15.5),(4.8,5.6)),limb(q,(26,89,15.5),(50,64,18),(5.6,2.5))),5.);d=smax(d,-ell(q,(16,95,1),(8,9,8)),7.);d=d+1.0*G(a-4.5,2.0)*sst(5,11,z)*sst(30,21,z)*fr+.3*G(z-34-.004*a*a,2.2)*sst(40,20,a)*fr   # brows drawn together
    e=a-31.3;zl=-6.5+.013*e*e;win=sst(17,9,np.abs(e+1.5))*fr;d=smin(d,ell(q,(30,65.6,0),(17.5,14.4,13.)),6.);d=smin(d,ell(q,(45,60,1),(8,9,7)),6.);d=d+3.4*G(z-zl,1.3)*win+1.3*G(z-8+.018*e*e,1.3)*win-.8*G(z-zl+5.5,2.8)*win+.6*G(z-zl+11.5,2.2)*win   # lowered lids, slit, bag under the eye
    d=smin(d,ell(q,(15,91,-38),(7.0,11,7.6)),5.);d=smax(d,-ell(q,(8.,99,-46),(4.4,8,4.2)),1.5);d=d+1.3*G(np.hypot(a-23,z+36),5.0)*fr
    ac=21+.40*(-32-z);wn=sst(-31,-37,z)*sst(-84,-70,z)*fr;d=d+2.4*G(a-ac,2.2)*wn-3.2*G(a-ac-8,6.)*wn;d=smin(d,ell(q,(43,61,-20),(14,13,10)),12.);d=d+3.*G(np.hypot(a-55,(z+52)*.7),13)*sst(20,40,w)   # fold beside the mouth, cheek bone, hollow cheek
    d=smin(d,limb(q,(0,93.5,-74),(20,84,-78.5),(6.2,4.4)),3.);d=d+2.6*G(z+66.5+.0165*a*a,1.7)*sst(27,21,a)*fr+2.*G(z+84,3.2)*sst(20,10,a)*fr   # full lower lip, mouth turned down
    d=smin(d,ell(q,(0,83,-105),(25,13,14)),10.);d=smin(d,limb(q,(50,8,-58),(20,76,-104),(8,9)),14.)   # square jaw
    gr=np.clip(Noise(5,(7,9,7))(q),-1.4,1.4);h=hair(q);b=beard(q);d=d-sst(-1.2,1.6,h)*(4.2+.6*gr+1.15*np.clip(1.6*Noise(9,(5.5,8,5.5))(q),-1,1))-sst(-6,6,b)*(1.8+.8*gr+1.2*sst(-85,-100,z)*sst(34,18,a))*(1-sst(-1.2,1.6,h));e=EAR(q);d=np.where((np.abs(z+10)<44)&(np.abs(w+8)<34),smax(d,a-61.5+.25*np.maximum(np.abs(z+10)-26,0)*-1,2.),d);d=smin(d,e,2.5);return d*.001*HS
# ---- relief read off the photo (pixels): folds = line, half width px, height mm (side of the steep foot: sign of the width); swellings and hollows = centre, radii px, angle, height mm
FO=[ # chest and flank
 ([(715,285),(740,290),(765,300),(776,312)],5,11),([(700,283),(712,288),(722,294)],4,5),([(638,302),(672,291),(702,285)],8,4),([(770,262),(790,276),(802,265)],5,9),([(795,260),(806,275),(808,292)],5,9),
 ([(598,332),(640,335),(680,350),(700,365),(707,377)],-7,14),([(640,326),(670,331),(700,349),(724,359)],-6,11),([(583,352),(610,343),(650,352),(692,367)],-7,9),([(693,384),(715,387),(742,399)],-7,18),
 ([(710,361),(724,369),(736,379)],-5,13),([(734,364),(748,373),(757,384)],-5,12),([(701,362),(698,380),(690,400),(700,421)],6,9),([(638,392),(655,396),(661,414),(673,426)],-5,11),([(623,399),(640,415),(656,431)],-6,12),
 ([(660,385),(680,390),(690,405),(680,421)],5,9),([(603,383),(630,378),(652,386)],-5,7),([(560,403),(580,390),(602,383)],-5,8),([(624,424),(631,445),(625,467)],6,11),([(645,430),(656,446),(650,467)],6,10),([(645,470),(625,473),(598,481)],5,7),
 ([(700,399),(716,412),(708,430)],5,10),([(666,442),(680,431),(697,428)],-6,8),([(733,345),(750,353),(772,349)],-5,8),([(729,330),(741,345),(735,362)],6,9),([(602,415),(585,428),(570,442)],6,5),([(676,400),(668,412),(655,418)],5,7),([(720,415),(705,432),(688,446)],6,7),
 # shorts, standing leg
 ([(403,488),(412,520),(408,560),(412,583)],5,5),([(424,482),(450,478),(480,489),(500,498)],-5,9),([(456,498),(446,515),(440,537)],6,8),([(470,504),(481,525),(478,547)],6,10),([(478,455),(500,464),(517,470)],-5,11),([(490,470),(510,478),(520,490)],-5,8),([(521,450),(540,455),(557,468)],-5,12),
 ([(540,480),(546,505),(536,530),(530,552)],6,14),([(562,489),(550,500),(548,522)],5,9),([(468,561),(490,550),(517,558)],-6,9),([(458,576),(490,570),(522,576)],-6,8),([(430,540),(450,550),(462,566)],-6,7),([(420,500),(431,520),(425,546)],5,7),([(560,455),(572,475),(566,497)],6,9),([(585,480),(575,505),(560,530)],6,8),([(512,520),(520,535),(512,552)],5,8),
 # shorts, kicking leg
 ([(406,377),(430,372),(456,366),(482,358),(500,341),(520,313)],-5,5),([(438,393),(470,388),(500,372),(519,352),(528,330)],-7,10),([(411,400),(440,409),(470,405),(503,386),(526,371)],-5,5),([(418,421),(445,426),(480,418),(505,405),(534,394)],-7,9),([(430,441),(455,447),(485,442),(516,424)],-6,6),([(470,370),(481,384),(477,401)],5,8),([(499,350),(507,366),(502,384)],5,7),([(425,383),(441,398),(436,415)],5,6),([(488,420),(498,433),(492,446)],5,6),
 # sleeves
 ([(818,231),(831,250),(826,277)],5,12),([(833,231),(850,245),(870,246)],-5,11),([(846,214),(838,235),(846,263)],5,10),([(812,260),(835,263),(858,260),(888,272)],-6,15),([(818,287),(850,279),(872,286)],-5,11),([(838,301),(860,295),(887,281)],-5,9),([(773,300),(792,306),(817,294)],-6,13),([(768,316),(790,326),(812,315)],-6,11),([(800,331),(830,311),(862,304)],-5,9),([(824,250),(845,270),(840,292)],5,9),([(866,212),(874,232),(868,250)],5,8),([(878,206),(889,240),(890,284)],5,8),
 ([(607,243),(625,262),(632,287)],6,11),([(642,231),(622,248),(605,268)],6,9),([(598,262),(612,280),(619,303)],5,9),([(657,244),(641,268),(626,287)],-6,9),([(658,250),(676,256),(692,264)],-5,6),
 # bare thigh and knee
 ([(350,521),(375,514),(399,510)],-6,6),([(398,248),(420,246),(445,250)],-6,5),([(452,300),(462,320),(455,350)],6,5)]
DO=[((549,424),(12,10),0,-12),((506,336),(13,17),-30,7),((474,420),(20,9),-18,8),((428,399),(10,11),0,-7),((512,392),(12,7),-25,6),((446,384),(16,6),-8,6),((702,300),(42,27),24,46),((690,338),(34,8),24,-14),((628,303),(25,15),-28,20),((640,326),(26,6),10,-9),((606,360),(38,20),-12,8),((612,442),(36,30),0,11),((785,250),(27,23),-20,8),((662,370),(12,7),-10,9),((503,524),(13,6),-5,8),((720,372),(9,5),25,7),((680,378),(8,5),0,6),
 ((767,276),(17,13),25,-38),((748,318),(13,18),20,-12),((500,505),(15,9),20,-24),((534,464),(14,6),15,-15),((712,397),(16,4),18,-12),((500,384),(17,5),-22,-13),((455,407),(20,5),-4,-12),((420,424),(10,7),20,-10),((875,275),(11,6),15,-14),((822,266),(8,9),0,-12),((640,398),(7,5),0,-9),((436,300),(16,24),10,-10)]
def relief(M,on):
    """push the drawn folds into the dense mesh along its normals; the folds run on round the body, the swellings stay on the photographer's side. on = 0..1 per point; returns the height in mm"""
    P=M.P.astype(np.float32);X,Y=pix(P);n=Noise(61,.13);bk=sst(-.05,-.45,-(M.N[:,1]));X=X+bk*14*n(P);Y=Y+bk*14*Noise(62,.13)(P);h=np.zeros(len(P));v=np.zeros(len(P));I=np.where(on>.01)[0];X=X[I];Y=Y[I]
    for l,w,am in FO:
        l=spline([(a,b,0) for a,b in l],9)[:,:2];sg=np.sign(w);w=abs(w)*1.25;k=np.where((X>l[:,0].min()-3*w)&(X<l[:,0].max()+3*w)&(Y>l[:,1].min()-3*w)&(Y<l[:,1].max()+3*w))[0]
        if not len(k):continue
        x,y=X[k],Y[k];b=np.full(len(k),1e9);S=np.zeros(len(k));T=np.zeros(len(k));m=len(l)-1
        for i in range(m):ex,ey=l[i+1]-l[i];wx,wy=x-l[i,0],y-l[i,1];t=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey),0,1);dx,dy=wx-ex*t,wy-ey*t;q=dx*dx+dy*dy;c=q<b;b[c]=q[c];S[c]=np.sign(ex*wy-ey*wx)[c];T[c]=(i+t[c])/m
        u=np.sqrt(b)*S*-sg/w;tp=sst(0,.16,T)*sst(1.,.80,T);r=np.where(u>0,np.exp(-(u/.30)**2),.45*np.exp(-(u/.7)**2)+.55*np.clip(1+u/2.6,0,1)**1.4)*tp*am;f=np.exp(-((u-.72)/.30)**2)*tp*am*.95;j=I[k];h[j]=np.maximum(h[j],r);v[j]=np.maximum(v[j],f)
    o=h-v*(1-np.clip(h/12,0,1));fr=(1-bk)
    for (x,y),(rx,ry),an,am in DO:c,q=math.cos(rad(an)),math.sin(rad(an));dx,dy=X-x,Y-y;r=np.hypot((dx*c+dy*q)/rx,(dy*c-dx*q)/ry);o[I]+=am*np.exp(-(r**2.6)*.9)*fr[I]
    o=o*on*(1.45-.75*bk);M.disp(M.lap(o,1)*.001);return o
def hem(P,a,b,sg=1):
    """metres beyond a hem line drawn on the photo"""
    X,Y=pix(P);d=unit((b[0]-a[0],b[1]-a[1],0));return sg*((X-a[0])*d[1]-(Y-a[1])*d[0])*.00299
HEM=dict(Hl=((400,484),(407,584),-1),Hr=((408,380),(516,322),1),Ul=((868,200),(893,290),1),Ur=((598,258),(616,316),-1))
def cloth(P):
    """loose shorts and sleeves over the body; the shirt lies on the skin"""
    s=SC;d=None;out=[]
    for c in 'lr':
        h=Bd.seg['H'+c];a,b=h.a,h.b;u=unit(b-a);L=np.linalg.norm(b-a);e=a+u*L*.62
        if not far(P,(a+e)/2,.60):q=smin(limb(P,a-u*.03,e+u*.10,np.array((.128*s,.116*s,.098*s))*(1.08 if c=='r' else 1.)),limb(P,Bd.pm,a+u*.10,(.115*s,.10*s)),.05);e=hem(P,*HEM['H'+c])-.010*np.sin(P@A(23,31,19));out.append(smax(q+.045*sst(-.11,.0,e),e,.006))
        g=Bd.seg['U'+c];a,b=g.a,g.b;u=unit(b-a);L=np.linalg.norm(b-a);e=a+u*L*.62
        if not far(P,(a+e)/2,.46):
            q=limb(P,a+u*.01,e+u*.10,(.078*s,.076*s,.062*s))
            if c=='l':q=smin(q,limb(P,U(778,303,-.06),U(888,268,-.05),(.070,.052)),.04)
            e=hem(P,*HEM['U'+c])-.014*np.sin(P@A(27,23,31)*1.3);out.append(smax(q+.018*sst(-.08,.0,e),e,.005))
    return np.minimum.reduce(out) if out else np.full(len(P),.3,np.float32)
def region(P):
    """1 where cloth lies: trunk, shorts, half sleeves"""
    r=np.ones(len(P),np.float32)
    for k in('Hl','Hr','Ul','Ur'):
        g=Bd.seg[k];z=np.clip(((P-A(*g.a))@g.R[:,2])/np.linalg.norm(g.b-g.a),0,1.6);o=ln(P-A(*g.a)-z[:,None]*A(*(g.b-g.a)));r=np.minimum(r,1-sst(-.004,.010,hem(P,*HEM[k]))*(o<.30)*(z>.2))
    return r*(1-sst(.0,.03,(P-A(*J['nk']))@A(*unit(J['nk']-Bd.pm))-.02)*(ln(P-A(*J['nk']))<.17))
def fig(P):
    lo,hi=P.min(0),P.max(0);d=Bd.field(P);d=smin(d,limb(P,J['nk']-up*.02,HC-up*.10-fwd*.045,(.105,.104,.104)),.05)
    if not far(P,J['sr'],.4):d=smin(d,ell(P,J['sr']+[-.01,-.02,.0],(.125,.120,.118)),.05)
    for sg in(-1,1):
        x=RH[:,0]*sg;d=smin(d,limb(P,HC-up*.06-fwd*.045+x*.10,J['nk']+fwd*.05+x*.02-up*.04,(.022,.018)),.02)
    d=smin(d,limb(P,U(733,346,.05),U(645,443,.03),(.105,.105)),.06);d=smin(d,limb(P,U(630,447,.02),U(552,509,-.02),(.105,.120)),.05)   # flank
    m=np.abs(d)<.13
    if m.any():q=P[m];d[m]=smin(d[m],cloth(q),.016)-.0045*region(q)
    if not far(P,HC,.36):d=smax(d,-limb(P,U(688,262,-.20),U(742,246,-.17),(.105,.085)),.05);d=smin(d,HEAD(P),.014)   # room for the chin
    if not far(P,J['al'],.42):d=smin(d,fL(P),.022)
    if not far(P,J['ar'],.42):d=smin(d,fR(P),.018)
    if not far(P,J['wl'],.40):d=smin(d,hL(P),.012)
    if not far(P,J['wr'],.40):d=smin(smin(d,hR(P),.012),chain(P,[U(556,322,.19),U(541,313,.13),U(519,313,.09)],[.022,.017,.012],.01),.02)
    if not far(P,BC,.3):
        r=P-A(*BC);l=ln(r);g=(1+5**.5)/2;V0=np.array([(a*s,b*t,0) for a,b in((1,g),) for s in(-1,1) for t in(-1,1)]);V0=np.concatenate([V0,V0[:,[2,0,1]],V0[:,[1,2,0]]]);V0/=np.linalg.norm(V0[0]);D=np.sort(-(r/np.maximum(l,1e-4)[:,None])@(V0@Rx(17)).T.astype(np.float32),1)   # 12 pentagon centres: seams between and around them
        e1=np.abs(np.degrees(np.arccos(np.clip(-D[:,0],-1,1)))-20.5);e2=np.where(-D[:,0]<math.cos(rad(20.5)),np.degrees(np.abs(D[:,0]-D[:,1])),9);d=smin(d,l-BR+.0028*np.exp(-(np.minimum(e1,e2)/1.3)**2),.010)
    return d
def paint(M,seed,cl=None):
    """weathered bronze of the photo: grey-lilac brown, pale bloom on everything that looks up, purple-brown undersides, green in patches"""
    M.paint('7a756d',cav=1.,edge=.6,var=.14,dark='241a18',cs=(.005,.014,.035),streak=.30,seed=seed);a=Noise(seed+5,(.22,.22,.30))(M.P)*.7+Noise(seed+6,.05)(M.P)*.35;c=Noise(seed+8,.020)(M.P)+np.random.default_rng(seed).normal(size=len(M.P))*.15;e=Noise(seed+9,.19)(M.P)+.4*c;X,_=pix(M.P);lg=sst(600,430,X)
    M.tone('79a08f',np.clip(a+.35*c-.05+.45*lg,0,1)*.60);u=M.N@unit((-.45,-.35,.82));M.tone('ccd4c9',np.clip(u-.15,0,1)*.64*np.clip(.72+a*.45+.35*c,0,1));M.tone('6b4f47',np.clip(e-.55,0,1)*.30);_,Y=pix(M.P);M.tone('57443a',np.clip(sst(340,250,X)*sst(520,600,Y)*(.62+.35*e),0,.8));M.tone('46312b',np.clip(-u*1.4+.08+.12*c,0,.88))
# chocolate brown patches where the rain does not wash the bronze: centre, radii (pixels), angle, strength
DK=[((786,249),(27,17),-15,.62),((767,276),(18,14),25,.58),((697,322),(36,13),22,.72),((749,318),(15,20),15,.65),((905,216),(24,13),-15,.60),((434,304),(17,24),10,.62),((350,282),(17,12),-25,.55),((360,570),(62,17),-4,.60),((288,572),(22,22),0,.50),((500,506),(18,10),20,.6),((612,500),(34,14),-25,.55),((660,470),(26,12),-40,.5),((460,455),(34,9),10,.5),((800,330),(40,9),-22,.5),((160,368),(34,10),-20,.55),((235,322),(60,9),-22,.45)]
def patches(M,w=1.):
    X,Y=pix(M.P);n=Noise(71,.05)(M.P)*.22+Noise(72,.018)(M.P)*.16;o=np.zeros(len(X))
    for (x,y),(rx,ry),an,am in DK:c,q=math.cos(rad(an)),math.sin(rad(an));dx,dy=X-x,Y-y;o=np.maximum(o,am*sst(1.35,.55,np.hypot((dx*c+dy*q)/rx,(dy*c-dx*q)/ry)+n))
    M.tone('4c352e',w*o*(1-.35*sst(.0,.4,M.N[:,1])))
NAMES=['body','head','hl','hr','fl','ball'];QU=[26800,10700,1400,1200,1800,2300]
import tempfile;CACHE=(os.environ.get('SC_OUT') or tempfile.gettempdir())+'/fenjin_'
def cached(names):
    for k in names:
        z=np.load(CACHE+k+'.npz');M=Mesh(z['P'],z['F']);M.C=z['C'];PART.append(quota(M,QU[NAMES.index(k)]))
        if 'keep' in z:M.keep=z['keep']
def figure(only=None):
    bl=[(HC-up*.040+fwd*.030,.258,.0025),(J['wl']+unit(U(868,48,-.16)-J['wl'])*.09,.150,.0036),(J['wr']+unit([-.35,-.25,-.75])*.13,.165,.0036),(U(188,757,.01),.215,.0036),((BC+J['ar'])/2-[0,0,.02],.300,.0040)]
    P=np.array(list(v for k,v in J.items() if k[0] in'nsewpka' and k[:2] not in('pa','pf','kf')));Ms=split(fig,P.min(0)-.26,P.max(0)+.26,.0047,bl,only=only and [NAMES.index(k)-1 for k in only if k in NAMES])
    for i,M in Ms:
        i+=1;pf=M.P.astype(np.float32)
        if i==0:
            bite(M,.030,.35,lim=.006,mask=np.prod([sst(r,r+.07,ln(M.P-np.asarray(c))) for c,r,_ in bl],0));on=M.lap(region(pf),2);X,_=pix(pf);on=np.maximum(on,.8*(X<470));hh=relief(M,on);M.smooth(1)
        elif i!=2 and i!=3:relief(M,region(pf)*sst(.012,.03,HEAD(pf)) if i==1 else np.maximum(M.lap(region(pf),2),.8*(pix(pf)[0]<470)))
        M.disp((.0007 if i==0 else .0014)*np.clip(Noise(31,.05)(M.P)*.6+Noise(32,.022)(M.P)*.5,-1.2,1.2)*(1. if i!=1 else .30))
        if i!=1:n=Noise(33,.040)(M.P)*.6+Noise(34,.018)(M.P)*.45;M.disp(M.lap((.0013 if i==0 else .0022 if i==4 else .0011)*np.sign(n)*np.clip(np.abs(n),0,1.2)**.6,1)*(1. if i in(0,4,5) else .4)*(np.where(np.abs(ln(M.P-BC)-BR)<.02,.25,1) if i==5 else 1))   # dabs of clay
        for j,(c,r,_) in enumerate(bl):
            dd=ln(M.P-np.asarray(c))
            if j+1==i:M.disp(-.0035*sst(r-.022,r-.002,dd))
            elif j+1>i:M.disp(-.0035*sst(r-.002,r-.022,dd)*(dd>r-.05))
        paint(M,3)
        if i==0:M.tone('33251f',np.clip(-hh/11,0,.82));M.tone('b9cdbd',np.clip(hh/18-.10,0,.55));M.keep=np.clip(.05+.75*on*(M.N[:,1]<.2),0,1)
        hd=HEAD(pf) if i==1 else 1.;patches(M,sst(.004,.02,hd))
        if i==1:
            q,_=hq(pf);n=(ln(M.P-HC)<.30)*sst(.014,.004,hd);h=sst(-1,2,hair(q))*n;b=sst(-3,4,beard(q))*n*(1-h);k=Noise(41,.012)(M.P);M.tone('54473f',h*np.clip(.22+.30*k,0,1));M.tone('54463f',b*np.clip(.26+.28*k,0,.7));er=(ear(q)<8)*(q[:,0]>52)*n;M.keep=np.clip(np.maximum(sst(40,62,q[:,1])*sst(75,50,q[:,2])*n,er)+.30*n+.25*h,0,1)*.75;M.tone('bcc8bd',(1-h)*(1-b)*n*np.clip(.30+.2*k,0,.5)*(q[:,1]>30)*sst(-.1,.4,M.N@unit((-.45,-.35,.82))));z_=lambda c,r:np.exp(-(ln((q-A(*c))/A(*r)))**2);M.tone('4a352f',np.clip((z_((56,48,40),(14,18,16))+.8*z_((60,28,-6),(14,17,24)))*(.95+.25*k),0,.85)*(1-er)*n);M.smooth(2)
        M.q=QU[i];np.savez(CACHE+NAMES[i]+'.npz',P=M.P,F=M.F,C=M.C,q=M.q,**({'keep':M.keep} if hasattr(M,'keep') else {}))
BLK=('688a7c','7fb09c','3f443e','665844')
def base():
    import a_monuments as MO
    MO.L=1;c,s=math.cos(rad(39.3)),math.sin(rad(39.3));R=np.array([[c,-s,0],[s,c,0],[0,0,1.]]);W,D,z0,z1=.65,.80,.08,.79
    def sheet(o,u,v,nu,nv):
        o,u,v=(R@np.asarray(k,float) for k in(o,u,v));g=np.linspace(0,1,nu+1)[:,None,None]*u+np.linspace(0,1,nv+1)[None,:,None]*v+o;M=grid(g);k=nv+1;I=np.arange((nu+1)*k).reshape(nu+1,k);A_,B_,C_,D_=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:];od=(np.add.outer(np.arange(nu),np.arange(nv))%2)[...,None];M=Mesh(M.P,np.concatenate([np.where(od,np.stack([A_,B_,C_],-1),np.stack([A_,B_,D_],-1)).reshape(-1,3),np.concatenate([np.where(od,np.stack([A_,C_,D_],-1),np.stack([B_,C_,D_],-1)).reshape(-1,3)])]));return Mesh(M.P,M.F[:,::-1]) if M.N.mean(0)@np.cross(u,v)<0 else M
    h=z1-z0;L=[sheet((-W,-D,z0),(2*W,0,0),(0,0,h),44,10),sheet((W,-D,z0),(0,2*D,0),(0,0,h),54,10),sheet((W,D,z0),(-2*W,0,0),(0,0,h),44,10),sheet((-W,D,z0),(0,-2*D,0),(0,0,h),54,10),sheet((-W,-D,z1),(2*W,0,0),(0,2*D,0),10,12)]
    n=64;t=np.linspace(0,2*math.pi,n+1);rr=.635
    for a,b in(((rr,z1),(rr,.898)),((rr,.898),(rr-.010,.908))):X=np.array([[(k[0]*math.cos(q),k[0]*math.sin(q),k[1]) for k in(a,b)] for q in t]);M=grid(X);L.append(Mesh(M.P,M.F[:,::-1]) if np.einsum('ij,ij->i',M.N,M.P*[1,1,0]).mean()<0 else M)
    X=np.array([[(k*math.cos(q),k*math.sin(q),.908) for k in(rr-.010,.42,.2,.002)] for q in t]);M=grid(X);L.append(Mesh(M.P,M.F[:,::-1]) if M.N[:,2].mean()<0 else M)
    for i,M in enumerate(L):
        p=M.P;rn=np.random.default_rng(i).normal(size=(3,len(p)));f=Noise(3,(.6,.6,.5))(p)*.22+Noise(4,(.08,.08,.35))(p)*.20+rn[0]*.52;g=Noise(5,(.09,.09,1.2))(p)*.4+Noise(6,.3)(p)*.6+rn[1]*.35
        M.C=np.tile(lin(BLK[0]),(len(p),1));M.tone(BLK[1],np.clip(f*.7,0,.75));M.tone(BLK[2],np.clip(-f*.5-.05,0,.5));M.tone(BLK[3],np.clip(g*.6-.55,0,.35));M.tone('39403a',np.clip(rn[2]-1.0,0,1)*.55)
        if i in(4,7):M.tone('5c6668',np.full(len(p),.80))
        elif i<4:
            q=(p@R);ed=np.minimum(W-np.abs(q[:,0]) if i in(0,2) else D-np.abs(q[:,1]),1);M.tone('3b332a',np.clip(1-(p[:,2]-z0)/.06,0,1)*.65+np.clip(1-(z1-p[:,2])/.035,0,1)*.35);M.tone('4d4335',np.clip(1-ed/.035,0,1)*.55)
        PART.append(quota(M,len(M.F)+3))
    b=B('low');q=[(x,y) for x,y,_ in ((R@np.array([x,y,0])) for x,y in((-W-.24,-D-.24),(W+.24,-D-.24),(W+.24,D+.24),(-W-.24,D+.24)))];b.prism(q,0,z0,'bk',True,True);PART.append(Hard(b,dict(bk='2b2a2b'),.3))
    PART.append(nameplate(1.72,-.75,-2,[('奋进',-.050,.40,.026,'hei'),(MO.W_(7),-.050,.56,.017,'hei'),(MO.W_(9),-.050,.68,.017,'hei')]))
if __name__=='__main__':
    # one part after the other (each under a minute), then join:  only=body  only=head  only=hl,hr,fl,ball  join    (no argument = everything);  join=head,ball -> trial file zz_fen
    ar=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];g=lambda k:next((a[len(k)+1:].split(',') for a in ar if a.startswith(k+'=')),None);on=g('only');jo=g('join')
    if not any(a.startswith('join') for a in ar):figure(on)
    if on is None:
        cached(jo and [k for k in jo if k in NAMES] or NAMES)
        if jo is None or 'base' in jo:base()
        S=[m for m in PART if isinstance(m,Mesh)];k=6 if jo is None else 99;PART=S[:k]+([merge(S[k:])] if S[k:] else [])+[m for m in PART if not isinstance(m,Mesh)]
        if jo:import sckit;sckit.DIR=CACHE[:-7]
        save('zz_fen' if jo else 'mon_fenjin',PART,near_(PART),900,ao=.55,ao_r=.25)
