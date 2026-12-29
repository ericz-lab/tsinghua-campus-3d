"""python (numpy, pillow) blender/b_taoli_zijing_tex.py -> tex/tzk_*_{c.jpg,n.png,r.jpg}: square mosaic tile of the towers of 桃李园 and 紫荆园, drawn from scratch (no photo pixels).
Counted on the close photos bi_92101538 and bi_9990668a: 22 tiles in one 2.5 m row (100 mm tile, wide joint). 桃李园: white joints from the second row up (partly worn away), dark joints in the two rows above the ground;
紫荆园: paler tile, dark joints. The crown of 桃李园 is weathered darker. 22 x 22 tiles = one row of windows; the lowest joint of the picture lies on the joint of the rows (z = -.1)."""
import numpy as np,os
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';N=1012;n=22;rg=np.random.default_rng(7);Y,X=(np.mgrid[0:N,0:N]+.5)/N;Y=(Y-.1/2.5)%1
def noise(sig):
    f=np.fft.fft2(rg.standard_normal((N,N)));k=np.hypot(np.fft.fftfreq(N)[:,None],np.fft.fftfreq(N)[None]);a=np.fft.ifft2(f*np.exp(-2*(np.pi*k*sig)**2)).real;return a/a.std()
def tile(name,col,jcol,joint,var,rough,worn=0.):
    fx,fy=(X*n)%1,(Y*n)%1;d=np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy))/(joint/113.6/2);m=np.clip((d-1)*1.6+.5,0,1);R=rg.standard_normal((n,n))[(Y*n).astype(int),(X*n).astype(int)]
    c=np.array(col)/255*(1+var*R+noise(1.2)*.010+noise(60)*.008)[...,None];w=np.clip(noise(26)*.35+worn,0,1)[...,None] if worn else 0;j=np.array(jcol)/255*(1+noise(2)*.05)[...,None]*(1-w)+c*.95*w;C=c*m[...,None]+j*(1-m)[...,None]
    Image.fromarray((np.clip(C,0,1)*255).astype('u1')).resize((1024,1024),3).save(T+name+'_c.jpg',quality=92);h=np.clip((d-.6)*.8,0,1)*.9
    dx=np.roll(h,-1,1)-np.roll(h,1,1);dy=np.roll(h,-1,0)-np.roll(h,1,0);v=np.stack([-dx,dy,np.ones_like(h)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True)
    Image.fromarray(((v*.5+.5)*255).astype('u1')).resize((1024,1024),3).save(T+name+'_n.png');Image.fromarray((np.clip(np.where(m>.5,rough+.03*R,.9),0,1)*255).astype('u1')).resize((512,512),3).save(T+name+'_r.jpg',quality=88)
tile('tzk_tl',(143,146,143),(188,190,185),9,.016,.42,.12)
tile('tzk_tb',(146,148,144),(98,101,98),7,.018,.42)
tile('tzk_zj',(168,172,167),(108,112,108),7,.018,.42)
tile('tzk_crn',(131,134,131),(160,161,155),7,.02,.55,.55)
