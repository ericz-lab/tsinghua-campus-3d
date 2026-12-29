"""web/public/c/place.json from data/ (system python)"""
import json,glob,math,os,runpy
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');J=lambda f:json.load(open(R+'/'+f));C=J('data/campus.json');G2=J('data/ground2.json');G=G2['layers']
r2=lambda q:[[round(a[0],2),round(a[1],2)] for a in q]
tiles={}
for f in glob.glob(R+'/web/public/c/near_*.json'):tiles.update({k:v[2:] for k,v in json.load(open(f)).items()})
# the hall's stairs and the gate's piers; the gate's three arches stay open
def q(F,a,b,c,d):
    t=math.radians(F[2]);return [[round(F[0]+x*math.cos(t)-y*math.sin(t),2),round(F[1]+x*math.sin(t)+y*math.cos(t),2)] for x,y in((a,c),(b,c),(b,d),(a,d))]
AUD,GATE=(1.3,.9,3.1),(.5,-304,4)
_P={};_ADD=[]  # blender/patch_*.py may say what really stops a walker round a building (SOLIDS instead of the outline of SOLIDS_FOR)
for f in sorted(glob.glob(R+'/blender/patch_*.py')):
    t=open(f).read()
    if 'SOLIDS_FOR' in t or 'SOLIDS_ADD' in t:
        d=runpy.run_path(f);_ADD+=d.get('SOLIDS_ADD',[])   # SOLIDS_ADD: walls and banks that are no building
        if 'SOLIDS_FOR' in d:_P[d['SOLIDS_FOR']]=d['SOLIDS']
S=[r2(o) for b in C['buildings'] for o in _P.get(b['id'],b['outer']) if not any(math.dist(v,GATE[:2])<9 for v in o)]
_qu=(96.6/math.hypot(96.6,6.7),6.7/math.hypot(96.6,6.7));_ADD.append([(-466.3+s*_qu[0]-o*_qu[1],-425.2+s*_qu[1]+o*_qu[0]) for s,o in((-93.4,7.1),(-18,7.1),(-18,22),(-93.4,22))])   # wall and bank north of 清华路 west (patch_ground2.py)
S+=[r2(o) for o in _ADD]
S+=[q(AUD,-8.7,8.7,-38.6,-15)]+[q(GATE,a,b,-1.3,1.3) for a,b in((-6.7,-5.2),(-3.9,-1.75),(1.75,3.9),(5.2,6.7))]
pl=lambda *k:[dict(o=r2(p['o']),h=[r2(h) for h in p['h']]) for n in k for p in G.get(n,[])]
def level(x,y):
    for w in G2['water']:
        X=[a[0] for a in w['o']];Y=[a[1] for a in w['o']]
        if min(X)-1<=x<=max(X)+1 and min(Y)-1<=y<=max(Y)+1:return w['z']
    return .02
TR=[]
for t in J('data/trees.json'):
    k=t.get('a',t['k']);q=dict(k=k,x=t['x'],y=t['y'],s=round(t['s'],2),r=round(t['r']),v=t['v'])
    if k in('lotus','reed'):q['z']=level(t['x'],t['y'])
    elif 'z' in t:q['z']=round(t['z'],2)
    TR.append(q)
PR=J('data/props.json') if os.path.exists(R+'/data/props.json') else {};import re
for a in [k for k in PR if re.match(r'(hedge_box|shrub_ball|rose)_\d$',k)]:   # planting in raised beds: plants with a height of their own
    for x,y,z,r,s in PR.pop(a):TR.append(dict(k=a[:-2],x=x,y=y,z=z,r=round(r),s=round(s,2),v=int(a[-1])))
def clear_lanes():
    """standing vehicles, bikes and people that a moving car, bus or bicycle would drive through (web/public/c/routes.json, blender/routes.py) are left out of the web page"""
    import math,collections;f=R+'/web/public/c/routes.json'
    if not os.path.exists(f):return
    G=collections.defaultdict(list);W=dict(car=1.0,bus=1.3,ride=.35)
    for k,L in J('web/public/c/routes.json').items():
        for r in L if k in W else ():
            P=r['p'];Q=[(P[i],P[i+1]) for i in range(0,len(P),3)]
            for a,b in zip(Q,Q[1:]+Q[:1]):G[int(a[0]//8),int(a[1]//8)].append((a,b,W[k]))
    def near(x,y,h):
        for u in range(int(x//8)-1,int(x//8)+2):
            for v in range(int(y//8)-1,int(y//8)+2):
                for a,b,w in G.get((u,v),()):
                    dx,dy=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/((dx*dx+dy*dy) or 1)))
                    if math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)<w+h:return True
    n=0
    for k in PR:
        if not re.match(r'(car_|ev_|campus_bus|bike_|trike|person_stand)',k):continue
        h=.95 if re.match('car_|ev_|campus',k) else .25;K=[t for t in PR[k] if not near(t[0],t[1],h)];n+=len(PR[k])-len(K);PR[k]=K
    print('LANES cleared of',n,'standing things')
clear_lanes()
D=dict(trees=TR,props=PR,lawn=pl('lawn','lawn2'),plant=pl('plant','cover'),solids=S,tiles=tiles,boards=J('web/public/c/boards.json'))
_t=R+'/web/public/c/place.json.tmp'
with open(_t,'w') as f:json.dump(D,f,separators=(',',':'))
os.replace(_t,R+'/web/public/c/place.json');print({k:len(v) for k,v in D.items()},round(os.path.getsize(R+'/web/public/c/place.json')/1e6,2),'MB; ground layers',list(G))
