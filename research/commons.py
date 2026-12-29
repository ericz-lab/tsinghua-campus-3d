"""Polite Wikimedia Commons access shared by every agent (one request at a time machine-wide, honours Retry-After).
 python3 commons.py find WORD [WORD2 ...]      list campus photos whose title/category/description contains ALL words (offline, photos.json)
 python3 commons.py search "free text"          full text file search on Commons (online)
 python3 commons.py cat "Category:Name"         files in a category (online)
 python3 commons.py get DIR "File:Title.jpg" .. download 1280 px previews into ref/DIR/ and append ref/DIR/CREDITS.txt"""
import json,urllib.request,urllib.parse,urllib.error,time,fcntl,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));API='https://commons.wikimedia.org/w/api.php';UA={'User-Agent':'campus-research/1.0'}
def fetch(url,gap=1.2):
    for i in range(8):
        with open('/tmp/tsinghua_commons.lock','w') as l:
            fcntl.flock(l,fcntl.LOCK_EX);w=0
            try:
                d=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=40).read();time.sleep(gap);return d
            except urllib.error.HTTPError as e:
                if e.code==404:return None
                w=min(60,int(e.headers.get('Retry-After') or 5)+1) if e.code in(429,503) else 4;time.sleep(w)
            except Exception as e:time.sleep(3)
    print('GAVE UP',url[:160],file=sys.stderr);return None
def api(**k):
    k.update(format='json',formatversion=2);d=fetch(API+'?'+urllib.parse.urlencode(k));return json.loads(d) if d else {}
II=dict(prop='imageinfo|coordinates',iiprop='url|size|extmetadata',iiurlwidth=1280,iiextmetadatafilter='LicenseShortName|Artist|DateTimeOriginal|ImageDescription',colimit=50)
def rec(p):
    i=(p.get('imageinfo') or [{}])[0];m=i.get('extmetadata',{});g=lambda k:re.sub('<[^>]+>','',str(m.get(k,{}).get('value',''))).strip();c=p.get('coordinates')
    return dict(thumb=i.get('thumburl'),full=i.get('url'),w=i.get('width'),h=i.get('height'),lic=g('LicenseShortName'),by=g('Artist')[:80],date=g('DateTimeOriginal')[:20],desc=g('ImageDescription')[:240],xy=[c[0]['lat'],c[0]['lon']] if c else None)
def gen(maxn=600,**g):
    out={};co={}
    while len(out)<maxn:
        r=api(action='query',**g,**II,**co)
        for p in r.get('query',{}).get('pages',[]):
            if p['title'].startswith('File:'):
                q=rec(p);o=out.get(p['title']);out[p['title']]=q if not o or q['thumb'] else o
        if 'continue' not in r:break
        co=r['continue']
    return out
def show(F):
    for t,f in F.items():print(t,'|',f.get('w'),'x',f.get('h'),'|',f.get('date'),'|',f.get('lic'),'|',(f.get('desc') or '')[:90].replace('\n',' '),'|',','.join(f.get('cats',[]))[:80])
if __name__=='__main__':
    c,*a=sys.argv[1:]
    if c=='find':
        F=json.load(open(H+'/photos.json'));show({t:f for t,f in F.items() if all(w.lower() in (t+' '.join(f['cats'])+(f.get('desc') or '')).lower() for w in a)})
    elif c=='search':show(gen(60,generator='search',gsrsearch=a[0]+' filetype:bitmap',gsrnamespace=6,gsrlimit=50))
    elif c=='cat':show(gen(300,generator='categorymembers',gcmtitle=a[0],gcmtype='file',gcmlimit=50))
    elif c=='get':
        D=H+'/../ref/'+a[0];os.makedirs(D,exist_ok=True);F=json.load(open(H+'/photos.json')) if os.path.exists(H+'/photos.json') else {}
        for t in a[1:]:
            f=F.get(t) or next(iter(gen(1,titles=t).values()),None)
            if not f or not (f.get('thumb') or f.get('full')):print('no file',t);continue
            n=re.sub(r'[^\w.-]+','_',t[5:])[-70:];p=D+'/'+n
            if not os.path.exists(p):
                d=fetch(f['thumb'] or f['full'],.6)
                if not d:continue
                open(p,'wb').write(d)
                with open(D+'/CREDITS.txt','a') as o:o.write(f"{n} | {t} | {f['by']} | {f['lic']} | https://commons.wikimedia.org/wiki/{urllib.parse.quote(t.replace(' ','_'))}\n")
            print('ref/'+a[0]+'/'+n)
