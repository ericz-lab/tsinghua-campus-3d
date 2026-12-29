"""PY blender/tex_avg.py : web/public/c/texavg.json, the mean colour (sRGB, 0-255) of every colour texture the page repeats.
The page paints a surface in this colour until its picture has arrived (without it, black). Run after webtex.py."""
import json,os;import numpy as np;from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/web/public/';D={}
for n in json.load(open(R+'c/tex.json')):
    a=np.asarray(Image.open(f'{R}tex/{n}_c.jpg').convert('RGB').reduce(4),'f4')/255;l=(a**2.2).mean((0,1));D[n]=[int(round(v)) for v in 255*l**(1/2.2)]
json.dump(D,open(R+'c/texavg.json','w'),separators=(',',':'));print(len(D),list(D.items())[:5],[k for k,v in D.items() if sum(v)<60])
