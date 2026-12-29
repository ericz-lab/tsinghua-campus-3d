"""Web copies of the textures and signs the rooms use (reads web/public/c/in_*.json).  <python with pillow> blender/in_tex.py"""
import glob,json,os;from concurrent.futures import ThreadPoolExecutor
from webtex import one,R,O
J=[]
for f in glob.glob(R+'/web/public/c/in_*.json'):
    d=json.load(open(f))
    for b in d['tex']:
        for k,s in(('c',1024),('n',512),('r',512)):
            g=next((p for e in('jpg','png') if os.path.exists(p:=f'{R}/tex/{b}_{k}.{e}')),None)
            if g:J.append((g,f'{O}{b}_{k}.jpg',s,86 if k=='c' else 88))
            else:print('missing',d['id'],b,k)
    J+=[(f'{R}/tex/{b}.png',f'{O}{b}.png',2048,0) for b in d['signs']]
with ThreadPoolExecutor(6) as ex:list(ex.map(one,J))
print(len(J),'files checked')
