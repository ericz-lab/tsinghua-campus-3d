"""Whole campus from OSM in the world frame of plan.py -> data/campus.json (buildings, ways, points, boundary)."""
import json,math,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data');la0,lo0=40.0024378,116.31825554615384;mx=111320*math.cos(math.radians(la0));my=111035
L=lambda g:[(round((p['lon']-lo0)*mx,2),round((p['lat']-la0)*my,2)) for p in g]
def ins(p,x,y):
    c=False
    for (a,b),(d,e) in zip(p,p[1:]+p[:1]):
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a:c=not c
    return c
def area(p):return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1])))/2
rel=json.load(open(R+'/rel.json'))['elements'][0]
def join(ms):
    ms=[list(m) for m in ms];r=ms.pop(0)
    while ms:
        for i,m in enumerate(ms):
            if m[0]==r[-1]:r+=m[1:];ms.pop(i);break
            if m[-1]==r[-1]:r+=m[::-1][1:];ms.pop(i);break
        else:break
    return r
BD=join([L(m['geometry']) for m in rel['members'] if m.get('role')=='outer'])
H=json.load(open(R+'/h.json'));B=[];W=[];P=[]
for e in json.load(open(R+'/b.json'))['elements']:
    t=e.get('tags',{});rs=[('outer',L(e['geometry']))] if 'geometry' in e else [(m.get('role'),L(m['geometry'])) for m in e.get('members',[]) if 'geometry' in m]
    if not rs:continue
    q=rs[0][1];x=sum(p[0] for p in q)/len(q);y=sum(p[1] for p in q)/len(q)
    if not ins(BD,x,y):continue
    B.append(dict(id=e['id'],name=t.get('name'),en=t.get('name:en'),kind=t.get('building'),levels=t.get('building:levels'),h=H.get(str(e['id'])),area=round(area(q)),outer=[r for k,r in rs if k!='inner'],inner=[r for k,r in rs if k=='inner'],c=(round(x,1),round(y,1))))
for e in json.load(open(R+'/r.json'))['elements']:
    t=e.get('tags',{})
    if 'lat' in e:
        p=L([e])[0]
        if ins(BD,*p):P.append(dict(tags=t,p=p))
        continue
    for g in ([e['geometry']] if e.get('geometry') else [m['geometry'] for m in e.get('members',[]) if 'geometry' in m]):
        q=L(g)
        if any(ins(BD,x,y) for x,y in q):W.append(dict(id=e['id'],tags=t,pts=q))
json.dump(dict(boundary=BD,buildings=B,ways=W,points=P),open(R+'/campus.json','w'),ensure_ascii=False)
if __name__=='__main__':
    import collections
    xs=[p[0] for p in BD];ys=[p[1] for p in BD];print('bounds',min(xs),max(xs),min(ys),max(ys),'closed',BD[0]==BD[-1],'area ha',area(BD)/1e4)
    print(len(B),'buildings',sum(1 for b in B if b['name']),'named',sum(1 for b in B if b['h']),'with h',sum(1 for b in B if b['levels']),'with levels')
    print(collections.Counter((k,v) for w in W for k,v in w['tags'].items() if k in('highway','natural','leisure','landuse','waterway','amenity','barrier','man_made')).most_common(45));print(collections.Counter((k,v) for w in P for k,v in w['tags'].items() if k in('highway','natural','leisure','amenity','barrier','tourism','historic','man_made')).most_common(30))
