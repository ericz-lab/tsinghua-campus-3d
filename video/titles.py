"""Place names as transparent 1920x1080 pictures: titles.py OUTDIR name=text ...   (a leading ! = the large title in the middle, a leading > = right half of a split picture)"""
import sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
MAC=sys.platform=='darwin'
F='/System/Library/Fonts/Supplemental/Songti.ttc' if MAC else '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
NAME='Songti SC' if MAC else 'Noto Serif CJK SC'
def font(s,bold=True):
    for i in range(12):
        try:f=ImageFont.truetype(F,s,index=i)
        except OSError:break
        if f.getname()==(NAME,'Bold' if bold else 'Regular'):return f
    raise SystemExit(NAME+' not found')
def spaced(d,xy,t,f,gap,fill):
    x,y=xy
    for c in t:d.text((x,y),c,font=f,fill=fill,anchor='ls');x+=d.textlength(c,font=f)+gap
    return x-gap
for a in sys.argv[2:]:
    n,t=a.split('=',1);im=Image.new('RGBA',(1920,1080),(0,0,0,0));big=t[0]=='!';right=t[0]=='>';t=t.lstrip('!>')
    f=font(118 if big else 104 if len(t)==1 else 62);gap=54 if big else 12;d=ImageDraw.Draw(im);w=sum(d.textlength(c,font=f) for c in t)+gap*(len(t)-1)
    xy=((1920-w)/2,590) if big else (960+72 if right else 84,1080-84)
    sh=Image.new('RGBA',im.size,(0,0,0,0));spaced(ImageDraw.Draw(sh),xy,t,f,gap,(0,0,0,190 if big else 230));sh=sh.filter(ImageFilter.GaussianBlur(9 if big else 6))
    
    if not big:   # a wide soft dark patch under the small names, so that they read on snow and pale floors too
        wide=Image.new('RGBA',im.size,(0,0,0,0));spaced(ImageDraw.Draw(wide),xy,t,f,gap,(0,0,0,255));wide=wide.filter(ImageFilter.GaussianBlur(22))
        for _ in range(3):im=Image.alpha_composite(im,wide)
    for _ in range(2 if big else 3):im=Image.alpha_composite(im,sh)
    spaced(ImageDraw.Draw(im),xy,t,f,gap,(255,255,255,240));im.save(f'{sys.argv[1]}/{n}.png')
