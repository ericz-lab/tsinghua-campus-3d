"""An anatomical nude figure as a field (for sc_houyi / sc_xingjian / sc_rider): from sc_anatomy import *
B=Body(J,s=1.4,fem=0,m=1.); f=B.field(P). J: joints in world metres (sl sr el er wl wr pl pr kl kr al ar), nk = neck base over the spine, tf/pf = where chest / pelvis look, fl/fr = where the toes point, ul/ur = foot 'up' (away from the sole).
s = scale (1 = a person of 1.80 m). m = muscle definition. Every part works in life-size metres in its own frame: x = outward (away from the body), y = front, z = down the limb."""
from sckit import *
def frame(z,y,x=None):
    """rows->columns matrix with z exact, y as near as possible, x = towards the hint x (may be a mirror frame)"""
    z=unit(z);y=np.asarray(y,float);y=unit(y-z*(y@z));q=np.cross(y,z)
    if x is not None and q@np.asarray(x,float)<0:q=-q
    return np.stack([q,y,z],1)
class Seg:
    def __init__(s,a,b,front,out,sc):s.a=np.asarray(a,float);s.b=np.asarray(b,float);s.R=frame(s.b-s.a,front,out).astype(np.float32);s.s=sc;s.L=float(np.linalg.norm(s.b-s.a))/sc;s.c=(s.a+s.b)/2
    def loc(s,P):return ((P-A(*s.a))@s.R)/s.s
    def w(s,x,y,z):return s.a+s.R@np.array([x,y,z],float)*s.s
def R3(x=0,y=0,z=0):return Rz(z)@Ry(y)@Rx(x)
def low(P,c,r):return ln(P-A(*c))-r
def uni(q,L,k):
    d=None
    for e in L:d=e if d is None else smin(d,e,k)
    return d
class Body:
    def __init__(b,J,s=1.,fem=0.,m=1.,k=.016,arm=1.,leg=1.,arm_f=None,hips=1.,gx=1.,gy=1.,shz=.0,noarms=False,waist=1.,nolegs=False):
        J={k_:np.asarray(v,float) for k_,v in J.items()};b.J=J;b.s=s;b.fem=fem;b.m=m;b.k=k;b.am=arm;b.lm=leg;b.waist=waist;b.noarms=noarms;b.nolegs=nolegs
        pm=(J['pl']+J['pr'])/2;up=J['nk']-pm;lat=J['pl']-J['pr'];b.P=np.stack([unit(lat-0*up),unit(J['pf']),unit(J.get('pu',up))],1);y=b.P[:,1];z=b.P[:,2]-0;x=unit(lat);y=unit(y-x*(y@x));z=np.cross(y,x);b.P=np.stack([x,y,z],1).astype(np.float32);b.pm=pm
        tu=unit(J.get('tu',up));lx=J['sl']-J['sr'];lx=unit(lx-tu*(lx@tu)*.55);y=unit(J['tf']);y=unit(y-lx*(y@lx));z=np.cross(y,lx);b.T=np.stack([lx,y,z],1).astype(np.float32);b.tm=(J['sl']+J['sr'])/2-z*shz*s+np.asarray(J.get('ts',(0,0,0)),float);b.gx=gx;b.gy=gy   # centre between the shoulder joints
        b.hw=np.linalg.norm(lat)/2/s/gx;b.seg={};tw=lambda x,y,z:b.tm+b.T@np.array([x*gx,y*gy,z],float)*s;pw=lambda x,y,z:b.pm+b.P@np.array([x*gx,y*gy,z],float)*s;b.tw=tw;b.pw=pw
        for c,sg in(('l',1),('r',-1)):
            if not noarms:
                a,e,w=J['s'+c],J['e'+c],J['w'+c];d1,d2=unit(e-a),unit(w-e);fr=d2-d1*(d2@d1);h=(arm_f or {}).get(c)
                if h is not None:fr=np.asarray(h,float)
                out=np.cross(d1,fr);o2=b.T[:,0]*sg;up_=b.T[:,2]
                # lateral side of the upper arm: opposite the body
                ref=o2+.6*up_
                sU=Seg(a,e,fr,ref,s);b.seg['U'+c]=sU
                pal=J.get('pal'+c);pal=fr if pal is None else pal;tb=J.get('thumb'+c);b.seg['F'+c]=Seg(e,w,pal,tb if tb is not None else ref,s)
            if not nolegs:
                h,k_,a=J['p'+c],J['k'+c],J['a'+c];d1,d2=unit(k_-h),unit(a-k_);bd=d2-d1*(d2@d1);kf=J.get('kf'+c);ft=-bd if np.linalg.norm(bd)>.12 else (b.P[:,1]);fs=d1-d2*(d1@d2) if np.linalg.norm(bd)>.12 else ft
                if kf is not None:ft=np.asarray(kf,float);fs=ft+0
                b.seg['H'+c]=Seg(h,k_,ft,b.P[:,0]*sg,s);b.seg['S'+c]=Seg(k_,a,fs,b.seg['H'+c].R[:,0],s)
    # ---------------------------------------------------------------- torso
    def torso(b,P):
        s,F,m=b.s,b.fem,b.m;GG=A(b.gx,b.gy,1);q=((P-A(*b.tm))@b.T)/s/GG;x=np.abs(q[:,0]);M=np.stack([x,q[:,1],q[:,2]],1);p=((P-A(*b.pm))@b.P)/s/GG;X=np.abs(p[:,0]);N=np.stack([X,p[:,1],p[:,2]],1);w=b.waist;g=1-.12*F
        S=lambda a,c,k=None,*_:smin(a,c,(b.k if k is None else k)*(1+.9*F))
        d=ell(M,(0,.000,-.160),(.150*g,.108*g,.200));d=smin(d,ell(M,(0,-.02,-.02),(.115*g,.070,.085)),.06)
        # belly: bent tube from the ribs to the pelvis, flattened to an oval
        a=b.tw(0,.005,-.25);c=b.pw(0,-.002,.04);mid=(a+c)/2+(b.T[:,1]+b.P[:,1])*.006*s;ay=unit(b.T[:,1]+b.P[:,1]);wz=(.092-.008*F)*w
        d=smin(d,un([limb(P,a,mid,(.100*s*b.gy,wz*s*b.gy),flat=(b.T[:,0],.80*b.gy/b.gx)),limb(P,mid,c,(wz*s*b.gy,.100*s*b.gy),flat=(b.P[:,0],.80*b.gy/b.gx))],.05*s)/s/b.gy,.05)
        h=min(b.hw/.09,1.02);d=smin(d,ell(N,(0,-.005,.035),(.145*h,.092,.090)),.05)
        # back
        
        for sg in(-1,1):   # long back muscles and the big back muscle run down to the pelvis along the bent spine
            e=[b.tw(sg*.036,-.074,-.05),b.tw(sg*.034,-.076,-.17),(b.tw(sg*.033,-.074,-.27)+b.pw(sg*.034,-.066,.17))/2,b.pw(sg*.032,-.064,.055)];d=S(d,chain(P,e,[.025*s,.027*s,.028*s,.020*s],.02*s)/s,.03)
            e=[b.tw(sg*.124*g,-.030,-.09),b.tw(sg*.100*g,-.040,-.200),(b.tw(sg*.072,-.050,-.29)+b.pw(sg*.085,-.045,.18))/2];d=S(d,chain(P,e,[.044*s,.036*s,.020*s],.03*s)/s,.035)
        d=S(d,ell(M,(.092*g,-.080,-.085),(.055,.030,.062),R3(0,0,-14)),.024);d=S(d,limb(M,(.040,-.096,-.03),(.150*g,-.062,.015),(.017,.019)),.02);d=S(d,limb(M,(.105,-.085,-.150),(.155*g,-.045,-.07),(.028,.024)),.022)
        d=S(d,limb(M,(.0,-.050,.062),(.135*g,-.030,.026),(.044,.022)),.035);d=S(d,limb(M,(.016,-.090,-.01),(.012,-.095,-.20),(.018,.010)),.03)
        # chest
        if F<.5:d=S(d,ell(M,(.074,.082,-.090),(.080,.034,.060),R3(-12,14,-22)),.014);d=S(d,limb(M,(.095,.075,-.075),(.158,.025,-.030),(.034,.030)),.02)
        else:d=S(d,ell(M,(.066,.066,-.080),(.074,.024,.060),R3(-14,10,-22)),.02);d=smin(d,ell(M,(.070,.084,-.122),(.043,.034,.040),R3(-18,0,-10)),.030)
        d=S(d,limb(M,(.018,.072,.006),(.085,.052,.026),(.0115,.0105)),.012);d=S(d,limb(M,(.085,.052,.026),(.165*g,.0,.030),(.0105,.011)),.014);d=smax(d,-(ell(M,(0,.098,.012),(.013,.022,.014))),.02)
        if m>.4:
            for i in range(4):z=-.140-.036*i;d=S(d,ell(M,((.121-.007*i)*g,.046+.005*i,z),(.010,.032,.0125),R3(24,0,-20)),.026)
            # straight belly muscle in rows, following the bend of the spine
            y0=wz*b.gy*s;R=lambda t:(np.array(a)*(1-t)**2+2*t*(1-t)*np.array(mid)*1.0+np.array(c)*t*t,unit(b.T[:,1]*(1-t)+b.P[:,1]*t),unit(b.T[:,0]*(1-t)+b.P[:,0]*t))
            for t,hw_,rz in((-.12,.036,.021),(.16,.036,.021),(.44,.035,.022),(.80,.031,.036)):
                o,fy,fx=R(t);fz=np.cross(fy,fx);Q=np.stack([fx,fy,fz],1).astype(np.float32)
                for sg in(-1,1):d=S(d,ell(P,o+fy*(y0+.001*s)+fx*sg*hw_*s*b.gx,(.031*s*b.gx,.0135*m*s,rz*s),Q)/s/b.gy,.010)
            for t,k_ in((.62,.105),):
                o,fy,fx=R(t);fz=np.cross(fy,fx);Q=np.stack([fx,fy,fz],1).astype(np.float32)
                for sg in(-1,1):d=S(d,ell(P,o+fx*sg*.088*s*b.gx*w+fy*.012*s,(.034*s*b.gx,.062*s*b.gy,.050*s),Q)/s/b.gy,.024)
        d=S(d,limb(N,(.108*h,.052,.082),(.124*h,-.008,.104),(.012,.013)),.03);d=S(d,limb(N,(.124*h,-.008,.104),(.055,-.070,.080),(.013,.014)),.03)
        d=S(d,ell(N,(.118*h,-.022,.045),(.048,.056,.062)),.03)
        # gluteals (follow the pelvis; the thigh joins with its own fields)
        G=(.070*h,-.066,-.030);d=S(d,ell(N,G,(.074+.006*F,.066+.004*F,.092),R3(0,-10,0)),.016);d=smax(d,-(limb(N,(0,-.172,-.12),(0,-.130,.040),(.026,.008))),.022)
        if F<.5:pass
        else:d=S(d,ell(N,(0,.058,-.035),(.035,.030,.045)),.03)
        return d*s*min(b.gx,b.gy)
    # ---------------------------------------------------------------- limbs
    def upper(b,P,c):
        g=b.seg['U'+c];q=g.loc(P);L=g.L;a=b.am;m=b.m;F=b.fem;k=b.k;z=lambda t:t*L/.30
        d=limb(q,(0,0,0),(0,0,L),(.038*a,.036*a,.034*a));D=1-.22*F
        d=smin(d,ell(q,(.016,.004,z(.040)),(.047*D*a,.056*D*a,.085)),.02)
        for y,zz,r in((.032,.060,.023),(.002,.072,.026),(-.030,.058,.023)):d=smin(d,ell(q,(.024 if y<.02 and y>-.02 else .012,y*a,z(zz)),(r*a*D,r*1.05*a*D,.082)),.010)
        d=smin(d,ell(q,(-.006,.026*a,z(.175)),(.031*a,.031*a*(1+.12*m),.078)),k*.8);d=smin(d,ell(q,(.017,.010*a,z(.225)),(.022*a,.026*a,.062)),k*.7)
        d=smin(d,ell(q,(-.012,-.026*a,z(.150)),(.029*a,.031*a,.092)),k*.8);d=smin(d,ell(q,(.018,-.024*a,z(.135)),(.025*a,.028*a,.080)),k*.7)
        d=smin(d,limb(q,(0,-.030*a,z(.22)),(0,-.027*a,L),(.018*a,.017*a)),.012)
        return d*g.s
    def fore(b,P,c):
        g=b.seg['F'+c];q=g.loc(P);L=g.L;a=b.am;k=b.k;z=lambda t:t*L/.26
        d=limb(q,(0,0,0),(0,0,L),(0,.35,.75,1),(.036*a,.034*a,.0255*a,.0235*a)) if 0 else limb(q,(0,0,0),(0,0,L),(.036*a,.035*a,.029*a,.0245*a),flat=((0,1,0),1.10))
        d=smin(d,ell(q,(.024*a,.006,z(.055)),(.026*a,.030*a,.092)),k*.7);d=smin(d,ell(q,(-.018*a,.012,z(.075)),(.029*a,.029*a,.088)),k*.7);d=smin(d,ell(q,(.004,-.022*a,z(.080)),(.025*a,.021*a,.085)),k*.6)
        d=smin(d,limb(q,(-.012,-.026*a,z(.0)),(-.020*a,-.010,z(.25)),(.013,.009)),.012);d=smin(d,ell(q,(-.021*a,-.013,z(.248)),(.010,.010,.011)),.010)
        for x in(-.008,.006):d=smin(d,limb(q,(x*1.6,.018*a,z(.15)),(x,.021*a,L),(.006,.0045)),.008)
        d=smin(d,ell(q,(0,-.028*a,z(-.008)),(.017*a,.016,.022)),.012);d=smin(d,ell(q,(-.032*a,-.006,z(-.012)),(.012,.013,.016)),.014)
        return d*g.s
    def thigh(b,P,c):
        g=b.seg['H'+c];q=g.loc(P);L=g.L;a=b.lm;k=b.k;F=b.fem;z=lambda t:t*L/.45;e=1+.06*F
        d=limb(q,(0,0,z(.02)),(0,0,L),(.076*a*e,.074*a*e,.062*a,.046*a))
        d=smin(d,ell(q,(.004,.044*a,z(.185)),(.038*a,.040*a,.165)),k);d=smin(d,ell(q,(.046*a,.012,z(.225)),(.035*a,.054*a,.155)),k);d=smin(d,ell(q,(-.030*a,.026*a,z(.345)),(.032*a,.034*a,.078)),k*.8)
        d=smin(d,ell(q,(.036*a,.024*a,z(.350)),(.024*a,.028*a,.070)),k*.8)
        d=smin(d,ell(q,(-.036*a,-.008,z(.120)),(.050*a*e,.060*a,.145)),k*1.4);d=smin(d,ell(q,(.020*a,-.046*a,z(.250)),(.033*a,.036*a,.155)),k*.9);d=smin(d,ell(q,(-.021*a,-.046*a,z(.240)),(.034*a,.036*a,.155)),k*.9)
        d=smin(d,limb(q,(.045*a,.052*a,z(-.02)),(-.042*a,.004,z(.38)),(.015,.014)),k*.8);d=smin(d,ell(q,(.050*a,.020,z(.02)),(.034*a,.040*a,.090)),.02)
        for x in(-1,1):d=smin(d,limb(q,(x*.026*a,-.040*a,z(.33)),(x*.030*a,-.032*a,z(.475)),(.012,.0085)),.010)
        d=smin(d,ell(q,(0,.040*a,L-.002),(.026*a,.021*a,.030)),.010)
        for x in(-1,1):d=smin(d,ell(q,(x*.027*a,.010*a,L),(.024*a,.036*a,.034)),.014)
        return d*g.s
    def shin(b,P,c):
        g=b.seg['S'+c];q=g.loc(P);L=g.L;a=b.lm;k=b.k;z=lambda t:t*L/.42
        d=limb(q,(0,0,0),(0,0,L),(.044*a,.043*a,.034*a,.029*a));d=smin(d,limb(q,(-.008,.020*a,z(.03)),(-.004,.008,z(.36)),(.024*a,.022*a)),.014)
        d=smin(d,ell(q,(-.023*a,-.028*a,z(.120)),(.036*a,.039*a,.102)),k*.8);d=smin(d,ell(q,(.021*a,-.028*a,z(.105)),(.034*a,.037*a,.092)),k*.8);d=smin(d,ell(q,(0,-.018*a,z(.205)),(.037*a,.030*a,.105)),k)
        d=smin(d,ell(q,(.017*a,.017*a,z(.130)),(.019*a,.021*a,.115)),k*.6);d=smin(d,ell(q,(.031*a,-.002,z(.150)),(.015*a,.021*a,.125)),k*.6)
        d=smin(d,limb(q,(0,-.030*a,z(.25)),(0,-.040*a,z(.405)),(.017*a,.011)),.014);d=smin(d,limb(q,(0,.040*a,z(.015)),(0,.034*a,z(.060)),(.012,.012)),.012)
        d=smin(d,ell(q,(-.029*a,.002,z(.405)),(.013,.016,.018)),.012);d=smin(d,ell(q,(.029*a,-.008,z(.420)),(.012,.014,.020)),.012)
        return d*g.s
    def field(b,P):
        s=b.s;pad=.10*s;d=b.torso(P) if not far(P,(b.tm+b.pm)/2,.62*s) else low(P,(b.tm+b.pm)/2,.50*s)
        for c in'lr':
            if not b.noarms:
                u,f=b.seg['U'+c],b.seg['F'+c]
                a0=u.a
                if not far(P,(b.tm+a0)/2,np.linalg.norm(b.tm-a0)/2+.18*s):   # shoulder girdle: whatever the arm does, collar bone, shoulder blade, breast and back muscles reach the upper arm
                    sg=1 if c=='l' else -1;h1=u.w(0,0,.03);h2=u.w(-.012,.006,.075);G=un([limb(P,b.tw(sg*.075,-.030,.0),a0,(.050*s,.046*s)),limb(P,b.tw(sg*.095,.055,-.075),h2,(.040*s,.024*s)),limb(P,b.tw(sg*.115,-.050,-.120),h2,(.044*s,.024*s)),limb(P,b.tw(sg*.080,-.080,-.060),h1,(.030*s,.028*s))],.030*s);d=smin(d,G,.030*s)
                if not far(P,(u.a+f.b)/2,max(np.linalg.norm(u.a-f.b)/2,.24*s)+.16*s):d=smin(d,smin(b.upper(P,c),b.fore(P,c),.022*s),.030*s)
            if not b.nolegs:
                h,f=b.seg['H'+c],b.seg['S'+c]
                if not far(P,h.c,(h.L/2+.17)*s):d=smin(d,b.thigh(P,c),.030*s)
                if not far(P,f.c,(f.L/2+.13)*s):d=smin(d,b.shin(P,c),.020*s)
        return d
def foot(ankle,toe,up,out,s=1.,bend=0.,grip=0.,lean=1.):
    """field of a bare foot. ankle = joint, toe = towards the toes, up = away from the sole, out = towards the little toe; bend = degrees the toes bend up at the ball (tiptoe), grip = toes curl down"""
    f=unit(toe);u=np.asarray(up,float);u=unit(u-f*(u@f));x=np.cross(f,u);x=x*np.sign(x@np.asarray(out,float) or 1);R=np.stack([x,f,u],1).astype(np.float32);O=A(*ankle);b=rad(bend);c,sn=math.cos(b),math.sin(b);H=lambda p:(p[0],.122+(p[1]-.122)*c-(p[2]+.062)*sn,-.062+(p[1]-.122)*sn+(p[2]+.062)*c)
    T=[(-.027,.132,.186,.0140,.0118)]+[(-.0055,.136,.183,.0092,.0080),(.0095,.132,.174,.0088,.0076),(.0225,.124,.162,.0084,.0073),(.0345,.112,.146,.0082,.0072)]
    def g(P):
        if far(P,O+A(*f)*.05*s,.21*s):return low(P,O+A(*f)*.05*s,.17*s)
        q=((P-O)@R)/s;d=ell(q,(.002,-.044,-.044),(.030,.036,.033));d=smin(d,limb(q,(0,-.044,-.030),(0,-.034,.040),(.024,.012)),.02);d=smin(d,ell(q,(0,.0,-.008),(.032,.038,.036)),.02)
        d=smin(d,limb(q,(-.004,.010,-.014),(-.012,.112,-.052),(.034,.023),flat=((1,0,0),.86)),.022);d=smin(d,limb(q,(.020,-.030,-.058),(.030,.100,-.061),(.017,.015)),.02);d=smin(d,ell(q,(-.028,.120,-.058),(.019,.026,.0185)),.016);d=smin(d,ell(q,(.004,.112,-.060),(.044,.026,.0165)),.016)
        for x0,y0,*_ in T[1:]:d=smin(d,limb(q,(x0*.35,.035,.0065),(x0,y0-.010,-.043),(.0032,.0045)),.007)
        d=smin(d,limb(q,(-.012,.030,.010),(-.026,.128,-.040),(.0040,.0050)),.008);t=None
        for i,(x0,y0,y1,r0,r1) in enumerate(T):
            p0=H((x0,y0-.016,-.058));p1=H((x0+.001,(y0+y1)/2,-.053+(.004 if i else 0)));p2=H((x0+.002,y1-.004,-.0655-.012*grip));e=un([limb(q,p0,p1,(r0,r0*.96)),limb(q,p1,p2,(r0*.98,r1))],.004);e=smax(e,-ell(q,H((x0+.002,y1-.002,-.055-.010*grip)),(r1*.72,r1*.9,r1*.42)),.0015);t=e if t is None else smin(t,e,.0022)
        return smin(d,t,.008)*s
    return g
def clay(M,seed,a=.0025,wl=.05,lo=None):
    """modelling marks of the clay: small pats and dabs with crisp borders"""
    n=Noise(seed,wl)(M.P)*.6+Noise(seed+1,wl*.45)(M.P)*.4;t=np.sign(n)*np.abs(n)**.7;return M.disp(a*(np.clip(t,-1.3,1.3)))
def pits(M,seed,n,r,d,mask=None,frm=None):
    """casting / clay holes: n small dents (r radius, d depth)"""
    g=np.random.default_rng(seed);i=np.arange(len(M.P));i=i[mask] if mask is not None else i;N=M.N.copy();D=np.zeros(len(M.P))
    from mathutils.kdtree import KDTree as K
    k=K(len(M.P));[k.insert(p,j) for j,p in enumerate(M.P)];k.balance()
    for j in g.choice(i,n):
        rr=r*g.uniform(.5,1.4);dd=d*g.uniform(.4,1.2)*(1 if g.random()<.72 else -.8)
        for p,v,l in k.find_range(M.P[j],rr):D[v]=min(D[v],-dd*(1-(l/rr)**2)) if dd>0 else max(D[v],-dd*(1-(l/rr)**2))
    return M.disp(D)
def bite(M,r,a,mask=None,lim=.02):
    """exaggerate the forms: push hollows deeper and swellings prouder. r = size of the forms (m), a = strength"""
    h=np.sqrt(np.mean(np.linalg.norm(M.P[M.E[:4000,0]]-M.P[M.E[:4000,1]],axis=1)**2));q=M.lap(M.P,max(2,min(140,int((r/h)**2))));d=np.einsum('ij,ij->i',M.P-q,M.N);d=np.clip(d*a,-lim,lim);d=M.lap(d,2);return M.disp(d if mask is None else d*mask)
