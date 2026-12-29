"""Corrections that make the light trees (lod 1, 0) match lod 2 in colour and density. data/tree_tune.json {asset:{lod:[r,g,b,size]}}: leaf cards are scaled about their own centre by size and their Blender material is multiplied by r,g,b.
The numbers were measured with out/D_tune.py (same light, cover and mean colour from two sides). Used at the end of every a_trees_*.py: ASSETS=tuned(ASSETS)"""
import json,os
import numpy as np
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','tree_tune.json')
def table():return json.load(open(F)) if os.path.exists(F) else {}
def apply(o,p):
    r,g,b,s=p;me=o.data;n=len(me.polygons)
    if not n or not len(me.vertices):return o
    mats=np.array([bool(m) and m.name.startswith('card') for m in me.materials] or [False]);mi=np.empty(n,'i4');me.polygons.foreach_get('material_index',mi);card=mats[np.minimum(mi,len(mats)-1)]
    ls,lt=np.empty(n,'i4'),np.empty(n,'i4');me.polygons.foreach_get('loop_start',ls);me.polygons.foreach_get('loop_total',lt);vi=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',vi);pl=np.repeat(np.arange(n),lt);k=card[pl];v=vi[k];f=pl[k];N=len(me.vertices)
    if not len(v):return o
    lab=np.arange(N)
    for _ in range(12):                                   # connected pieces = single cards
        m=np.full(n,N);np.minimum.at(m,f,lab[v]);q=lab.copy();np.minimum.at(q,v,m[f])
        if (q==lab).all():break
        lab=q
    u=np.zeros(N,bool);u[v]=True
    if abs(s-1)>.004:
        co=np.empty(N*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);w=u.astype('f4');c=np.maximum(np.bincount(lab,w,N),1);ce=np.stack([np.bincount(lab,co[:,j]*w,N) for j in range(3)],1)/c[:,None];co[u]=ce[lab[u]]+(co[u]-ce[lab[u]])*s;me.vertices.foreach_set('co',co.ravel().astype('f4'))
    for i,m in enumerate(me.materials):                   # colour: only in the Blender material (Cycles cards shade each other, the web page has its own light), one copy per asset
        if not(m and m.name.startswith('card')) or max(abs(r-1),abs(g-1),abs(b-1))<.01:continue
        m=m.copy();me.materials[i]=m;nt=m.node_tree
        for t in [q for q in nt.nodes if q.type=='TEX_IMAGE']:
            L=[l.to_socket for l in t.outputs['Color'].links]
            if not L:continue
            x=nt.nodes.new('ShaderNodeVectorMath');x.operation='MULTIPLY';x.inputs[1].default_value=(r,g,b);nt.links.new(t.outputs['Color'],x.inputs[0])
            for q in L:nt.links.new(x.outputs[0],q)
    me.update();return o
# Sunlit crowns against sunlit walls and roofs in the same photo (水木清華與工字廳, 清華大學荷塘, Lawn_of_Tsinghua 14:38, 清華大學醫學科學樓2): the modelled leaves were too dark. Gain on the leaf colour in the Blender materials, the same at every lod.
GAIN=dict(willow=1.45,willow_hk=1.4,ginkgo=1.4,ginkgo_wash=1.4,poplar=1.35,poplar_ca=1.35,plane=1.25,sophora=1.2,sophora_old=1.2,sophora_pendula=1.2,ash=1.25,elm=1.25,robinia=1.25,goldenrain=1.2,maple=1.25,eucommia=1.25,oak=1.2,paulownia=1.2,metasequoia=1.3,peach=1.2,crabapple=1.2,magnolia=1.2,horsechestnut=1.2,redpine=1.15,lacebark=1.1,cedar=1.1,juniper=(.80,1.06,1.12),hedge_juniper=(.85,1.05,1.05),arborvitae=(.95,1.1,1.05))
def lift(o,k):
    g=GAIN.get(k,1.)
    if g==1:return o
    g=g if isinstance(g,tuple) else (g,g,g)
    for m in o.data.materials:
        if not m or not m.name.startswith(('leaf','card')) or m.get('lifted') or not m.use_nodes:continue
        m['lifted']=1;nt=m.node_tree
        for n in list(nt.nodes):
            s={'BSDF_PRINCIPLED':'Base Color','BSDF_TRANSLUCENT':'Color'}.get(n.type)
            if not s:continue
            q=n.inputs[s]
            if not q.links:c=q.default_value;q.default_value=(*[min(v*w,1.) for v,w in zip(c[:3],g)],1);continue
            f=q.links[0].from_socket;x=nt.nodes.new('ShaderNodeVectorMath');x.operation='MULTIPLY';x.inputs[1].default_value=g;nt.links.new(f,x.inputs[0]);nt.links.new(x.outputs[0],q)
    return o
def tuned(A):
    def w(k,f):
        def g(lod):
            o=f(lod);p=table().get(k,{}).get(str(lod)) if lod<2 else None
            return lift(apply(o,p) if p else o,k.rsplit('_',1)[0])
        return g
    return {k:w(k,f) for k,f in A.items()}
