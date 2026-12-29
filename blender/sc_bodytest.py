import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sc_anatomy import *
F=float(sys.argv[-1]);w=.18-.02*F
J=dict(nk=(0,.03,1.53),sl=(w,.02,1.45),sr=(-w,.02,1.45),el=(.34,.03,1.21),wl=(.42,-.14,1.03),er=(-.34,.03,1.21),wr=(-.42,-.14,1.03),pl=(.09,.01,.92),pr=(-.09,.01,.92),kl=(.12,-.02,.48),kr=(-.12,-.02,.48),al=(.13,.03,.07),ar=(-.13,.03,.07),tf=(0,-1,0),pf=(0,-1,0),kfl=(0,-1,0),kfr=(0,-1,0))
B1=Body(J,1.,fem=F,m=1.1 if F<.5 else .7,k=.012,arm=1-.15*F,leg=1-.02*F)
fL=foot(J['al'],(.2,-1,0),(0,0,1),(1,0,0));fR=foot(J['ar'],(-.2,-1,0),(0,0,1),(-1,0,0));h=head((0,.0,1.70))
def f(P):
    d=B1.field(P);d=smin(d,fL(P),.012);d=smin(d,fR(P),.012);d=smin(d,limb(P,B1.tw(0,-.028,.03),(0,.015,1.65),(.070,.053)),.04);return smin(d,h(P),.012)
M=sculpt(f,(-.6,-.35,0),(.6,.3,1.85),.004);M.paint('8a8a8a',cav=.5);save('zz_body',[M],45000)
