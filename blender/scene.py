"""Assemble the whole old campus. blender -b -P blender/scene.py -- [--shots a,b] [--res 1600x1000] [--spp 128] [--skip mod,mod] [--save]"""
import sys,os,math,json,importlib,argparse,random,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
import kit,preview
from kit import *
G=json.load(open(ROOT+'/data/ground.json'))
kit.PLAIN['track']=((.30,.075,.05),.9,0);kit.PLAIN['canalwall']=((.20,.19,.175),.9,0)
LEVEL=dict(lawn=.07,field=.03,track=.03,plant=.06,paving=0,asphalt=-.012,sidewalk=.0,apron=.04)
BANK_Y=[-37.6,-36.4,-34,-31,-28,-25,-23.5];BANK_H=[.10,.34,.50,.55,.55,.52,.40];BANK_W=[5.,8.2,9.6,10.,9.6,8.,6.]
def bank(sx,t,y):return .07+(np.interp(y,BANK_Y,BANK_H)-.07)*(1-t*t*(3-2*t))
def ground():
    b=B('ground');mats=dict(lawn='grass',field='grass',track='track',plant='grass',paving='paving',asphalt='asphalt',sidewalk='sidewalk',apron='granite')
    for k,m in mats.items():
        z=LEVEL[k]
        for p in G[k]:
            try:b.fill([(x,y,z) for x,y in p['o']],m,[[(x,y,z) for x,y in h] for h in p['h'] if len(h)>2])
            except Exception as e:print('fill fail',k,e)
    # grass banks either side of the hall's stair landing (aud13)
    with b.at(1.3,.9,0,3.1):
        for sx in(-1,1):
            ys=BANK_Y;hs=BANK_H;w=BANK_W
            for i in range(6):
                for u in range(10):
                    f=lambda t:(1-t*t*(3-2*t))
                    P=lambda i,t:(sx*(8.6+w[i]*t),ys[i],.07+(hs[i]-.07)*f(t))
                    q=[P(i,u/10),P(i,(u+1)/10),P(i+1,(u+1)/10),P(i+1,u/10)];b.face(q if sx>0 else q[::-1],'grass',None,True)
    b.build()
    b=B('farland')
    b.box(-6000,6000,-6000,6000,-2.4,-2.3,'grass','bsewn');[b.face(q,'grass') for q in ([(-6000,-6000,-.02),(6000,-6000,-.02),(6000,-371.9,-.02),(-6000,-371.9,-.02)],[(-6000,271.9,-.02),(6000,271.9,-.02),(6000,6000,-.02),(-6000,6000,-.02)],[(-6000,-372,-.02),(-269.9,-372,-.02),(-269.9,272,-.02),(-6000,272,-.02)],[(261.9,-372,-.02),(6000,-372,-.02),(6000,272,-.02),(261.9,272,-.02)])]
    b.build()
    k=B('kerbs')   # one granite kerb per planted edge
    for q in('lawn','plant'):
        for p in G[q]:
            for r in [p['o']]+p['h']:
                for a,c in zip(r,r[1:]+r[:1]):
                    d=math.dist(a,c)
                    if d<.05:continue
                    n=((c[1]-a[1])/d,-(c[0]-a[0])/d);w=.12;zt=.11
                    A,C_,D,E=(a[0],a[1]),(c[0],c[1]),(c[0]-n[0]*w,c[1]-n[1]*w),(a[0]-n[0]*w,a[1]-n[1]*w)
                    k.face([(*A,zt),(*C_,zt),(*D,zt),(*E,zt)],'granite');k.face([(*A,-.1),(*C_,-.1),(*C_,zt),(*A,zt)],'granite');k.face([(*D,-.1),(*E,-.1),(*E,zt),(*D,zt)],'granite')
    k.build()
    w=B('water')
    for p in G['water']:
        pond=min(x for x,y in p['o'])<-150 and max(x for x,y in p['o'])<-80 and max(y for x,y in p['o'])<0
        zw=-.55 if pond else -1.75
        w.fill([(x,y,zw) for x,y in p['o']],'water',[[(x,y,zw) for x,y in h] for h in p['h'] if len(h)>2])
        for r in [p['o']]+p['h']:
            for a,c in zip(r,r[1:]+r[:1]):
                if math.dist(a,c)<.02:continue
                w.face([(*c,zw-.1),(*a,zw-.1),(*a,.1),(*c,.1)],'granite')
    for p in G['bridge']:
        w.fill([(x,y,.0) for x,y in p['o']],'paving')
        o=p['o'];ls=sorted([(math.dist(a,c),a,c) for a,c in zip(o,o[1:]+o[:1])],reverse=True)
    w.build()
    import bmesh   # flat ground must face up: the web build culls back faces
    for o in bpy.data.objects:
        if o.name.split('.')[0] in('ground','farland','water') and o.type=='MESH':
            bm=bmesh.new();bm.from_mesh(o.data);f=[q for q in bm.faces if q.normal.z<-.5 and q.calc_center_median().z>-2.35];bmesh.ops.reverse_faces(bm,faces=f);bm.to_mesh(o.data);bm.free();print('ground faces turned',o.name,len(f))
def scatter(name,pts,objs,mat_=None):
    """pts: array n×(x,y,z,rot,scale,idx) -> geometry-nodes instances of objs"""
    pts=np.asarray(pts,dtype=float);col=bpy.data.collections.new(name+'_src')
    for i,o in enumerate(objs):
        o.name=f'{name}_{i:02d}'
        for c in list(o.users_collection):c.objects.unlink(o)
        col.objects.link(o)
    me=bpy.data.meshes.new(name);me.vertices.add(len(pts));me.vertices.foreach_set('co',pts[:,:3].ravel())
    for n,j,t in(('rot',3,'FLOAT'),('scl',4,'FLOAT'),('idx',5,'INT')):
        a=me.attributes.new(n,t,'POINT');a.data.foreach_set('value',pts[:,j].astype('i4' if t=='INT' else 'f4'))
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    ng=bpy.data.node_groups.new(name,'GeometryNodeTree');ng.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');ng.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=ng.nodes;i,o=N.new('NodeGroupInput'),N.new('NodeGroupOutput');ip=N.new('GeometryNodeInstanceOnPoints');ci=N.new('GeometryNodeCollectionInfo');ci.inputs[0].default_value=col;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True
    def at(n,t):
        a=N.new('GeometryNodeInputNamedAttribute');a.data_type=t;a.inputs[0].default_value=n;return a.outputs[0]
    cx=N.new('ShaderNodeCombineXYZ');K=ng.links.new;K(at('rot','FLOAT'),cx.inputs[2]);K(i.outputs[0],ip.inputs['Points']);K(ci.outputs[0],ip.inputs['Instance']);ip.inputs['Pick Instance'].default_value=True;K(at('idx','INT'),ip.inputs['Instance Index']);K(cx.outputs[0],ip.inputs['Rotation']);K(at('scl','FLOAT'),ip.inputs['Scale']);K(ip.outputs[0],o.inputs[0])
    m=ob.modifiers.new(name,'NODES');m.node_group=ng;return ob
def inpoly(P,pts):
    """vectorised even-odd test, holes included"""
    r=np.zeros(len(pts),bool)
    for L in [P['o']]+P['h']:
        x,y=pts[:,0],pts[:,1]
        for (x0,y0),(x1,y1) in zip(L,L[1:]+L[:1]):
            if y0==y1:continue
            c=((y0>y)!=(y1>y))&(x<(x1-x0)*(y-y0)/(y1-y0)+x0);r^=c
    return r
def vegetation(near):
    import plants
    r=np.random.default_rng(4);keep=[bpy.context.scene.collection]
    kinds=dict(ash=[plants.ash(s) for s in range(4)],poplar=[plants.poplar(s) for s in range(2)],cedar=[plants.cedar(s) for s in range(2)],juniper=[plants.juniper(s) for s in range(3)],willow=[plants.willow(0)],ginkgo=[plants.ginkgo(0)])
    for k,o in kinds.items():
        t=[(q['x'],q['y'],.02,math.radians(q['r']),q['s'],q['v']%len(o)) for q in G['trees'] if q['k']==k]
        if t:scatter('tree_'+k,t,o)
    gp=[plants.grass_patch(s) for s in range(4)]
    def cells(layers,step,clip,dens=1):
        out=[]
        for l in layers:
            for p in G[l]:
                o=np.array(p['o']);a,b=np.maximum(o.min(0),clip[:2]),np.minimum(o.max(0),clip[2:])
                if (b<=a).any():continue
                X,Y=np.meshgrid(np.arange(a[0]+.5,b[0],step),np.arange(a[1]+.5,b[1],step));q=np.stack([X.ravel(),Y.ravel()],1);q=q[r.random(len(q))<dens]
                if len(q):q=q[inpoly(p,q)];out.append(np.c_[q,np.full(len(q),LEVEL[l])])
        return np.concatenate(out) if out else np.zeros((0,3))
    c=cells(['lawn'],.95,(-60,-200,80,0));n=len(c);scatter('grass',np.c_[c,r.integers(0,4,n)*math.pi/2,r.uniform(.95,1.15,n),r.integers(0,4,n)],gp)
    gp2=[plants.grass_patch(10+s) for s in range(3)]
    c=cells(['plant'],.95,near);bk=[]
    from math import cos,sin,radians
    for sx in(-1,1):   # blades on the banks beside the hall steps
        for y in np.arange(-37.2,-23.8,.9):
            W_=np.interp(y,BANK_Y,BANK_W)
            for x in np.arange(.5,W_-.3,.9):
                a,b_=sx*(8.6+x),y;q=radians(3.1);bk.append((1.3+a*cos(q)-b_*sin(q),.9+a*sin(q)+b_*cos(q),bank(sx,x/W_,y)))
    bk=np.array(bk);scatter('bankgrass',np.c_[bk,r.integers(0,4,len(bk))*math.pi/2,np.full(len(bk),1.05),r.integers(0,3,len(bk))],[plants.grass_patch(20+k_) for k_ in range(3)]);n=len(c);scatter('groundcover',np.c_[c,r.integers(0,4,n)*math.pi/2,r.uniform(1.0,1.9,n),r.integers(0,3,n)],gp2);print('grass cells',n)
def haze(k=2300.,col=(5.6,6.7,8.0),top=.62):
    """aerial perspective from the depth pass; the sky itself is left alone"""
    sc=bpy.context.scene;bpy.context.view_layer.use_pass_z=True;t=bpy.data.node_groups.new('haze','CompositorNodeTree');sc.compositing_node_group=t;sc.render.use_compositing=True
    t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');N=t.nodes;K=t.links.new;r=N.new('CompositorNodeRLayers');o=N.new('NodeGroupOutput')
    def m(op,a,b=None):
        n=N.new('ShaderNodeMath');n.operation=op
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:K(v,n.inputs[i])
        return n.outputs[0]
    d=r.outputs['Depth'];f=m('MULTIPLY',m('SUBTRACT',1.,m('EXPONENT',m('DIVIDE',d,-k))),m('LESS_THAN',d,20000.));f=m('MINIMUM',f,top)
    x=N.new('ShaderNodeMix');x.data_type='RGBA';K(f,x.inputs[0]);K(r.outputs['Image'],x.inputs[6]);x.inputs[7].default_value=(*[c*.115 for c in col],1);K(x.outputs[2],o.inputs[0])
def clouds(w,cover=.5):
    nt=w.node_tree;N=nt.nodes;K=nt.links.new;bg=N['Background'];sky=bg.inputs[0].links[0].from_node
    g=N.new('ShaderNodeTexCoord');gs=N.new('ShaderNodeSeparateXYZ');K(g.outputs['Generated'],gs.inputs[0]);gm=N.new('ShaderNodeMath');gm.operation='MAXIMUM';gm.inputs[1].default_value=.004;K(gs.outputs[2],gm.inputs[0]);gc=N.new('ShaderNodeCombineXYZ');K(gs.outputs[0],gc.inputs[0]);K(gs.outputs[1],gc.inputs[1]);K(gm.outputs[0],gc.inputs[2]);K(gc.outputs[0],sky.inputs['Vector']) if 'Vector' in sky.inputs else None
    tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');K(tc.outputs['Generated'],sp.inputs[0])
    z=N.new('ShaderNodeMath');z.operation='ADD';z.inputs[1].default_value=.09;K(sp.outputs[2],z.inputs[0]);mz=N.new('ShaderNodeMath');mz.operation='MAXIMUM';mz.inputs[1].default_value=.03;K(z.outputs[0],mz.inputs[0])
    dv=[N.new('ShaderNodeMath') for _ in(0,1)]
    for i,d in enumerate(dv):d.operation='DIVIDE';K(sp.outputs[i],d.inputs[0]);K(mz.outputs[0],d.inputs[1])
    cb=N.new('ShaderNodeCombineXYZ');K(dv[0].outputs[0],cb.inputs[0]);K(dv[1].outputs[0],cb.inputs[1])
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.55,.95,1);mp.inputs['Rotation'].default_value=(0,0,.5);mp.inputs['Location'].default_value=(3.1,1.4,0);K(cb.outputs[0],mp.inputs[0])
    a=N.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=1.05;a.inputs['Detail'].default_value=12;a.inputs['Roughness'].default_value=.56;a.inputs['Distortion'].default_value=.25;K(mp.outputs[0],a.inputs['Vector'])
    m=N.new('ShaderNodeMapRange');m.interpolation_type='SMOOTHSTEP';m.inputs[1].default_value=1-cover;m.inputs[2].default_value=1-cover+.2;m.inputs[4].default_value=.85;K(a.outputs[0],m.inputs[0])
    f=N.new('ShaderNodeMapRange');f.inputs[1].default_value=.0;f.inputs[2].default_value=.16;K(sp.outputs[2],f.inputs[0]);mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';K(m.outputs[0],mu.inputs[0]);K(f.outputs[0],mu.inputs[1])
    # lit cloud colour: brighter where thin, greyer where thick
    cr=N.new('ShaderNodeMapRange');cr.inputs[1].default_value=1-cover;cr.inputs[2].default_value=1-cover+.32;cr.inputs[3].default_value=17;cr.inputs[4].default_value=11;K(a.outputs[0],cr.inputs[0])
    cc=N.new('ShaderNodeCombineColor')
    for i,s in enumerate((1.0,.985,.965)):
        q=N.new('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=s;K(cr.outputs[0],q.inputs[0]);K(q.outputs[0],cc.inputs[i])
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';K(mu.outputs[0],mx.inputs[0]);K(sky.outputs[0],mx.inputs[6]);K(cc.outputs[0],mx.inputs[7]);hz=N.new('ShaderNodeMix');hz.data_type='RGBA';hf=N.new('ShaderNodeMapRange');hf.inputs[1].default_value=.0;hf.inputs[2].default_value=-.004;K(sp.outputs[2],hf.inputs[0]);K(hf.outputs[0],hz.inputs[0]);K(mx.outputs[2],hz.inputs[6]);hz.inputs[7].default_value=(5.6,6.7,8.0,1);K(hz.outputs[2],bg.inputs[0])
SHOTS=dict(hall_dusk=((-13,-66,1.65),(3.5,-18,9.5),30,(262,11),.35),   # cam, look, lens, sun(az cw from north, el), ev
 hall=((9,-112,1.7),(3,-10,11),42,(228,34),-.62),hall_near=((-9,-58,1.65),(3,-18,11),30,(228,34),-.62),gate=((.8,-326,1.6),(.5,-304,5.2),30,(218,36),-.62),gate_side=((-9,-316,1.5),(1.5,-304,4.6),26,(215,32),-.62),
 sundial=((18.6,-194,1.6),(11.5,-60,6.5),27,(232,32),-.62),xuetang=((40.6,-176.8,1.65),(58,-158.5,5.9),24,(232,34),-.62),science=((-21.5,-122,1.7),(-36,-96,7.2),21,(118,36),-.62),library=((44.5,86,1.65),(66,113,8.5),28,(215,36),-.62),
 aerial=((-70,-265,95),(20,-60,0),32,(232,36),-.62),aerial2=((95,-215,60),(0,-40,4),32,(232,34),-.62),axis=((0,-345,38),(3,-60,6),40,(232,34),-.62),top=((0,-60,420),(0,-59.9,0),30,(200,50),-.62))
def assemble(skip=(),veg=True):
    t=time.time();ground();made={}
    for m in('auditorium','gate','xuetang','science','teach','library','context'):
        if m in skip or not os.path.exists(f'{ROOT}/blender/{m}.py'):print('MISSING',m);continue
        try:
            M=importlib.import_module(m);n0=set(bpy.data.objects);M.build();x,y,r=M.PLACE;e=bpy.data.objects.new(m,None);bpy.context.collection.objects.link(e)
            for o in set(bpy.data.objects)-n0-{e}:
                if o.parent is None:o.parent=e
            e.location=(x,y,0);e.rotation_euler.z=math.radians(r);made[m]=M;print('BUILT',m,round(time.time()-t,1),flush=True)
        except Exception as ex:
            import traceback;traceback.print_exc();print('FAILED',m,ex,flush=True)
    if veg and os.path.exists(ROOT+'/blender/plants.py') and 'plants' not in skip:
        vegetation((-75,-330,150,130))
    web=os.environ.get('WEB')
    if veg or web:
        import plants
        for m in('science','library'):
            if m in made and hasattr(made[m],'IVY') and hasattr(plants,'ivy'):
                o=plants.ivy(made[m].IVY,7,95000) if web else plants.ivy(made[m].IVY,7);o.parent=bpy.data.objects[m];o.name='ivy_'+m
    if os.path.exists(ROOT+'/blender/dressing.py') and 'dressing' not in skip:
        import dressing;dressing.build(made)
    print('ASSEMBLED',round(time.time()-t,1),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--shots',default='hall');a.add_argument('--res',default='1600x1000');a.add_argument('--spp',type=int,default=96);a.add_argument('--skip',default='');a.add_argument('--save',action='store_true');a.add_argument('--noveg',action='store_true');a.add_argument('--out',default='shot');a.add_argument('--cover',type=float,default=.47)
    A=a.parse_args(sys.argv[sys.argv.index('--')+1:]);preview.reset();assemble(A.skip.split(','),not A.noveg)
    if A.save:bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/out/site.blend',compress=True)
    w,h=map(int,A.res.split('x'));preview.cycles(w,h,A.spp)
    for s in A.shots.split(','):
        c,l,lens,sun,ev=SHOTS[s];wd=preview.world(*sun);clouds(wd,A.cover);haze();bpy.context.scene.view_settings.exposure=ev;preview.camera(c,l,lens);preview.render(f'{ROOT}/out/{A.out}_{s}.jpg')
