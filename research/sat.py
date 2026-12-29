"""Esri World Imagery z19 for the whole campus -> research/sat.jpg (reference only). px = ((x+4.2-X0)*K,(Y1-y)*K)"""
import math,urllib.request,concurrent.futures as cf,io,json
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
R=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/';la0,lo0=40.0024378,116.31825554615384;mx=111320*math.cos(math.radians(la0));my=111035
BD=json.load(open(R+'data/campus.json'))['boundary'];X0,X1,Y0,Y1=min(p[0] for p in BD)-40,max(p[0] for p in BD)+40,min(p[1] for p in BD)-40,max(p[1] for p in BD)+40
z=19;n=2**z
def xy(x,y):
    lat,lon=la0+y/my,lo0+x/mx;return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
a,b=xy(X0,Y1);c,d=xy(X1,Y0);im=Image.new('RGB',((int(c)-int(a)+1)*256,(int(d)-int(b)+1)*256));bad=[]
def g(p):
    for i in range(3):
        try:return p,Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{p[1]}/{p[0]}',headers={'User-Agent':'campus-research/1.0'}),timeout=20).read())).convert('RGB')
        except Exception as e:err=e
    return p,None
T=[(i,j) for i in range(int(a),int(c)+1) for j in range(int(b),int(d)+1)]
with cf.ThreadPoolExecutor(12) as ex:
    for p,t in ex.map(g,T):
        if t is None:bad.append(p)
        else:im.paste(t,((p[0]-int(a))*256,(p[1]-int(b))*256))
im=im.crop((int((a-int(a))*256),int((b-int(b))*256),int((c-int(a))*256),int((d-int(b))*256)));im.save(R+'research/sat.jpg',quality=90)
k=im.width/(X1-X0);json.dump(dict(X0=X0-4.2,Y1=Y1,K=k,Ky=im.height/(Y1-Y0)),open(R+'research/sat.json','w'));print(im.size,'tiles',len(T),'missing',len(bad),k,im.height/(Y1-Y0))
