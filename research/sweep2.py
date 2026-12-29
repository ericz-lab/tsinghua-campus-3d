import json,re;from commons import *
BAD=re.compile(r'alumni|people|faculty|logo|press|Indemnity|Changsha|Peking Union|Zhang|Zhou|Zhongxiu|Bamboo|Events|Hong Kong|Partnership|Daoxiang|Chaoyang|Daxing|Guanghua|Shangdi|Yongfeng|Zhengzhou|Changping|Lu Mei|Boxer|president|Shenzhen|Taiwan|video|audio|Seal|book|journal',re.I)
F={};seen=set();L=['Category:Tsinghua University']
def add(o,cat):
    for t,f in o.items():
        if re.search(r'\.(jpe?g|png|webp|tiff?)$',t,re.I):F.setdefault(t,dict(f,cats=[]))['cats'].append(cat)
    json.dump(F,open(H+'/photos.json','w'),ensure_ascii=False,indent=0)
while L:
    N=[]
    for c in L:
        if c in seen:continue
        seen.add(c);add(gen(900,generator='categorymembers',gcmtitle=c,gcmtype='file',gcmlimit=50),c[9:])
        r=api(action='query',list='categorymembers',cmtitle=c,cmtype='subcat',cmlimit=200)
        for m in r.get('query',{}).get('categorymembers',[]):
            if not BAD.search(m['title']):N.append(m['title'])
        print(c,len(F),flush=True)
    L=N
for i in range(5):
    for j in range(4):
        la,lo=39.9925+i*.0045,116.3105+j*.0058;add(gen(500,generator='geosearch',ggscoord=f'{la}|{lo}',ggsradius=420,ggslimit=50,ggsnamespace=6),'(geo)')
    print('geo',i,len(F),flush=True)
print('DONE',len(F),sum(1 for f in F.values() if f['xy']),'with xy')
