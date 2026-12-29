import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
c=(0,0,1.6);R=Rz(20)@Rx(4);h=head(c,R);ha=hand((.25,-.1,1.3),(0,-.3,1),(0,-1,.0),'L',curl=(20,35,25),thumb=15);hb=hand((-.25,-.1,1.3),(0,-.3,1),(0,-1,.0),'R',curl=(60,70,40),thumb=30)
def f(P):
    d=h(P);d=smin(d,limb(P,(0,.02,1.2),(0,.01,1.5),(.14,.055,.055)),.03);d=np.minimum(d,ha(P));return np.minimum(d,hb(P))
M=sculpt(f,(-.4,-.3,1.1),(.4,.2,1.75),.0025)
print('A',time.time()-t0,flush=True)
M.stroke(M.cast([(-.05,0,1.40),(0,0,1.35),(.05,0,1.40)]),.012,.006,'fold')
print('B',time.time()-t0,flush=True)
M.paint('a86a63',streak=.3);print('C',time.time()-t0,flush=True);save('test',[M],40000)
