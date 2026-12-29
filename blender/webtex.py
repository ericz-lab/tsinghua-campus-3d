"""Textures for the web page: only what the exported tiles and trees use. Colour 1024 px, normal and roughness 512 px. Writes web/public/c/tex.json (names that have a texture set)."""
import glob,os,json,struct
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');O=R+'/web/public/tex/'
def mats(f):
    with open(f,'rb') as h:
        h.read(12);n,_=struct.unpack('<II',h.read(8));return {m['name'].replace('X_','',1) for m in json.loads(h.read(n)).get('materials',[])}
def one(a):
    f,o,s,q=a
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f):return
    im=Image.open(f)
    if o.endswith('.png'):im.thumbnail((s,s));im.save(o)
    else:im.convert('RGB').resize((s,s),Image.LANCZOS).save(o,quality=q)
if __name__=='__main__':
    M=set().union(*[mats(f) for f in glob.glob(R+'/web/public/c/n_*.glb')+[R+'/web/public/c/trees.glb']]);J=[];T=[]
    for b in sorted({m.split('@')[0].split('.')[0] for m in M}|{'grass','soil'}):
        if os.path.exists(f'{R}/tex/{b}_c.jpg'):
            T.append(b)
            for k,s in(('c',1024),('n',512),('r',512)):
                f=next((p for e in('jpg','png') if os.path.exists(p:=f'{R}/tex/{b}_{k}.{e}')),None)
                if f:J.append((f,f'{O}{b}_{k}.jpg',s,86 if k=='c' else 88))
                else:print('missing',b,k)
        for p in(b.replace('card_','leaf_'),b):
            f=f'{R}/tex/{p}.png'
            if os.path.exists(f):J.append((f,f'{O}{p}.png',1024,0));break
    # the other three seasons: leaf atlases and distant trees
    L=[]
    for f in glob.glob(R+'/tex/season/leaf_*_au.png'):
        n=os.path.basename(f)[:-7]
        if any(o==f'{O}{n}.png' for _,o,_,_ in J):L.append(n);J+=[(f.replace('_au.png',f'_{k}.png'),f'{O}{n}_{k}.png',1024,0) for k in('sp','au','wi')]
    json.dump(sorted(L)+sorted(os.path.basename(f)[:-7] for f in glob.glob(O+'board_*_au.png')),open(R+'/web/public/c/season.json','w'))
    with ProcessPoolExecutor(6) as ex:list(ex.map(one,J))
    json.dump(T,open(R+'/web/public/c/tex.json','w'));print(len(M),'materials',len(T),'texture sets',len(J),'files')
