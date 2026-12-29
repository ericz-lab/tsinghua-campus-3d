"""python3 full.py OUT.jpg "File:Title.jpg"  full-size original from Commons (same polite queue as commons.py); credit line in ref/sculpt/CREDITS.txt"""
import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import commons as C
o,t=sys.argv[1:3];P=json.load(open(C.H+'/photos.json'));p=P.get(t) if isinstance(P,dict) else next((x for x in P if x.get('title')==t),None)
if not p or not p.get('full'):r=C.api(action='query',titles=t,**C.II);p=C.rec(r['query']['pages'][0])
d=C.fetch(p['full']);open(o,'wb').write(d);print(o,len(d))
open(os.path.dirname(os.path.abspath(o))+'/CREDITS.txt','a').write(f"{os.path.basename(o)} | {t} | {p.get('by')} | {p.get('lic')} | commons.wikimedia.org\n")
