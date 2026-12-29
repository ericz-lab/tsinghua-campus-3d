"""Textures and signs of the 逸夫馆 hall (own drawing, numpy + PIL). Run with the venv python; glyphs from system fonts."""
import numpy as np,glob,json
from PIL import Image,ImageDraw,ImageFont
T=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';ID='in_lib_yifu_hall_'
def noise(h,w,a=1.,sx=1.,sy=1.,lo=1,hi=1e9,seed=0):
    r=np.random.default_rng(seed);fy=np.fft.fftfreq(h)[:,None]*h*sy;fx=np.fft.fftfreq(w)[None]*w*sx;f=np.sqrt(fx*fx+fy*fy);A=np.where((f>=lo)&(f<=hi),1/np.maximum(f,1e-6)**a,0);n=np.fft.ifft2(np.fft.fft2(r.standard_normal((h,w)))*A).real;return (n-n.mean())/n.std()
def save(n,c,h,r,k=1.):
    Image.fromarray(np.clip(c,0,255).astype('u1')).save(T+ID+n+'_c.jpg',quality=88)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;N=np.dstack([-dx,dy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
    q=max(1,h.shape[0]//512);s=(h.shape[1]//q,h.shape[0]//q);Image.fromarray(((N*.5+.5)*255).astype('u1')).resize(s).save(T+ID+n+'_n.png');Image.fromarray((np.clip(r,0,1)*255).astype('u1')).resize(s).save(T+ID+n+'_r.jpg',quality=85)
RGB=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
n=1024;yy,xx=np.mgrid[0:n,0:n]
# precast parapets: warm white, bush-hammered, 2 m
g=noise(n,n,.35,1,1,40,seed=1);m=noise(n,n,1.7,1,1,2,seed=2);p=np.clip(noise(n,n,.6,1,1,60,300,seed=3)-1.5,0,1);v=noise(n,n,1.6,3,.6,2,seed=4)
save('conc',RGB('d6d0c6')*(1+.022*g+.02*m+.018*v-.13*p)[...,None],g*.35-p*1.5,np.full((n,n),.85),.35)
# slim red-brown brick, 240 x 60 mm with pale joints, running bond, 1.92 m
H=32;W=8;bh=n//H;bw=n//W;row=yy//bh;off=(row%2)*(bw//2);cx=(xx+off)%n//bw;u=(xx+off)%bw;w=yy%bh;R=np.random.default_rng(5);t=R.normal(0,1,(H,W));hue=R.random((H,W));T_=t[row,cx][...,None];C=RGB('88503f')*(1+.055*T_)+np.where(hue[row,cx]>.82,1,0)[...,None]*np.array([-11,-8,-6.])
j=(u<5)|(w<5);nz=noise(n,n,.6,1,1,20,seed=6);C=C*(1+.03*nz)[...,None];C[j]=RGB('8f7468')*(1+.03*nz[j])[...,None];save('brick',C,np.where(j,-1.6,0)+nz*.12,np.where(j,.95,.72),.8)
# column tiles: upright 60 x 240 mm, glazed red-brown, every second level joint wider, .96 m
W=16;H=4;bw=n//W;bh=n//H;t=np.random.default_rng(8).normal(0,1,(H,W));u=xx%bw;w=yy%bh;row=yy//bh;j=(u<4)|(w<5)|((row%2==0)&(w<10));nz=noise(n,n,.9,3,1,6,seed=9);C=RGB('895a4d')*(1+.04*t[row,xx//bw]+.03*nz)[...,None];C[j]=RGB('5f4a42');save('tile',C,np.where(j,-1.4,0)+nz*.06,np.where(j,.9,.36),.8)
# carpet, blue grey, 1 m
g=noise(n,n,.1,1,1,60,seed=10);m=noise(n,n,1.5,1,1,2,seed=11);save('carpet',RGB('575d68')*(1+.06*g+.02*m)[...,None],g*.6,np.full((n,n),.97),.5)
def wood(name,c,seed,am=1.,r=.4):
    b=noise(n,n,1.35,14,1,2,seed=seed);f=noise(n,n,.5,40,1,20,seed=seed+1);w=np.sin((yy/n*2*np.pi*9)+2.4*noise(n,n,1.9,5,1,1,8,seed=seed+2));C=RGB(c)*(1+am*(.05*b+.035*f+.04*w))[...,None];save(name,C,f*.12,r+.05*f,.4)
wood('oak','a8683a',20,1.,.32);wood('yellow','c48f4a',30,1.,.42);wood('red','8a3a22',40,.9,.34)
# shelves seen from the side: 6 boards, books of mostly blue and grey spines, 1.95 m high x 1.95 m
C=np.zeros((n,n,3))+RGB('c9ccc6');h=np.zeros((n,n));R=np.random.default_rng(50);pal=[RGB(q) for q in('51698a','6f86a3','9fb0bf','d3d2c8','36506f','8a8f92','7a4a42','b9a98c','46635c','c9c9d0','2f3b4c','64707c')]
for k in range(6):
    y0=int(k*n/6)+8;y1=int((k+1)*n/6);C[y0:y1]=RGB('8d9087');x=0
    while x<n:
        if R.random()<.07:x+=int(R.integers(8,34));continue
        for _ in range(int(R.integers(2,9))):
            ww=int(R.integers(7,20));hh=int((y1-y0)*R.uniform(.72,.92))
            c=pal[int(R.integers(len(pal)))]*R.uniform(.85,1.12)
            if x>=n:break
            C[y1-hh:y1,x:x+ww-1]=c;C[y1-hh:y1,x+ww-1:x+ww]*=.55;C[y1-int(hh*.3):y1-int(hh*.18),x:x+ww-1]=np.minimum(c*.5+120,235);h[y1-hh:y1,x:x+ww]=R.uniform(.3,1);x+=ww
save('books',C,h*2,np.full((n,n),.7),.3)
# desk front, ledges: white-grey terrazzo, slabs 1.0 x .5; lobby floor .9 m squares in a grey stone
g=noise(n,n,.2,1,1,60,seed=60);s=np.clip(noise(n,n,.5,1,1,50,260,seed=61)-1.2,0,1);C=RGB('cfccc4')*(1+.018*g-.18*s)[...,None];j=(xx%n<4)|(yy%(n//2)<4);C[j]*=.8;save('terrazzo',C,np.where(j,-1,0),np.where(j,.8,.38),.5)
g=noise(n,n,.4,1,1,30,seed=62);m=noise(n,n,1.4,1,1,2,seed=63);t=np.random.default_rng(3).normal(0,1,(2,2));C=RGB('8f8a84')*(1+.04*g+.02*m+.03*t[yy//512,xx//512])[...,None];j=(xx%512<5)|(yy%512<5);C[j]*=.62;save('stone',C,np.where(j,-1,0),np.where(j,.8,.26),.5)
# ---- lettering
F=lambda k,s,i=0:ImageFont.truetype((glob.glob(f'/System/Library/AssetsV2/com_apple_MobileAsset_Font8/*/AssetData/{k}.ttc')+glob.glob(f'/System/Library/Fonts/**/{k}.*',recursive=True))[0],s,index=i)
def sign(name,w,h,bg=(0,0,0,0)):im=Image.new('RGBA',(w,h),bg);return im,ImageDraw.Draw(im),lambda:im.save(T+'ins_lib_yifu_hall_'+name+'.png',optimize=True)
im,d,s=sign('motto',1024,96,(186,100,76,0));f=F('Xingkai',92,2)
for i,c in enumerate('自强不息厚德载物'):x=(-4.64,-3.41,-2.33,-1.14,1.07,2.23,3.43,4.64)[i];d.text((512+x*1024/10.4,46),c,font=f,fill=(186,100,76,255),anchor='mm',stroke_width=2,stroke_fill=(186,100,76,255))
s()
def panel(name,cols,sig):
    im,d,s=sign(name,280,1024,(226,221,208,255));f=F('Libian',46,1)
    for i,c in enumerate(cols):
        y=70
        for q in c:
            if q in '，。':d.text((222-i*72+10,y-20),q,font=F('Libian',36,1),fill=(24,20,18),anchor='mm')
            else:d.text((222-i*72,y),q,font=f if q not in '望創' else F('Baoli',46,1),fill=(24,20,18),anchor='mm',stroke_width=1,stroke_fill=(24,20,18))
            y+=55
    f=F('Libian',28,1);y=835
    for q in sig:d.text((78,y),q,font=f,fill=(24,20,18),anchor='mm');y+=31
    s()
panel('pasteur',['科學是沒有國界的，因為她是屬','於人類的財富，是照亮世界的火','把，但是學者是屬於祖國的。'],'路易·巴斯德');panel('luxun',['有一分勞動，就有一分收','獲，日積月累從少到多，','奇迹就可以創造出來。'],'魯迅');panel('marx',['在科學上沒有平坦的大道，只有','不畏勞苦沿着陡峭山路攀登的','人，才有希望達到光輝的頂點。'],'卡爾·馬克思')
im,d,s=sign('shelf',512,300,(226,228,230,255));d.rounded_rectangle((14,14,497,285),24,outline=(40,60,110),width=7);f=F('Songti',62,1);d.text((256,105),'翻阅后请将图书放',font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',56,index=1),fill=(30,34,60),anchor='mm');d.text((256,195),'在车上 谢谢合作',font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',56,index=1),fill=(30,34,60),anchor='mm');s()
# LED line as runs of lit points: [x0,x1,y0,y1] in points, 16 high
f=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',14);Q=[]
def led(txt,x,y):
    im=Image.new('L',(400,18));d=ImageDraw.Draw(im);d.fontmode='1';d.text((1,1),txt,font=f,fill=255);a=np.array(im)>0
    for j in range(18):
        i=0
        while i<400:
            if a[j,i]:
                k=i
                while k<400 and a[j,k]:k+=1
                Q.append([x+i,x+k,y-j,y-j+1]);i=k
            else:i+=1
for t_,x,y in(('馆际互借处 Interlibrary Loans',0,0),('让书库变智库',345,14),('Cashier',470,0),('借书证办理处 Card Center',545,0),('Circulation of Closed Stack',730,0)):led(t_,x,y)
json.dump(Q,open(T+ID+'led.json','w'));print(len(Q))
