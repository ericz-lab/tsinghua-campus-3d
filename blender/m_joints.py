"""Where the joints of the packed walkers are: blender -b -P blender/m_joints.py   -> web/public/c/mv_joints.json (read by web/idle.ts)
Builds only the skeleton of every figure of m_walkers.py (stops the builder before any skin is made) and checks it against the packed matrices: a joint moved by its parent's matrix and by its own has to land
in the same place in all 48 frames.   Units and frame as in the pack: metres in the figure's own proportions, faces -y, z up, index 0 of a pair = the body's right = -x.
Per figure: j 22 rest positions; hold {R,L}: what the hand has; hand {R,L}: [fingers f, out of the palm n] at rest; hk size of the hand (1 = a man of 1.72 m); eye between the eyes at rest;
front how far clothes and gear stand out in front of the chest joint (metres, rest pose); long skirt or coat below the knee; skin its colour, linear; hip the side where a shoulder bag hangs; fix bones that stand on the ground and stay where they are."""
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,m_walkers as W
PACK=W.ROOT+'/web/public/c/go_movers_walk'
NAMES=['pelvis','chest','head']+[a+b for a in('thigh','shin','foot','toe','upperarm','forearm','hand') for b in('_R','_L')]+['prop','skirt_FR','skirt_FL','skirt_BR','skirt_BL']
PAR=[-1,0,1,0,0,3,4,5,6,7,8,1,1,11,12,13,14,-1,0,0,0,0]
HOLD=dict(w_m_shorts=dict(R='cup'),w_m_phone=dict(R='phone'),w_m_slides=dict(L='bag'),w_m_sport=dict(R='bag'),w_m_big=dict(R='cup'),w_f_dress=dict(R='strap'),w_f_hoodie=dict(R='phone'),w_f_skirt=dict(L='books'),w_f_shade=dict(R='umbrella'),
    w_f_office=dict(L='bag'),w_f_shorts=dict(L='cup'),w_m_lecturer=dict(R='bag'),w_old_woman=dict(R='trolley'),w_old_stick=dict(R='stick'),w_parent=dict(L='child'),w_child=dict(R='parent'),w_int_m_tall=dict(L='tablet'),w_courier=dict(R='box',L='box'),
    w_cleaner=dict(R='broom',L='bag'),w_gardener=dict(R='rake',L='bag'),w_grad_m=dict(L='scroll'),c_m_coat=dict(R='bag'),c_f_coat=dict(R='strap'),c_old_woman=dict(R='trolley'),c_parent=dict(L='child'),c_child=dict(R='parent'))
HIP=dict(w_m_shirt='L',w_f_long='L',w_f_lecturer='R',w_parent='R',w_int_f_afro='L',w_int_f_dress='R',c_f_coat2='R')
class Stop(Exception):pass
def skeleton(name):
    init=W.Fig.__init__
    def halt(s,*a,**k):init(s,*a,**k);raise Stop(s)
    W.Fig.__init__=halt
    try:W.FIG[name][0]()
    except Stop as e:return e.args[0]
    finally:W.Fig.__init__=init
def main():
    pk=W.Packed(PACK);out={};worst=(0,'','');A=lambda M,p:M[...,:3]@p+M[...,3]
    for a in pk.d['assets']:
        if a['kind']!='walk':continue
        n=a['name'];s=skeleton(n);J={q:s.T(v[None],q=='H')[0]*s.k for q,v in s.J.items()};an=J['an',0][2];M=pk.M[pk.i[n]];hold=HOLD.get(n,{});par=list(PAR);j=np.zeros((22,3));j[0],j[1],j[2]=J['O'],J['C'],J['H']
        for i in(0,1):
            for b,q in((3,'hip'),(5,'kn'),(7,'an'),(11,'sh'),(13,'el'),(15,'wr')):j[b+i]=J[q,i]
            j[9+i]=J['an',i]+[0,-.128*s.k,-an];j[18+i]=j[20+i]=J['hip',i]
        bag=[i for i,c in enumerate('RL') if hold.get(c)=='bag'];fix=[]
        if bag:r=s.arm[(-1,1)[bag[0]]];j[17]=s.T((r.W+r.f*.085+r.n*.018)[None])[0]*s.k;par[17]=15+bag[0]
        elif any(v in('trolley','stick') for v in hold.values()):fix=[17]+([18] if 'trolley' in hold.values() else [])
        for b in range(1,22):
            if par[b]<0 or b in fix:continue
            e=np.linalg.norm(A(M[:,b],j[b])-A(M[:,par[b]],j[b]),axis=-1).max()
            if e>worst[0]:worst=(e,n,NAMES[b])
            if e>.002:print('BAD',n,NAMES[b],round(e*1000,2),'mm')
        l=a['lod'][0];g=lambda k,t:np.frombuffer(pk.b,t,l['nv']*4,l[k]).reshape(-1,4);p=g('pos','<i2')[:,:3]*pk.d['scale'];w=g('bwt','u1')/255.;bi=g('bid','u1');tw=(w*np.isin(bi,(0,1))).sum(1)
        k=(tw>.95)&(np.abs(p[:,0])<.14*s.k)&(p[:,2]>j[1][2])&(p[:,2]<j[11][2]-.06*s.k);front=j[1][1]-p[k,1].min();fr=lambda v:[round(float(x),4) for x in W.un(v)]
        out[n]=dict(j=[[round(float(x),4) for x in q] for q in j],hold=hold,hand={c:[fr(s.arm[sg].f),fr(s.arm[sg].n)] for c,sg in(('R',-1),('L',1))},hk=round(s.k*(1. if s.m else .93)*(.97 if s.kid else 1),4),eye=[round(float(x),4) for x in s.T(W.D3(0,-.105,1.622)[None],True)[0]*s.k],front=round(float(front),3),skin=[round(float(c),4) for c in s.skin[:3]],long=int(bool(s.g.get('hemlong'))),fix=fix)
        if n in HIP:out[n]['hip']=HIP[n]
        if par!=PAR:out[n]['par']=par
    json.dump(dict(names=NAMES,parents=PAR,figures=out),open(W.ROOT+'/web/public/c/mv_joints.json','w'),separators=(',',':'));print('JOINTS',len(out),'figures; worst',round(worst[0]*1000,3),'mm',*worst[1:]);print({n:(v['front'],v['eye']) for n,v in out.items()})
main()
