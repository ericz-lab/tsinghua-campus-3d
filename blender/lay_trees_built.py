"""What really stands on the ground: height raster (0.5 m cells) of all baked building modules -> out/lay_trees_built.npz {h, x0, y0, c}. Read by lay_trees.py so that no trunk or crown ends up in a wall, roof, step or yard wall.
blender -b -P blender/lay_trees_built.py   (~1 min; run it again when a building module was baked anew)"""
import bpy,glob,os,sys
import numpy as np
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));CA=R+'/out/cache/';C=.5;X0,Y0,X1,Y1=-960,-1300,1200,1160
W,H=int((X1-X0)/C),int((Y1-Y0)/C);Z=np.zeros(W*H,np.float32);rng=np.random.default_rng(1)
mods=[m for m in ('auditorium','gate','xuetang','science','teach','library')]+sorted({os.path.basename(f).rsplit('_',1)[0] for f in glob.glob(CA+'z_*_0.blend')}-{'z_ground'})
for m in mods:
    f=f'{CA}{m}_0.blend';bpy.ops.wm.read_factory_settings(use_empty=True)
    if not os.path.exists(f):continue
    with bpy.data.libraries.load(f) as (a,b):b.objects=list(a.objects)
    for o in b.objects:
        if o is not None and o.type in('MESH','EMPTY'):bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update();n0=int((Z>.3).sum())
    for o in bpy.context.collection.objects:
        if o.type!='MESH' or not len(o.data.polygons):continue
        me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles);t=np.empty(n*3,np.int32);me.loop_triangles.foreach_get('vertices',t);v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);M=np.array(o.matrix_world);v=v@M[:3,:3].T+M[:3,3];T=v[t.reshape(-1,3)]
        e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0];L=np.maximum(np.linalg.norm(e1[:,:2],axis=1),np.linalg.norm(e2[:,:2],axis=1));L=np.maximum(L,np.linalg.norm((T[:,2]-T[:,1])[:,:2],axis=1));A=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])/2
        k=np.clip(np.ceil(A/.03+L/.2)+3,3,200000).astype(int);i=np.repeat(np.arange(n),k)
        for q in np.array_split(i,max(1,len(i)//4000000)):
            u,w=rng.random(len(q)),rng.random(len(q));s=u+w>1;u[s],w[s]=1-u[s],1-w[s];P=T[q,0]+e1[q]*u[:,None]+e2[q]*w[:,None];gi=((P[:,0]-X0)/C).astype(int);gj=((P[:,1]-Y0)/C).astype(int);ok=(gi>=0)&(gi<W)&(gj>=0)&(gj<H);np.maximum.at(Z,gj[ok]*W+gi[ok],P[ok,2].astype(np.float32))
    print('BUILT',m,int((Z>.3).sum())-n0,'cells',flush=True)
np.savez_compressed(R+'/out/lay_trees_built.npz',h=Z.reshape(H,W),x0=X0,y0=Y0,c=C)
