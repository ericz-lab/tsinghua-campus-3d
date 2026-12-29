"""What is lit when: one use per building for web/night.ts. Plain python: python3 blender/night_data.py -> web/public/c/night.json
rows [use, x0,y0,x1,y1,...] with the outline; uses: 0 homes 1 student flats 2 teaching and libraries 3 offices and labs 4 dark after hours 5 canteens and shops 6 halls and gyms 7 sheds 8 warm old halls
door lamps (globe and lamp_glass in the near tiles, x,y,z,size) come from data/night_lamps.json, read off the tiles once"""
import json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));B={b['id']:b for b in json.load(open(R+'/data/campus.json'))['buildings']};Z={int(i):k for k,v in json.load(open(R+'/data/zones.json')).items() for i in v}
DORM=('dormitory',);HOME=('residential','hotel')
def use(b):
    n=b['name'] or '';k=b['kind'];z=Z.get(b['id'],'')
    if any(q in n for q in('大礼堂','同方部','校史馆','艺术博物馆','档案馆','二校门','天文台','太平间','幼儿','鸣鼓亭','物理楼实验')):return 4
    if any(q in n for q in('工字厅','古月堂','临漪榭','甲所','丙所')) or z=='gongzi':return 8
    if any(q in n for q in('餐厅','食堂','超市','购物','底商','面包','服务楼','邮局','C楼','快递')) or k in('retail','commercial'):return 5
    if any(q in n for q in('新清华学堂','音乐厅','体育馆','游泳','射击','篮球','活动中心')) or k in('stadium',):return 6
    if any(q in n for q in('教学楼','图书馆','老馆','逸夫馆','李文正','阶梯教室','清华学堂','建筑馆','美术学院','经济管理','文北楼','文南楼','明理楼','苏世民')):return 2
    if k in DORM or any(q in n for q in('宿舍','善斋','明斋','平斋','新斋','静斋','强斋')):return 1
    if k in HOME or '公寓' in n:return 0
    if k in('bungalow','service','warehouse','roof','grandstand','pavilion','kindergarten') or b['area']<160:return 7
    if k=='school' or '附中' in n:return 4
    return 3
O=[]
for b in B.values():
    for r in b['outer'][:1]:O.append([use(b)]+[round(c,1) for p in r[:-1] for c in p])
json.dump(dict(houses=O,lamps=json.load(open(R+'/data/night_lamps.json'))),open(R+'/web/public/c/night.json','w'),separators=(',',':'));import collections;print(len(O),collections.Counter(o[0] for o in O),os.path.getsize(R+'/web/public/c/night.json'))
