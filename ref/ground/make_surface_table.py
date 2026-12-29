"""way id -> surface code. Rules in research/ground.md. python make_surface_table.py -> ways_surface.json"""
import json,os
from collections import Counter
from shapely.geometry import LineString,Point,Polygon
P=os.path.dirname(os.path.abspath(__file__))+'/../../';d=json.load(open(P+'data/campus.json'))
N={'清华路':('ASPH_MAIN','seen'),'新民路':('ASPH_MAIN','seen'),'学堂路':('CONC_ROAD','seen near y=10; asphalt N of y=270 in 2015'),'至善路':('ASPH_MAIN','seen'),'明德路':('ASPH_MAIN','assumed'),'日新路':('ASPH_MAIN','osm'),'紫荆路':('ASPH_MAIN','assumed'),'近春路':('ASPH_MAIN','assumed'),'光华路':('ASPH_MAIN','assumed'),'熙春路':('CONC_ROAD','osm partial'),
'莲桥':('GRANITE_PINK','seen'),'望桥':('GRANITE_PINK','assumed'),'照澜院商业街':('ASPH_OLD','assumed')}
SP={'西大操场':'FIELD_WEST','东大操场':'FIELD_EAST','东区体育馆':'TRACK_RED','紫荆操场':'FIELD_ZIJING','紫荆篮球场':'COURT_BLUE_BB','紫荆网球场':'COURT_TENNIS_OLD','东操篮球场':'COURT_PINK','东操排球场':'COURT_PINK','东棒垒球场':'BASEBALL','沙滩排球场':'SAND_COURT','门球场':'TURF_ART'}
OS={'asphalt':'ASPH_OLD','concrete':'CONC_ROAD','concrete:plates':'CONC_ROAD','paving_stones':'PAVER_GREY','cobblestone':'COBBLE','sand':'SAND_COURT','artificial_turf':'TURF_ART','paved':'PAVER_GREY'}
X={1378022596:('PLAZA_LAWN_S','seen'),83980122:('PLAZA_LAWN_S','seen')}
out={}
for w in d['ways']:
    t=w['tags'];n=t.get('name','');h=t.get('highway');s=t.get('surface');p=w['pts']
    c=LineString(p).centroid if len(p)>1 else Point(p[0]);x,y=c.x,c.y
    old=-560<x<130 and -340<y<0
    if w['id'] in X:v=X[w['id']]
    elif n in N and h:v=N[n]
    elif n in SP:v=(SP[n],'seen')
    elif t.get('leisure')=='pitch' or t.get('leisure')=='track':
        q=t.get('sport','')
        v=('SAND_COURT','osm') if s=='sand' else ('COURT_TENNIS_BLUE','seen') if 'tennis'==q and 750<x<830 and 40<y<130 else ('COURT_NAVY','seen') if 540<x<590 and 0<y<110 else ('COURT_GREEN_RED','seen') if 600<x<730 and 330<y<390 else ('TRACK_RED','assumed') if t.get('leisure')=='track' else ('TURF_ART','seen') if 'soccer' in q else ('COURT_GREEN_RED','assumed')
    elif t.get('natural')=='water' or t.get('water') or t.get('waterway'):v=('WATER','osm')
    elif h=='pedestrian':v=('GRANITE_AXIS','seen') if 600<x<780 and y<-230 else ('GRANITE_XQT','seen') if 320<x<420 and -310<y<-220 else (OS.get(s,'PAVER_GREY'),'osm' if s else 'assumed')
    elif h in('residential','unclassified'):v=(OS[s],'osm') if s in OS else ('ASPH_OLD','assumed')
    elif h=='service':v=(OS[s],'osm') if s in OS else (('PAVER_GREY','assumed') if t.get('service')=='parking_aisle' else ('ASPH_OLD','assumed'))
    elif h=='cycleway':v=(OS[s],'osm') if s in OS else (('CYCLE_RED_BLUE','published') if x>740 and y>-250 else ('PAVER_GREY','assumed'))
    elif h in('footway','path'):v=(OS[s],'osm') if s in OS else (('SLATE_PATH','assumed') if old and h=='path' else ('PAVER_BROWN','assumed') if old else ('PAVER_GREY','assumed'))
    elif h=='steps':v=('GRANITE_STEP','assumed')
    elif t.get('leisure') in('garden','park') or t.get('natural') in('grassland','wood') or t.get('landuse') in('grass','forest'):v=('LAWN' if t.get('landuse')=='grass' or t.get('natural')=='grassland' else 'GROUND_WOOD','assumed')
    else:continue
    out[w['id']]=dict(surface=v[0],basis=v[1],name=n or h or t.get('leisure') or t.get('natural') or '',c=[round(x,1),round(y,1)])
json.dump(out,open(P+'ref/ground/ways_surface.json','w'),ensure_ascii=False,indent=0)
print(len(out),Counter(v['surface'] for v in out.values()));print(Counter(v['basis'].split(' ')[0] for v in out.values()))
print([ (k,v['name'],v['c'],v['basis']) for k,v in out.items() if v['surface'] in('CYCLE_RED_BLUE','GRANITE_XQT','GRANITE_AXIS','SAND_COURT','COURT_TENNIS_BLUE','COURT_NAVY','COURT_GREEN_RED','COBBLE')])
