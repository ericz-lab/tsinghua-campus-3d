"""List every Commons photo of the campus: category tree + geotag search. Writes photos.json"""
import json,urllib.request,urllib.parse,time,concurrent.futures as cf,re
API='https://commons.wikimedia.org/w/api.php'
def q(**k):
    k.update(format='json',formatversion=2,maxlag=30)
    for i in range(4):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(API+'?'+urllib.parse.urlencode(k),headers={'User-Agent':'campus-research/1.0'}),timeout=30))
            if 'error' in r:raise Exception(r['error'].get('code'))
            return r
        except Exception as e:time.sleep(1.5+2*i)
    print('FAILED',k);return {}
files={};seen=set()
def members(c):
    out=[];co={}
    while 1:
        r=q(action='query',list='categorymembers',cmtitle=c,cmlimit=500,cmtype='file|subcat',**co);out+=[m['title'] for m in r.get('query',{}).get('categorymembers',[])]
        if 'continue' not in r:return out
        co=r['continue']
level=['Category:Tsinghua University'];BAD=re.compile(r'alumni|people|faculty|logo|press|Indemnity|Changsha|Peking Union|Zhang|Zhou|Zhongxiu|Bamboo|Events|Hong Kong|Partnership|Daoxiang|Chaoyang|Daxing|Guanghua|Shangdi|Yongfeng|Zhengzhou|Changping|Lu Mei|Boxer|presidents|hospital|Shenzhen|Taiwan|Hsinchu|publications|journals|video|audio|document|Seal|book',re.I)
with cf.ThreadPoolExecutor(4) as ex:
    for d in range(4):
        nxt=[]
        for c,ms in zip(level,ex.map(members,level)):
            seen.add(c)
            for m in ms:
                if m.startswith('Category:'):
                    if m not in seen and not BAD.search(m):nxt.append(m)
                elif m.startswith('File:') and re.search(r'\.(jpe?g|png|webp)$',m,re.I):files.setdefault(m,{'cats':[],'xy':None})['cats'].append(c[9:])
        level=sorted(set(nxt));print('depth',d,len(seen),'cats',len(files),'files, next',level[:60],flush=True)
        if not level:break
    pts=[(39.9925+i*.0045,116.3105+j*.0058) for i in range(5) for j in range(4)]
    def geo(p):return q(action='query',list='geosearch',gscoord=f'{p[0]}|{p[1]}',gsradius=420,gslimit=500,gsnamespace=6).get('query',{}).get('geosearch',[])
    for g in ex.map(geo,pts):
        for m in g:
            if re.search(r'\.(jpe?g|png|webp)$',m['title'],re.I):files.setdefault(m['title'],{'cats':['(geo)'],'xy':None})['xy']=[m['lat'],m['lon']]
    print('with geo',len(files),flush=True)
    T=sorted(files);chunks=[T[i:i+50] for i in range(0,len(T),50)]
    def info(t):return q(action='query',titles='|'.join(t),prop='imageinfo|coordinates',iiprop='url|size|extmetadata',iiurlwidth=1280,iiextmetadatafilter='LicenseShortName|Artist|DateTimeOriginal|ImageDescription',colimit=500).get('query',{}).get('pages',[])
    for pg in ex.map(info,chunks):
        for p in pg:
            i=(p.get('imageinfo') or [{}])[0];m=i.get('extmetadata',{});g=lambda k:re.sub('<[^>]+>','',m.get(k,{}).get('value','')).strip()
            f=files.get(p['title']);
            if f is None:continue
            f.update(thumb=i.get('thumburl'),full=i.get('url'),w=i.get('width'),h=i.get('height'),lic=g('LicenseShortName'),by=g('Artist')[:80],date=g('DateTimeOriginal')[:20],desc=g('ImageDescription')[:240])
            c=p.get('coordinates')
            if c:f['xy']=[c[0]['lat'],c[0]['lon']]
json.dump(files,open('photos.json','w'),ensure_ascii=False,indent=0);print('TOTAL',len(files),'xy',sum(1 for f in files.values() if f['xy']))
