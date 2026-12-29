"""mon_wenyiduo: Wen Yiduo by Qian Shaowu (1986), rough red granite, seated with the pipe; plinth, name wall. Sizes from a camera fit of two photos (research/sc_wen_ma.md).
Origin = as before: middle of the plinth at x -.10; front -y. All metres."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import sckit as SK
import zlib,base64
from itertools import combinations
_red=SK.reduce_;ROUGH=[0]
# head: keep > .9 (eyes, moustache edge) stays at full density
def thin(P,F,n,keep,k0=1.75):
    """n triangles, much denser where keep is 1: an even reduction first, then only the rest is thinned"""
    p,f=_red(P,F,min(len(F)-1,int(n*k0)),None if k0==1.75 else (keep>.9)*1.);t=KDTree(len(P));[t.insert(v,i) for i,v in enumerate(P)];t.balance();k=keep[np.array([t.find(v)[1] for v in p])];k=(k>.5)*1. if len(P)==ROUGH[0] else np.where(k>.9,1.,np.where(k>.5,.80,0.));return _red(p,f,n,k)
def even(P,F,n,keep=None):
    """rough stone wants an even mesh (its grain is one triangle wide): reduce a slightly noisy copy, then go back to the surface"""
    red=_red if keep is None or n<4000 else thin
    if len(P)!=ROUGH[0] or n<4000:return red(P,F,n,keep,1.76) if red is thin else red(P,F,n,keep)
    N=SK._normals(P,F);p,f=red(P+N*(np.random.default_rng(1).normal(size=len(P))*.0016)[:,None],F,n,keep);t=BVHTree.FromPolygons(P.tolist(),F.tolist());return np.array([tuple(t.find_nearest(V(q))[0]) for q in p]),f
SK.reduce_=even
from mathutils.geometry import tessellate_polygon
# ------------------------------------------------------------------ chisel work
def cells(P,cell,seed=1,stretch=None):
    """nearest and second jittered site of every point: (site index hash, vector to the site, edge distance). stretch = 3x3 matrix applied first (long chips)"""
    Q=P@np.asarray(stretch) if stretch is not None else P;Q=Q/cell;I=np.floor(Q).astype(int);b1=np.full(len(P),9.);b2=np.full(len(P),9.);v=np.zeros((len(P),3));hs=np.zeros(len(P))
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for dz in(-1,0,1):
                J=I+(dx,dy,dz);n=(J[:,0]*73856093^J[:,1]*19349663^J[:,2]*83492791^seed*2654435)&0x7fffffff;r=lambda k:((n*(1103515245+k*12345)+k*987654321)&0x7fffffff)/2147483647.
                s=J+np.stack([r(1),r(2),r(3)],1);w=Q-s;l=np.einsum('ij,ij->i',w,w);k=l<b1;b2=np.where(k,b1,np.minimum(b2,l));b1=np.where(k,l,b1);v[k]=w[k];hs[k]=n[k]
    return hs,v,np.sqrt(b2)-np.sqrt(b1)
def chips(M,cell,amp,seed=1,stretch=None,edge=.35):
    """displacement of a surface knocked off in flat chips: every cell its own tilted plane"""
    h,v,e=cells(M.P,cell,seed,stretch);r=lambda k:((h*(48271+k*7919))%65521)/65521.*2-1;t=np.stack([r(1),r(2),r(3)],1);return amp*(np.einsum('ij,ij->i',t,v)*.9+.35*r(4)-edge*np.exp(-(e/.10)**2))
G=.21   # top of the plinth
# ------------------------------------------------------------------ lettering: outlines of the brush strokes, drawn after the photos (wall x from the left edge, z from the ground), 1/2000 and 1/4000 m
W_WALL=r"""c-l3YTa2C8Rmb<a&$(aboS8G@@i=xS&e(05v=s<iNTjL~MU_esmlve=4S_@@gy5|&AOvqHNFad_AjAtGwGS1v2o;Es)h4D<N)i$$w&TlW?3wX+Zs&g8{Qmzl_~@JSo$uRw?R8)OwfvRvTlN2~y%Ue)VVuW)9LGV7aTF)<EM~$}?%#?>@ig|h8^q=CfOj9qRQSi34M(vY4q_q9xsJK?uO1p96V^kUzjZ!EzPCav)Ob<|<q%^%JdU;SVO$D>m<)$}k7704gVz6;PL1z8&z8dNSP8?}<ctjaGGPh&rSK$P=fq+-iEZAl@TLT%YB-Ib;J(a#KJ3J=hCbhcJ=u^CotOv{s3$@?T=tU;cUkC^kRs2iGo;LgDc_0ELkrSD3L0g&E`=2+wZby{%Fw8UJ-Gbc@aeU;Ydth`79Yg_iZ`KfKS~2*PC8=64qV=W(n(As&nfQ)-1TAu-jnEd!Wn}&<(w+-GjJF=zhljOKfZ=N#KS0FU{8^=+g!<T2ETLY6nUD1n-nLOtlKQ|r`S7+yL|8P_84h&`i%WKc8I$ge{1}@#GVFkmZ4D#KOMdZl^mSZp(8E42S*RE@*aDK@H@6vx|}{hk{#|&koYV<MuH>s*uhdG-b~{j=Z}!%3D57v+sHKFzH1-r^EL&&uVSw<>r0$og!YPUm%uv1cm)m@l4ZG*b+YI&8Q$RRd+7EC-!r7j!SQC;;BS>{35lKy&+>Z}O=Z!?^T^lc={#QKv?iXj4E0rhU%>v)W7RT}r-Jl<n>Akvzux*Gv2YmQh)?4VI_SXfgew{DBFiWa(a8|IJVcfq;-DW7pm~h<P0@A|pDOXGa94zS6&VIRKjq95*1yaCJ+#(AD^oN#=I;>MM)3vKY$Is}?JpBAMJQcBBRS-hCq9TDnv(*Wy2A4UvbT`!vyP=RYrc+LikCL;FF`4TbQ36ih#ZgbshhDC-j8c&rUHHW!wT;!$XJDzJfV!&X6#$?ffl-NJ5F+}QFLecoglVLoK^|@oP5Ii186RVuh;*zrg)1;^)XUC#NP+DQ88TPc{zNe^(Qq^pYyzrpNx>}z%elPGo77+l4O&Au33wpuYa?45iO>We8Q@Zy{!}P5O)VrrxoF~hTn+iQtKCLC3r|e{Sm7s$ew^!Ic(NH#pwxX&NxvqJAqP%&k!2&+96No`06TL<k3xveV=Kq*HS?=CagMR$COp#JumND3pHsy1Vus*pV0m+JIm<m@9N*KCgHq>hUCc;Jmm}F^Q}Lw_M&{Kiw+N=qo`8MDDwOG-X#7z9L|tIx|?FTLuj6|O7b6?-w~PSDBeZJ6C@O^19ped#rjV<F>*b^BTljZ9J?+dk)pq8YrY&liFON)u}fr;GWNaT_#MM(0n1+GE(w)lkiPp^e~C|%^($EaGO{$#_f_<;&8l^zRF0@2b(Qn-Xh1ph6bZX<@H*db;0p&xeIHtfa8?fAX}(xZV~@P+fOJ2OZ{jz*<cjgRjt59C`_=K;7m0{`_+I;QWyabh=he}>GN*ib!E2F>oo3~iTd!A+Sk-feO~T1OF;`>H%sH$I56RGX1orSddEgxTjd+)WPK~R93}yJsvaVq{VpQFT==dmZ@wQFWl!H8=fozE&tBGFGdhc>_!WMZ<b{muFx?CxH*AR^)*sXdpwe+%Tf|b|FLf>xRsL0a-&x=r%Ehl`A;O#Vy>=Culbxce-<=7F_bKTg2-lCEyx*qeU$2wJt9(Fu-4a#zUBj~&-{__!BAG5Ycmf3eyRnhAf>ss)*X)dQxxvYQ{rtvv^NL4ju-U~r-zRTyHqbTnhQz9Z)_%v+2<EX5jArn=|-)C@^CP!bgCZyXT+$r*vJ5{lJ)>Yb>sEO5;2Re9Z*S?;{2CCo*{$}iPJMqgwG=Dz4+PYr3OC%^y^jQ5qe^2=+${$-&Szy_g=%R;R^z<GvrKo!vyS7&m?J4@NLRmf_l%TxbLs$Lyfupa7v?)^=S(_!YN`=a^jHQ(0a_A^+udMMV@A{pE+Gcpc^-k5gO$@GcM#iW^m_wN<8K%ygQ+Sb_qO!}=+kX3TJTfXsx?=XQO61%uRWBL7gmtPxXlx}Y3n{leiK;*=j-VJnLoFAE`9bq?WdxlmXJ&c-A{C@yZY%blzVp@H_Ft5<&V7=&&n0wH#6I6^|3SH6OLgp{`*3{Xe6gq&*TaqW^W_d+b;iDj<f*<XDCRn@VL5w~s$7jrmHreRKE>lYaJUZtRaZ4tz^su^6YV}_@0lfv=xb(Nq3S2k2tm2LO76Oh_pZa65YmhsaYSxYPMjDg&Rl1dO@-sO!WUZ`<$uCA?%~0GJf(|2bounKc!#wUxX<9hWqXCH>fC5fXiM4o58<xhIy<0>AH||QQdn23nygs0eEG1bL^JP}_LXUWg5PWGPO|el7^4l}+pSc&Y%DzlRX#B8P&Ssom!Pv0eztY5RPt|~yX%}Ya1}{oJJtSITenMTC?t$aZXxvpC_HgC9HPY@za)q9c@CPYcSExNQfRl{E-fsgjH4(Tf?WFMb^~i&3#;`Xm-gW37@N->%N=u&MECOEI`XZdg(B8lHoj6emG7inhvw*0m~=lXk854lxT0aKG-Rc+))U@*9}j*D5AAR-k5=v#7I>CZE(PWJ>^c9!7s4dMs!xok|Gf5EX~(fDy!AEX=p|%YVtp?B5<FF1tK|1da?uie%%R+gvghU2w@Ov0rk&Hr&``uHugL2wyeZ<51y299*58*BVd&cY<9G|?IAL{)dN6Yal1-AVEe2uE5$C1smnTLiM@DWNoO2PX!i`mHV->EN^}j0Vq?9q!j3^sA@)L0Ia@cMEUg=+)ulsR<GF4%eHHJLxaP9NvfxT@x^o`$S(|6)`(Cu-2+m%yT<~aUTc$fEz{!Ca@J%9}vV>`TpZr9!SG<jEn?-kB!;H}HhQVnXjMs?#=$E*4WRmrM*iK44x*-wPTegI$Zx;rbn8<Wo*I6^bdyF%lN{A5t1%EROpHFr2u-tWQTg)pl9cIkbzeIMDCE9D=G);;`mM#fQYRL)+5gJ+G#m1*RKtG2)pOU}8ZG1d1Fo^w|yUr5_)o0fNh@!qWcYN@~~dG;w9?YPD#o#)`X_DU%S1!0%B%u62Mda1QqdSL#O_Mby|>sy+`^DL7fY7bd|>iCL$3#+NaRmZISvBh7-rFyZsy(^OacP(8Ndsd8PC$4NA=-;I>oyMtAx3FxQcWpF$9UPx>S62<saK^-yaNyo{-I#63J?%DD`2^Lgj4W;YVBHqHgl8&y?ZMqm{Au8RHe-)^f`*>Ps=Ku^ULr)GX#D>!eC`f3XCz&6ccfU@W>qTuq<5wLu8-#)7#C*nBISuDQZM%ALZx-HxEyA#zaLs_3HKr^L4C(}YkyrF7~>3F)3>2?1$oMRR8yA1M(g*BMa~r}I>l>7?0*m&&YyMO|7NJIeXS^+EimUJP8ALuxz_$Sdxq}GM~;yf&|@vg!-eFg@ke-_vf&}ziMLq{=NP5voL0pD6d6ZQxCNhGcP)3hyU*$$VvnACs1u&6qnyQ4<2Oak2B%yJpGLFWP!S$GFbb{P_l}({H_ox7D#z8Z;w(~eAF3Wo+THgIAnQ&--GXQ+?hn~_Ol|xwXB`?F%l|}a=#|%yqs5BniLcLctr=OQh?J2rPTAdpym8>FrwEJe>>C9njGI%=q03x_pzh)t9$9y_*0iPXyrv3r3;q^8+1UQFW*k3t|FGmK!RNxH_NC&)o#I1~+<i28=xIvE5nHxJ(vFs{`(@$y4c-f(D4V2Q{m0l+Q8z)`%05{t%$)lXmvG`D)`DkJd+>V-Its+Vq8Hfo6llq|O*xD2pp&dSR!wMLV&9c>j4w$J;QnK%okdMDKIu-NZ!DdsnqGzTEYAv1U3cyoqw!q$vv$6i^$GII_s(Yo6>B&jKDTyMknYo-wv0TLQH9(^C+Zoh<c{l9u=|CM5z-KSB(Y=1x?9Y0Civ_kcL+)4u!b^Q%2;*b2SOmv!v9q)u!VIuII&?YtZ6_x+~68G%P5b}qO6_?Ial|*>sd0WYg#p(Do^AmmGCfXf|nuN2(KvHjoa@Ovc@~Ijj)QQSBFMDBcGs}(oj`ar{B6!NEtmY=4o16azFAr?Hh%xG3cQ)q9jjw&p+@+nWxSA33*zR3;A*}{L0#Y7Sv~G5^&$stV6D0oO*6hbqrPA$7r7Pi>+@Jwpg9D=7+57alU2)^7CvEwm9)jViISr`$Dhj)~kh@^)|LlJzGulm2Wh^SvYn@QG9A1kOUEa6jxlUwZG!-Z_&+!b1YGGl~<&wOWuu5dsE5yMF{JUYQIs?j7YKYK6<!gjjC>B%;hzZ{TB*PKmo&e<c?X96O187o^ageyrgG4@`ogKqvF0oXzvabljeU+{m2{3D5@TL`q4Me5+_YK+42N0?|iWXuN8M}74B7yD(Ajb@XS~kX=vZ5!-+bd!}ire&eN4a95^bIM$j*XpKDzzs1khSIb0$vW;vQ-s3$vi<`&LR;+ZR+_+5dUOh`KSoq19q%IY*UUrxFYZ#cSyLh|RCL}y9|i#|-f+<WetX6~q0$qzzY>b0M`TGjZ~_EcQ8PTF2|r!Ysu<ESpWhHtLG%WiYCAoP_sH>aNSm0US<o*us(e!2CR`6JH%oA|e2wbzj5*faS@_~{<C{>XJa<5{)rQXr4ikw$q$_~kMYD7~hPSDVi431ikWzOv4pdaAm+zQ%cfqbj`Vc~H-YtnOL$*nN{M)#BN8Pm4jPMv2exEv+?>tzi@}bw8ZOFNHGB;PuEI%pH4M)}7{UGD^oYlS=r2ioHpFTMn{AEqpzs*ZwsBA87QW^Z97rxnSQ&spqUWCnxS>`#pU4mY+1N-zB5$RU+$WEWJ>|0zKVw@7`rc*Ql$Ecgq7b3*Yv%Zf>mpZ}Fc!UDT9q$P;y(1EcOP-m>TZ_!Ttw9JyO)aRoYgcfljqqXW~|bX@31o#|uzWEwTY*zgofQ_2LIJK^0KwdHaA6eny$?Gl{pBVSaXEsUm#jIhG%_?&$ACOZ;Fr_P1wea#-GD7x#3NebRd?uS~gQVW0AjQ=7lTb@ufsY#J2PrLr4joqF>R(arQ`<48r{~uxQsCv_NLdYp)pT2BN+G$_QOTX%fdY&~UT=5IxNA1;o?z|sMda|LJ-x*R29l^>7RoBWv`-3HQZptPd<Fc{q({WsM3_{=k2Zx$MB>"""
W_PL=r"""c-keENpD+a7=@3o6FZ5gn>dM`rb*qF7FVI*stiR)PzDKvREeJeVha+86}v7#Ecpd&kXV&%L5NMIBDE3=P})G+CdD*O<HWIZ<2knLm*>04@^HW5ob#S{a9Y=rv(dWsY(jVJu|2YpHEn2r+N9QON-OeoNwb>PY4vSZGa6Z5O@5uz)vOn7+g;nST^m=$G73!U*iD`X*0Ge@R!~CA8rZ)UfV^sZ_5kE2$QfnTg>_7E<+<s@lGTI+<8ABPnzi_>aQc|4?0O(2l+xRrID?Kkm{xRB1$6mnZCZrgY1Rkk@DhA4>4IvRhBvUM=4lVK0K9du>#Q{F92gI5-J+;JsZ*Lq*}B~hqsf9XB?Eg(F}Ys_Er!hN_9Tq(z!uS)hx3%Str$j=KwU~3+}?#frq}T;&Z#siv-%6<DZN5GlPcR!c4TuzeM&tWgSi7{U^Q?jh{Eic4mszdNvN3&h++p%_iZLrH4A3Prr{f+IR)z^`kHoHONwR!uV;oQ+jxG5)7#{<3`-U4A*=~G<N!wu)FO8hpl)&YA+E=WzhPCf+_abVoN{FQ$Vz%-Nlq=`ldB7#wIqlxz9l`Qm0ShZBl5fjX29)j*s69Nq#;ZtC5d$eV=vtQn<^W_<q{c=sD;`J%&Wv)vk$<|;B}0cdiD`|=0U4+CaNNyo>vqnJw6>nQ4jFVRbQNHJESgZ+`gcjb7ik>hpfANKE#a%E(d5V!xXS4?iYBS(0h2E!yBig%!ySHkEqu%s(4;c@pTTy5z)2rdxKu-vmfAP9sU9J^#{tIl8FS-yhKbBs86txMPZ8H=ZW9fan|BQ^^jVa;k%EA0X`Wu`IySO0sn}~%jpGF5ACu(o8I)+%sJbqLN?jkqI$cy;SuX0*jd~o>tMGz*R+3db{n57<RB92j>~oABi>Eo>T>@OC)?cZQbTc^ETf?hb{<d8QqyOss0cC4s04zmM~|GeaPT*J#(4YOsiAroyahFIA;+w^&-yqqX4y^R%`6TS!6{KA1-jkWJxlX$6MqIrqM=JY`t=a)aqg|aHOZ=>rp<d<`Rs<*;fCv)9T>}YpQn0QRW3h1ov;Yc82dh0F0w?}LGPehXxroLMPkjeGscO4+s@CZ+|-zYHBXF}$o~|YJbv$j7*lC})7#>%bimF4<<5~b8h_2-^(rVX6UPC*8eX^>eL{7_(b45K!Y`NoBiI6*Gjp}nW^KpZ^t*`9XUSbJbfahI$v_H*s9f*lsbZla#p)9My3F^d+@2uP0k1OZSHrsldke-0)!D-%SKlpk9H$;iob|!zrGN1z*^kKe^^<TK56MqP)#T6K-LM{N^u!I&Zgbns-3AVHm^LnFEpk|7f-ds(q1=3G&|%~HdipwZsbOvwINc*0I;ORSAH4vSxNg}!=2-={dWc_#vrpX4<sp8!O!m<4^0m)|J+SxjBu4x_I%^+H4~KGiUI=^LWjC+i!P{eQ`1)e@JMS@lvq9g?vFDRXpL%wBvUvCwU0LE;tlZ+ns-0oAfTxQ%nI?jJ$!~E+a?Ui!*#OlE71Q5%SMjM!6bh@j1x`$Ff`1~cOrKb%!)#EgnXkMBl)4J35^<l(b318WPJQXQjvVJdZD2nTXNT@|b1Sgt>F-1sRSH*MqaF%iTmd7?^NarHp3m<t=NnW_OyB1}@!ZrN@?7WDH8=amak7?w*Nee8;-763h77%w2k%<wa4f9Z6ZpE!3|fSFTx-c!!>B#EdC(&NNjTrgJqzdmUexH5n6BjFUR>_qa}&Nc%#(1sY4&k`KT;zmsTWR;6p^@p=>GscNCSN"""
def loops(s,u):
    a=np.frombuffer(zlib.decompress(base64.b85decode(s)),'<i2').astype(int);o=[];i=0
    while i<len(a):n=a[i];d=a[i+1:i+1+2*n].reshape(-1,2);o.append(np.cumsum(d,0)/u);i+=1+2*n
    return o
def inside(p,c):x,y=c.T;x2,y2=np.roll(x,-1),np.roll(y,-1);m=(y>p[1])!=(y2>p[1]);return bool((m&(p[0]<(x2-x)*(p[1]-y)/np.where(m,y2-y,1)+x)).sum()%2)
def glyphs(b,L,x0,y,m):
    """flat gold strokes on a plane facing -y"""
    ar=[.5*np.sum(c[:,0]*np.roll(c[:,1],-1)-c[:,1]*np.roll(c[:,0],-1)) for c in L];sg=np.sign(max(ar,key=abs));O=[i for i in range(len(L)) if ar[i]*sg>0]
    for i in O:
        H=[j for j in range(len(L)) if ar[j]*sg<0 and inside(L[j][0],L[i])];V_=[[V((*p,0)) for p in L[k]] for k in [i]+H];pts=[p for v in V_ for p in v]
        for t in tessellate_polygon(V_):
            q=[(pts[k].x+x0,y,pts[k].y) for k in t];a=(q[1][0]-q[0][0])*(q[2][2]-q[0][2])-(q[1][2]-q[0][2])*(q[2][0]-q[0][0])
            if abs(a)>1e-9:b.face(q if a>0 else q[::-1],m)
# ------------------------------------------------------------------ body
def prof(z,pts):a=np.array(pts);return np.interp(z,a[:,0],a[:,1]).astype(np.float32)
def body(P):
    x,y,z=P.T
    # block of the gown from the seat down. The lap is turned to his left: its front runs back towards +x, more and more with the height
    x0=prof(z,[(.2,-.635),(.6,-.62),(.95,-.60),(1.15,-.52)]);x1=prof(z,[(.2,.465),(.45,.425),(.8,.355),(1.0,.30),(1.15,.24)]);y1=prof(z,[(.2,.43),(.6,.41),(1.0,.37),(1.2,.33)])
    a=prof(z,[(.2,-.435),(.444,-.375),(.70,-.29),(.84,-.225),(.93,-.20),(1.05,-.15)]);b_=prof(z,[(.2,.134),(.444,.10),(.70,.21),(.84,.29),(.93,.34),(1.05,.38)]);fr=(a+b_*(x+.09)-y)/np.sqrt(1+b_*b_)
    d=smax(smax(np.maximum(x0-x,-9),x-x1,.05),y-y1,.10);d=smax(d,fr,.16)
    d=smax(d,z-(1.055+.10*(y+.1)-.05*np.clip(x-.1,0,1)),.12);d=smax(d,-(z-G),.004)
    d=d+.022*np.exp(-((x+.08+.35*(z-.9))/.11)**2)*sst(.45,.8,z)*(y<.0)                                       # hollow between the knees
    # trunk, bent forward and turned to his left
    Ry_=Rz(16);t=un([ell(P,(-.15,.20,1.18),(.355,.315,.30),Ry_),ell(P,(-.16,.19,1.42),(.36,.300,.32),Ry_)],.12);t=smin(t,limb(P,(-.45,.12,1.565),(.0,.13,1.60),(.150,.150)),.10);t=smin(t,ell(P,(-.15,.17,1.66),(.24,.20,.19)),.09)
    t=smin(t,limb(P,(-.52,.06,1.24),(-.30,.10,1.20),(.18,.18)),.08)
    # his right arm: heavy sleeve, elbow out, flat underside just over the lap, forearm up
    R=un([limb(P,(-.485,.08,1.565),(-.660,-.035,1.27),(.145,.158)),limb(P,(-.665,-.05,1.262),(-.475,-.205,1.375),(.158,.138))],.05);R=smax(R,1.118-z,.03);R=smax(R,(P-A(-.462,-.225,1.415))@A(*unit((.45,-.55,.75))),.012)
    R=smax(R,(P-A(-.785,-.09,1.26))@A(*unit((-.93,-.36,.08))),.03);R=smax(R,(P-A(-.64,-.185,1.25))@A(*unit((-.25,-.96,-.12))),.03)
    R=smin(R,limb(P,(-.49,-.19,1.37),(-.440,-.295,1.515),(.114,.092)),.012);t=smin(t,R,.03);t=smin(t,d,.05)
    # his left arm: hangs from the shoulder, then lies across the lap; the wide cuff stands off the gown
    L=limb(P,(.075,.03,1.590),(.115,-.02,1.20),(.150,.160),flat=((1,.15,0),1.12))
    e=A(.115,-.01,1.13);c=A(-.130,-.285,.920);u=unit(c-e);n=unit(np.cross(u,(-.10,-.08,.22)));v=np.cross(n,u);q=P-e;U,W_,N_=q@A(*u),q@A(*v),q@A(*n);lw=np.interp(U,[-.1,.0,.36],[.165,.162,.138]).astype(np.float32)
    fa=smax(np.maximum(-U-.14,U-float(np.linalg.norm(c-e))),smax(np.abs(W_)-lw,np.abs(N_)-.088,.09),.012);L=smin(L,fa,.05)
    d=smin(t,L,.012);d=smin(d,limb(P,(-.13,-.20,1.00),(-.300,-.255,.79),(.062,.040)),.03)      # stone left under the hand on the lap
    # chest cut flat, facing a little to his left
    d=smax(d,-smax(-((P-A(-.24,-.122,1.50))@A(*unit((.24,-.95,.16)))),1.20-z,.03),.02)
    # high wrapped scarf: core, a tall band whose rim runs from behind the ear down under the beard, then the thick roll over the shoulders
    d=smin(d,ell(P,(-.24,.05,1.66),(.17,.15,.12)),.05);d=smin(d,limb(P,(-.24,.05,1.64),(-.315,.0,1.82),(.135,.090)),.03)
    c=chain(P,[(-.428,.075,1.848),(-.405,-.005,1.792),(-.338,-.064,1.726),(-.240,-.090,1.672),(-.155,-.070,1.690),(-.100,-.010,1.755),(-.090,.06,1.815),(-.20,.13,1.85),(-.36,.12,1.868),(-.428,.075,1.848)],[.046,.050,.052,.052,.052,.050,.050,.052,.048,.046],.03,flat=((0,0,1),.72));d=smin(d,c,.010)
    c=chain(P,[(-.47,.10,1.67),(-.44,-.02,1.620),(-.33,-.078,1.590)],[.080,.070,.052],.04);d=smin(d,c,.03)
    c=chain(P,[(-.11,-.035,1.680),(-.03,.03,1.71),(-.02,.15,1.735),(-.19,.21,1.745),(-.40,.18,1.70)],[.050,.076,.084,.084,.08],.04);d=smin(d,c,.03)
    d=smin(d,limb(P,(-.04,.10,1.66),(.13,.10,1.56),(.12,.12)),.08)
    return d
# ------------------------------------------------------------------ head
HC,HS=(-.297,-.116,1.953),1.762;HR=Rz(38.6)@Rx(15.7)@Ry(-19.4)
def hullf(pts):
    P=np.array(pts,float);S={}
    for t in combinations(range(len(P)),3):
        n=np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]]);l=np.linalg.norm(n)
        if l<1e-6:continue
        n/=l;d=(P-P[t[0]])@n
        if (d>=-1e-6).all():n=-n
        elif not(d<=1e-6).all():continue
        S[tuple(n.round(3))]=(P[t[0]],n)
    return list(S.values())
LOW=hullf([(-88,8,50),(-62,38,84),(30,50,70),(66,54,46),(95,20,35),(95,15,72),(90,0,110),(94,-27,88),(92,-32,56),(84,-20,2),(-47,-41,118),(-8,-90,100),(-55,-43,107),(-20,-89,90),(-64,-60,33),(42,-97,92),(80,-70,60),(-60,-48,-12),(-40,-78,-24),(45,-85,-30),(76,-40,-20),(-72,14,-10),(-63,32,6),(-53,31,37),(-40,30,51),(-20,35,59),(4,37,62),(20,46,57),(42,46,45),(58,42,32),(76,25,2),(79,20,-28),(74,8,-48),(74,-30,-50)])
TOP=hullf([(78,-9,137),(47,-26,142),(43,-80,133),(8,12,135),(30,50,70),(62,46,94),(-62,38,84),(90,0,108),(80,-60,80),(20,-90,80),(-30,-40,80)])
def pl(q,p,n):n=unit(n);return (q-np.array(p,np.float32))@n.astype(np.float32)
def hedron(q,pts,k=4.):
    d=None
    for p,n in pts:e=pl(q,p,n);d=e if d is None else (smax(d,e,k) if k else np.maximum(d,e))
    return d
def hairf(q):
    """hair, head frame mm: two hewn blocks, corners triangulated from four photos"""
    d=np.minimum(hedron(q,LOW,1.2),hedron(q,TOP,1.2));x,w,z=q.T
    return smax(d,-np.maximum(np.maximum(z-6,-w-34),w-20),4.)      # ear free
EA=28
ip=lambda X,*pts:np.interp(X,[p[0] for p in pts],[p[1] for p in pts]).astype(np.float32)
FT=Rz(-1.)
def soft(X,r):return np.sqrt(X*X+r*r)-r
def lids(X):
    """edge of the upper lid, edge of the lower lid, front of the eyeball (head mm) over the distance X from the middle"""
    we_=ip(X,(4,70),(10,72.5),(16,76),(22,77.3),(28,76.6),(34,73.8),(41,68.6),(48,61.5),(55,54),(62,46))
    zu=ip(X,(8,-7),(10.5,-3.),(12.5,.5),(15.5,3.7),(20,5.3),(26,5.2),(34,3.6),(42,1.),(48,-1.8),(54,-5));zl=ip(X,(10,-1.4),(16,-3.2),(26,-4.9),(34,-5.0),(42,-3.8),(49,-2.2),(54,-4));return zu,zl,we_
def headf(P):
    """face as solid forms, head frame mm (x own left, w forward, z up; mirrored in x). Heights triangulated between the bust and the face photo"""
    if far(P,HC,.46):return ln(P-A(*HC))-.40
    q0=hframe(P,HC,HR,HS);q=q0@FT;x,w,z=q.T;X=np.abs(x);p=np.stack([X,w,z],1);Xs=soft(X,6.)
    # masses: broad forehead, jaw in flat planes, neck
    fo=smax((((X/71)**2.05+(np.abs(z+5)/75)**2+(np.abs(w-10)/75)**2.4)**.4-1)*62,-(z-1),9.)
    fa=hedron(p,[((30,75.,-28),(.38,.92,-.05)),((54,59,-24),(.75,.66,-.05)),((49,60.5,-19),(.68,.62,.42)),((30,74,-17),(.36,.86,.36)),((69,22,-12),(.98,.19,-.10)),((65,22,-72),(.76,.18,-.60)),((44,59,-98),(.55,.70,-.40)),((0,60,-122),(0,.45,-.9)),((0,0,20),(0,0,1)),((0,-40,0),(0,-1,0))],9.)
    d=smin(fo,fa,12.);d=smin(d,limb(p,(0,-14,-40),(0,-34,-190),(54,58)),14.)
    # brow: one heavy ridge, nearly straight, dropping outward; the socket is cut in under it
    zb=ip(X,(0,12),(10,16.5),(22,19.5),(33,19.5),(45,15.5),(56,9.5),(64,5));fr=sst(30,45,w)
    d=d-1.0*np.exp(-((z-zb-6.5)/8.5)**2)*sst(70,56,X)*sst(2,14,X)*fr
    so=hedron(p,[((36,66,21),(0,-.10,1)),((36,66,-8),(0,-.45,-.9)),((10,66,0),(-.90,-.42,0)),((58,56,0),(.80,-.60,0))],4.);so=smax(so,-(w-ip(X,(10,64),(17,69.5),(27,73.5),(37,71),(46,65.5),(52,62),(57,62)))*.85,2.);so=smax(so,z-zb,1.2);d=smax(d,-so,3.)
    # eye: relief over one curved surface we_: round ball, heavy upper lid with an undercut lower edge, rim of the lower lid, pouch with fine wrinkles. Edges from the face photo (bust photo averaged in)
    Ey=Rz(-38);zu,zl,we_=lids(X)
    inn=9.5-X;out=X-52.;sl=ip(X,(14,1),(28,.93),(40,.80),(52,.70))
    eb=smax(smax(smax((w-(we_-1.8+2.2*np.exp(-((X-27)/9.5)**2)-.052*(z-1.5)**2))*sl,np.abs(z)-13,1.),inn+1.,1.5),out+3,1.5)
    t=np.clip((z-zu)/(ip(X,(12,13.5),(20,15.5),(30,15.),(40,11.5),(50,5.))-zu),-.2,1.5);ub=we_+(2.1+2.3*np.sin(np.clip(t,0,1)*np.pi))*ip(X,(34,1.),(50,.45))-5.5*sst(.55,1.25,t)*ip(X,(12,1.),(30,1),(48,.4))
    up_=smax(smax(smax(smax((w-ub)*sl,zu-z+.18*(we_+2.4-w),.7),z-19,2.),inn-1.5,3.),out-2,4.)
    y_=(zl-z)/ip(X,(10,.5),(20,.85),(30,1.),(42,.8),(50,.5));lb=we_+ip(X,(12,.3),(24,1.6),(38,1.6),(50,.0))+.5*np.sin(np.clip(y_/4.5,0,1)*np.pi)-(1.6*np.exp(-((y_-5.5)/1.3)**2)+1.4*np.exp(-((y_-11.2)/1.1)**2)*sst(20,28,X))*sst(51,45,X)*sst(11,17,X)-.07*np.maximum(y_-4,0)**1.35-.7*np.maximum(X-46,0)
    lo=smax(smax(smax((w-lb)*sl,-y_,.8),y_-24,4.),out-3,3.)
    bk=30-w;d=smin(d,np.maximum(lo,bk),5.);d=smin(d,np.maximum(eb,bk),.4);d=smin(d,np.maximum(up_,bk),1.)
    # cheek: heavy bag, hanging over the furrow that runs from the nose wing
    d=smin(d,ell(p,(30.5,42.5,-31),(31,32,21),Ey),4.);d=d+1.9*np.exp(-((z+37.+.72*(X-19))/2.4)**2)*sst(15,21,X)*sst(56,42,X)*sst(28,40,w)
    d=smin(d,limb(p,(53,50.,-10.5),(63,20,-3),(10.5,9.)),8.);d=smin(d,ell(p,(50,45.5,-30),(17,19.,17),Rz(-45)),8.);d=smin(d,limb(p,(54,37,-24),(56.5,12,-33),(15.5,14.)),9.);d=smin(d,ell(p,(43,36,-50),(23,25,27),Rz(-35)),10.)
    d=d+3.8*np.exp(-((X-17.5)/5.5)**2)*sst(-41,-28,z)*sst(-7,-16,z)*fr      # hollow between eye, cheek and nose
    # nose: broad flat bridge, tip block, wings, flat underside with nostrils
    n=hedron(p,[((0,84.5,-2),(0,.935,.355)),((11.5,89,-20),(.62,.72,.30)),((19,82,-36),(.93,.33,.18)),((0,94.5,-36.),(0,.55,-.83)),((0,96.5,-34),(0,1,.0)),((0,80,12),(0,.3,1))],1.6)
    n=smin(n,smax(ell(p,(15.,78.5,-36.5),(7.6,11.5,8.6),Rz(-12)),-(z+45),1.5),1.6)
    d=smin(d,smax(n,-(w-46),1.),2.5);d=smax(d,-ell(p,(10.,87.5,-44.),(5.2,6.5,4.6),Rz(-14)),1.)
    # moustache: a solid wedge out to the tip of the nose, sharp lower edge, corners down; all under it cut back
    ze=-65.5-.0070*Xs**2;we=94.5-.15*Xs-.0110*Xs**2;sl=.62*np.exp(-(X/24)**2)+.04
    top=(w-(we-np.maximum(z-ze,0)*sl))*ip(X,(0,.8),(20,.80),(45,.75));m=smax(smax(top,ze-z+.12*(we-w),1.8),smax(X-40-.25*(z+84),40-w,2.),9.);m=smax(m,z+44+.45*np.maximum(X-14,0),4.)
    cut=smax(smax(z-ze-.12*(we-w),X-45,5.),-(z+94.),3.);d=smax(d,-smax(cut,-(w-(we-ip(X,(0,11.5),(24,9.5),(46,5)))),2.),1.);d=smin(d,m,ip(X,(25,1.5),(44,8)))
    # lower lip, full, corners down; hollow under it
    zq=z+.0055*X**2;pq=np.stack([X,w+.006*X**2,zq],1);d=smin(d,ell(pq,(0,70.3,-77.3),(29,15.5,7.5)),1.)
    # beard: one tuft from a crisp top edge under the hollow down into the scarf
    d=smin(d,hedron(p,[((0,88,-106),(.0,1,.06)),((21,84,-104),(.40,.91,.0)),((35,63,-106),(.96,.26,-.12)),((0,86,-95.),(0,.30,.95)),((0,82,-150),(0,0,-1)),((0,20,-100),(0,-1,0)),((0,87,-126),(0,.80,-.60))],2.5),2.)
    # ear: rim, hollow, lobe
    e=ell(p,(75,-14,-27),(7.5,20,28),Rz(EA));e=smax(e,-ell(p,(86,-10,-23),(13,11,17),Rz(EA)),1.2);e=smin(e,ell(p,(76,2,-26),(5,4.5,7)),2.);d=np.where(x<0,smin(d,e,3.),d)
    # frown furrows between the brows
    for a_,b_,t_ in(((4.5,7),(2.8,36),1.9),((11,16),(15,36),.8)):t=np.clip((z-a_[1])/(b_[1]-a_[1]),0,1);d=d+t_*np.exp(-((X-(a_[0]+(b_[0]-a_[0])*t))/2.0)**2)*sst(a_[1]-4,a_[1]+3,z)*sst(b_[1]+3,b_[1]-12,z)*(w>40)
    # spectacles: raised band over the root of the nose, flat bars at the temples
    d=smin(d,chain(p,[(0,87.4,1.5),(5.,86.6,1.5),(8.6,82.,.8)],[2.8,2.7,2.2],1.),.4);
    for a_,b_ in((A(56,62.5,.5),A(66,48,1.)),(A(66,48,1.),A(75.5,20,2.))):v=unit(b_-a_);Rr=np.stack([np.cross(v,(0,0,1)),v,(0,0,1)],1);d=smin(d,rbox(p,(a_+b_)/2,(4.,float(np.linalg.norm(b_-a_))/2+.8,5.),1.,Rr),.6)
    h=hairf(q0);return smin(d,h,.6)*.001*HS
_hr=hand((-.430,-.300,1.485),(.0,-.62,.79),(.12,.78,.62),'R',1.60,curl=((34,80,40),(36,82,40),(37,83,41),(39,84,42)),spread=.2,thumb=30)
_hl=hand((-.150,-.245,1.035),(-.54,-.20,-.80),(.40,.70,-.60),'L',1.70,curl=((8,12,6),(8,12,6),(8,13,6),(9,14,7)),spread=-.3,thumb=0)
def pipe(P):
    a,c=(-.478,-.360,1.62),(-.490,-.372,1.80);b=smax(limb(P,a,c,(.030,.047)),P[:,2]-1.742-.12*(P[:,0]+.485),.003);b=smax(b,-limb(P,(-.485,-.368,1.72),(-.490,-.372,1.80),(.022,.031)),.003);return smin(b,limb(P,(-.480,-.362,1.668),(-.300,-.218,1.672),(.024,.008)),.012)
def hands(P):
    return un([smin(smin(_hr(P)-.0028,pipe(P),.006),limb(P,(-.46,-.265,1.42),(-.435,-.315,1.50),(.060,.056)),.02),smin(_hl(P)-.0050,limb(P,(-.08,-.23,1.03),(-.155,-.29,.99),(.072,.064)),.02)],.001)
JIT=.0015   # pick marks of the point chisel, one per vertex of the light mesh
def crease(name,nf):
    """second pass over the saved near level: the first nf triangles are the point-chiselled gown (every triangle becomes a small break with its own plane and tone); the hair gets hard edges between its planes; face and hands keep their fine normals"""
    f=DIR+name+'.npz';z=dict(np.load(f));P,N,C,F=(z[k+'1'] for k in 'PNCF');P=P.astype(float);C=C.copy();r=np.random.default_rng(3).normal(size=len(P));r=np.clip(np.where(r<0,r*1.35,r*.8),-2.6,1.5);calm=lambda Q:1-.88*sst(.36,.22,np.linalg.norm(Q-np.array([-.27,-.06,1.72+ZB]),axis=1));r*=calm(P);v0=np.unique(F[:nf]);P[v0]+=N[v0]*(r[v0]*JIT)[:,None];C[v0]*=(1+.10*r[v0])[:,None]
    c=P[F].mean(1)-np.array([0,0,ZB]);hair=np.zeros(len(F),bool);i=np.where((np.linalg.norm(c-np.array(HC),axis=1)<.36)&(c[:,2]>1.9))[0];hair[i]=hairf(hframe(c[i].astype(np.float32),HC,HR,HS))<1.5;hair[:nf]=False;R=hair.copy();R[:nf]=True;I=np.where(R)[0]
    g=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);a=np.linalg.norm(g,axis=1);u_=g/np.maximum(a,1e-12)[:,None];n=N[F[I]].astype(float);cm=calm(P[F].mean(1))[I];w=np.where(I<nf,.36*cm,.55)[:,None,None];n=n*(1-w)+u_[I][:,None]*w;n/=np.linalg.norm(n,axis=2,keepdims=True)
    t=1+.075*np.random.default_rng(8).normal(size=len(I));col=C[F[I]]*np.where(I<nf,1+(t-1)*cm,1+(t-1)*.5)[:,None,None];rest=np.unique(F[~R]);m=np.full(len(P),-1);m[rest]=np.arange(len(rest));k=len(rest)
    z['P1']=np.r_[P[rest],P[F[I]].reshape(-1,3)].astype('f4');z['N1']=np.r_[N[rest],n.reshape(-1,3)].astype('f4');z['C1']=np.clip(np.r_[C[rest],col.reshape(-1,3)],0,1).astype('f4');z['F1']=np.r_[m[F[~R]],np.arange(3*len(I)).reshape(-1,3)+k].astype('i4');np.savez_compressed(f,**z);print('  crease: vertices',len(P),'->',len(z['P1']))
def grain(M,a=.14,seed=5):
    r=np.random.default_rng(seed).normal(size=len(M.P));r=M.lap(r,2);r/=r.std();M.C=np.clip(M.C*(1+a*np.where(r<0,1.5,.8)*np.clip(r,-2,2.2))[:,None],0,1)
def lime(M,seed=31):
    n=Noise(seed,(.10,.10,.30))(M.P)*.6+Noise(seed+1,.035)(M.P)*.45;M.tone('c9a79c',np.clip((n-1.35)*1.5,0,.45))
NEAR=51900
COL=dict(blk='23282d',tile='1c262d',tile2='222c33',joint='a0967c',gold='c79a3c',pale='a9a496',plate='8f8468',conc='9a9384',back='3b3e3d',slab='a7a296',slab2='9d988c')
ZB=.15   # height of the paved platform; everything above is measured from its top
def site(b):
    """plinth of four slabs, wall of seven columns, stone blocks and kerb under the wall. x of the photo fit - 1.37, y + .795"""
    X=-1.37;x0,x1,y0,y1=.451+X,2.092+X,-.723,.795
    b.box(x0+.004,x1-.004,y0+.004,y1-.002,0,G-.004,'joint','b')
    for i in range(4):
        a,c=x0+i*.41025,x0+(i+1)*.41025;b.box(a+.0015,c-.0015,y0,y0+.02,0,G-.022,'blk','n');b.box(a+.0015,c-.0015,y0-.006,y0+.40,G-.020,G,'blk','b')
    for s_ in(-1,1):
        xx=x0 if s_<0 else x1
        for k in range(4):a=y0+k*.372;b.box(*((xx,xx+.02) if s_<0 else (xx-.02,xx)),a+.0015,min(a+.3705,y1),0,G-.022,'blk','x')
        b.box(*((xx-.006,xx+.41) if s_<0 else (xx-.41,xx+.006)),y0+.4015,y1,G-.020,G,'blk','b')
    b.box(x0+.412,x1-.412,y0+.4015,y1,G-.020,G,'blk','b')
    glyphs(b,loops(W_PL,4000),X,y0-.0028,'gold')
    text(b,'(',1.100+X,.088,.052,'gold','lat',y0-.0028);text(b,'1899',1.205+X,.088,.046,'gold','lat',y0-.0028);text(b,'-',1.281+X,.088,.040,'gold','lat',y0-.0028);text(b,'1946',1.362+X,.088,.046,'gold','lat',y0-.0028);text(b,')',1.440+X,.088,.052,'gold','lat',y0-.0028)
    text(b,'錢绍武作并书辞',.648+X,.056,.028,'gold','xing',y0-.0028);text(b,'清华大学',1.790+X,.086,.030,'gold','xing',y0-.0028);text(b,'敬立',1.925+X,.083,.030,'gold','xing',y0-.0028);text(b,'一九八六年四月',1.885+X,.045,.023,'gold','xing',y0-.0028)
    b.box(x1,x1+.004,y0+.03,y0+.21,.045,.185,'plate','x')
    # wall
    C=[0,.52,1.12,1.722,2.323,2.923,3.440,4.035];Z=[.296,.850,1.700,2.532];Y=y1;T=.42
    b.box(X+.004,C[-1]+X-.004,Y+.004,Y+T,Z[0]+.004,Z[-1]-.002,'joint','')
    for i in range(7):
        for k in range(3):b.box(C[i]+X+.003,C[i+1]+X-.003,Y,Y+.02,Z[k]+.003,Z[k+1]-.003,'tile' if (i*3+k)%2 else 'tile2','n')
    for xx in(X,C[-1]+X):
        for k in range(3):b.box(*((xx,xx+.02) if xx<0 else (xx-.02,xx)),Y+.001,Y+T,Z[k]+.002,Z[k+1]-.002,'tile2','')
    b.box(X,C[-1]+X,Y,Y+T,Z[-1]-.002,Z[-1],'blk','');b.box(X+.001,C[-1]+X-.001,Y+T-.01,Y+T+.002,Z[0],Z[-1]-.001,'back','')
    b.box(X,2.092+X,Y,Y+T,0,Z[0]-.002,'blk','b')              # closed foot behind the figure
    b.box(2.092+X,2.40+X,Y+.03,Y+T-.03,0,Z[0],'conc','b');b.box(3.66+X,3.90+X,Y+.03,Y+T-.03,0,Z[0],'conc','b')   # stone blocks; the gap between them is open
    for i in range(4):b.box(2.10+X+i*.52,2.10+X+i*.52+.515,Y-.10,Y+.02,0,.10,'conc','b')
    glyphs(b,loops(W_WALL,2000),X,Y-.0028,'gold')
    # paved platform: front edge 1.3 m before the plinth, right edge just past the wall (photo of 2005 or so)
    px0,px1,py0,py1=-1.95,2.72,-2.03,1.24;b.box(px0+.004,px1-.004,py0+.004,py1-.004,-ZB,-.004,'joint','b');n=4;w=(px1-px0)/n
    for i in range(n):b.box(px0+i*w+.002,px0+(i+1)*w-.002,py0,py0+.34,-ZB,0,'slab2','b')
    y=py0+.344;k=0
    while y<py1-.05:
        y2=min(y+.55,py1);o=(k%2)*.45;xs=[px0]+[px0+o+j*.93 for j in range(1,6) if px0+.2<px0+o+j*.93<px1-.2]+[px1]
        for a_,c_ in zip(xs,xs[1:]):b.box(a_+.002,c_-.002,y+.002,y2-.002,-ZB,0,'slab' if (k+int(a_*7))%3 else 'slab2','bn')
        y=y2;k+=1
def planes(M,cell,clip,mask=1.,seed=0,rounds=6,turn=1.6):
    """hew a mesh into flat planes: group its points by place and normal, then press every group onto its own mean plane (at most clip metres)"""
    r=np.random.default_rng(seed);N=M.lap(M.N,8);N/=np.linalg.norm(N,axis=1,keepdims=True);X=np.c_[M.P/cell,N*turn];S=X[r.choice(len(X),len(X)//30,replace=False)];n=max(8,int(M.h**2*len(M.P)/cell**2*1.3));C=[S[0]];d=np.full(len(S),9e9)
    for _ in range(n-1):d=np.minimum(d,((S-C[-1])**2).sum(1));C.append(S[d.argmax()])
    C=np.array(C);near=lambda Y:np.concatenate([(((y[:,None]-C)**2).sum(2)).argmin(1) for y in np.array_split(Y,len(Y)//2500+1)])
    for _ in range(rounds):
        a=near(S);C=np.array([S[a==k].mean(0) if (a==k).any() else C[k] for k in range(len(C))])
    a=near(X);m=np.maximum(np.bincount(a,minlength=len(C)),1);mean=lambda V_:np.stack([np.bincount(a,V_[:,k],len(C)) for k in range(3)],1)/m[:,None]
    c=mean(M.P);u=mean(N);u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-9);t=np.clip(np.einsum('ij,ij->i',c[a]-M.P,u[a]),-clip,clip)*mask;M.P=M.P+M.lap(u[a]*t[:,None],2);M.dirty();return M
def dressb(M):
    """the gown: broad planes with arrises, coat edge over the scarf end, fine pitting"""
    z=M.P[:,2];up=sst(1.0,1.15,z);near=sst(.34,.22,np.linalg.norm((M.P-[-.25,-.05,1.66])*[1,1,.9],axis=1));M.keep=sst(.62,.30,np.linalg.norm(M.P-[-.25,-.10,1.55],axis=1));planes(M,.17,.018,.95*(1-near))
    L_=[(-.105,0,1.73),(-.125,0,1.65),(-.150,0,1.58),(-.216,0,1.505),(-.300,0,1.457),(-.343,0,1.405),(-.348,0,1.32)];M.stroke(M.cast(spline(L_,24),(0,-1,0)),.050,.024,'step',taper=(.05,.10))
    M.disp(chips(M,.055,.0035,5)*(.5+.5*(1-up))+chips(M,.028,.0022,8,edge=.5)+(chips(M,.10,.0040,3))*(1-up))
def trim(M,f,d):
    """drop the triangles that lie deeper than d inside the field f"""
    k=(f(M.P.astype(np.float32))>-d)[M.F].any(1);F=M.F[k];u=np.unique(F);m=np.zeros(len(M.P),int);m[u]=np.arange(len(u));Q=Mesh(M.P[u],m[F]);Q.h=M.h;Q._n=M.N[u];Q.keep=M.keep[u] if hasattr(M,'keep') else None;return Q
def rows(H):
    """after painting: faint rows of the claw chisel down the cheeks, dark line round the eyeball and between the lips"""
    q=hframe(H.P,HC,HR,HS)@FT;X,w,z=np.abs(q[:,0]),q[:,1],q[:,2];s=75*np.arctan2(X,np.maximum(w,1))+.30*z+2.2*Noise(51,45)(q);a=np.sin(s*2*np.pi/8.)*np.clip(.75+.5*Noise(52,24)(q),0,1.3)*sst(20,30,X)*sst(80,66,X)*sst(-15,-22,z)*sst(-80,-58,z)*sst(5,20,w)
    H.C=np.clip(H.C*(1+.09*a)[:,None],0,1);H.P=H.P+H.N*(a*.0005)[:,None];H.dirty()
    zu,zl,_=lids(X);o=sst(10,14,X)*sst(50,45,X)*(w>50);H.tone('5c3234',o*(.72*np.exp(-((z-zu)/1.1)**2)+.65*np.exp(-((z-zl)/.9)**2)+.50*np.exp(-((zl-z-5.6)/1.)**2))+.40*np.exp(-((z+86.3+.0055*X*X)/1.5)**2)*sst(30,22,X)*(w>62))
def dress(H):
    """tool work on the head: broken planes and rows of the point chisel on the hair, fine even pitting on the face"""
    q=hframe(H.P,HC,HR,HS);h=sst(3.,.6,hairf(q));d=(chips(H,.070,.0028,21)+chips(H,.024,.0014,22)+chips(H,.011,.0011,26,np.diag([.45,.45,1.6])))*h
    X,w,z=np.abs(q[:,0]),q[:,1],q[:,2];b=sst(-90,-97,z)*sst(48,40,X)*sst(38,46,w);d=d+b*(chips(H,.020,.0030,31,np.diag([1.5,1.,.6]))+chips(H,.010,.0014,32));fc=(1-h)*sst(-4,8,w)*(z>-118)*(1-.8*sst(1.35,.9,np.hypot((X-31)/19,z/9)));d=d+fc*(chips(H,.016,.00030,41,np.diag([1.,1.,1.6]),edge=.1));H.disp(d);H.keep=np.where((h<.3)&(w>4)&(z>-115),.7,0.)+.3*((np.abs(X-31)<21)&(z>-16)&(z<12)&(w>44)&(w<84)|(X<38)&(w>62)&(np.abs(z+66+.007*X*X)<3)|(X<30)&(w>68)&(np.abs(z+78+.0055*X*X)<8));return h
if __name__=='__main__':
    T=[]
    M=sculpt(body,(-.95,-.70,.17),(.62,.62,2.0),.0055)
    dressb(M)
    M.paint('966562',cav=.65,edge=.25,var=.12,dark='5c3234',streak=.10,top=('b98d84',.22),foot=('8a6f66',.10));lime(M);grain(M,.12);M.share=1.;ROUGH[0]=len(M.P)
    H=sculpt(headf,(-.56,-.36,1.58),(.02,.20,2.32),.0025);HA=sculpt(hands,(-.62,-.62,.62),(.02,-.05,1.80),.0034)
    H.smooth(4,sst(1.5,4.,hairf(hframe(H.P.astype(np.float32),HC,HR,HS))));dress(H);HA.disp(chips(HA,.020,.0013,24)+chips(HA,.010,.0007,25))
    H=trim(H,body,.016);HA=trim(HA,body,.016)
    for m,sh in((H,15.2),(HA,4.)):m.paint('9a6864',cav=.62,edge=.15,var=.03,dark='5c3234',top=('b98d84',.2),cs=(.008,.026));grain(m,.11);m.share=sh;rows(m) if m is H else None
    b=B('w');site(b);Hd=Hard(b,COL,.30)
    for m in(M,H,HA):m.P=m.P+np.array([0,0,ZB]);m.dirty()
    for h in(Hd,):h.b.v=[(x,y,z+ZB) for x,y,z in h.b.v]
    save('mon_wenyiduo',[M,H,HA,Hd],NEAR,1150)
    if not DRAFT:
        ar=[m.share*np.linalg.norm(np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]),axis=1).sum() for m in(M,H,HA)];print([round(NEAR*a/sum(ar)) for a in ar]);crease('mon_wenyiduo',int(NEAR*ar[0]/sum(ar))-4)
