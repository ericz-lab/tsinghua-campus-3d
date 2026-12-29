"""middle and far versions of the modules without own detail levels: faces too small to be seen from there are dropped.  Use at the end of build(): return thin(objects)"""
import os
import numpy as np,bmesh
def thin(O,lim=(.004,.12)):
    lv=int(os.environ.get('LV',2))
    if lv>0:return O
    a=lim[0] if lv==0 else lim[1]
    for o in O:
        if o is None or o.type!='MESH' or o.name.startswith('ivy'):continue
        me=o.data;s=np.empty(len(me.polygons));me.polygons.foreach_get('area',s);k=set(np.nonzero(s<a)[0].tolist())
        if not k:continue
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index in k],context='FACES');bm.to_mesh(me);bm.free()
    return O
