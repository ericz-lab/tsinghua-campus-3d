"""web/public/c/credits.html: every reference picture with author, licence and link, from ref/*/CREDITS*.txt"""
import glob,html,os,re
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');rows={};web=set()
for f in glob.glob(R+'/ref/**/CREDITS*.txt',recursive=True):
    for l in open(f,errors='replace'):
        p=[x.strip() for x in l.split('|')];u=next((x for x in p if x.startswith('http')),None) or next(iter(re.findall(r'https?://\S+',l)),None)
        if not u:continue
        if len(p)>=5 and 'commons.wikimedia' in u:rows[u]=(p[1].replace('File:',''),re.sub('<.*?>','',p[2]),p[3])
        else:web.add((u,l.strip()[:160]))
e=html.escape;A=sorted({v[1] for v in rows.values()})
h='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>资料来源</title><style>body{font:14px/1.7 "PingFang SC",system-ui,sans-serif;max-width:980px;margin:32px auto;padding:0 20px;color:#26231f;background:#faf8f4}a{color:#6b2a7f}td{padding:4px 14px 4px 0;border-bottom:1px solid #e6e1d8;vertical-align:top;overflow-wrap:anywhere}table{border-collapse:collapse;width:100%}</style>'
h+=f'<h1>资料来源</h1><p>建筑轮廓、道路和水面：© OpenStreetMap 贡献者（ODbL）。卫星影像（只用于量取位置和屋顶，未放进模型）：Esri World Imagery。照片只作对照参考，没有用作贴图。共 {len(rows)} 张 Wikimedia Commons 照片、{len(A)} 位作者。</p><table>'
h+=''.join(f'<tr><td><a href="{e(u)}" rel="noopener">{e(t)}</a><td>{e(a)}<td>{e(c)}' for u,(t,a,c) in sorted(rows.items(),key=lambda q:(q[1][1],q[1][0])))+'</table><h2>网页</h2><ul>'+''.join(f'<li><a href="{e(u)}" rel="noopener">{e(u[:110])}</a>' for u in sorted({u for u,_ in web}))+'</ul></html>'
open(R+'/web/public/c/credits.html','w').write(h);print(len(rows),'pictures',len(A),'authors',len(web),'web')
