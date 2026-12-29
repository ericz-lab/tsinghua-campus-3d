"""Satellite crop with OSM outlines. python crop.py x0 y0 x1 y1 out.jpg [width=1400] [--plain] ; world metres, north up. Prints px->world."""
import sys,json
from PIL import Image,ImageDraw,ImageFont;Image.MAX_IMAGE_PIXELS=None
R=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/';a=[q for q in sys.argv[1:] if not q.startswith('--')];x0,y0,x1,y1=map(float,a[:4]);out=a[4];W=int(a[5]) if len(a)>5 else 1400
s=json.load(open(R+'research/sat.json'));im=Image.open(R+'research/sat.jpg').crop((int((x0-s['X0'])*s['K']),int((s['Y1']-y1)*s['Ky']),int((x1-s['X0'])*s['K']),int((s['Y1']-y0)*s['Ky'])));k=W/(x1-x0);im=im.resize((W,int((y1-y0)*k)),Image.LANCZOS)
if '--plain' not in sys.argv:
    d=ImageDraw.Draw(im);f=ImageFont.truetype('/System/Library/Fonts/STHeiti Light.ttc',max(11,W//110));C=json.load(open(R+'data/campus.json'));Q=lambda p:((p[0]-x0)*k,(y1-p[1])*k)
    for b in C['buildings']:
        for o in b['outer']+b['inner']:d.line([Q(p) for p in o],fill=(255,70,60),width=2)
        x,y=Q(b['c'])
        if 0<x<W and 0<y<im.height:d.text((x,y),b['name'] or str(b['id'])[-5:],fill=(255,240,60),font=f,anchor='mm',stroke_width=2,stroke_fill=(0,0,0))
    for i in range(int(x0//50+1)*50,int(x1),50 if x1-x0<900 else 200):d.line([Q((i,y0)),Q((i,y1))],fill=(90,200,255),width=1);d.text(Q((i,y1)),str(i),fill=(90,230,255),font=f,stroke_width=1,stroke_fill=(0,0,0))
    for i in range(int(y0//50+1)*50,int(y1),50 if x1-x0<900 else 200):d.line([Q((x0,i)),Q((x1,i))],fill=(90,200,255),width=1);d.text(Q((x0,i)),str(i),fill=(90,230,255),font=f,stroke_width=1,stroke_fill=(0,0,0))
im.save(out,quality=88);print(out,im.size,'x=%g+px/%.4f y=%g-py/%.4f'%(x0,k,y1,k))
