"""Which building belongs to which modelling zone -> data/zones.json {zone:[ids]}"""
import json,os,re
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data');C=json.load(open(R+'/campus.json'))
DONE={33457842,515228722,83805067,226633636,79701310,79701309,80716732,79701306,20779765}  # own modules of the first round
Z={}
def zone(b):
    n=b['name'] or '';x,y=b['c']
    if b['id'] in DONE:return 'done'
    if y>480 and x<-70 or (x<-40 and y>420 and '宿舍' not in n) or (re.fullmatch(r'\d+号楼',n) and y>860) or (y>740 and x<60 and '紫荆' not in n and '桃李' not in n):return 'north'
    if '紫荆' in n or n in('桃李园餐厅','玉树园餐厅','芝兰园餐厅','C楼 - 学生服务中心','节水科研教育基地','学生区快递服务站') or y>620:return 'zijing'
    if x<-130 and y>195:return 'sci_north'
    if x<-80 and y>20 and x<-140:return 'sci_west'
    if x<-240 and y>-420:return 'jinchun'
    if -240<=x<-80 and -420<y<20:return 'gongzi'
    if -100<=x<140 and -320<y<300 and not(y>210 and x<20 and '馆' not in n):return 'old'
    if x<520 and y>110:return 'dorms'
    if 520<=x<800 and y>-20:return 'sports'
    if x>=740 and y>-180:return 'eaststrip'
    if 540<x<930 and -400<y<=-140 and not(x>880):return 'zhulou'
    if x<350 and y<-420 or x<330 and y<-290:
        return 'southwest' if x<-80 and y<-0 else 'zhaolan' if x<105 and not re.match('东|南',n) else 'southeast_res'
    if x<540 and y>-300:return 'humanities' if n in('新清华学堂','校史馆','蒙民伟音乐厅','人文社科图书馆（凯风楼）','蒙民伟人文楼','新土木馆','何善衡馆 （土木馆）','焊接馆') else 'teaching'
    if x>=690 and y<=-140:return 'arts' if x>850 and '环境' not in n and '建筑' not in n else 'arch'
    if y<-590:return 'fit'
    return 'sem'
for b in C['buildings']:Z.setdefault(zone(b),[]).append(b['id'])
json.dump(Z,open(R+'/zones.json','w'))
if __name__=='__main__':
    B={b['id']:b for b in C['buildings']}
    for k,v in Z.items():print('\n##',k,len(v),' '.join((B[i]['name'] or str(i)) for i in v)[:1500])
