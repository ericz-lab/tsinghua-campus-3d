"""悟 (赵萌, 2001): cast-steel book 2.0 x 1.3 m lying half sunk in its bed, a face rising from the cover, 20 x 28 characters turning into 0 and 1 on the slopes of the face.
Everything is built in the COVER FRAME (x across, y from the chin edge up, z out of the cover; cover x -.65...65, y 0..2) and then laid down.
The face is measured: both photos (mp024, mp025) were solved as cameras on the flat cover and matched against each other; FH_/CH_ (sheets), the nose sections NS and the lip curves U/Mo/L are read from that height map. Change numbers only against the photos.  blender -b -P blender/sc_wu.py [-- draft]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import a_monuments as MO
MO.L=1
UP=unit((-.235,.325,.915));_y=unit(np.array([0,1,0])-UP*UP[1]);R_=np.stack([np.cross(_y,UP),_y,UP])   # cover frame -> world
OFF=np.array([0,-.95,0]);Z0=.105
def world(P):P=np.asarray(P,float);q=(P+OFF)@R_.T;q[:,2]+=Z0-((A(.62,0,-.075)+OFF)@R_.T)[2]*1.;return q
# ------------------------------------------------------------ face: heights in mm every 5 cm (x -.50...50), measured by triangulating both photos; FH_ forehead sheet y 1.95->1.00, CH_ cheeks, mouth ground and chin y 1.30->.25
FH_="0,-1,0,0,1,1,2,1,1,1,1,0,0,0,0,0,0,0,0,0,0;-8,-8,-2,8,18,26,30,30,29,27,24,19,14,11,8,4,0,-3,-4,-4,-2;-12,-13,-3,14,36,47,53,54,55,53,50,42,33,25,20,12,2,-6,-8,-7,-4;-8,-10,-5,13,41,52,58,65,69,71,68,61,51,41,37,25,8,-6,-9,-7,-5;-6,-8,-5,11,36,53,66,77,85,87,86,81,70,57,56,42,19,0,-7,-8,-5;-5,-5,1,20,46,70,89,101,110,114,113,110,103,93,82,64,38,15,-1,-4,-4;-4,-1,14,39,69,97,119,134,148,154,153,153,147,134,116,94,65,35,10,-2,-4;-4,5,30,62,97,128,154,176,197,208,207,206,199,181,156,129,97,61,26,2,-4;-3,14,51,95,137,170,195,219,243,255,250,251,242,227,197,166,133,93,46,7,-4;-1,22,71,129,176,211,233,246,261,265,263,264,260,249,231,205,170,126,66,15,-2;1,27,79,142,193,228,245,256,265,269,270,269,265,258,244,225,192,144,80,23,-2;4,33,83,139,192,232,252,263,272,276,280,278,271,262,251,235,205,157,90,28,-1;8,43,94,143,192,234,260,270,278,283,286,285,280,271,258,241,212,165,98,34,0;11,49,101,155,202,240,265,275,281,288,291,291,287,280,265,247,220,171,103,38,3;11,52,114,172,222,257,272,281,289,295,298,297,291,283,268,255,228,177,108,42,4;10,54,120,182,232,266,277,282,286,293,296,297,291,284,269,259,234,181,111,42,3;8,51,118,179,226,259,274,279,280,283,285,286,283,278,268,253,225,177,109,40,3;7,46,109,166,210,242,260,269,272,276,278,277,274,268,257,240,211,166,102,34,2;8,43,98,149,190,221,241,253,260,264,266,264,260,253,241,222,194,153,94,30,3;12,42,86,130,168,198,219,233,242,247,249,248,243,235,221,201,173,133,82,32,6"
CH_="8,50,109,160,214,249,265,274,281,288,291,292,287,280,265,247,221,171,103,38,3;14,55,116,171,222,256,270,281,289,294,296,295,289,278,266,253,224,175,108,44,7;22,62,116,168,211,240,257,270,281,288,289,286,277,265,253,238,211,167,109,53,16;26,64,114,161,195,216,232,247,261,271,274,270,259,244,229,215,194,157,106,55,20;23,61,111,157,184,198,212,225,241,253,257,253,241,224,210,197,182,151,101,51,17;15,52,108,156,181,197,206,216,231,242,245,241,229,214,205,195,177,149,94,39,9;6,38,100,153,180,197,208,223,232,238,239,235,226,213,204,196,176,147,87,26,2;4,33,88,147,180,198,214,224,232,237,237,234,226,216,204,193,176,139,76,20,0;6,33,78,134,174,200,212,220,229,236,238,234,227,214,202,189,168,124,64,15,1;3,25,67,123,164,190,207,218,228,236,239,236,226,213,203,186,159,110,52,7,0;3,20,54,109,152,180,202,215,227,237,243,240,227,212,198,178,146,97,39,3,-1;4,18,46,94,139,169,191,210,226,238,247,244,229,207,184,165,131,80,29,4,-2;4,15,38,81,127,159,177,198,225,240,247,247,227,198,175,154,116,62,17,1,0;4,11,29,67,109,142,162,183,209,223,230,230,212,182,160,134,96,44,11,-1,-1;2,8,20,52,89,126,146,164,180,190,195,194,183,164,145,116,74,27,2,-2,-2;2,9,13,37,72,106,132,146,154,158,161,161,153,141,128,98,52,11,-2,-3,-2;1,8,8,21,50,87,119,132,145,149,152,148,137,123,112,81,36,1,-4,-6,-3;1,6,6,12,29,61,98,125,148,159,160,154,138,113,87,52,15,-6,-6,-6,-2;2,7,6,8,14,36,69,110,136,148,151,148,122,75,39,11,0,-3,-4,-5,-2;2,5,4,6,9,17,33,60,93,113,117,104,65,31,10,0,-2,-4,-4,-2,0;1,2,1,5,6,6,13,20,31,37,36,27,12,2,-4,-4,-5,-6,-3,-2,0;-1,0,1,3,3,3,3,2,3,1,-4,-6,-6,-5,-5,-3,-2,-3,-2,0,1"
HS=.0025;SX=np.arange(-.60,.6001,HS);SY=np.arange(.20,2.0001,HS);_X,_Y=np.meshgrid(SX,SY);_AX=np.abs(_X)
def blur2(z,n):
    for _ in range(n):p=np.pad(z,1,'edge');z=(p[2:,1:-1]+p[:-2,1:-1]+p[1:-1,2:]+p[1:-1,:-2]+2*z)/6
    return z
def bil(Z,x,y):
    i=np.clip((x-SX[0])/HS,0,len(SX)-1.01);j=np.clip((y-SY[0])/HS,0,len(SY)-1.01);a,b=i.astype(int),j.astype(int);u,v=i-a,j-b;return (Z[b,a]*(1-u)*(1-v)+Z[b,a+1]*u*(1-v)+Z[b+1,a]*(1-u)*v+Z[b+1,a+1]*u*v).astype(np.float32)
def sheet(s,y0):
    """smooth surface through a table of heights"""
    T=np.array([[float(v) for v in r.split(',')] for r in s.split(';')])/1000;T=np.maximum(T,-.004)[::-1];ky=y0-.05*np.arange(len(T))[::-1];kx=np.arange(-.5,.501,.05);R=T.copy()
    for k in range(3):
        U=np.stack([np.interp(SX,kx,r,0,0) for r in R]);Z=np.stack([np.interp(SY,ky,U[:,i]) for i in range(len(SX))],1);Z=blur2(Z,150);R=R+(T-bil(Z,*np.meshgrid(kx,ky))) if k<2 else R
    return Z
FH=sheet(FH_,1.95);CH=sheet(CH_,1.30)
ip=lambda x,k,v:np.interp(x,k,v)
def sm1(k,v,n=9):
    """curve y(x) on the grid columns, corners rounded a little"""
    c=np.interp(SX,k,v)
    for _ in range(n):c[1:-1]=(c[:-2]+2*c[1:-1]+c[2:])/4
    return c
BRk=[-.42,-.38,-.345,-.32,-.28,-.20,-.15,-.10,-.075,-.060,-.045,.040,.050,.065,.10,.17,.21,.28,.32,.35,.38,.42];BRv=[1.02,1.09,1.140,1.160,1.172,1.178,1.170,1.160,1.146,1.12,1.09,1.09,1.115,1.140,1.158,1.168,1.173,1.170,1.158,1.13,1.09,1.02]
BR=sm1(BRk,BRv,6)[None]
t=np.clip((BR-_Y)/.056,0,1);rmp=.75*t+.25*t*t*(3-2*t);H=FH+(np.minimum(CH,FH+.004)-FH)*rmp;fo=sst(.40,.30,_AX);t=BR-_Y     # brow: one sharp edge, a slope of 5 cm that looks at the chin, then the flat of the cheek; it dies out over the outer third
H=H+.0045*np.exp(-((t-.066)/.018)**2)*sst(.09,.13,_AX)*sst(.31,.25,_AX)-.0035*np.exp(-((t-.044)/.007)**2)*sst(.09,.13,_AX)*sst(.31,.25,_AX)  # closed lid, very soft
H=H+.0028*np.exp(-((t+.004)/.006)**2)*sst(.055,.09,_AX)*sst(.33,.24,_AX)
# philtrum: two ridges that spread into the cupid's bow, valley between
pw=sst(.765,.735,_Y)*sst(.640,.652,_Y);k=np.clip((.75-_Y)/.10,0,1);rx=.030+.002*k;H=H+pw*((.004+.008*k**2)*np.exp(-((_AX-rx-.002*k**3)/(.0098+.0085*k**3))**2)-(.005+.003*k)*np.exp(-(_X/.017)**2))
# lips: upper edge U, mouth line Mo, lower edge L, each with its own height
U=sm1([-.20,-.165,-.135,-.10,-.055,-.030,0,.034,.060,.10,.14,.170,.20],[.672,.667,.660,.653,.650,.6565,.6385,.6575,.652,.650,.651,.654,.660],2);zU=sm1([-.20,-.17,-.14,-.12,-.10,-.06,-.03,0,.034,.06,.08,.10,.12,.14,.16,.18,.20],[.145,.168,.196,.212,.226,.249,.262,.2655,.266,.250,.238,.226,.208,.188,.170,.157,.143],3)
Mo=sm1([-.20,-.165,-.14,-.10,-.036,0,.06,.12,.16,.20],[.662,.654,.640,.627,.619,.612,.618,.632,.641,.650],4);zM=sm1([-.20,-.165,-.14,-.10,-.06,0,.06,.10,.14,.17,.20],[.143,.148,.160,.180,.193,.198,.194,.178,.152,.142,.138],4)
L=sm1([-.20,-.15,-.14,-.10,-.068,0,.064,.092,.13,.156,.20],[.640,.622,.606,.568,.5515,.547,.5445,.568,.598,.620,.645],2);zL=sm1([-.20,-.16,-.14,-.12,-.10,-.08,-.04,0,.04,.06,.08,.10,.12,.14,.16,.20],[.138,.146,.159,.179,.197,.213,.217,.218,.217,.213,.205,.191,.174,.158,.146,.136],4)
U,zU,Mo,zM,L,zL=[c[None] for c in(U,zU,Mo,zM,L,zL)];wl=sst(-.178,-.150,_X)*sst(.203,.172,_X)
over=sst(.045,0,_Y-U)*wl;H=np.where(_Y>=U,H+(np.maximum(zU,H-.01)-H)*over**1.6,H)                      # skin above the lip runs up to the edge
u=np.clip((U-_Y)/np.maximum(U-Mo,.004),0,1);up=zU-(zU-zM)*u**1.45
v=np.clip((Mo-_Y)/np.maximum(Mo-L,.006),0,1);lo=zM+(zL-zM)*sst(-.10,.42,v)-.007*sst(.72,1.,v)*(zL>.19)
CU=CH-.006*np.exp(-((_Y-.515)/.03)**2)*sst(.17,.08,_AX);dr=np.clip((L-_Y)/(.013+.012*sst(.06,.13,_AX)),0,1);be=lo+(CU-lo)*(1-(1-dr)**1.35)
hl=np.where(_Y>=U,H,np.where(_Y>=Mo,up,np.where(_Y>=L,lo,be)));reg=(_Y<U+.002)&(_Y>.46);H=np.where(reg,H+(hl-H)*wl,H)
H=H-.015*np.exp(-((_Y-Mo)/.0055)**2)*sst(-.170,-.12,_X)*sst(.190,.13,_X)-.009*np.exp(-((_X+.166)/.014)**2-((_Y-.652)/.016)**2)-.010*np.exp(-((_X-.186)/.013)**2-((_Y-.646)/.016)**2)
H=H-.010*np.exp(-((_X-.135)/.035)**2-((_Y-.592+.6*(_X-.135))/.018)**2)-.008*np.exp(-((_X+.145)/.030)**2-((_Y-.585-.6*(_X+.145))/.018)**2)
q=np.hypot((_X-.150)/.060,(_Y-.610)/.075);H=H+.0065*np.exp(-((q-1)/.16)**2)*sst(.165,.19,_X)*sst(.53,.57,_Y)            # fold round the right-hand mouth corner
# nose: sections in mm at 0,4,6,8,10,12,14 cm from the middle
NY=[.74,.775,.79,.81,.83,.85,.87,.90,.95,1.00,1.05,1.10,1.13,1.16];NK=[0,.030,.044,.060,.080,.100,.107,.122,.150]
NS=np.array([[349,348,344,329,305,281,270,229,212]]*2+[[349,348,344,329,304,280,268,229,212],[349,348,344,325,303,275,262,229,212],[348,347,343,322,294,267,254,230,213],[346,345,339,308,286,259,247,231,213],[340,340,334,298,270,242,235,223,213],[331,329,322,291,257,235,230,223,212],[317,316,309,282,254,236,231,222,212],[305,304,297,274,250,234,229,221,211],[294,293,287,266,242,228,224,217,208],[285,284,279,261,237,222,218,212,205],[284,283,276,256,236,222,218,212,205],[285,280,270,250,230,215,210,205,200]])/1000.
rw=np.stack([np.interp(SY,NY,NS[:,i]) for i in range(9)],1);NZ=np.stack([np.interp(np.abs(SX),NK,r) for r in rw]);
for _ in range(60):NZ[1:-1]=(NZ[:-2]+2*NZ[1:-1]+NZ[2:])/4
NZ=blur2(NZ,6)
base=sm1([-.2,-.112,-.100,-.080,-.060,-.036,-.018,.018,.036,.060,.080,.100,.112,.2],[.784,.784,.785,.784,.775,.761,.756,.756,.761,.773,.782,.783,.780,.780],3)[None]
kb=sst(1.150,1.105,_Y);inn=_AX<.150;NH=np.where(inn&(_Y<1.16),NZ,-1.);HN=np.where(_Y>base,np.where(kb>=1,np.maximum(H,NH),np.maximum(H,H+(NH-H)*kb)),H);tw=np.clip((base-_Y)/.012,0,1);wn=sst(.114,.106,_AX)
under=(_Y<=base)&(_Y>base-.03)&(_AX<.115);HN=np.where(under,np.maximum(H,np.where(tw<1,NZ-.004-(NZ-.004-H)*tw**.8,H)),HN)
HF=np.maximum(HN,-.004)*1.
HF[(HF<.0005)]=-.012;_g=np.gradient(HF,HS);GS=1/np.sqrt(1+np.minimum(_g[0]**2+_g[1]**2,9.));GS=blur2(GS,3)
def nostril(P):
    x,y,z=P.T;q=np.stack([np.abs(x),y,z],1);return un([ell(q,(.050,.764,.272),(.0255,.050,.027),Rz(-8)@Rx(18)),ell(q,(.072,.772,.262),(.021,.034,.020),Rz(-14)@Rx(14))],.012)
def f(P):
    x,y,z=P.T;d=(z-bil(HF,x,y))*bil(GS,x,y)
    if not far(P,(0,.77,.27),.16):d=smax(d,-nostril(P),.005)
    return smax(d,-z-.012,.003)
def spine(P):
    """top cover edge, rounded back and lower cover as one bent plate (section in x-z, along y)"""
    x,y,z=P.T;L=[(-.56,-.018),(-.62,-.0175),(-.660,-.026),(-.700,-.060),(-.722,-.115),(-.715,-.180),(-.678,-.240),(-.62,-.274),(-.50,-.286),(.0,-.288),(.665,-.288)];d=9.
    for (a,b),(c,e) in zip(L,L[1:]):
        ex,ez=c-a,e-b;t=np.clip(((x-a)*ex+(z-b)*ez)/(ex*ex+ez*ez),0,1);d=np.minimum(d,np.hypot(x-a-ex*t,z-b-ez*t))
    th=np.interp(z,[-.29,-.2,-.05,0],[.021,.020,.014,.0125]);return smax(d-th,np.abs(y-1.0)-np.interp(z,[-.29,-.25,-.05],[1.020,1.012,1.002]),.008)
print('go',flush=True)
M=sculpt(f,(-.58,.24,-.012),(.55,1.965,.42),.0036);S=sculpt(spine,(-.76,-.04,-.33),(.70,2.04,.0),.0085)
# ------------------------------------------------------------ tool marks: rakes in the sockets, scratches and pits on the skin
fr=(0,0,1);on=lambda p:np.array([(a,b,float(bil(HF,a,b))) for a,b in p]);rg=np.random.default_rng(4);brow=lambda x:float(np.interp(x,BRk,BRv))
for s in(-1,1):
    for i in range(34):
        x=s*(.085+.215*i/33);y=brow(x)-.006;M.stroke(on([(x,y-rg.uniform(0,.008)),(x+s*.006,y-.024),(x+s*.010,y-.046-rg.uniform(0,.014))]),.0036,.0019,'groove')
    for i in range(16):
        a=rg.uniform(.10,.30);y=1.085-rg.uniform(0,.05);M.stroke(on([(s*a,y),(s*(a+.02),y-.018),(s*(a+.032),y-.044)]),.0034,.0011,'groove')
for i in range(60):
    x,y=rg.uniform(-.24,.26),rg.uniform(.40,1.04);w=rg.uniform(0,3.1);l=rg.uniform(.02,.06)
    if abs(x)<.12 and y>.53:continue
    M.stroke(on([(x,y),(x+l*math.cos(w),y+l*math.sin(w))]),.0040,rg.uniform(.0010,.0026),'groove')
Nf=Noise(5,.05);Ng=Noise(6,(.012,.05,.02));Np=Noise(16,.022);fm=np.clip((M.P[:,2]-.02)/.05,0,1)*(1-.75*sst(.115,.09,np.abs(M.P[:,0]))*sst(.55,.58,M.P[:,1])*sst(1.18,1.12,M.P[:,1]));M.disp((.0010*Nf(M.P)+.0005*Ng(M.P)-.0022*np.clip(Np(M.P)-.9,0,1))*fm)
# ------------------------------------------------------------ colour, zone by zone from the photos: violet-brown skin with blue-grey clouds, green-black foot, gold only where hands polish
M.paint('453b3a',cav=1.0,edge=.55,var=.09,dark='191b18',cs=(.006,.018),seed=3);x,y,z=M.P.T;ax=np.abs(x);n3=Noise(8,.16)(M.P);n4=Noise(9,.06)(M.P);n5=Noise(12,.028)(M.P);g=lambda cx,cy,a,b:np.exp(-((x-cx)/a)**2-((y-cy)/b)**2);cl=lambda v,m=1.:np.clip(v,0,m);pat=lambda v,a=.35,b_=.65:sst(a,b_,v+(.16*n4+.13*n5)*np.clip(v*3,0,1))   # pat: patches with a ragged border
brw=np.interp(x,BRk,BRv);t=brw-y;Uy,My,Ly=(np.interp(x,SX,c[0]) for c in(U,Mo,L));by=np.interp(x,SX,base[0]);edge=z/np.maximum(np.interp(y,[.28,.34,.40,.48,.55,.8,1.2,1.5,1.7,1.9],[.17,.20,.17,.15,.15,.19,.24,.22,.12,.05]),.03)
M.tone('4c5160',pat(.36+.20*n3)*sst(.35,.7,edge)*.55);M.tone('5d4c40',pat(.40-.22*n3)*sst(.35,.7,edge)*.7)                      # mottled skin: lavender grey, olive brown
M.tone('586270',pat(.8*g(-.25,1.03,.10,.08)+.5*g(-.17,.72,.08,.05)+.8*g(.0,1.17,.13,.03)+.6*g(-.20,1.27,.13,.09)+.75*g(.205,.585,.045,.09)+.5*g(.17,.86,.03,.13))*.8)
M.tone('5b4631',pat(1.0*g(.22,.93,.08,.15)+.9*g(-.19,.79,.09,.06)+.7*g(-.2,.60,.05,.09)+.6*g(.12,.72,.06,.03))*.75);M.tone('452f35',pat(.8*g(.24,.80,.06,.08)+.7*g(-.26,.90,.06,.07)+.8*g(-.08,.52,.10,.03))*.6)
fz=sst(1.185,1.23,y)*sst(1.86,1.70,y);M.tone('86621f',cl(fz*pat(1.0*g(.17,1.42,.19,.34)+.50*g(-.06,1.56,.22,.16),.22,.62)*(.9+.12*n4)*.9))                       # forehead: gold on the right-hand half
gr=sst(.74,.36,edge+.09*n4+.05*n5)*(1-.9*sst(1.40,1.62,y)*sst(.02,.05,z));M.tone('161c18',cl(gr*(.45+.55*sst(.95,.6,y)+.45*sst(.12,.30,x)),.94));M.tone('36483f',cl(gr*sst(.035,.004,z)*.7))       # green-black foot
M.tone('141916',cl(sst(-.002,.006,t)*sst(.074,.044,t+.006*n5)*sst(.055,.09,ax)*sst(.37,.29,ax)*np.where(x<0,.97,.90)));M.tone('828d92',cl(np.exp(-((t-.066)/.010)**2)*sst(.08,.12,ax)*sst(.32,.25,ax)*np.where(x<0,.25,.65)+.75*g(.095,1.112,.020,.022)+.5*g(.31,1.12,.03,.025)))
M.tone('39423f',cl(sst(.047,.064,ax)*sst(.125,.090,ax)*sst(.86,.90,y)*sst(1.15,1.09,y)*.85));M.tone('c79a4a',np.exp(-((t+.003)/.0045)**2)*sst(.05,.08,ax)*sst(.32,.22,ax)*.85)
ns=sst(.062,.046,ax)*sst(by-.004,by+.004,y)*sst(1.15,1.08,y);M.tone('99701f',ns*cl(.90+.12*n3));M.tone('e2c276',ns*g(0,.83,.036,.12)*.72);M.tone('976a28',cl(sst(.115,.095,ax)*sst(.040,.055,ax)*sst(by-.002,by+.006,y)*sst(.90,.84,y)*.92))
M.tone('1a1009',sst(by+.004,by-.003,y)*sst(.730,.742,y)*(ax<.118)*.94);M.tone('c08d3c',np.exp(-((y-by-.005)/.005)**2)*(ax<.106)*.8);M.tone('0b0906',sst(.0075,.0015,nostril(M.P.astype(np.float32)))*.97)
M.tone('231d18',cl(sst(.022,.012,ax)*sst(.752,.735,y)*sst(.004,.018,y-Uy)*.8));M.tone('c28e40',cl(np.exp(-((ax-.031)/(.007+.010*sst(.70,.655,y)))**2)*sst(.752,.71,y)*sst(-.012,-.002,y-Uy)*.85+np.exp(-((y-Uy+.002)/.005)**2)*sst(.15,.06,ax)))
M.tone('4a331b',cl(sst(-.003,-.008,y-Uy)*sst(My-.004,My+.004,y)*(ax<.18)*.92));M.tone('12100c',cl(np.exp(-((y-My+.001)/.0105)**2)*(x>-.172)*(x<.19)*.97));M.tone('23231c',cl(sst(-.004,-.014,y-Uy)*sst(My-.004,My+.004,y)*sst(.03,.09,ax)*(ax<.18)*.85))
lz=(y<My-.010)&(y>Ly-.002);M.tone('4f3420',lz*sst(.14,.10,ax)*.9);M.tone('242119',lz*sst(.068,.088,x)*(x<.19)*.85);M.tone('bd8a42',np.exp(-((y-Ly-.007)/.008)**2)*sst(.115,.07,ax)*np.where(x>.066,.3,.95));M.tone('1f201b',cl(sst(-.001,-.005,y-Ly)*sst(-.040,-.018,y-Ly)*sst(.17,.12,ax)*.92))
M.tone('434d48',cl(pat(.9*g(.15,.42,.05,.06)+.9*g(-.19,.47,.05,.06)+.8*g(-.02,.525,.13,.016))*.8));M.tone('7d8789',cl(pat(.95*g(.205,.575,.04,.075))*.8));M.tone('87602f',cl(pat(1.25*np.exp(-(((x+.012)/.105)**2+((y-.438)/.066)**2)**2),.35,.6)*.92));M.tone('b08a4e',cl(pat(1.0*g(-.005,.45,.055,.032),.35,.65)*.6));M.tone('2e2a22',cl(1.0*g(-.01,.355,.13,.022)*.8))
K_=np.where(ax<.22,1.,0)*np.where((y>.52)&(y<1.20),1.,0);M.keep=.10+.32*M.lap(K_,40)*1.
# glints and hollows of the hammered skin
q=M.lap(M.P,14);cv=np.einsum('ij,ij->i',q-M.P,M.N);M.C*=(1-np.clip(cv/.0011,-1,1)*.24*fm)[:,None]
M.tone('4f6c76',sst(.030,.008,z+.004*n4)*.9);M.tone('35443f',sst(1.16,1.0,np.hypot(x/.45,(y-1.02)/.72))*sst(.030,.008,z)*.6);M.C=np.clip(M.lap(M.C,5),0,1)
# the flat field of the cover as an even grid that keeps its colours: teal field, brown frame, rubbed edge
gx=np.r_[-.652,-.645,-.612,np.linspace(-.58,.58,22),.612,.645,.652];gy=np.r_[-.002,.005,.038,np.linspace(.075,1.925,34),1.962,1.995,2.002];gX,gY=np.meshgrid(gx,gy);nx,ny=len(gx),len(gy);gP=np.c_[gX.ravel(),gY.ravel(),np.zeros(nx*ny)];idx=np.arange(nx*ny).reshape(ny,nx);cut=np.stack([gX.ravel(),gY.ravel()],1)
qd=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4);GF=np.concatenate([qd[:,[0,1,2]],qd[:,[0,2,3]]]);K=Mesh(gP.copy(),GF);bd=np.minimum(np.minimum(.652-np.abs(gP[:,0]),gP[:,1]+.002),2.002-gP[:,1]);n3=Noise(8,.30)(gP+A(.2,.1,0));n4=Noise(9,.09)(gP);K.C=np.tile(lin('4f6c76'),(len(gP),1))*(1+.10*n3+.07*n4)[:,None];K.tone('4c6466',np.clip(n4*.6-.1,0,.6));K.tone('6b5f5c',sst(.060,.030,bd+.012*n4)*.55);K.tone('a07c48',sst(.007,.002,bd)*.8);K.tone('5c5a62',np.clip(Noise(41,.22)(gP)*.6-.05,0,.55));K.tone('35443f',sst(1.16,1.0,np.hypot((gP[:,0])/.45,(gP[:,1]-1.02)/.72))*.55)
b=kit.B('e');E4=[(-.652,-.002),(.652,-.002),(.652,2.002),(-.652,2.002)]
for p,q_ in zip(E4,E4[1:]+E4[:1]):MO.tri(b,[(*p,-.026),(*q_,-.026),(*q_,0),(*p,0)],[(0,1,2),(0,2,3)],'ed',False)
HE=Hard(b,dict(ed='5d4c36'),cut=.2)
S.paint('566258',cav=.5,edge=.3,var=.14,streak=.35,dark='222a24',seed=12);a,b,c=S.P.T;S.tone('8a9a8e',np.clip(sst(-.262,-.27,c)*(S.N[:,2]>.5)*(.5+.4*Noise(3,.2)(S.P)),0,.8));S.tone('7a6448',np.clip(sst(-.05,-.01,c),0,1)*.6)
# ------------------------------------------------------------ pages: uneven leaves
b=kit.B('p');rr=np.random.default_rng(2);nb=26;zz=np.linspace(-.026,-.268,nb+1);ins=lambda i:.030-.034*(i/nb)**2.2+rr.uniform(-.0022,.0022)
xl=lambda z:-.70+.10*((z+.147)/.125)**2+.028
prev=None
for i in range(nb):
    z1,z0=zz[i],zz[i+1];fy=ins(i);rx=.632+.022*(i/nb)**2+rr.uniform(-.002,.002);xa=xl((z0+z1)/2);m='pg%d'%(i%4);ts=np.linspace(0,1,7);wv=lambda t:.0035*np.sin(9*t+i*.35)
    F=[(xa+(rx-xa)*t,fy+wv(t)) for t in ts]+[(rx+wv(t),fy+(1.985-fy)*t) for t in ts[1:]]+[(rx+(xa-rx)*t,1.985) for t in ts[1:]]
    for (p,q_) in zip(F,F[1:]):MO.tri(b,[(p[0],p[1],z0),(q_[0],q_[1],z0),(q_[0],q_[1],z1),(p[0],p[1],z1)],[(0,1,2),(0,2,3)],m,False)
    if prev:
        for (p,q_,r_,s_) in zip(F,F[1:],prev[1:],prev):MO.tri(b,[(p[0],p[1],z1),(q_[0],q_[1],z1),(r_[0],r_[1],z1),(s_[0],s_[1],z1)],[(0,1,2),(0,2,3)],'pgd',False)
    prev=F
HP=Hard(b,dict(pg0='66655a',pg1='4d5045',pg2='74705f',pg3='434840',pgd='2b2b25'),cut=.2)
# ------------------------------------------------------------ characters: the grid of the cover as generic raised marks; 0 and 1 where the straightened photos show them (rows 6.8 cm apart, x in cm read row by row). The rows hidden behind the left temple and the crown are filled like the right-hand side
NL=[5,4,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,4,3,4,5,5,6,20,20,20];NR=[8,6,5,4]+[3]*17+[4,5,6,8,0,0,0]
FL={0:'g-25.6 g-19.6 g-13.6 g-7.6 g-1.6 g4.4 g10.4',1:'g-31 g-26 0-21 1-16.5 0-12 0-7.5 1-3 0 1.5 1 6 0 10.5 0 15 1 19.5 g24.5',2:'g-38.5 g-34 0-28.5 g29.5',3:'g-39.6 1-36 0-32.5 1 27 0 30.6 g34.4 g39.5',4:'g-40.6 0-37.4 1-34.4 0 30.5 0 34.2 0 37.2 g40.6',5:'g-41 0-37.8 0-34.8 1 34.4 0 37.7 0 41',6:'g-41.4 1-38.2 0-35 0 34.7 0 37.7 0 41.2',7:'g-41.6 0-38.6 1-35.6 0-20.5 0 34.8 1 38.2 g41.8',8:'g-41.8 0-38.8 0-35.8 1 23 0 27.1 0 31.7 0 35 0 38.8 g42',9:'g-42 1-39 0-36 1 11.8 0 16 0 32.1 1 39 g42.2',10:'g-42 0-39 0 39.2 g42.2',11:'g-42 0-39 1-36.4 1 36.7 0 39 0 42.1',12:'g-42 1-39 1 39.5 0 42.2',13:'g-41.8 0-39.4 1-36.8 1 42.3',14:'g-41.8 0-39.2 0-36.3 0-33.2 0 35.1 0 38.5 s30.3',15:'g-41.6 1-38.8 0-35.5 0 41.5',16:'g-41.2 1-38.5 1-35 s21.4 s33.2 1 37.7 1 41.2',17:'0-38.3 0 37.3 0 40.6',18:'1-38 0-34 1-30.3 0-26.2 1 26 0 29.4 1 33.2 0 36.2 0 40.3',19:'1-33 0 32 0 35.7 0 40',20:'0-37.7 0-32.8 1-28.8 0 31.1 0 35.3 0 39.8',21:'0-32 0-27.4 1-23.6 0-20.3 1 25.5 1 29.6 0 34.2',22:'1-26.5 0-22.5 1-18.6 1-14.8 0 17.8 0 22.6 0 27.9',23:'1-25.8 0-21.4 0-16.4 0-12 1-6.8 1-2.6 0 2 0 7 0 12.4 1 16.5 0 21.8',24:'0-19 1-13.4 0-7.7 0-1.8 0 4 1 9.8'}
import re
b=kit.B('t');tr=BVHTree.FromPolygons(np.concatenate([M.P,K.P]).tolist(),np.concatenate([M.F,K.F+len(M.P)]).tolist());cnt=[0,0,0];rq=np.random.default_rng(17)
_gs=blur2(np.maximum(HF,0)*sst(.215,.24,_Y),24);_gy,_gx=np.gradient(_gs,HS)
def mark():
    """strokes that look like a character from a step away: 2-3 bars, 1-2 posts, sometimes a slanting foot"""
    Q=[];t=.040;ys=np.sort(rq.choice([-.40,-.20,0,.20,.40],rq.integers(3,6),replace=False))
    for y in ys:a,e=rq.uniform(-.44,-.26),rq.uniform(.26,.44);Q.append([(a,y-t),(e,y-t),(e,y+t),(a,y+t)])
    for x in rq.choice([-.27,0,.27],rq.integers(1,3),replace=False):l,h_=sorted(rq.choice([-.44,ys[0],ys[-1],.44],2,replace=False)) if rq.random()<.6 else (-.44,.44);h_=max(h_,l+.35);Q.append([(x-t,l),(x+t,l),(x+t,h_),(x-t,h_)])
    if rq.random()<.45:
        for k in(-1,1):Q.append([(k*.06-t,0),(k*.06+t,0),(k*.40+t,-.46),(k*.40-t,-.46)])
    return np.array(Q,float).reshape(-1,2),[t_ for i in range(len(Q)) for t_ in((4*i,4*i+1,4*i+2),(4*i,4*i+2,4*i+3))]
def put(ch,x,y,h,lift,side,lean=0.,m='lt'):
    """one sign tangent to the surface at (x,y): its row stays level, its height follows the slope"""
    P,F=mark() if ch is None else MO.glyph(ch,'tim',1)[:2];P=np.asarray(P,float);gx,gy=float(bil(_gx,x,y)),float(bil(_gy,x,y));gx,gy=np.clip(gx,-1.7,1.7),np.clip(gy,-1.7,1.7);u=unit((1,0,gx));v=np.array([0,1,gy]);v=unit(v-u*(v@u));n=np.cross(u,v)
    if ch:P=(P-(P.min(0)+P.max(0))/2)/np.ptp(P[:,1])*(1.06 if ch=='0' else 1.0,1);c_,s_=math.cos(rad(lean)),math.sin(rad(lean));P=np.stack([P[:,0]*c_+P[:,1]*s_,P[:,1]*c_-P[:,0]*s_],1)
    c=np.array([x,y,max(float(bil(HF,x,y)),0)]);Q=[]
    for a,e in P*h:
        r=tr.ray_cast(V(c+u*a+v*e+n*.05),V(-n))
        if r[0] is None or r[3]>.10:cnt[1]+=1;return
        Q.append(tuple(r[0]))
    Q=np.array(Q);top=Q+n*lift;MO.tri(b,top,F,m,False);cnt[2]+=len(F);cnt[0]+=1;e={}
    for t in F:
        for i,j in((0,1),(1,2),(2,0)):e[(t[i],t[j])]=1
    for i,j in e:
        if (j,i) not in e:
            o=np.cross(top[j]-top[i],n)
            if -o[1]>.35*abs(o[0]) or (ch and o[0]>0 and o[0]>abs(o[1])):MO.tri(b,[top[i],Q[i]-n*.002,Q[j]-n*.002,top[j]],[(0,1,2),(0,2,3)],side,False)
for i in range(28):
    yy=1.9118-.0683*i
    for j in range(20):
        if j<NL[i] or j>=20-NR[i]:put(None,-.557+.0601*j,yy,.062,.0070,'ld')
    for k,v_ in re.findall(r'([01gs]) ?(-?[\d.]+)',FL.get(i,'')):
        x=float(v_)/100
        if k=='g':put(None,x,yy,.054,.0065,'ld')
        elif k=='s':put(None,x,yy-(.030 if x<.25 else .02),.044 if x<.32 else .024,.0060,'ld')
        else:put(k,x,yy-.012+(.012 if i>21 else 0),.057,.0065,'dd',16*float(sst(.62,.38,yy))*np.clip(x/.2,-1,1)*(i<24)+rq.uniform(-3,3),'lt' if yy>1.2 else 'lb')
HT=Hard(b,dict(lt='b8a47b',lb='806b46',ld='5f5a46',dd='2e2a20'),cut=.2);print('characters',cnt,'tris',len(b.f),flush=True)
# ------------------------------------------------------------ lay everything down; soil, kerb, pebbles, name stone. Kerb line and slope of the ground read from a plan made of both photos (front flat, 9 cm higher at the far end)
for m in(M,S,K):m.P=world(m.P);m.dirty();m.__dict__.pop('_kd',None)
for h in(HP,HT,HE):h.b.v=[tuple(p) for p in world(np.array(h.b.v))]
RING=[(-.95,-.66),(-.88,-.78),(-.74,-.91),(-.60,-.95),(-.35,-.955),(0,-.955),(.29,-.925),(.525,-.84),(.595,-.70),(.64,-.45),(.665,-.10),(.685,.20),(.695,.60),(.69,.94),(.63,1.15),(.53,1.30),(.385,1.425),(.21,1.50),(-.15,1.55),(-.55,1.50),(-.85,1.30),(-.98,.95),(-1.0,.40),(-.99,-.20)]
NK_=40;kr=spline(RING,NK_+1,True);kc=np.array([-.15,.25]);gz=lambda x,y:.10*np.clip((y+.55)/1.42,0,1.15)*sst(1.72,1.45,np.hypot(x-kc[0],y-kc[1]))
b=kit.B('k');rk=np.random.default_rng(7)
for i in range(NK_):
    p,q_=kr[i],kr[i+1];d=unit(q_-p);n=np.array([d[1],-d[0]]);n=n if n@(p-kc)>0 else -n;g_=.0015;a0,a1=p+d*g_,q_-d*g_;w=.066+rk.uniform(-.006,.006);h=.020+rk.uniform(-.004,.005);G4=[a1,a0,a0+n*w,a1+n*w]
    if np.cross(G4[1]-G4[0],G4[2]-G4[0])<0:G4=G4[::-1]
    c_=np.mean(G4,0);V8=[(*u_,float(gz(*u_))-.03) for u_ in G4]+[(*(u_+(c_-u_)*.025),float(gz(*u_))+h) for u_ in G4];MO.tri(b,V8,[(4,5,6),(4,6,7)]+[t for k in range(4) for t in((k,(k+1)%4,4+(k+1)%4),(k,4+(k+1)%4,4+k))],'kb%d'%rk.integers(3),False)
MO.tri(b,[(-.195,-1.03,.021),(-.145,-1.03,.021),(-.085,-1.52,.021),(-.135,-1.52,.021)],[(0,1,2),(0,2,3)],'jt',False)   # the joint in the gravel in front
HK=Hard(b,dict(kb0='7f817f',kb1='727473',kb2='8b8c88',jt='857b69'),cut=.3)
def bed(P):
    """nearly flat soil; under the raised side of the book an earth bank: steep toward the front and right, where the photos show flat soil up to the book, gentle at the back and left, which no photo shows"""
    x,y,z=P.T;D=(R_@A(0,0,1));p0=world(np.array([[0,1.0,-.302]]))[0];zc=p0[2]-(D[0]*(x-p0[0])+D[1]*(y-p0[1]))/D[2]
    m=np.exp(-(np.maximum(x-.36,0)/.06)**2-(np.maximum(-.62-y,0)/.07)**2-(np.maximum(-.50-x,0)/.20)**2-(np.maximum(y-.75,0)/.24)**2)
    g0=gz(x,y);h=g0+.022+np.clip(np.minimum(zc-.012,.60)-g0,0,1)*m+.006*Noise(3,.25)(P)*sst(.02,-.06,poly2(x,y,kr[:-1]));return smax((z-h)*.6,poly2(x,y,kr[:-1]),.01)
E_=sculpt(bed,(-1.05,-1.05,-.03),(.75,1.6,.62),.016);E_.paint('5e4731',cav=.4,edge=.1,var=.18,dark='33281c',seed=21);E_.tone('4a5f28',np.clip(Noise(31,.16)(E_.P)*1.6-1.3,0,1)*.6);E_.tone('7a6148',np.clip(Noise(33,.10)(E_.P)*1.2-.7,0,1)*.6)
# grass tufts where the photos have them
b=kit.B('gs');rp=np.random.default_rng(5)
for cx,cy,n_ in((-.72,-.80,26),(-.62,-.84,16),(-.42,-.80,12),(.52,-.74,18),(.47,.78,20),(.52,1.02,26),(.60,1.12,14),(.44,1.18,14)):
    for _ in range(n_):
        a,r=rp.uniform(0,6.28),rp.uniform(0,.065);p=np.array([cx+r*math.cos(a),cy+r*math.sin(a)]);z0=float(gz(*p));l=rp.uniform(.05,.11);w=rp.uniform(0,3.14);e=np.array([math.cos(w),math.sin(w)])*.0045;t_=p+np.array([math.cos(a),math.sin(a)])*l*rp.uniform(.2,.8);MO.tri(b,[(*(p-e),z0),(*(p+e),z0),(*t_,z0+l)],[(0,1,2)],'gs%d'%rp.integers(3),False)
HG=Hard(b,dict(gs0='4f7a24',gs1='628c2e',gs2='3f641d'),cut=.3)
# packed pebbles: every stone a raised cell with a light middle and a dark joint
NA,NR=118,10;th=np.arctan2(kr[:-1,1]-kc[1],kr[:-1,0]-kc[0])%(2*math.pi);rr_=np.linalg.norm(kr[:-1]-kc,axis=1);o_=np.argsort(th);rin=lambda t:np.interp(t%(2*math.pi),th[o_],rr_[o_],period=2*math.pi)+.055
frac=np.r_[0,np.cumsum(np.linspace(1,1.55,NR))];frac/=frac[-1];PT=[];CC=[];FT=[]
rout=lambda t:1.80+.05*np.sin(5*t)
def gv(t,f,z,c):r=rin(t)+(rout(t)-rin(t))*f;x,y=kc[0]+r*math.cos(t),kc[1]+r*math.sin(t);PT.append((x,y,float(gz(x,y))+z));CC.append(c);return len(PT)-1
PC=[lin(h) for h in('a5a5a0','bcbbb4','84847f','cbcac5','9c9080','74746f')]
dk=lin('45443f');ed=[[None]*(2*NA) for _ in range(NR+1)];da=2*math.pi/(2*NA)
for k in range(NR+1):
    for j in range(2*NA):
        s_=(-1)**(j+k);w=.17/NR*s_ if 0<k<NR else 0;ed[k][j]=gv((j+rp.uniform(-.28,.28))*da,frac[k]+w+(rp.uniform(-.16,.16)/NR if 0<k<NR else 0),*((.014,PC[rp.integers(6)]*rp.uniform(.8,1.1)) if 0<k<NR and rp.random()<.36 else (.003,dk*rp.uniform(.6,1.3))))
for k in range(NR):
    for i in range(NA):
        j=2*i+(k%2);J=[j%(2*NA),(j+1)%(2*NA),(j+2)%(2*NA)];R6=[ed[k][J[0]],ed[k][J[1]],ed[k][J[2]],ed[k+1][J[2]],ed[k+1][J[1]],ed[k+1][J[0]]];c=gv((j+1+rp.uniform(-.2,.2))*da,(frac[k]+frac[k+1])/2,rp.uniform(.010,.022),PC[rp.integers(6)]*rp.uniform(.75,1.15))
        FT+=[(R6[q],R6[(q+1)%6],c) for q in range(6)]
PT=np.array(PT);FT=np.array(FT);nz=np.cross(PT[FT[:,1]]-PT[FT[:,0]],PT[FT[:,2]]-PT[FT[:,0]])[:,2];FT[nz<0]=FT[nz<0][:,[0,2,1]];GV=Mesh(PT,FT);GV.C=np.clip(np.array(CC),0,1)
class FarOnly(Hard):
    """nothing near; far away a plain cover in the mean colour of field and characters (the reduced field keeps only its brown corners)"""
    def tris(s):return np.zeros((0,3,3)),np.zeros((0,3)),np.zeros((0,3))
b=kit.B('fo');fq=world(np.array([(-.615,.035,.003),(.615,.035,.003),(.615,1.965,.003),(-.615,1.965,.003)]));MO.tri(b,[tuple(p) for p in fq],[(0,1,2),(0,2,3)],'fo',False);FO=FarOnly(b,dict(fo='667a7c'))
MS=None
def nst(P):
    q=(P-A(-1.72,-.55,.0))@(Rz(25)@Rx(-16));x,y,z=q.T;return rbox(q,(0,.055,.13),(.19,.075,.17),.012)+.004*Noise(4,.06)(P)*(y>-.012)
MS=sculpt(nst,(-2.05,-.9,-.05),(-1.35,-.1,.45),.009);MS.paint('8f918c',cav=.3,edge=.1,var=.12,seed=8,foot=('6d6450',.08))
b2=kit.B('n');RN=Rz(25)@Rx(-16)
def on_st(u,v):p=A(-1.72,-.55,0)+RN@A(u,-.024,v);return (p.astype(float),(RN@A(0,-1,0)).astype(float))
P_,F_,_=MO.glyph('悟','kai',1);MO.tri(b2,[on_st(u*.085,.225+v*.085)[0] for u,v in P_],F_,'nm',False)
[print(n,len(h.tris()[0]),end=' ') for n,h in dict(HE=HE,HP=HP,HT=HT,HK=HK,HG=HG).items()];ar=lambda m:np.linalg.norm(np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]),axis=1).sum()
W=[(M,17300),(S,1600),(K,len(K.F)+50),(E_,1300),(MS,260),(GV,len(GV.F)+60)];BUD=sum(n for _,n in W)
for m,n in W:m.share=n/ar(m)
save('mon_wu',[M,S,K,HE,HP,HT,HK,E_,GV,HG,FO,MS,Hard(b2,dict(nm='4f6a62'))],near=BUD,far_=900,ao=.5)
