"""Called by build_site.ts: python site_pack.py <web/public> <out dir> <cache dir>
Writes the served copy of the assets: textures as WebP, models and motion data gzipped (the page unpacks them), the rest as it is. Prints the list of gzipped paths as JSON."""
import sys,os,re,json,gzip,struct,hashlib,shutil,glob
import numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
SRC,OUT,CACHE=sys.argv[1:4];LIM=25*2**20
def trim(b):
    """trees.glb is stored raw: drop the digits nobody sees (0.5 mm in place, 1/512 in direction, 1/16384 in texture, 8 bit colour) so that gzip can work"""
    n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);d=bytearray(b);o=28+n;done=set();q={'POSITION':1024,'NORMAL':256,'TEXCOORD_0':8192}
    for m in j['meshes']:
        for p in m['primitives']:
            assert not p.get('extensions')
            for k,a in p['attributes'].items():
                if a in done:continue
                done.add(a);A=j['accessors'][a];v=j['bufferViews'][A['bufferView']];s=o+v.get('byteOffset',0)+A.get('byteOffset',0);w={'VEC2':2,'VEC3':3,'VEC4':4}[A['type']];assert not v.get('byteStride')
                if k in q:x=np.frombuffer(d,'<f4',A['count']*w,s);y=np.round(x*q[k])/q[k]+0.0;x[:]=y
                elif k=='COLOR_0' and A['componentType']==5123:x=np.frombuffer(d,'<u2',A['count']*w,s);x[:]=np.round(x/257).astype('<u2')*257
    return bytes(d)
def one(f):
    r=os.path.relpath(f,SRC);b=open(f,'rb').read();e=os.path.splitext(f)[1];t=f'{OUT}/{r}'
    if e=='.png' and r.startswith('tex/'):t=t[:-4]+'.webp';kind='webp'
    elif re.search(r'^tex/.*_[cnr]\.jpg$',r):t=t[:-4]+'.webp';kind='webp'+{'c':'82','n':'88','r':'82'}[f[-5]]
    elif e in('.glb','.bin','.nav'):kind='gz'
    else:kind=''
    os.makedirs(os.path.dirname(t),exist_ok=True)
    if not kind:shutil.copyfile(f,t);return None
    c=f'{CACHE}/{hashlib.sha1(b+kind.encode()+b"3").hexdigest()}'
    if not os.path.exists(c):
        if kind[:4]=='webp':Image.open(f).save(c+'.t','WEBP',quality=int(kind[4:] or 90),alpha_quality=100,method=5,exact=True)
        else:
            if r in('c/trees.glb','vr/trees.glb'):b=trim(b)
            open(c+'.t','wb').write(gzip.compress(b,9,mtime=0))
        os.replace(c+'.t',c)
    if kind=='gz':t+='.gz'
    shutil.copyfile(c,t);return r if kind=='gz' else None
if __name__=='__main__':
    os.makedirs(CACHE,exist_ok=True);rooms={q['id'] for q in json.load(open(SRC+'/c/rooms.json'))}
    F=[f for d in('c','draco','tex','vr') for f in glob.glob(f'{SRC}/{d}/**/*',recursive=True) if os.path.isfile(f)]
    def room(f):
        n=os.path.basename(f);return n.startswith('in_') and '/c/' in f and not any(n==f'in_{i}.{e}' for i in rooms for e in('glb','json','nav')) and not any(n==f'in_{i}_{k}.webp' for i in rooms for k in('lamp','day'))
    F=[f for f in F if not room(f) and not os.path.basename(f).startswith('.')]
    with ProcessPoolExecutor(4) as x:gz=[r for r in x.map(one,F,chunksize=8) if r]
    big=[f for f in glob.glob(OUT+'/**/*',recursive=True) if os.path.isfile(f) and os.path.getsize(f)>LIM];assert not big,big
    print(json.dumps(sorted(gz)))
