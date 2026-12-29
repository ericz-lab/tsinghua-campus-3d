"""Takes finished figures, gear and movers over for the page: hero_*, bike, board, movers_walk/ride/cars -> go_* (what the page loads), so that work on the sources never shows half-done.
python3 web/publish_figures.py   Checks that every part is there and frees the hem of the jacket from the hands (vertices round the waist that were bound to an arm)."""
import json,os,sys
import numpy as np
C=os.path.dirname(os.path.abspath(__file__))+'/public/c/'
def put(n,m,b):
    for e,d in(('.bin',bytes(b)),('.json',json.dumps(m,separators=(',',':')).encode())):
        with open(C+n+e+'.tmp','wb') as f:f.write(d)
        os.replace(C+n+e+'.tmp',C+n+e)
    print('go',n,round(len(b)/1e6,1),'MB')
want=sys.argv[1:]   # names to take over (hero, bike, board, movers_walk ...); none = all
for g in 'mf' if not want or 'hero' in want else '':
    m=json.load(open(C+f'hero_{g}.json'));b=bytearray(open(C+f'hero_{g}.bin','rb').read());P={p['part']:p for p in m['parts']}
    lack={'body','head','hair','hair_helmet','helmet','skates','shoes'}-set(P)
    if lack or m.get('bytes',len(b))!=len(b):print('hero',g,'not complete',lack,'- kept as it was');continue
    N=[j['name'] for j in m['joints']];par=[j['parent'] for j in m['joints']];q=P['body'];n=q['nv'];V=np.frombuffer(b,'<f4',n*3,q['pos']).reshape(-1,3);S=np.frombuffer(b,'u1',n*4,q['sid']).reshape(-1,4).copy();W=np.frombuffer(b,'u1',n*4,q['swt']).reshape(-1,4).astype(float)
    arm=np.array([any(k in x for k in('elbow','wrist','hand','finger','thumb')) for x in N]);w=W*arm[S];bad=(abs(V[:,0])<.22)&(V[:,1]>.7)&(V[:,1]<1.25)&(w.sum(1)>4)
    W[bad]-=w[bad];z=bad&(W.sum(1)<1);S[z,0]=N.index('pelvis');W[z,0]=255
    for i in np.where(bad)[0]:
        x=np.floor(W[i]*255/W[i].sum()).astype(int);x[x.argmax()]+=255-x.sum();W[i]=x
    b[q['sid']:q['sid']+n*4]=S.tobytes();b[q['swt']:q['swt']+n*4]=W.astype('u1').tobytes();print('hero',g,'hem',int(bad.sum()));put('go_hero_'+g,m,b)
for n in('bike','board','movers_walk','movers_ride','movers_cars'):
    if not want or n in want:put('go_'+n,json.load(open(C+n+'.json')),open(C+n+'.bin','rb').read())
