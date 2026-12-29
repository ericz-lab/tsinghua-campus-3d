"""吴晗像, 近春园, north of 晗亭 (张得蒂, unveiled 27 April 1986): light warm-grey granite in two stones, the figure grows out of the rough block.  blender -b -P blender/sc_wuhan.py [-- head|hands|mid]   (SC_OUT=folder/ writes elsewhere; the full run takes 70-100 s)
Measured: two photos solved together (29 points, 1-2 px); CAMS = those cameras in the frame of the statue (z=0 = ground, y=-.5 = front face of the block). Back: no photo, kept plain. See research/sc_confucius_wuhan.md"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import json
import sckit as SK
_red=SK.reduce_;SCALE=((0,.9,1.35,1.5,1.75,2.1,2.25,3.),(.80,.85,1.05,1.35,1.35,1.2,2.9,2.9))
def lens(P,F,n,keep=None):
    """reduce a copy that is blown up where detail counts (hands, head), then go back to the real place: more triangles there"""
    if n<4000:return _red(P,F,n)
    z=P[:,2];g=np.linspace(-.1,3.,600);s_=np.interp(g,*SCALE);I=np.r_[0,np.cumsum((s_[1:]+s_[:-1])/2*np.diff(g))];Q=np.c_[P[:,:2]*np.interp(z,*SCALE)[:,None],np.interp(z,g,I)]
    p,f=_red(Q,F,n);t=BVHTree.FromPolygons(Q.tolist(),F.tolist());o=np.empty_like(p)
    for i,q in enumerate(p):
        h,_,j,_=t.find_nearest(V(q));a,b,c=Q[F[j]];h=np.array(h);nn=np.cross(b-a,c-a);A2=max(nn@nn,1e-20);u=np.cross(c-b,h-b)@nn/A2;v=np.cross(a-c,h-c)@nn/A2;o[i]=np.array([u,v,1-u-v])@P[F[j]]
    return o,f
SK.reduce_=lens
ip=lambda z,zs,vs:np.interp(z,zs,vs).astype(np.float32)
_g=np.linspace(-1,4,1001)
def ips(z,zs,vs,w=.045):k=np.exp(-(np.arange(-40,41)*.005/w)**2);return np.interp(z,_g,np.convolve(np.pad(np.interp(_g,zs,vs),40,'edge'),k/k.sum(),'valid')).astype(np.float32)
CAMS=json.loads('''{"F":[[[0.99405,-0.10545,-0.02734],[-0.03016,-0.02529,-0.99923],[0.10467,0.9941,-0.02832]],[-0.4986,-5.3182,1.5],3378.0],"G":[[[0.93756,0.34779,0.00505],[0.02722,-0.0589,-0.99789],[-0.34676,0.93572,-0.06469]],[1.0001,-3.0407,1.6305],801.5]}''')
PP=dict(F=(1512,2016),G=(340.5,454))
def cam(M,v,pts):
    """drop a drawing made in photo v (its own pixels) onto the surface"""
    R,C,f=CAMS[v];R=np.array(R);o=[]
    for x,y in pts:
        d=R.T@np.array([(x-PP[v][0])/f,(y-PP[v][1])/f,1.]);h=M.tree().ray_cast(V(C),V(d/np.linalg.norm(d)))
        if h[0] is not None:o.append(tuple(h[0]))
    o=np.array(o).reshape(-1,3)
    for _ in range(3):
        if len(o)>4:o[1:-1]=(o[:-2]+2*o[1:-1]+o[2:])/4
    return o
def patch(P,d,v,poly,t,k=.012,k2=.006):
    """a layer of cloth t thick lying on the surface d, its outline drawn in photo v"""
    R,C,f=CAMS[v];q=(P-A(*C))@np.array(R,np.float32).T;w=np.maximum(q[:,2],.5);e=smax(d-t,poly2(q[:,0]/w*f+PP[v][0],q[:,1]/w*f+PP[v][1],spline(poly,40,True))*w/f,k);e=smax(e,P[:,1]-.22,.02);return e if k2 is None else smin(d,e,k2)
def onY(v,x,y,Y):R,C,f=CAMS[v];d=np.array(R).T@np.array([(x-PP[v][0])/f,(y-PP[v][1])/f,1.]);return np.array(C)+d*((Y-C[1])/d[1])
# ---------------------------------------------------------------- head
# frame fitted to 17 points of both photos (eyes, nose, mouth, chin, brows, ears; errors 1-4 cm, mostly under 2): x own left, w forward, z up, millimetres of a life-size head
HS=2.13;HR=Rz(22.5)@Ry(-7.5)@Rx(1);HC=tuple(np.array((-.100,.276,2.469))+HR@np.array([.002,.010,.002])*2.13)
# the big masses: horizontal sections of head and face at height z: half width, front, widest place, back (forward = +), exponent of the front half
SEC=np.array([(-125,30,70,8,-30,1.9),(-108,38,77,8,-34,1.9),(-95,49,84,4,-40,1.85),(-80,60,86,0,-48,1.8),(-62,67,88,-4,-64,1.8),(-42,69,89,-5,-88,1.95),(-20,69,89,-5,-106,2.2),(0,68,90,-4,-112,2.25),(18,68,96,-6,-115,2.25),(32,68,97,-8,-116,2.25),(55,67,91,-10,-115,2.2),(75,64,78,-12,-112,2.1),(95,59,62,-14,-106,2.),(130,55,48,-16,-94,2.)],float)
def skew(q):
    """his left half is a little broader than his right cheek (both outlines)"""
    x,w,z=q.T;return x/np.where(x>0,1+.08*sst(0,25,x),1-.06*sst(-20,-45,z)*sst(0,-25,x)),w,z
def mass(q):
    x,w,z=skew(q);hw,wf,w0,wb,n=[ips(z*.01+1.5,SEC[:,0]*.01+1.5,SEC[:,i]*.01,.07)*100 for i in range(1,6)];u=w-w0;D=np.where(u>0,wf-w0,w0-wb);n=np.where(u>0,n,2.1);r=((np.abs(x)/hw)**n+(np.abs(u)/D)**n)**(1/n);l=np.hypot(x,u);d=np.where(r>.3,l*(1-1/np.maximum(r,.3)),-l*2.3)*.86
    d=smax(d,ell(np.stack([x,w,np.maximum(z,22)],1),(0,-24,22),(82,114,TOP)),16);return smax(d,-(z+105-np.maximum(74-w,0)*.12-.0025*x*x),22)      # vault above, rounded underside of the chin
TOP=90
LENS=spline([(9,7),(12,13),(21,17.5),(34,19),(49,15),(58,7),(58.5,-3),(51,-12),(36,-17),(21,-15.5),(12,-8)],36,True)
HAIR=((-180,-174,-170,-160,-150,-120,-90,-60,-32,-20,-12,-6,0,10,20,33,42,52,62,75,90,105,120,133,146,155,162,171,180),(64,66,78,100,112,116,119,116,114,110,80,66,62,64,68,70,62,54,47,42.5,43.5,46,50,54,59,64,63,64,64))   # the hairline: polar angle and angle off the face axis, cast from both photos
def hedge(q):
    """signed distance (mm) to the hairline, negative in the hair"""
    x,w,z=q.T;z=z-30;return (np.interp(np.degrees(np.arctan2(z,x)),*HAIR)-np.degrees(np.arctan2(np.hypot(x,z),w)))*1.6
kearR,kearL=[head(HC,HR,HS,lambda q,o=o:np.stack([q[:,0]-o,q[:,1]-EAR[0],q[:,2]-EAR[1]],1)) for o in(-5.,6.)]
EAR=(4,-6)
MZ=lambda a:-62.6+.0020*a*a-.9*np.exp(-(a/5.)**2)                               # the closed line of the mouth: nearly level, corners a little lifted
MW=26.
def mouth(x,z):
    """front surface (w) of the lower face round the closed mouth: philtrum, cupid's bow, full lower lip, hollow under it"""
    a=np.abs(x);G=lambda v,s_:np.exp(-(v/s_)**2);zm=MZ(a);u=np.clip(a/MW,0,1)
    w=ips(z*.01+1.5,np.array((-100,-92,-86,-78,-70,-62,-54,-47,-40))*.01+1.5,np.array((87.5,90.2,89.8,87.4,89.2,90.6,91.2,90.4,89.6))*.01,.025)*100-ip(z,(-92,-80,-64,-54,-44),(.0070,.0090,.0135,.0115,.0085))*a*a
    w=w-1.3*G(x,3.2)*sst(-41,-45,z)*sst(-56,-52,z)+.5*G(a-6.5,2.6)*sst(-41,-46,z)*sst(-58,-54,z)
    hu=np.maximum(9.0*(1-u**2.1)-1.7*G(x,3.4),.4);t=(z-zm)/hu;up=np.where(t<.3,1-((.3-np.clip(t,0,.3))/.3)**2*.75,1-.12*np.clip(t-.3,0,.6)/.6-.88*sst(.84,1.14,t)-.10*np.exp(-((t-1.17)/.14)**2));w=w+np.where(z>=zm,up*4.3*(1-u**2.6)*sst(1.6,1.2,t),0)
    hl=np.maximum(11.4*(1-np.clip(a/23.5,0,1)**2.4),.4);t=(zm-z)/hl;lo=np.where(t<.42,1-((.42-np.clip(t,0,.42))/.42)**2*.80,1-.40*np.clip(t-.42,0,.5)/.5-.60*sst(.85,1.18,t));w=w+np.where(z<zm,lo*5.0*(1-np.clip(a/24.5,0,1)**2.6),0)
    w=w-1.9*G(z-zm,1.25)*sst(MW+2,MW-5,a)-1.5*G(np.hypot(a-MW-.5,(z-zm)*1.1),4.2)            # the line, the small hollows at its ends
    return w-1.9*G(z+79.8,3.8)*sst(20,5,a)
def fhead(P,hair=True):
    """millimetres of a life-size head throughout"""
    q=hframe(P,HC,HR,HS);x,w,z=q.T;a=np.abs(x);s=np.stack([a,w,z],1).astype(np.float32);E=lambda c,r,R=None:ell(s,c,r,R);C=lambda pts,rs,kk=4.:chain(s,pts,rs,kk)
    d=mass(q)
    d=smin(d,E((31,59,-40),(27,25,24)),22);d=smin(d,E((26,34,-72),(32,32,25)),22);d=smin(d,E((0,73,-62),(33,20,20)),16);d=smin(d,E((0,72.5,-90),(20,17,14)),14);d=smin(d,E((0,44,-98),(29,32,15)),16)      # full cheeks and jowls, muzzle, chin, the roll under it
    d0=d
    k_=sst(45,24,a)*sst(-93,-80,z-.65*np.maximum(a-14,0))*sst(-34,-46,z)*sst(45,60,w);d=d+k_*((mouth(x,z)-w)*-.80-d)
    # nose: short, round tip set high, moderate wings
    n=smin(C([(0,81.5,10),(0,90.0,-8),(0,94.5,-21)],[9.0,9.2,9.6]),E((0,98.4,-26.),(10.6,11,9.8)),10);n=smin(n,E((12.8,89.5,-32.3),(7.1,11,7.2)),4.5);n=smin(n,E((0,95,-36.5),(7.5,10.5,5.5)),6);n=smax(n,-E((7.8,100,-43.),(3.4,5.8,3.4)),2.5);d=smin(d,n,5)
    # brows: short thick blocks right on the rims; a knot between them
    d=smin(d,C([(9,88,14),(22,89.5,18),(38,85,19.5),(53,72,16)],[5.4,5.9,6.0,4.8]),16);d=smin(d,E((0,84,20),(12,12,13)),14)
    d1=d
    # shallow sockets inside the frames, narrow eyes with heavy upper lids
    l2=poly2(a,z,LENS);fl=90.3-.0085*np.maximum(a-14,0)**2;d=smax(d,-smax(l2+2,fl-w,3),2.5)
    d=smin(d,E((15.8,82,3.5),(7.6,11,11)),4)      # filled beside the nose
    u=(a-33.5)/15.;ball=E((33.5,70.4,-4.5),(19,19,15));up=smax(ball-2.5,(2.9-4.4*u*u-z)*.95,1.2);lo=smax(ball-2.1,(z+7.4-3.6*u*u)*.95,1.4);iris=1.1-.6*sst(5.0,3.2,np.hypot(a-32.5,z+2.0));d=smin(d,smin(np.minimum(ball+iris,up),lo,1.),3)
    d=smin(d,E((34,69.5,-18),(15,11,4.5)),8)                                       # slight bags
    # spectacles: a low ridge round each eye (thick above, faint below), bridge, broad flat side piece
    th=ip(z,(-14,-6,2,12),(.85,.9,1.3,1.0));wd=ip(z,(-14,0,12),(1.1,1.2,1.6));d=d+.6*np.exp(-((l2-5.4)/1.5)**2)*sst(2,8,z)*sst(14,20,w);d=smin(d,smax(smax(d1-th,np.abs(l2-1.)-wd,1.),20-w,2),.8)
    d=smin(d,smax(smax(d1-2.0,np.abs(z-(7.5-.035*a*a))-1.7,1.),a-12,1.),2.4)
    d=smin(d,smax(smax(d0-5.5,np.abs(z-ip(w,(-20,0,45,66),(10.5,10,6,1)))-ip(w,(35,62),(6.6,9.5)),2.5),smax(w-68,-6-w,2),2),2.)
    d=smin(d,smax(smax(np.abs(a-57)-6,np.abs(z-2)-8.5,3),np.abs(w-62)-9.5,3),2)      # the square end pieces of the frame
    d=smin(d,ell(q,(66,-12,-14),(11,13,24)),4);d=smin(d,ell(q,(-65,-14,-14),(10,11,22)),4)
    for sg,kr in((-1,kearR),(1,kearL)):d=smin(d,smax(smax(kr(P)/(.001*HS),ell(s,(80+sg*4,-8,-18),(20,30,40)),2),-sg*x,1),2.5)
    if hair:
        e=hedge(q);tl=sst(32,42,x);t=(1-tl)*(3.4+8.5*sst(35,62,z)*sst(-60,30,w+z*.5)+2.5*sst(20,-40,w)-1.5*sst(35,10,z)*sst(0,40,w))+tl*5.;d=smin(d,smax(d0-t*(1+.05*NH(P)),e,7.),2.)
    return d*(.001*HS)
NH=Noise(12,(.045,.030,.045),12)
# ---------------------------------------------------------------- hands
# both are blunt granite hands about 2.1 x life; joints triangulated from the two photos (F: knuckle bumps on the silhouette, G: dome beside the cuff)
fa=unit((-.80,-.59,0));CU=[np.array(p) for p in((-.365,-.27,1.701),(-.285,-.432,1.573),(-.22,-.535,1.462))]      # cuff of the left sleeve: top, middle, bottom
cn=unit(np.cross(CU[2]-CU[0],(.5,-.9,0)));cn=cn*(-1 if cn[0]>0 else 1)
LF=(([(-.375,-.345,1.640),(-.449,-.268,1.612),(-.452,-.185,1.602),(-.42,-.13,1.60)],(.036,.034,.031,.027)),([(-.362,-.378,1.585),(-.427,-.305,1.548),(-.436,-.22,1.540),(-.405,-.16,1.54)],(.037,.035,.032,.028)),([(-.345,-.388,1.530),(-.400,-.318,1.490),(-.412,-.235,1.484),(-.385,-.17,1.484)],(.036,.033,.031,.027)),([(-.325,-.385,1.485),(-.366,-.325,1.450),(-.375,-.25,1.446),(-.35,-.19,1.45)],(.031,.029,.026,.023)))
def Lh(P):
    """his left hand: a compact fist closed round the right sleeve, the fingers go behind the arm"""
    w=(-.215,-.375,1.575);d=un([limb(P,w,L_[0],(.055,R_[0]+.006)) for L_,R_ in LF],.030);d=smin(d,un([chain(P,L_,R_,.010) for L_,R_ in LF],.0045),.012)
    for L_,R_ in LF:d=smin(d,ell(P,L_[1],(R_[1]*1.10,)*3),.010)
    return d
RF=(([(449,411,-.140),(451,425,-.155),(453,444,-.145),(454,459,-.125)],(.0262,.0262,.0245,.0215)),([(457,406,-.120),(462,418,-.135),(465,435,-.128),(463,454,-.110)],(.0262,.0262,.0245,.0215)),([(466,405,-.095),(470,417,-.110),(472,430,-.104),(469,444,-.086)],(.0255,.0252,.0235,.021)),([(472,406,-.065),(477,415,-.078),(478,424,-.074),(476,434,-.060)],(.023,.022,.021,.019)))
RF=[([onY('G',*p) for p in L_],R_) for L_,R_ in RF];RW=onY('G',412,430,-.20)
def Rh(P):
    """his right hand comes out under the left elbow, broad back, fingers bent over the edge of the cloth; beside it the corner of cloth"""
    d=un([limb(P,RW,L_[0],(.052,R_[0]+.007)) for L_,R_ in RF],.03);d=smin(d,un([chain(P,L_,R_,.007) for L_,R_ in RF],.0035),.010)
    for L_,R_ in RF:d=smin(d,ell(P,L_[1],(R_[1]*1.10,)*3),.008)
    x,y,z=P.T;A_,B_,C_=(.385,-.100),(.482,.185),(.24,.30);t=np.clip((y+.10)/.285,0,1);w=smax(poly2(x,y,(A_,B_,C_)),smax(z-(1.640-.012*t),(1.500+.088*t)-z,.004),.006)
    return smin(d,w,.010)
# ---------------------------------------------------------------- stone
def pl(x,y,x0,y0,nx,ny):l=math.hypot(nx,ny);return ((x-x0)*nx+(y-y0)*ny)/l
def low(P):
    x,y,z=P.T;d=smax(-y-.50,pl(x,y,-.526,-.35,-1,-.02),.02);d=smax(d,pl(x,y,-.526,-.36,-.86,-.5)-ip(z,(.55,1.1),(0,-.085)),.02);d=smax(d,pl(x,y,.545,-.5,.965,-.262),.012);d=smax(d,smax(pl(x,y,.70,.07,.96,.27),y-.55,.05),.04)
    d=smax(d,((x-.45)*.2+(y+.5)*-.62+(z-.985)*.77),.012);d=smax(d,((x-.71)*.72+(y-.1)*-.10+(z-.95)*.68),.03);return smax(smax(d,z-1.105,.006),-z-.02,.004)
HEM=np.array([onY('F',x_,y_,-.56)[[0,2]] for x_,y_ in((1120,2570),(1160,2578),(1205,2600),(1250,2620),(1290,2602),(1390,2590),(1500,2560))])
def robe(P):
    """the skirt of the gown hanging over the lower stone, left of the name: soft folds, uneven hem, a narrow fold lapped over it at the right"""
    x,y,z=P.T;yf=ip(z,(.5,.8,1.1,1.3),(-.562,-.558,-.552,-.52));u=x+.06*(z-.8);G_=lambda c,w_:np.exp(-((u-c)/w_)**2)
    yf=yf+.014*G_(-.395,.022)-.010*G_(-.345,.035)+.016*G_(-.262,.022)*sst(1.08,.95,z)-.008*G_(-.215,.03)
    d=smax(yf-y,pl(x,y,-.545,-.35,-1,.0)-ip(z,(.5,.55,.68,.83,1.0,1.1),(-.03,-.015,-.02,.012,-.005,-.03)),.03);d=smax(d,pl(x,y,-.545,-.36,-.86,-.5)-ip(z,(.5,.74,1.1),(.012,-.025,-.085)),.04)
    d=smax(d,x+.105,.04);hem=np.interp(x,HEM[:,0],HEM[:,1]).astype(np.float32)+.10*np.maximum(y+.35,0);d=smax(d,hem-z,.010)
    d=patch(P,d,'F',[(1462,2150),(1492,2150),(1494,2300),(1490,2430),(1482,2560),(1440,2544),(1392,2520),(1402,2420),(1425,2300),(1446,2210)],.020,.014,.012)
    return smax(d,smax(z-1.12,y-.30,.05),.01)
def up(P):
    """the upper stone below the arms: gown on the left, rough rock on the right"""
    x,y,z=P.T;zz=(1.05,1.12,1.25,1.40,1.55,1.7);yf=ip(z,(1.05,1.12,1.25,1.40,1.52,1.62,1.75,1.90),(-.566,-.556,-.500,-.44,-.36,-.12,.12,.36));yf=yf+sst(-.12,.10,x)*ip(z,(1.05,1.12,1.4,1.5),(.24,.215,.05,0))
    d=smax(yf-y,-(x-ip(z,zz,(-.535,-.525,-.492,-.474,-.46,-.42))),.03);d=smax(d,pl(x,y,0,-.2,-.885,-.465)+.885*ip(z,zz,(-.534,-.525,-.503,-.468,-.44,-.42)),.04)
    d=smax(d,.986*(x-ip(z,(1.05,1.19,1.32,1.42,1.6,1.8),(.572,.529,.438,.372,.36,.33)))-.168*(y+.2),.07);r1=.991*(x-ip(z,(1.1,1.3,1.5,1.62,1.75,1.9),(.618,.603,.595,.565,.50,.42)))+.132*(y-.1)
    d=smax(d,smax(r1,y-ip(z,(1.1,1.5,1.9),(.60,.60,.46)),.05),.03);d=smax(d,(z-1.90)*.9+(y-.3)*.3,.05);
    d=patch(P,d,'F',[(1240,1960),(1258,2070),(1292,2150),(1345,2206),(1400,2238),(1436,2212),(1452,2160),(1474,2080),(1486,1960)],.012+.030*sst(1.42,1.16,z),.020,.012)      # one smooth lobe of the gown
    d=patch(P,d,'F',[(1500,2075),(1520,2085),(1512,2200),(1494,2230),(1456,2230),(1478,2150)],.018,.016,.014)                                    # top of the hanging fold, runs out into the block
    return patch(P,smax(d,1.094-z,.006),'G',[(444,474),(454,442),(480,412),(500,412),(498,430),(497,470),(486,496),(464,514),(457,521),(455,515),(447,500)],.017,.007,.004)       # smooth cloth with a sharp corner under his right hand
neck=lambda P:smax(limb(P,(-.081,.352,2.08),(-.092,.365,2.36),(.137,.131)),P[:,2]-2.38,.01)
collar=lambda P:smax(limb(P,(-.081,.340,2.08),(-.089,.360,2.30),(.149,.133)),P[:,2]-(2.205+.25*(P[:,1]-.20)),.006)
def body(P):
    x,y,z=P.T;zz=(1.45,1.65,1.80,1.95,2.05,2.13,2.18);yf=ips(z,zz,(-.18,-.12,-.050,.005,.045,.105,.16));hw=ips(z,zz,(.34,.35,.35,.34,.30,.20,.13));yb=ips(z,zz,(.50,.50,.49,.47,.44,.38,.34));cx=-.075
    r=(np.abs((x-cx)/hw)**2.6+np.abs((y-(yf+yb)/2)/((yb-yf)/2))**2.6)**(1/2.6);d=(r-1)*np.minimum(hw,(yb-yf)/2)*np.clip(.55+.45*r,.55,1.2);d=smax(smax(d,z-2.17,.03),1.45-z,.01)
    d=smin(d,ell(P,(-.06,.36,1.93),(.36,.17,.24)),.05)          # plain rounded back under the gown (no photo)
    # shoulders and upper arms
    dr=chain(P,[(-.16,.29,2.11),(-.350,.245,1.985),(-.378,.05,1.78),(-.372,-.10,1.62)],[.110,.132,.118,.112],.05);dl=chain(P,[(.02,.30,2.11),(.240,.315,2.045),(.305,.15,1.84),(.290,-.01,1.725)],[.110,.132,.132,.120],.05)
    d=smin(d,smin(dr,dl,.02),.045)
    d=smin(d,limb(P,(-.36,-.10,1.665),(.20,-.14,1.68),(.112,.095)),.015)                                 # right forearm, under the left one
    n=neck(P);co=collar(P);d=smin(smin(d,smax(n,z-2.20,.01),.022),co,.007)                                   # neck and stand collar
    # left forearm in its wide sleeve
    s=smin(limb(P,(.285,-.05,1.712),(-.27,-.43,1.605),(.118,.118)),limb(P,(.150,-.22,1.600),(-.20,-.47,1.535),(.098,.098)),.06);s=smax(s,(P-A(*CU[1]))@A(*cn),.010)
    return smin(d,s,.012)
def f(P):
    x,y,z=P.T;d=np.full(len(P),9.,np.float32)
    if z.min()<1.15:
        d=low(P);d=smin(d,robe(P),.030);q=smax(smax(np.abs(x-.330)-.091,np.abs(z-.5115)-.3655,.003),np.abs(y+.5)-.018,.002);d=smax(d,-q,.003)       # the sunk panel of the name
    if z.max()>1.05 and z.min()<1.95:d=np.minimum(d,up(P))
    lap=None
    if z.max()>.98 and z.min()<1.25:
        e=smax(patch(P,-.600-.10*(z-1.1)-y,'F',[(1318,2130),(1346,2206),(1400,2240),(1440,2212),(1456,2130)],0,.040,None),smax(y+.45,z-1.17,.02),.02);lap=sst(.0,.012,d-e);d=smin(d,e,.012)
    if z.max()>1.35:
        d=smin(d,body(P),.012)
    if z.max()>1.05 and z.min()<1.15:g=.010*np.exp(-((z-1.100-.004*np.sin(x*11)-.002*np.sin(x*37+y*21))/.0036)**2);d=d+(g if lap is None else g*(1-lap))
    return d
HEAD='head' in sys.argv;HANDS='hands' in sys.argv;OUT=os.environ.get('SC_OUT')
if OUT:SK.DIR=OUT
def ln_(v,pts,w,d,kind='groove',**k):
    p=cam(M,v,spline(pts,14))
    if len(p)>1:M.stroke(p,w,d,kind,**k)
def hs(pts,w,d,kind='groove',**k):
    """lines on the face, drawn in millimetres of the head frame (x, z) seen from the front"""
    o=[];fr=HR@np.array([0,-1.,0])
    for x_,z_ in spline([(a,0,b) for a,b in pts],14)[:,[0,2]]:
        c=np.array(HC)+HR@np.array([x_,0,z_])*HS*.001;h=M.tree().ray_cast(V(c+fr*.6),V(-fr))
        if h[0] is not None:o.append(tuple(h[0]))
    if len(o)>1:M.stroke(np.array(o),w,d,kind,**k)
def hp(L):return np.array([np.array(HC)+HR@np.array([x_,-w_,z_])*HS*.001 for x_,w_,z_ in L])
def face():
    for e in(-1,1):hs([(e*20,-33),(e*26,-41),(e*31.5,-50),(e*34,-59)],.028,.0036,taper=(.4,.75))
def hair():
    """combed over from the parting on his left to the right temple and back; short pitted sides"""
    for i,w in enumerate(np.linspace(40,-80,7)):M.stroke(M.onto(spline(hp([(40-abs(w)*.1,w,98),(8,w-4,108),(-30,w-12,100),(-58,w-20,78),(-74,w-28,52)]),16)),.022,.0022+.0010*(i%3),'groove',taper=(.3,.3))
def strokes():
    F_=lambda p,w,d,kind='groove',**k:ln_('F',p,w,d,kind,**k)
    G_=lambda p,w,d,kind='groove',**k:ln_('G',p,w,d,kind,**k)
    # chest against the arms
    F_([(1272,1535),(1290,1600),(1310,1680),(1328,1745)],.026,.026);F_([(1255,1530),(1262,1600),(1275,1680),(1290,1750)],.030,.010,'ridge');F_([(1610,1500),(1625,1560),(1615,1640),(1580,1700)],.022,.010,'ridge');F_([(1600,1530),(1604,1590),(1588,1650),(1545,1725)],.026,.013,taper=(.2,.35))
    G_([(386,354),(400,350),(414,360),(421,376)],.020,.012,'fold');F_([(1300,1790),(1400,1785),(1490,1757),(1530,1746)],.018,.012,'groove')
    G_([(427,266),(425,283),(420,305),(412,328)],.020,.010);G_([(440,276),(437,290),(429,312)],.017,.008)      # creases at the left armhole
    # the wide sleeve: long shallow sagging folds
    G_([(268,388),(290,404),(318,417),(360,421),(405,412),(440,394)],.036,.011,'fold',side=-1);G_([(285,430),(325,441),(370,437),(415,418)],.030,.008,'fold',side=-1);G_([(275,378),(330,372),(390,366),(432,352)],.026,.006)
    # gown below the arms
    F_([(1268,2040),(1290,2105),(1340,2148),(1385,2152),(1430,2122),(1462,2050)],.024,.012,'groove');F_([(1200,1985),(1192,2070),(1184,2170)],.028,.010)
def facets(P,sp,am,seed):
    """flat chisel facets: every cell of about sp metres is a small tilted plane"""
    rg=np.random.default_rng(seed);lo=P.min(0)-sp;n=np.ceil((P.max(0)+sp-lo)/sp).astype(int);C=(np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3)+rg.uniform(.1,.9,(n.prod(),3)))*sp+lo
    kd=KDTree(len(C));[kd.insert(c,i) for i,c in enumerate(C)];kd.balance();i=np.array([kd.find(p)[1] for p in P]);D=rg.normal(size=C.shape);D/=np.linalg.norm(D,axis=1)[:,None];return np.clip(np.einsum('ij,ij->i',P-C[i],D[i])*2/sp+rg.uniform(-.4,.4,len(C))[i],-1.3,1.3)*am
def finish(m,cav=.34):
    m.P[:,2]+=.06;m.dirty();m.paint('ada59b',cav=cav,var=.02,edge=.08,streak=.05*(cav<.5),top=('8f8a82',.25),dark='46423d');z=m.P[:,2]
    m.C*=(1+.075*np.random.default_rng(3).normal(size=len(z)))[:,None];m.tone('6b665e',.30*sst(.45,.0,z));m.C=np.clip(m.C,.02,1);m.area=np.linalg.norm(np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]),axis=1).sum();return m
def collar_():
    # stand collar: seam round its foot, front opening, knot button
    M.stroke(M.onto(spline([(-.081+.149*math.sin(t),.342-.149*math.cos(t),2.142+.028*(1-math.cos(t))) for t in np.linspace(-2.6,2.6,24)],60)),.0085,.0060,'cut',taper=(0,0))
    ln_('G',[(373.5,267),(373,271),(372,277)],.010,.0085,'cut',taper=(0,.1));ln_('F',[(1412,1519),(1432,1520),(1453,1515)],.013,.0110,'ridge',taper=(.12,.12));ln_('F',[(1412,1525),(1432,1526),(1452,1521)],.007,.006,'cut')
PARTS=[]
if not HANDS:
    M=sculpt(lambda P:smin(smin(fhead(P),smax(neck(P),2.17-P[:,2],.01),.010),smax(collar(P)-.002,2.105-P[:,2],.004),.003),(-.42,-.05,2.09),(.26,.72,2.82),.0024);face();hair();collar_();M.smooth(1);M.smooth(8,sst(1,6,hedge(hframe(M.P,HC,HR,HS)))*.8*(poly2(np.abs(hframe(M.P,HC,HR,HS)[:,0]),hframe(M.P,HC,HR,HS)[:,2],LENS)>7)*(np.abs(hframe(M.P,HC,HR,HS)[:,2]-3)>14)*((np.abs(hframe(M.P,HC,HR,HS)[:,2]+65)>14)|(np.abs(hframe(M.P,HC,HR,HS)[:,0])>31)));q=hframe(M.P,HC,HR,HS);M.smooth(24,np.exp(-(((np.abs(q[:,0])-28)/9)**2+((q[:,2]+89)/8)**2))*(q[:,1]>30)*.8);q=hframe(M.P,HC,HR,HS);M.disp(M.lap(sst(-4,-14,hedge(q))*((q[:,2]>21)|((q[:,1]<-22)&(q[:,2]>-60)))*(np.hypot(np.abs(q[:,0])-80,q[:,2]+8)>30)*facets(M.P,.036,.0017,4),2));M.disp(.0009*Noise(41,.028,16)(M.P)*sst(2.30,2.24,M.P[:,2]));finish(M,.62);q=hframe(M.P-[0,0,.06],HC,HR,HS);x,w,z=q.T;a=np.abs(x);l2=poly2(a.astype(np.float32),z,LENS);fr=sst(45,60,w)
    M.tone('57524c',M.lap(fr*np.clip(.26*sst(1,-3,l2)*sst(-9,9,z)+.55*np.exp(-((z-MZ(a))/1.3)**2)*sst(28,18,a)+.40*np.exp(-((z+79)/4)**2)*sst(26,10,a)+.40*sst(-37,-41,z)*sst(-47,-43,z)*sst(20,13,a),0,.7),2)*.8);PARTS.append((M,18300))
if not HEAD:
    for g,lo,hi in((Lh,(-.56,-.52,1.36),(-.12,-.05,1.74)),(Rh,(.18,-.30,1.36),(.54,.30,1.74))):M=sculpt(g,lo,hi,.0030);M.smooth(1);PARTS.append((finish(M),3600))
if not HEAD:
    M=sculpt(f,(-.62,-.70,1.05 if HANDS else 0),(.76,.64,2.32),.0060 if 'mid' in sys.argv or HANDS else .0042);strokes();M.smooth(2);P=M.P;x,y,z=P.T
    rock=np.maximum(sst(1.13,1.09,z)*(1-sst(.01,.0,np.abs(robe(P)))),sst(1.52,1.45,z)*sst(.02,.18,x)*sst(1.08,1.11,z));rock=np.maximum(rock,sst(.36,.44,y)*sst(2.0,1.8,z));inp=(np.abs(x-.33)<.096)&(np.abs(z-.51)<.37)&(y<-.40)
    R,C,f_=CAMS['G'];q=(P-C)@np.array(R).T;cl=poly2(q[:,0]/q[:,2]*f_+PP['G'][0],q[:,1]/q[:,2]*f_+PP['G'][1],[(436,470),(452,430),(480,405),(500,405),(498,470),(486,496),(456,520),(441,498)])
    rock=np.where((cl<6)&(y<.2)&(z>1.1),0,rock);rock=np.minimum(rock,np.where(y<-.38,np.where(z<1.0,.04,.15),1));rock=np.where((z>1.12)&(y<.12),np.minimum(rock,.18),rock);rock=M.lap(rock,6)*(~inp)
    i=np.where(rock>.02)[0];q=np.zeros(len(P));q[i]=facets(P[i],.105,.0085,5)+facets(P[i],.045,.0030,6);M.disp(M.lap(rock*q,1));PARTS.append((finish(M),30000));M.C=np.clip(M.C*(1+.07*np.random.default_rng(8).normal(size=len(P))*(~inp))[:,None],.02,1)
for m,n in PARTS:m.share=n/m.area
# ---------------------------------------------------------------- the name, in green running hand, as on the stone
b=B('x');Y=-.4838;gz=lambda x_,y_:onY('F',x_,y_,-.482)
def sign(c,x_,y0,y1,font='xing',k=1.):
    p,q=gz(x_,y0),gz(x_,y1);h=(p[2]-q[2])*k;text(b,c,(p[0]+q[0])/2,(p[2]+q[2])/2+.06,h,'green',font,Y)
def bar(pts,w):
    q=np.array([gz(*p) for p in pts])[:,[0,2]]+[0,.06];t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.c_[-t[:,1],t[:,0]]*w/2*np.r_[.5,[1]*(len(q)-2),.5][:,None];u,v=q+n,q-n
    for i in range(len(q)-1):b.face([(a[0],Y,a[1]) for a in (v[i],v[i+1],u[i+1],u[i])],'green')
if not (HEAD or HANDS):
    sign('吴',1738,2368,2438);sign('晗',1746,2453,2522)
    for c,y0,y1 in(('一',2590,2616),('九',2610,2635),('〇',2639,2662),('九',2660,2685),('一',2702,2726),('九',2721,2747),('六',2744,2780),('九',2776,2806)):sign(c,1748 if y0<2700 else 1752,y0,y1)
    bar([(1731,2594),(1740,2584),(1751,2581),(1762,2585),(1770,2595)],.0045);bar([(1732,2808),(1741,2816),(1752,2819),(1763,2815),(1770,2806)],.0045);bar([(1751,2689),(1751,2698),(1752,2707)],.0050)
# ---------------------------------------------------------------- foot: a patch of soil with a few broad-leaved plants
    rg=np.random.default_rng(7);n=26;a=np.arange(n)*2*math.pi/n;R_=1+.10*np.sin(a*3+1)+.07*np.sin(a*5);ring=[(.05+1.02*R_[i]*math.cos(a[i]),-.02+.98*R_[i]*math.sin(a[i])) for i in range(n)]
    for i in range(n):
        p,q=ring[i],ring[(i+1)%n];b.face([(p[0],p[1],.004),(q[0],q[1],.004),(.05+(q[0]-.05)*.75,-.02+(q[1]+.02)*.75,.045),(.05+(p[0]-.05)*.75,-.02+(p[1]+.02)*.75,.045)],'soil');b.face([(.05+(p[0]-.05)*.75,-.02+(p[1]+.02)*.75,.045),(.05+(q[0]-.05)*.75,-.02+(q[1]+.02)*.75,.045),(.05,0,.075)],'soil')
    GR=('4d7a2c','5f8f35','3d6424','7aa646')
    for cx,cy,rr,hh,m in((-.04,-.82,.27,.46,80),(.84,-.22,.16,.40,40),(-.70,-.42,.15,.24,20)):
        for i in range(m):
            t=rg.uniform(0,2*math.pi);u=math.sqrt(rg.uniform(0,1));c=np.array([cx+rr*u*math.cos(t),cy+rr*u*math.sin(t)*.8,.05+hh*rg.uniform(.35,1.)*(1-.55*u*u)]);out=unit([math.cos(t)*u+.01,math.sin(t)*u,-.35+rg.normal(0,.2)]);sd=unit(np.cross((0,0,1),out));up_=np.cross(out,sd);s_=rg.uniform(.045,.072);col=GR[rg.integers(4)]
            tip=c+out*s_*1.25-up_*s_*.15;bk=c-out*s_*.55;l,r_=c+sd*s_*.72+up_*s_*.18,c-sd*s_*.72+up_*s_*.18;b.face([bk,tip,r_],col);b.face([bk,l,tip],col)
            if i%9==0:w=.003;b.face([(cx-w,cy,.04),(cx+w,cy,.04),tuple(bk+[w,0,0]),tuple(bk-[w,0,0])],'stem')
h=Hard(b,dict(green='1f4a3a',soil='6b5a45',stem='6d7f45',**{k:k for k in('4d7a2c','5f8f35','3d6424','7aa646')}),.3)
save('mon_wuhan'+('_head' if HEAD else '_hands' if HANDS else ''),[m for m,_ in PARTS]+([] if HEAD or HANDS else [h]),sum(n for _,n in PARTS),1300)
