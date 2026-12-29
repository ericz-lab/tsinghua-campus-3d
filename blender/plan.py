"""World frame: metres, x east, y north, z up, origin = centroid of the auditorium footprint (OSM). Writes data/plan.json"""
import json,math,os
R=os.path.join(os.path.dirname(__file__),'..','data')
la0,lo0=40.0024378,116.31825554615384;mx=111320*math.cos(math.radians(la0));my=111035
L=lambda g:[(round((p['lon']-lo0)*mx,2),round((p['lat']-la0)*my,2)) for p in g]
H=json.load(open(R+'/h.json'));B=[];W=[]
for e in json.load(open(R+'/b.json'))['elements']:
    t=e.get('tags',{})
    rs=[('outer',L(e['geometry']))] if 'geometry' in e else [(m.get('role'),L(m['geometry'])) for m in e.get('members',[]) if 'geometry' in m]
    if not rs:continue
    q=rs[0][1];x=sum(p[0] for p in q)/len(q);y=sum(p[1] for p in q)/len(q)
    if -300<x<290 and -380<y<300:B.append(dict(id=e['id'],name=t.get('name'),levels=t.get('building:levels'),h=H.get(str(e['id'])),outer=[r for k,r in rs if k!='inner'],inner=[r for k,r in rs if k=='inner'],c=(round(x,1),round(y,1))))
for e in json.load(open(R+'/r.json'))['elements']:
    t=e.get('tags',{});g=e.get('geometry') or ([dict(lat=e['lat'],lon=e['lon'])] if 'lat' in e else None)
    gs=[g] if g else [m['geometry'] for m in e.get('members',[]) if 'geometry' in m]
    for g in gs:
        q=L(g)
        if any(-300<x<290 and -400<y<300 for x,y in q):W.append(dict(tags=t,pts=q))
json.dump(dict(buildings=B,ways=W),open(R+'/plan.json','w'),ensure_ascii=False)
if __name__=='__main__':
    for b in B:
        if b['name'] in('大礼堂','科学馆','清华学堂','老馆','同方部','第二教学楼','西阶梯教室','新水利馆','第一教学楼'):print(b['name'],b['outer'],b['inner'],b['h'])
