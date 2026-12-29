"""python (numpy, pillow) blender/b_shuimu_paint.py -> tex/sh_paint_*: one sheet of painted timber and carved brick for 自清亭, 闻亭 and the pond front of 工字厅, drawn from scratch with simple shapes (no photo is used).
Looked at for layout and colours: ref/shuimu/清華大學自清亭.jpg, tp_ziqingting.jpg, 清華大學聞亭.jpg, 聞亭古鐘.jpg, 水木清華下雪景.jpg, dm_shuimu_front.jpg. CELL (pixels of the 1024 sheet: x0, y0 from the top, x1, y1) is read by b_shuimu_ting.py."""
import math,random
CELL=dict(q_out=(0,0,1024,190),q_in=(0,190,1024,380),w_a=(0,380,704,520),w_b=(0,520,704,660),under=(0,660,704,692),wing=(704,380,768,500),collar=(704,500,896,550),box1=(768,380,832,444),box2=(832,380,896,444),fly=(896,380,960,444),raf=(960,380,1024,444),shou=(896,444,960,508),pearl=(960,444,1024,508),
  ruyi=(704,550,864,710),strip=(864,550,1024,590),brick=(0,692,420,872),brick2=(424,712,700,872),knot=(864,590,944,670),shoe=(944,590,1024,670),plain=(710,720,1010,860),queti=(0,880,300,1010))
if __name__=='__main__':
    import numpy as np,os
    from PIL import Image,ImageDraw,ImageFilter
    T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';K=3;N=1024;im=Image.new('RGB',(N*K,N*K),(111,39,32));d=ImageDraw.Draw(im);rg=random.Random(5)
    BL,GR,RD,GD,CR,TE,WH,PK,DK=(28,38,150),(22,84,66),(146,34,28),(214,176,84),(232,222,198),(120,196,176),(240,238,230),(224,128,150),(18,22,40)
    H=np.full((N,N),0.)                                                       # relief of the carved brick
    R=lambda a,c:d.rectangle([v*K for v in a],fill=c)
    P=lambda q,c:d.polygon([(x*K,y*K) for x,y in q],fill=c)
    E=lambda x,y,r,c,ry=None:d.ellipse([(x-r)*K,(y-(ry or r))*K,(x+r)*K,(y+(ry or r))*K],fill=c)
    LN=lambda q,c,w:d.line([(x*K,y*K) for x,y in q],fill=c,width=max(1,int(w*K)),joint='curve')
    mix=lambda a,b,t:tuple(int(p+(q-p)*t) for p,q in zip(a,b))
    def key(x0,y0,x1,y1,c,w=1.6,vert=False):
        """running fret"""
        L=(y1-y0) if vert else (x1-x0);B=(x1-x0) if vert else (y1-y0);n=max(1,round(L/B/1.0));s=L/n;f=(lambda u,v:(x0+v,y0+u)) if vert else (lambda u,v:(x0+u,y0+v))
        for i in range(n):
            o=i*s;q=[(.0,.92),(.12,.92),(.12,.08),(.88,.08),(.88,.72),(.40,.72),(.40,.40),(.62,.40)];LN([f(o+a*s,b*B) for a,b in q],c,w);LN([f(o+.88*s,.92*B),f(o+s,.92*B)],c,w)
    def flower(x,y,r,c,c2,n=8,core=(230,190,80)):
        for q,k in((1.,c),(.68,c2),(.42,mix(c,c2,.4))):
            for i in range(n):a=2*math.pi*(i+(q<1)*.5)/n;E(x+math.cos(a)*r*.55*q,y+math.sin(a)*r*.55*q,r*.36*q+.4,k)
        E(x,y,r*.16,core)
    def leaf(x,y,a,l,c,w=.34):
        ca,sa=math.cos(a),math.sin(a);P([(x+l*(u*ca-v*sa),y+l*(u*sa+v*ca)) for u,v in((0,0),(.3,-w*.8),(.7,-w*.6),(1,0),(.7,w*.6),(.3,w*.8))],c)
    def scroll(x,y,s,c,w=1.3):
        for g in(-1,1):LN([(x+g*s*(.15+.55*t)*math.cos(t*4.6)*.9+g*s*.35,y+s*(.15+.35*t)*math.sin(t*4.6)) for t in [i/14 for i in range(15)]],c,w)
        LN([(x-s*.9,y+s*.45),(x+s*.9,y+s*.45)],c,w)
    def landscape(b,seed,tone=0):
        """washed hills, water and pines inside the box"""
        x0,y0,x1,y1=b;r=random.Random(seed);w,h=x1-x0,y1-y0
        for i in range(24):R((x0,y0+h*i/24,x1,y0+h*(i+1)/24+1),mix(((214,214,204),(170,196,214))[tone],(236,230,214),i/24))
        for k in range(4):
            c=mix((150,158,150),(72,92,84),k/3);cx=x0+w*r.uniform(.05,.95);ww=w*r.uniform(.12,.22);top=y0+h*r.uniform(.12,.45);base=y0+h*(.62+.08*k);P([(cx+ww*u+r.uniform(-2,2),top+(base-top)*abs(u)**.8+r.uniform(-2,2)) for u in [i/8-1 for i in range(17)]]+[(cx+ww,base),(cx-ww,base)],c)
        R((x0,y0+h*.80,x1,y1),(206,214,208))
        for _ in range(14):q=x0+w*r.random();z=y0+h*r.uniform(.74,.97);LN([(q,z),(q+w*r.uniform(.02,.09),z)],(150,170,172),.7)
        for _ in range(6):
            q=x0+w*r.uniform(.04,.96);z=y0+h*r.uniform(.5,.8);LN([(q,z),(q+r.uniform(-3,3),z-h*.24)],(70,50,40),1.2)
            for _ in range(5):E(q+r.uniform(-7,7),z-h*r.uniform(.14,.32),r.uniform(3,7),(44,78,58),2.4)
        q=x0+w*r.uniform(.3,.7);z=y0+h*.78;R((q-9,z-7,q+9,z),(200,180,150));P([(q-13,z-7),(q+13,z-7),(q+7,z-13),(q-7,z-13)],(70,66,70))
    def birds(b):
        x0,y0,x1,y1=b;w,h=x1-x0,y1-y0
        for i in range(24):R((x0,y0+h*i/24,x1,y0+h*(i+1)/24+1),mix((166,196,216),(226,226,206),i/24))
        [E(x0+w*a,y0+h*c,q,k,q*.7) for a,c,q,k in((.47,.92,46,(112,96,74)),(.56,.86,40,(134,116,88)),(.42,.80,24,(150,132,102)),(.52,.70,30,(160,142,110)),(.60,.72,18,(126,108,82)),(.50,.62,17,(176,158,124)))];[E(x0+w*a,y0+h*c,7,(70,60,50),4) for a,c in((.46,.78),(.55,.80),(.51,.90),(.59,.92))]
        for x,y,r_,c,c2 in((.20,.52,17,PK,(246,206,214)),(.30,.30,12,(236,170,186),WH),(.33,.74,14,(196,40,44),(232,96,90)),(.69,.38,17,(240,190,200),WH),(.79,.58,18,(200,38,42),(236,110,96)),(.86,.28,12,PK,(250,220,226)),(.12,.74,11,(240,196,204),WH)):
            for i in range(7):leaf(x0+w*x,y0+h*y,i*.9+x*9,r_*1.7,((40,92,60),(70,120,72))[i%2])
            flower(x0+w*x,y0+h*y,r_,c,c2,9)
        for x,y,s in((.47,.34,1),(.55,.30,-1)):
            X,Y=x0+w*x,y0+h*y;leaf(X-s*16,Y-8,.5 if s>0 else math.pi-.5,30,(70,58,60),.30);leaf(X-s*8,Y-4,.6 if s>0 else math.pi-.6,16,(216,150,90),.34);E(X-s*15,Y-9,4.6,(60,50,54));LN([(X+s*8,Y+8),(X+s*24,Y+17)],(40,36,44),2.4)
    def lobed(cx,y0,w,h,o):
        """outline of the hanging picture field: lobes, straight upper edge"""
        q=[]
        for i in range(61):
            t=math.pi*i/60;l=1+.055*abs(math.sin(t*4.5));q.append((cx+(w+o)*math.cos(t)*l**.5,y0+(h+o)*math.sin(t)**.82*l))
        return q
    def field(cx,y0,w,h,draw,seed):
        for o,c in((24,GD),(22,(40,58,150)),(18,(108,140,206)),(14,(190,206,232)),(11,WH),(9,(236,140,60)),(6,(200,60,40)),(3,(250,226,190))):P(lobed(cx,y0,w,h,o),c)
        lay=Image.new('L',im.size,0);ImageDraw.Draw(lay).polygon([(x*K,y*K) for x,y in lobed(cx,y0,w,h,0)],fill=255);keep=im.copy();draw((cx-w-4,y0,cx+w+4,y0+h+8));im.paste(Image.composite(im,keep,lay))
    def dots(x,y0,y1,w,cs):
        R((x,y0,x+w,y1),DK);n=int((y1-y0)/w/1.02)
        for i in range(n):y=y0+(i+.5)*(y1-y0)/n;E(x+w/2,y,w*.44,cs[i%2]);E(x+w/2-1,y-1,w*.18,WH)
    def suzhou(cell,pic,seed):
        """green purlin, red board, blue beam under one another; at both ends pearl strings and flower panels, the picture field hanging over all three"""
        x0,y0,x1,y1=cell;a,b=y0+(y1-y0)*.36,y0+(y1-y0)*.60;w=x1-x0;R((x0,y0,x1,a),GR);R((x0,a,x1,b),RD);R((x0,b,x1,y1),BL)
        for y in(a,b):LN([(x0,y),(x1,y)],GD,2)
        for s in(0,1):
            X=(lambda v:x0+v) if s==0 else (lambda v:x1-v)
            bx=lambda p,q,yy,zz,c:R((min(X(p),X(q)),yy,max(X(p),X(q)),zz),c)
            bx(0,14,y0,y1,TE);bx(14,18,y0,y1,GD);bx(18,74,y0,y1,(26,40,120))                       # flower panels, one in each member
            for yy,zz,c in((y0,a,(26,40,120)),(a,b,GR),(b,y1,(150,40,40))):
                bx(20,72,yy+2,zz-2,c);flower(X(46),(yy+zz)/2,min(20,(zz-yy)*.44),(226,120,110),(246,214,206),10)
                for e in(26,66):
                    for f in(yy+7,zz-7):E(X(e),f,4,TE)
            for p in(74,140):dots(min(X(p),X(p+12)),y0,y1,12,((224,176,80),(222,120,120)))
            bx(86,140,y0,y1,GR);bx(86,140,a,b,(30,44,140));bx(86,140,b,y1,GR)
            for yy,zz,c in((y0,a,PK),(a,b,TE),(b,y1,TE)):scroll(X(113),(yy+zz)/2-3,19 if zz-yy>50 else 14,c)
            for i in range(3):                                                            # small plants on green and red
                x=X(190+44*i);y=(y0+a)/2+(-6,7,-3)[i];LN([(x-16,y+8),(x,y-2),(x+16,y+6)],(90,150,100),1.4);[leaf(x+q,y+4,2.2*q,10,(74,134,84)) for q in(-9,2,11)];flower(x,y-2,9,((240,214,220),(236,190,80),(236,150,170))[i],WH,6)
                y=(a+b)/2;LN([(x-14,y+6),(x+14,y-4)],(110,150,80),1.3);[E(x+u,y+v,5,(232,172,60)) for u,v in((-8,2),(5,-3))];leaf(x+3,y+5,.4,10,(80,130,70))
            cx=X(190);LN([(cx-26,b+10),(cx-26,y1-12),(cx+26,y1-12),(cx+26,b+10),(cx-14,b+10),(cx-14,y1-24),(cx+14,y1-24),(cx+14,b+20),(cx,b+20)],GD,2.2);LN([(cx+26,y1-12),(cx+44,y1-12)],GD,2.2)
            cx,cy=X(258),(b+y1)/2+1;(P([(cx-30,cy-24),(cx+30,cy-24),(cx+17,cy+22),(cx-17,cy+22)],WH),P([(cx-26,cy-21),(cx+26,cy-21),(cx+15,cy+19),(cx-15,cy+19)],(226,232,216))) if (s+seed)%2 else (E(cx,cy,31,WH,24),E(cx,cy,28,(232,214,170),21))
            LN([(cx-14,cy+10),(cx+2,cy-4),(cx+14,cy-12)],(90,70,50),1.8);[E(cx+u,cy+v,3.6,(236,180,60)) for u,v in((-8,2),(0,-8),(8,-4),(12,-13),(-2,3))]
            cx=X(328);R((cx-30,cy-19,cx+30,cy+19),WH);landscape((cx-27,cy-16,cx+27,cy+16),seed*7+s)
        field((x0+x1)/2,y0,w*.145,(y1-y0)*.80,pic,seed)
    suzhou(CELL['q_out'],birds,1);suzhou(CELL['q_in'],lambda b:landscape(b,4),2)
    for nm,sd,tone in(('w_a',11,0),('w_b',23,0)):                                             # 闻亭: key panels between pearl strings, cartouche in the middle
        x0,y0,x1,y1=CELL[nm];w=x1-x0;R((x0,y0,x1,y1),RD);LN([(x0,y1-2),(x1,y1-2)],BL,5);LN([(x0,y0+1),(x1,y0+1)],BL,4)
        for s in(0,1):
            X=(lambda v:x0+v) if s==0 else (lambda v:x1-v);B2=lambda p,q,c:R((min(X(p),X(q)),y0,max(X(p),X(q)),y1),c)
            B2(0,44,GR);B2(0,5,TE);B2(44,48,GD);B2(60,104,(24,44,130));B2(104,108,GD);dots(min(X(48),X(60)),y0,y1,12,((224,176,80),(196,70,60)));dots(min(X(108),X(120)),y0,y1,12,((224,176,80),(196,70,60)))
            for p,c in((8,TE),(64,(150,176,232))):key(min(X(p),X(p+34)),y0+3,max(X(p),X(p+34)),y1-3,c,2.4,True);key(min(X(p),X(p+34))+1,y0+4,max(X(p),X(p+34))+1,y1-2,GD,1.)
        for o,c in((20,GD),(18,(40,110,90)),(13,(130,190,160)),(9,WH),(6,(226,120,60)),(2,(250,226,190))):P(lobed((x0+x1)/2,y0,w*.255,(y1-y0)*.76,o),c)
        lay=Image.new('L',im.size,0);ImageDraw.Draw(lay).polygon([(x*K,y*K) for x,y in lobed((x0+x1)/2,y0,w*.255,(y1-y0)*.76,0)],fill=255);keep=im.copy();landscape(((x0+x1)/2-w*.27,y0,(x0+x1)/2+w*.27,y0+(y1-y0)*.82),sd);im.paste(Image.composite(im,keep,lay))
        for s in(-1,1):
            cx=(x0+x1)/2+s*w*.285;P([(cx-s*34,y1-34),(cx+s*30,y1-34),(cx+s*36,y1-8),(cx-s*52,y1-8)],WH);P([(cx-s*30,y1-31),(cx+s*27,y1-31),(cx+s*32,y1-11),(cx-s*46,y1-11)],(222,206,150));[leaf(cx,y1-14,a,18,(96,110,70),.14) for a in(-2.6,-2,-1.4,-.8)]
    x0,y0,x1,y1=CELL['under'];R((x0,y0,x1,y1),(120,180,160))
    for i in range(44):x=x0+16*i;LN([(x+2,y1-9),(x+5,y0+9),(x+11,y0+9),(x+11,y0+17),(x+7,y0+17)],(52,120,100),2.4)
    # ------- pond front of 工字厅: beam wings beside a column head (light at the column side = left), collar, picture blocks, rafter ends
    x0,y0,x1,y1=CELL['wing'];R((x0,y0,x1,y1),(52,54,60));R((x0,y0,x0+9,y1),(90,176,166));R((x0+9,y0,x0+14,y1),GD);R((x0+14,y0,x1,y1),(120,92,60));key(x0+17,y0+2,x0+33,y1-2,(36,74,160),3.4,True);key(x0+17,y0+2,x0+33,y1-2,CR,1.2,True);R((x0+34,y0,x0+36,y1),CR);R((x0+36,y0,x1-6,y1),(84,60,44));key(x0+38,y0+2,x1-8,y1-2,(214,196,150),2.2,True);R((x1-5,y0,x1,y1),CR)
    x0,y0,x1,y1=CELL['collar'];R((x0,y0,x1,y1),(96,40,34));key(x0,y0+9,x1,y1-15,(80,170,140),4);key(x0,y0+9,x1,y1-15,CR,1.4);R((x0,y0,x1,y0+3),GD);R((x0,y0+3,x1,y0+7),(40,70,150));R((x0,y1-13,x1,y1),(110,80,54));key(x0,y1-11,x1,y1-3,CR,1.4);R((x0,y1-2,x1,y1),GD)
    for nm,k in(('box1',0),('box2',1)):
        x0,y0,x1,y1=CELL[nm];R((x0,y0,x1,y1),(44,92,150));R((x0+5,y0+5,x1-5,y1-5),GD);R((x0+7,y0+7,x1-7,y1-7),((222,206,164),(206,214,206))[k]);cx,cy=(x0+x1)/2,(y0+y1)/2
        if k:P([(cx-10,cy+15),(cx+10,cy+15),(cx+13,cy-2),(cx+5,cy-8),(cx-5,cy-8),(cx-13,cy-2)],(70,90,130));[leaf(cx,cy-6,a,15,(60,100,70)) for a in(-2.3,-1.5,-.8)];flower(cx+5,cy-15,5,PK,WH,6)
        else:R((cx-14,cy+2,cx+14,cy+7),(110,70,50));P([(cx-8,cy+2),(cx+8,cy+2),(cx+10,cy-11),(cx-10,cy-11)],(60,100,96));LN([(cx-13,cy+7),(cx-13,cy+17)],(110,70,50),2.4);LN([(cx+13,cy+7),(cx+13,cy+17)],(110,70,50),2.4)
    x0,y0,x1,y1=CELL['fly'];R((x0,y0,x1,y1),(24,86,66));cx,cy=(x0+x1)/2,(y0+y1)/2                          # 卍 in gold on green
    R((x0+3,y0+3,x1-3,y0+7),GD);R((x0+3,y1-7,x1-3,y1-3),GD);R((x0+3,y0+3,x0+7,y1-3),GD);R((x1-7,y0+3,x1-3,y1-3),GD);LN([(cx-15,cy),(cx+15,cy)],GD,6);LN([(cx,cy-15),(cx,cy+15)],GD,6)
    for u,v,p,q in((-15,0,-15,17),(15,0,15,-17),(0,-15,-17,-15),(0,15,17,15)):LN([(cx+u,cy+v),(cx+p,cy+q)],GD,6)
    x0,y0,x1,y1=CELL['raf'];R((x0,y0,x1,y1),BL);cx,cy=(x0+x1)/2,(y0+y1)/2;E(cx,cy,30,GD);E(cx,cy,26,(30,60,150));E(cx,cy,18,(150,190,214));E(cx,cy,12,(20,40,120));E(cx,cy,5,WH)
    x0,y0,x1,y1=CELL['shou'];R((x0,y0,x1,y1),(40,66,140));cx,cy=(x0+x1)/2,(y0+y1)/2                       # 福 / 寿 squares of the lower rafters
    R((x0+3,y0+3,x1-3,y0+6),CR);R((x0+3,y1-6,x1-3,y1-3),CR);R((x0+3,y0+3,x0+6,y1-3),CR);R((x1-6,y0+3,x1-3,y1-3),CR)
    for y in(-16,-8,0,8,16):LN([(cx-16,cy+y),(cx+16,cy+y)],CR,3)
    LN([(cx,cy-20),(cx,cy+20)],CR,3);LN([(cx-16,cy+2),(cx-16,cy+18)],CR,3);LN([(cx+16,cy+2),(cx+16,cy+18)],CR,3)
    x0,y0,x1,y1=CELL['pearl'];R((x0,y0,x1,y1),BL)                                                          # striped ball hanging under the middle post
    for i,c in enumerate((RD,(236,140,60),WH,(60,140,110),(40,58,150),(160,190,226),WH,(214,70,60))*2):P([(x0+i*8-32,y0),(x0+i*8-24,y0),(x0+i*8+8,y1),(x0+i*8,y1)],c)
    # ------- door panels: gold cloud head in a gold frame on the red of the joinery
    W0=(111,39,32);x0,y0,x1,y1=CELL['ruyi'];R((x0-2,y0-2,x1+2,y1+2),W0);g=(222,176,62);q=[(x0+7,y0+7),(x1-7,y0+7),(x1-7,y1-7),(x0+7,y1-7),(x0+7,y0+7)];LN(q,g,4.5);[E(*p,2.2,g) for p in q]
    cx,cy=(x0+x1)/2,(y0+y1)/2
    for s in(-1,1):
        C=[(0,-47),(8,-39),(20,-39),(33,-36),(45,-27),(54,-14),(56,0),(51,13),(42,20),(30,20),(22,13),(21,3),(27,-4),(35,-3),(38,3),(35,9)];LN([(cx+s*a,cy+b+8) for a,b in C],g,4.6)
        C=[(0,-31),(12,-29),(25,-25),(36,-16),(42,-4)];LN([(cx+s*a,cy+b+8) for a,b in C],g,2.6)
        C=[(0,-20),(9,-14),(16,-6),(14,4),(18,14),(27,30),(14,29),(8,36),(0,33)];LN([(cx+s*a,cy+b+8) for a,b in C],g,3.6);LN([(cx+s*4,cy+20),(cx+s*13,cy+32)],g,3)
        LN([(cx,cy+8),(cx+s*9,cy+13)],g,3)
    LN([(cx,cy-40),(cx,cy-24)],g,3);E(cx,cy+2,4,g)
    x0,y0,x1,y1=CELL['strip'];R((x0-1,y0,x1,y1),W0);LN([(x0+13,y0+11),(x1-13,y0+11),(x1-9,(y0+y1)/2),(x1-13,y1-11),(x0+13,y1-11),(x0+9,(y0+y1)/2),(x0+13,y0+11)],g,4)
    # ------- carved grey brick of the breast walls of 自清亭
    base=(142,142,138);rl=Image.new('L',(N,N),0);r=ImageDraw.Draw(rl)
    for nm in('brick','brick2'):
        x0,y0,x1,y1=CELL[nm];R((x0,y0,x1,y1),base);cx,cy=(x0+x1)/2,(y0+y1)/2;w,h=(x1-x0)/2,(y1-y0)/2;r.rectangle([x0,y0,x1,y1],fill=90);r.rectangle([x0+4,y0+4,x1-4,y1-4],fill=60)
        for o,v in((0,150),(7,70),(13,130),(18,64)):
            q=[];a,b=w*.80-o,h*.72-o;n=.16
            for sx,sy in((1,1),(-1,1),(-1,-1),(1,-1)):
                c=[(a,b*.42),(a*.93,b*.5),(a*.90,b*.72),(a*.84,b*.80),(a*.80,b)];c=[(cx+sx*u,cy+sy*v_) for u,v_ in c];q+=c if sx*sy>0 else c[::-1]
            r.polygon(q,fill=v)
        for i in range(8):a=2*math.pi*i/8;r.ellipse([cx+h*.24*math.cos(a)-h*.12,cy+h*.24*math.sin(a)-h*.12,cx+h*.24*math.cos(a)+h*.12,cy+h*.24*math.sin(a)+h*.12],fill=200)
        r.ellipse([cx-h*.15,cy-h*.15,cx+h*.15,cy+h*.15],fill=110);r.ellipse([cx-h*.07,cy-h*.07,cx+h*.07,cy+h*.07],fill=220)
        for sx in(-1,1):
            for sy in(-1,1):
                X,Y=cx+sx*w*.90,cy+sy*h*.84
                for i in range(5):a=math.atan2(-sy,-sx)+(i-2)*.42;r.ellipse([X+13*math.cos(a)-6,Y+13*math.sin(a)-6,X+13*math.cos(a)+6,Y+13*math.sin(a)+6],fill=160)
                r.ellipse([X-7,Y-7,X+7,Y+7],fill=180)
        for f in(.25,.5,.75):X=x0+(x1-x0)*f;r.line([(X,y0),(X,y0+7)],fill=30);r.line([(X,y1-7),(X,y1)],fill=30)
    R(CELL['plain'],(150,150,146))
    x0,y0,x1,y1=CELL['queti'];R((x0,y0,x1,y1),(30,11,9));sx,sy=(x1-x0)/.52,(y1-y0)/.24;Q=lambda L,c,w:LN([(x0+u*sx,y0+v*sy) for u,v in L],c,w)      # carved spandrel: cloud keys in pale green with white edges, the gaps dark (水木清華下雪景.jpg)
    KQ=[[(.0,.012),(.52,.012)],[(.508,.0),(.508,.045)],[(.52,.042),(.40,.042)],[(.392,.04),(.392,.095)],[(.40,.092),(.28,.092)],[(.272,.09),(.272,.155)],[(.28,.150),(.14,.150)],[(.132,.15),(.132,.235)],[(.14,.228),(.0,.228)],[(.012,.0),(.012,.24)],[(.05,.012),(.05,.10),(.10,.10),(.10,.055),(.075,.055)],[(.05,.14),(.05,.19),(.095,.19),(.095,.125),(.012,.125)],[(.14,.012),(.14,.11),(.225,.11),(.225,.06),(.18,.06),(.18,.085)],[(.27,.012),(.27,.06),(.34,.06),(.34,.035)],[(.40,.012),(.40,.03),(.46,.03)],[(.10,.075),(.14,.075)],[(.225,.075),(.27,.075)],[(.34,.05),(.39,.05)]]
    for c,w in(((226,232,222),9),((92,176,160),5.6)):[Q(l,c,w) for l in KQ]
    x0,y0,x1,y1=CELL['knot'];R((x0,y0,x1,y1),(24,86,70));scroll((x0+x1)/2,(y0+y1)/2-6,30,TE,3);LN([(x0+3,y0+3),(x1-3,y0+3),(x1-3,y1-3),(x0+3,y1-3),(x0+3,y0+3)],GD,2.4)
    x0,y0,x1,y1=CELL['shoe'];R((x0,y0,x1,y1),(26,80,120));cx,cy=(x0+x1)/2,(y0+y1)/2
    for k,c in((34,GD),(31,TE),(25,WH),(21,(40,130,110)),(14,GD),(11,(24,70,60))):LN([(cx+k*(1-.05*i)*math.cos(i*.45),cy+k*(1-.05*i)*math.sin(i*.45)) for i in range(15)],c,3)
    im=im.resize((N,N),Image.LANCZOS);A=np.asarray(im).astype(float)/255;H=np.asarray(rl.filter(ImageFilter.GaussianBlur(1.1))).astype(float)/255
    n=np.random.default_rng(3);f=lambda s:np.asarray(Image.fromarray((n.random((N//s,N//s))*255).astype('u1')).resize((N,N),Image.BICUBIC)).astype(float)/255-.5
    g=1+.10*f(64)+.08*f(16)+.07*f(4);m=(H>0)
    A=A*np.where(m,1+.35*f(40)+.18*f(8)+.16*f(2),g)[...,None]                                            # weathered brick, slightly faded paint
    occ=np.asarray(rl.filter(ImageFilter.GaussianBlur(5))).astype(float)/255-H;A=A*np.where(m,1-np.clip(occ,0,.25)*1.9+np.clip(-occ,0,.2)*.7,1)[...,None]
    A=A*.93+.012;Image.fromarray((np.clip(A,0,1)*255).astype('u1')).save(T+'sh_paint_c.jpg',quality=91)
    h=H*3.2+np.where(m,.35*f(3),.03*f(3));dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.9;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.9;v=np.stack([-dx,dy,np.ones_like(h)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);Image.fromarray(((v*.5+.5)*255).astype('u1')).save(T+'sh_paint_n.png')
    Image.fromarray((np.clip(np.where(m,.9,.52)+.05*f(12),0,1)*255).astype('u1')).save(T+'sh_paint_r.jpg',quality=88)
