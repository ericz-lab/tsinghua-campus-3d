"""Trees, props and textures for the headset page, cut down to what is seen between 二校门 and 大礼堂.  python3 web/vr_pack.py  ->  web/public/vr/
trees.glb, props.glb: the same meshes, only the kinds that stand there.  tex/: 512 px WebP.  boards.webp: every tree card from the side in one column of 384 px cells.  pack.json: places and lists."""
import json,struct,os,re
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
W=os.path.dirname(os.path.abspath(__file__));C=W+'/public/c/';O=W+'/public/vr/';T=W+'/public/tex/';os.makedirs(O+'tex',exist_ok=True)
CX,CY=0,-200;P=json.load(open(C+'place.json'))
def subset(src,dst,want):
    b=open(src,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    kids={c for q in j['nodes'] for c in q.get('children',[])};up={c:i for i,q in enumerate(j['nodes']) for c in q.get('children',[])}
    keep=[i for i,q in enumerate(j['nodes']) if 'mesh' in q and want(j,i,up)]
    out=bytearray();bv=[];acc=[];mv={};ma={}
    def view(i):
        if i not in mv:
            v=dict(j['bufferViews'][i]);o=v.get('byteOffset',0);v['byteOffset']=len(out);out.extend(B[o:o+v['byteLength']]);out.extend(b'\0'*(-len(out)%4));v['buffer']=0;mv[i]=len(bv);bv.append(v)
        return mv[i]
    def ac(i):
        if i not in ma:
            a=dict(j['accessors'][i])
            if 'bufferView' in a:a['bufferView']=view(a['bufferView'])
            ma[i]=len(acc);acc.append(a)
        return ma[i]
    ms=[];mm={};nodes=[]
    for i in keep:
        q=j['nodes'][i];k=q['mesh']
        if k not in mm:
            m=json.loads(json.dumps(j['meshes'][k]))
            for p in m['primitives']:
                p['attributes']={a:ac(v) for a,v in p['attributes'].items()};p['indices']=ac(p['indices'])
                d=p.get('extensions',{}).get('KHR_draco_mesh_compression')
                if d:d['bufferView']=view(d['bufferView'])
            mm[k]=len(ms);ms.append(m)
        assert i not in up or not any(t in j['nodes'][up[i]] for t in('translation','rotation','scale','matrix')),'a parent moves this node'
        r={a:v for a,v in q.items() if a!='children'};r['mesh']=mm[k];nodes.append(r)
    J={'asset':j['asset'],'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':ms,'materials':j['materials'],'accessors':acc,'bufferViews':bv,'buffers':[{'byteLength':len(out)}]}
    for k in('extensionsUsed','extensionsRequired'):
        if k in j:J[k]=j[k]
    s=json.dumps(J,separators=(',',':')).encode();s+=b' '*(-len(s)%4);open(dst,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(s)+len(out))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(out),b'BIN\0')+out);print(os.path.basename(dst),len(nodes),'meshes',round((28+len(s)+len(out))/1e6,1),'MB')
box=lambda x,y,r:abs(x-CX)<r and abs(y-CY)<r
# trees: near the way as models, everywhere to 520 m as cards
near=[t for t in P['trees'] if abs(t['x'])<150 and -440<t['y']<60];far=[t for t in P['trees'] if box(t['x'],t['y'],520)]
j=json.loads((lambda b:b[20:20+struct.unpack('<I',b[12:16])[0]])(open(C+'trees.glb','rb').read()));var={}
for q in j['nodes']:
    if 'mesh' in q:var.setdefault(re.sub(r'_\d+$','',q['name']),[]).append(q['name'])
need={var[t['k']][t['v']%len(var[t['k']])] for t in near if t['k'] in var}
subset(C+'trees.glb',O+'trees.glb',lambda j,i,up:j['nodes'][i]['name'] in need)
order={k:v for k,v in var.items()}
cards=sorted({f"{t['k']}_{t['v']%len(var[t['k']])}" for t in far if t['k'] in var}&set(P['boards']));S=384
strip=Image.new('RGBA',(S*8,S*((len(cards)+7)//8)))
for i,c in enumerate(cards):strip.paste(Image.open(f'{T}board_{c}.png').convert('RGBA').resize((S,S),Image.LANCZOS),(i%8*S,i//8*S))
strip.save(O+'boards.webp',quality=86,method=5,exact=True);print('boards',len(cards),strip.size,round(os.path.getsize(O+'boards.webp')/1e6,2),'MB')
# props
SKIP=re.compile(r'^(person_walk|person_stand|sit_bench|rider|jog|push_bike)_');props={k:[q for q in L if box(q[0],q[1],260)] for k,L in P['props'].items() if not SKIP.match(k)};props={k:L for k,L in props.items() if L}
def pw(j,i,up):
    n=j['nodes'][i]['name']
    while not re.search(r'(_L\d|@\d)$',n) and i in up:i=up[i];n=j['nodes'][i]['name']
    return re.sub(r'(_L\d|@\d)$','',n) in props
subset(C+'props.glb',O+'props.glb',pw)
seats=[q for k,L in P['props'].items() if k.startswith('sit_bench_') for q in L]
idx={c:i for i,c in enumerate(cards)};kinds=sorted({t['k'] for t in far if t['k'] in var});r=lambda v:round(v,2)
rows=[[kinds.index(t['k']),t['v']%len(var[t['k']]),r(t['x']),r(t['y']),r(t.get('z',.02)),r(t['s']),r(t['r'])] for t in far if t['k'] in var]
json.dump({'kinds':kinds,'names':{k:var[k] for k in kinds},'trees':rows,'cards':cards,'h':[P['boards'][c] for c in cards],'props':props,'seats':seats,'tiles':P['tiles'],'lawn':[[[r(a),r(c)] for a,c in q['o']] for q in P['lawn'] if any(abs(a)<130 and -400<c<0 for a,c in q['o'])]},open(O+'pack.json','w'),separators=(',',':'));print('places',len(rows),sum(map(len,props.values())),round(os.path.getsize(O+'pack.json')/1e6,2),'MB')
# textures: walls and ground of the four tiles, leaves and bark of the near trees
names=set()
for t in('-1_-1','0_-1','-1_-2','0_-2'):
    b=open(f'{C}n_{t}.glb','rb').read();q=json.loads(b[20:20+struct.unpack('<I',b[12:16])[0]]);names|={m['name'][2:].split('@')[0] for m in q['materials']}
TEX=set(json.load(open(C+'tex.json')));tj=json.loads((lambda b:b[20:20+struct.unpack('<I',b[12:16])[0]])(open(O+'trees.glb','rb').read()));mats=set()
for m in tj['meshes']:
    for p in m['primitives']:mats.add(re.sub(r'\.\d+$','',tj['materials'][p['material']]['name']))
jobs=[(f'{n}_c.jpg',512) for n in names&TEX]+[(f'{n}_n.jpg',512) for n in names&TEX if n.startswith('g_') or 'brick' in n or n in('granite','stucco')]+[(re.sub('^card_','leaf_',m)+'.png',512) for m in mats if m.startswith('card_')]+[(f'{m}_c.jpg',256) for m in mats&TEX]+[('ins_xuetang.png',1024)]
def one(a):
    f,s=a;p=T+f
    if not os.path.exists(p):return f
    im=Image.open(p);im=im.convert('RGBA' if f.endswith('png') else 'RGB');im.thumbnail((s,s),Image.LANCZOS);im.save(O+'tex/'+f.rsplit('.',1)[0]+'.webp',quality=88 if '_n.' in f else 82,method=4,exact=True)
print('textures',len(jobs),'missing',[x for x in ThreadPoolExecutor(8).map(one,jobs) if x],round(sum(os.path.getsize(O+'tex/'+f) for f in os.listdir(O+'tex'))/1e6,1),'MB')
