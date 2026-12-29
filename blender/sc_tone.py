"""Small colour corrections for the page, whose one matte material shows no highlights; used by a_monuments.py and sc_publish.py."""
import numpy as np
SOFT={'mon_lotus':.55,'mon_ren':.5}                                # steel painted light and dark reads as zebra stripes under the page's light: neutral tones drawn towards their middle
GAIN={'mon_lion_gz_w':1.25,'mon_lion_gz_e':1.25,'mon_rider':2.0,'mon_confucius':.88,'mon_fenjin':.82,'mon_graduation':1.6,'mon_tutors':1.35}                                             # dark metal without its highlights turns into a black cut-out in the shade
def soften(o,n):
    if n not in SOFT and n not in GAIN:return
    a=o.data.color_attributes['Col'].data;c=np.empty(len(a)*4,'f4');a.foreach_get('color',c);c=c.reshape(-1,4);r=c[:,:3]
    if n in GAIN:c[:,:3]=np.clip(r*GAIN[n],0,1);a.foreach_set('color',c.ravel());return
    g=r.mean(1);m=(r.max(1)-r.min(1))<.2*np.maximum(g,.03)
    mid=np.exp(np.log(np.maximum(g[m],.01)).mean())*1.15;r[m]*=((mid**(1-SOFT[n])*np.maximum(g[m],.01)**SOFT[n])/np.maximum(g[m],.01))[:,None];c[:,:3]=np.clip(r,0,1);a.foreach_set('color',c.ravel())
