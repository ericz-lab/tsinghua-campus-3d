"""The two main figures of the web page (a young man, a young woman, students; no real person, no brand):
  blender -b -P blender/hero.py                          builds both -> web/public/c/hero_m.json/.bin, hero_f.json/.bin
  blender -b -P blender/hero.py -- m head hair ...       builds only these groups of one figure, the rest comes from the cache (HERO_CACHE), then writes
  blender -b -P blender/hero.py -- test m <sheet> ...    renders the written file in test poses -> out/hero_m_<sheet>.jpg
Everything is modelled here: skin from signed distance fields, clothes sewn as shells and draped by the cloth solver over the figure, hair as locks.
Built facing -y, z up, own left +x; written for three.js: y up, facing +z, own left +x.  Rest: upright, arms 37 degrees from the body, palms to the body."""
import sys,os,math,json,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
from concurrent.futures import ThreadPoolExecutor
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));t0=time.time()
OUTD=os.environ.get('HERO_OUT') or ROOT+'/web/public/c';CACHE=os.environ.get('HERO_CACHE') or ''
A=lambda *a:np.array(a,np.float32);un=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-9)
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def lin(h):return np.array([(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4))])
length=lambda a:np.sqrt(np.einsum('ij,ij->i',a,a))
SIDE=(('L',1),('R',-1))
# ------------------------------------------------------------------ skeleton
LIST='pelvis spine chest neck head shoulderL elbowL wristL shoulderR elbowR wristR hipL kneeL ankleL hipR kneeR ankleR'.split()+[f'wheel{s}{i}' for s in'LR' for i in(1,2,3,4)]+['handTipL','handTipR']+[b+s for s in'LR' for b in('clavicle','toe','fingers','fingers2','thumb')]
LIST=LIST[:27]+['clavicleL','clavicleR','toeL','toeR','fingersL','fingers2L','thumbL','fingersR','fingers2R','thumbR']
HALF=[b+s for b in('hip','knee','ankle','shoulder','elbow','wrist') for s in'LR'];NAMES=LIST+[h+'_half' for h in HALF];ID={n:i for i,n in enumerate(NAMES)};NJ=len(NAMES)
PAR=dict(pelvis=None,spine='pelvis',chest='spine',neck='chest',head='neck')
for s in'LR':PAR.update({k+s:v for k,v in(('clavicle','chest'),('shoulder','clavicle'+s),('elbow','shoulder'+s),('wrist','elbow'+s),('fingers','wrist'+s),('fingers2','fingers'+s),('thumb','wrist'+s),('hip','pelvis'),('knee','hip'+s),('ankle','knee'+s),('toe','ankle'+s),('handTip','wrist'+s))});PAR.update({f'wheel{s}{i}':'ankle'+s for i in(1,2,3,4)})
PAR.update({h+'_half':PAR[h] for h in HALF})
Y0=.035;ARM=37;ZA=.178;FLOOR=.098;WR=.040;WY=[-.0275-.1215,-.0275-.0405,-.0275+.0405,-.0275+.1215]   # FLOOR: height of the bare sole under the ankle joint
class Skel:
    def __init__(s,sex):
        s.sex=sex;m=s.m=sex=='m';s.H=H=1.78 if m else 1.67;s.k=H/1.78
        s.HX=HX=.090 if m else .087;s.ZH,s.ZK=(1.050,.609) if m else (.994,.579);s.SX,s.SZ=(.178,1.528) if m else (.156,1.438);s.UA,s.FA=(.295,.258) if m else (.270,.237);s.hand=.190 if m else .172
        J=s.J=dict(pelvis=A(0,Y0,1.075 if m else 1.020),spine=A(0,Y0+.015,1.168 if m else 1.108),chest=A(0,Y0+.018,1.325 if m else 1.255),neck=A(0,Y0+.018,1.600 if m else 1.505),head=A(0,Y0+.002,1.716 if m else 1.614));s.U,s.F,s.N,s.T={},{},{},{}
        for n,g in SIDE:
            u=A(g*math.sin(math.radians(ARM)),0,-math.cos(math.radians(ARM)));e=math.radians(4);f=u*math.cos(e)+A(0,-1,0)*math.sin(e);S=A(g*s.SX,Y0+.008,s.SZ);E=S+u*s.UA;W=E+f*s.FA;q=A(-g,0,0);q=un(q-(q@f)*f).astype('f4');t=np.cross(q,f)*g;t=un(t if t[1]<0 else -t).astype('f4')
            s.U[n],s.F[n],s.N[n],s.T[n]=u,f,q,t;h=s.hand;J['shoulder'+n],J['elbow'+n],J['wrist'+n],J['handTip'+n]=S,E,W,W+f*h
            J['fingers'+n]=W+f*h*.500;J['fingers2'+n]=W+f*h*.735;J['thumb'+n]=W+f*h*.170+t*h*.135+q*h*.05;J['clavicle'+n]=A(g*.024,Y0-.030,s.SZ-.010)
            J['hip'+n],J['knee'+n],J['ankle'+n]=A(g*HX,Y0,s.ZH),A(g*HX,Y0,s.ZK),A(g*HX,Y0,ZA);J['toe'+n]=A(g*HX,Y0-(.128 if m else .114),.108)
            for i,y in enumerate(WY):J[f'wheel{n}{i+1}']=A(g*HX,y,WR)
        for h in HALF:J[h+'_half']=J[h]
        s.sole=.072 if m else .073
# ------------------------------------------------------------------ write
def write(K,parts):
    """parts: dicts part,P,F,N,C (linear rgb + roughness 0..1),W (nv x NJ),met (0..1 or None), all per vertex"""
    B=[];off=0;js=[]
    def blob(a):
        nonlocal off
        b=a.tobytes();o=off;B.append(b);off+=len(b);p=-off%4;B.append(b'\0'*p);off+=p;return o
    V3=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1).astype('<f4');tot=0;rng=np.random.default_rng(1)
    for part in('body','head','hair','hair_helmet','helmet','skates','shoes','backpack'):
        q=[p for p in parts if p['part']==part]
        if not q:continue
        n=np.cumsum([0]+[len(p['P']) for p in q]);cat=lambda k:np.concatenate([p[k] for p in q]).astype(float);P,N,c=cat('P'),cat('N'),cat('C');me=np.concatenate([np.zeros(len(p['P'])) if p.get('met') is None else np.broadcast_to(p['met'],len(p['P'])) for p in q]).astype(float);F=np.concatenate([p['F']+n[i] for i,p in enumerate(q)]).astype(int)
        w=np.concatenate([p['W'] for p in q]).astype(float);ix=np.argsort(-w,1,kind='stable')[:,:4];g=np.take_along_axis(w,ix,1);g/=np.maximum(g.sum(1,keepdims=True),1e-9);b=np.floor(g*255+.5).astype(int);b[:,0]+=255-b.sum(1);ix=np.where(b>0,ix,0)
        c=np.clip(c,0,1);c8=np.floor(c*255+np.concatenate([rng.uniform(.25,.75,(len(c),1)).repeat(3,1),np.full((len(c),1),.5)],1)).astype(int);m8=np.round(np.clip(me,0,1)*255).astype(int)
        K_=np.c_[np.round(P*2e5),np.round(N*200),np.round(c*255),ix,b,m8].astype('i4');_,i,inv=np.unique(K_,axis=0,return_index=True,return_inverse=True);F=inv.ravel()[F];P,N,c8,ix,b,m8=P[i],N[i],c8[i],ix[i],b[i],m8[i];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
        use=np.unique(F);re=np.full(len(P),-1);re[use]=np.arange(len(use));F=re[F];P,N,c8,ix,b,m8=[a[use] for a in(P,N,c8,ix,b,m8)]
        assert (b.sum(1)==255).all() and b.min()>=0 and np.isfinite(P).all() and np.isfinite(N).all() and F.max()<len(P),part
        N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);tot+=len(F);o=dict(part=part,nv=len(P),ni=int(F.size),pos=blob(V3(P)),nor=blob(V3(N)),col=blob(np.clip(c8,0,255).astype('u1')),sid=blob(ix.astype('u1')),swt=blob(b.astype('u1')),idx=blob(F.astype('<u4')))
        if m8.any():o['met']=blob(m8.astype('u1'))
        js.append(o);print('PART',part,'tris',len(F),'verts',len(P))
    J=K.J;v3=lambda a:[round(float(v),5) for v in(a[0],a[2],-a[1])];jo=[dict(name=n,parent=-1 if PAR[n] is None else ID[PAR[n]],p=v3(J[n]),**(dict(half=n[:-5]) if n.endswith('_half') else {})) for n in NAMES]
    # hinge axes in the rest frame: a positive turn (right hand rule) about them bends the joint the natural way
    ax={}
    for n,g in SIDE:ax.update({'elbow'+n:v3(np.cross(K.F[n],K.T[n])),'fingers'+n:v3(np.cross(K.F[n],K.N[n])),'fingers2'+n:v3(np.cross(K.F[n],K.N[n])),'thumb'+n:v3(un(np.cross(K.T[n]*.40+K.F[n]*.91+K.N[n]*.06,K.T[n]*-.17+K.F[n]*.76+K.N[n]*.63))),'knee'+n:[1,0,0],'toe'+n:[-1,0,0]})
    b=b''.join(B);out=f'{OUTD}/hero_{K.sex}';d=dict(joints=jo,parts=js,norType='f32',sole=dict(skates=0,shoes=K.sole),height=K.H,axes=ax,bytes=len(b))
    open(out+'.bin.tmp','wb').write(b);open(out+'.json.tmp','w').write(json.dumps(d,separators=(',',':')));os.replace(out+'.bin.tmp',out+'.bin');os.replace(out+'.json.tmp',out+'.json');print('HERO',K.sex,'tris',tot,'bytes',len(b),round(time.time()-t0,1),'s',flush=True)
# ------------------------------------------------------------------ test pictures from the written files (three.js axes, plain linear blend skinning)
def load(sex):
    d=json.load(open(f'{OUTD}/hero_{sex}.json'));b=open(f'{OUTD}/hero_{sex}.bin','rb').read();R=[]
    for p in d['parts']:
        g=lambda k,t,w:np.frombuffer(b,t,p['nv']*w,p[k]).reshape(-1,w);R.append((p['part'],g('pos','<f4',3).astype(float),g('nor','<f4',3).astype(float),g('col','u1',4)/255.,g('sid','u1',4).astype(int),g('swt','u1',4)/255.,np.frombuffer(b,'<u4',p['ni'],p['idx']).reshape(-1,3).astype(int),g('met','u1',1)[:,0]/255. if 'met' in p else np.zeros(p['nv'])))
    return d,R
def axr(v,a):v=un(v);a=math.radians(a);K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def halfrot(R):
    a=math.acos(max(-1,min(1,(np.trace(R)-1)/2)))
    if a<1e-6:return np.eye(3)
    v=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]);return axr(v,math.degrees(a)/2)
def pose_mats(d,po):
    """po: joint -> list of (axis letter or vector or 'h' = hinge, degrees), applied right to left in the parent's frame"""
    js=d['joints'];L={};E=np.eye(3)
    for j in js:
        R=np.eye(3)
        for ax,a in po.get(j['name'],[]):R=R@axr(d['axes'][j['name']] if ax=='h' else E['xyz'.index(ax)] if isinstance(ax,str) else ax,a)
        L[j['name']]=R
    for j in js:
        if 'half' in j:L[j['name']]=halfrot(L[j['half']])
    G=[None]*len(js)
    def get(i):
        if G[i] is None:
            j=js[i];p=np.array(j['p']);k=j['parent']
            if k<0:G[i]=(L[j['name']],p)
            else:Q,o=get(k);G[i]=(Q@L[j['name']],o+Q@(p-np.array(js[k]['p'])))
        return G[i]
    return [get(i) for i in range(len(js))]
def posed(d,R,po,hide=()):
    G=pose_mats(d,po);A_=np.array([g[0] for g in G]);t=np.array([g[1]-g[0]@np.array(j['p']) for g,j in zip(G,d['joints'])]);O=[]
    for part,P,N,c,ix,w,F,m in R:
        if part in hide:continue
        M=np.einsum('nk,nkij->nij',w,A_[ix]);T=np.einsum('nk,nkj->nj',w,t[ix]);O.append((part,np.einsum('nij,nj->ni',M,P)+T,np.einsum('nij,nj->ni',M,N),c,F,m))
    return O
def sym(**k):
    """both sides, mirrored in y and z turns ('h' hinges mirror by themselves)"""
    o={}
    for n,l in k.items():
        for q,s in SIDE:o[n+q]=[(ax,a if ax in'xh' else a*s) for ax,a in l]
    return o
FIST=sym(fingers=[('h',80)],fingers2=[('h',80)],thumb=[('h',50)])
POSES=dict(rest={},
  stand=dict(**sym(shoulder=[('z',-28)],elbow=[('h',12)],fingers=[('h',18)],fingers2=[('h',22)],clavicle=[('z',-3)])),
  walk=dict(hipL=[('x',-28)],kneeL=[('x',8)],ankleL=[('x',-2)],hipR=[('x',16)],kneeR=[('x',28)],ankleR=[('x',18)],toeR=[('h',28)],shoulderL=[('x',22),('z',-28)],elbowL=[('h',14)],shoulderR=[('x',-24),('z',28)],elbowR=[('h',28)],spine=[('x',4)],chest=[('y',7)],**sym(fingers=[('h',25)],fingers2=[('h',30)])),
  run=dict(hipL=[('x',-62)],kneeL=[('x',85)],hipR=[('x',28)],kneeR=[('x',35)],ankleR=[('x',22)],toeR=[('h',30)],shoulderL=[('x',42),('z',-25)],elbowL=[('h',90)],shoulderR=[('x',-38),('z',25)],elbowR=[('h',90)],spine=[('x',10)],chest=[('y',10)],**sym(fingers=[('h',55)],fingers2=[('h',60)])),
  bike=dict(pelvis=[('x',18)],spine=[('x',16)],chest=[('x',14)],neck=[('x',-18)],head=[('x',-20)],hipL=[('x',-105)],kneeL=[('x',100)],ankleL=[('x',-8)],hipR=[('x',-48)],kneeR=[('x',38)],**sym(clavicle=[('y',-8)],shoulder=[('x',-82),('z',-22)],elbow=[('h',18)],wrist=[('x',10)],fingers=[('h',80)],fingers2=[('h',80)],thumb=[('h',30)])),
  squat=dict(**sym(hip=[('z',14),('x',-122)],knee=[('x',135)],ankle=[('x',-24)],shoulder=[('x',-70),('z',-20)],elbow=[('h',20)]),spine=[('x',28)],chest=[('x',20)],neck=[('x',-20)],head=[('x',-15)]),
  eagle=dict(**sym(hip=[('z',65),('y',85)],knee=[('x',12)],shoulder=[('z',50)],elbow=[('h',10)]),chest=[('x',8)]),
  bend=dict(spine=[('x',42)],chest=[('x',38)],neck=[('x',-25)],head=[('x',-20)],**sym(hip=[('x',-15)],knee=[('x',25)],shoulder=[('x',-60)])),
  twist=dict(spine=[('y',30)],chest=[('y',30)],neck=[('y',20)],head=[('y',25)],**sym(shoulder=[('z',-20)],elbow=[('h',30)])),
  up=dict(**sym(clavicle=[('z',25)],shoulder=[('z',108)],elbow=[('h',4)])),
  arms=dict(**sym(shoulder=[('z',-25),('x',-25)],elbow=[('h',143)],wrist=[('x',-20)])),
  fist=dict(**sym(shoulder=[('z',-20),('x',-30)],elbow=[('h',80)]),**FIST),
  lift=dict(hipL=[('x',-125)],kneeL=[('x',120)],hipR=[('x',30)],kneeR=[('x',90)],shoulderL=[('x',-90)],shoulderR=[('x',60)]),
  push=dict(pelvis=[('x',78)],neck=[('x',-20)],head=[('x',-15)],**sym(hip=[('x',0)],toe=[('h',45)],ankle=[('x',-30)],shoulder=[('x',-75),('z',20)],elbow=[('h',80)],wrist=[('x',-60)])),
  cross=dict(spine=[('x',12)],chest=[('x',10)],**sym(hip=[('x',-78),('y',58)],knee=[('x',125)],ankle=[('x',15)],shoulder=[('x',-32),('z',-22)],elbow=[('h',45)])))
SH=('skates','helmet','hair_helmet','backpack');SK=('shoes','hair','backpack');BP=('skates','helmet','hair_helmet')
SHEETS=dict(turn=[('rest',a,'full',SH) for a in(0,45,90,180,225)],game=[('stand',200,'game',SH),('walk',205,'game',SH),('walk',35,'game',SH),('bike',215,'game',SH)],skate=[('rest',a,'full',SK) for a in(0,45,90,180,225)],face=[('rest',a,'face',SH) for a in(0,35,90,180)],near=[('rest',a,'near',SH) for a in(0,40)],eyes=[('rest',a,'eyes',SH) for a in(0,30)],hface=[('rest',a,'face',SK) for a in(0,35,90,180)],
  hand=[('rest',90,'hand',SH),('rest',-90,'hand',SH),('fist',60,'hand',SH),('rest',10,'hand',SH)],torso=[('rest',20,'torso',SH),('rest',180,'torso',SH),('rest',110,'torso',SH),('bend',180,'torso',SH)],move=[('walk',60,'full',SH),('walk',200,'full',SH),('run',50,'full',SH),('run',230,'full',SH),('bike',60,'full',SH),('bike',200,'full',SH)],
  low=[('squat',30,'full',SH),('squat',150,'full',SH),('cross',30,'full',SH),('cross',180,'full',SH),('push',60,'full',SH)],wide=[('eagle',0,'full',SH),('eagle',180,'full',SH),('lift',90,'full',SH),('twist',0,'full',SH),('bend',90,'full',SH)],arms=[('up',0,'full',SH),('up',180,'full',SH),('arms',30,'full',SH),('arms',200,'full',SH)],
  groin=[('eagle',0,'hip',SH),('eagle',180,'hip',SH),('squat',60,'hip',SH),('squat',200,'hip',SH),('bike',90,'hip',SH)],shoulder=[('up',0,'torso',SH),('up',150,'torso',SH),('squat',90,'torso',SH),('arms',60,'torso',SH)],shoe=[('rest',a,'foot',SH) for a in(35,90,180,270)]+[('walk',250,'footR',SH)],boot=[('rest',a,'foot',SK) for a in(35,90,150,270)],ear=[('rest',a,'near',SH) for a in(70,-90)],grip=[('fist',a,'hand',SH) for a in(-60,0,150,240)],pack=[('stand',a,'full',BP) for a in(0,60,180,215)])
def scene():
    sc=bpy.context.scene;[bpy.data.objects.remove(o) for o in list(bpy.data.objects)];sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=True;sc.view_settings.view_transform='AgX';sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=90
    try:
        pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices();[setattr(d,'use',d.type=='METAL') for d in pr.devices];sc.cycles.device='GPU'
    except Exception as e:print('no gpu',e)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.62,.74,.92,1);bg.inputs[1].default_value=.9
    su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));su.data.energy=3.4;su.data.angle=.02;su.data.color=(1,.95,.86);bpy.context.collection.objects.link(su);su.rotation_euler=(math.radians(48),0,math.radians(-38))
    mt=bpy.data.materials.new('v');mt.use_nodes=True;nt=mt.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    for nm,(o,i) in dict(col=('Color','Base Color')).items():at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name=nm;nt.links.new(at.outputs[o],bs.inputs[i]);nt.links.new(at.outputs['Alpha'],bs.inputs['Roughness'])
    at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name='met';nt.links.new(at.outputs['Fac'],bs.inputs['Metallic'])
    gm=bpy.data.materials.new('g');gm.use_nodes=True;next(n for n in gm.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.33,.32,.30,1)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));bpy.context.collection.objects.link(cam);sc.camera=cam;return sc,mt,gm,cam
def test(sex,names):
    from mathutils import Vector as V
    d,R=load(sex);sc,mt,gm,cam=scene();b2=lambda P:np.stack([P[:,0],-P[:,2],P[:,1]],1)
    for nm in names:
        im=[]
        for i,(po,ang,view,hd) in enumerate(SHEETS[nm]):
            ob=[];a=math.radians(ang);Q=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]).T;G=pose_mats(d,POSES[po]);al=posed(d,R,POSES[po],hd);lo=min(p[1][:,1].min() for p in al);pts=np.concatenate([p[1] for p in al])@Q.T;pts[:,1]-=lo
            for part,P,N,c,F,m in al:
                P=P@Q.T-np.array([0,lo,0]);N=N@Q.T;me=bpy.data.meshes.new('m');me.from_pydata(b2(P).tolist(),[],F.tolist());at=me.color_attributes.new('col','FLOAT_COLOR','POINT');at.data.foreach_set('color',c.astype('f4').ravel());at=me.attributes.new('met','FLOAT','POINT');at.data.foreach_set('value',m.astype('f4'));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);me.normals_split_custom_set_from_vertices(b2(N).tolist());me.materials.append(mt);o=bpy.data.objects.new('m',me);bpy.context.collection.objects.link(o);ob.append(o)
            me=bpy.data.meshes.new('g');me.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]);me.materials.append(gm);o=bpy.data.objects.new('g',me);bpy.context.collection.objects.link(o);ob.append(o)
            jp=lambda n:Q@G[ID[n]][1]-np.array([0,lo,0]);ex=np.array;ctr=(pts.min(0)+pts.max(0))/2
            t,r,rx,ry,di,el=dict(full=lambda:(ctr,max(np.ptp(pts[:,1]),np.ptp(pts[:,0])*1.35,1.2)*.54,520,720,4.2,.10),game=lambda:(ctr+ex([0,.18,0]),1.5,900,1000,3.2,.24),face=lambda:(jp('head')+Q@ex([0,.045,.03]),.19,620,680,1.6,.03),near=lambda:(jp('head')+Q@ex([0,.030,.03]),.135,1000,1000,1.2,.02),eyes=lambda:(jp('head')+Q@ex([0,.02,.08]),.075,1000,760,1.,.0),foot=lambda:(ex([0,.19,0])+Q@ex([.0,0,.03]),.215,640,560,1.5,.22),footR=lambda:(jp('ankleR'),.2,640,560,1.5,.12),hand=lambda:(jp('wristL')+(jp('handTipL')-jp('wristL'))*.4,.15,620,620,1.5,.05),hip=lambda:(jp('pelvis')-ex([0,.06,0]),.34,520,580,3.,.0),torso=lambda:(ex([0,jp('chest')[1]+.02,jp('chest')[2]]),.42,620,680,3.,.08))[view]()
            T=np.array([t[0],-t[2],t[1]]);C_=T+np.array([0,-di,di*el]);cam.location=C_;cam.rotation_euler=(V(T)-V(C_)).to_track_quat('-Z','Y').to_euler();cam.data.sensor_fit='VERTICAL';cam.data.angle=2*math.atan(r/di);cam.data.clip_start=.02;sc.render.resolution_x,sc.render.resolution_y=rx,ry;f=f'{ROOT}/out/_hero_{sex}_{nm}_{i}.jpg';sc.render.filepath=f;bpy.ops.render.render(write_still=True);im.append(f);[bpy.data.objects.remove(o) for o in ob]
        os.system('magick '+' '.join(im)+f' +append -quality 90 {ROOT}/out/hero_{sex}_{nm}.jpg');[os.remove(f) for f in im];print('SHEET',nm,round(time.time()-t0,1),flush=True)
# ------------------------------------------------------------------ fields and meshes
from a_people_walk import smin,smax,ell,limb,rbox,Loft,Noise,Rx,Ry,Rz
import openvdb
EX=ThreadPoolExecutor(12)
def pev(f,P,n=60000):
    P=np.asarray(P,np.float32)
    if len(P)<=n:return f(P).astype(np.float32)
    return np.concatenate(list(EX.map(lambda i:f(P[i:i+n]).astype(np.float32),range(0,len(P),n))))
def mesh_sdf(f,lo,hi,h):
    """narrow band sampling: coarse grid first, fine samples only near the surface -> quads"""
    B=5;lo=np.array(lo,float)-3*h;n=np.ceil((np.array(hi)+3*h-lo)/(h*B)).astype(int)+1;H=h*B
    g=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3);d=pev(f,lo+(g+.5)*H-.5*h);near=np.abs(d)<H*1.6
    D=np.repeat(np.repeat(np.repeat(np.sign(d).reshape(n)*3*h,B,0),B,1),B,2).astype(np.float32);b=g[near]
    o=np.stack(np.meshgrid(*[np.arange(B)]*3,indexing='ij'),-1).reshape(-1,3);I=(b[:,None,:]*B+o[None]).reshape(-1,3);v=pev(f,lo+I*h);D[I[:,0],I[:,1],I[:,2]]=np.clip(v,-3*h,3*h)
    G=openvdb.FloatGrid(3*h);G.copyFromArray(D);G.gridClass=openvdb.GridClass.LEVEL_SET;p,q=G.convertToQuads(isovalue=0);return np.asarray(p,float)*h+lo,q.astype(int)[:,::-1]
tri=lambda q:np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]) if q.shape[1]==4 else q
def obj(P,F,name='t'):
    me=bpy.data.meshes.new(name);me.from_pydata(np.asarray(P,float).tolist(),[],np.asarray(F).tolist());o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
def drop(o):me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
def meshof(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());r=e.to_mesh();p=np.empty(len(r.vertices)*3);r.vertices.foreach_get('co',p);r.calc_loop_triangles();t=np.empty(len(r.loop_triangles)*3,int);r.loop_triangles.foreach_get('vertices',t);e.to_mesh_clear();return p.reshape(-1,3),t.reshape(-1,3)
def reduce_(P,F,n,keep=None):
    """collapse to n triangles; keep: 0..1 per vertex, 1 = keep dense"""
    F=tri(np.asarray(F))
    if len(F)<=n:return P,F
    o=obj(P,F);m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(F);m.use_collapse_triangulate=True
    if keep is not None:
        g=o.vertex_groups.new(name='k');q=np.round(np.clip(keep,0,1)*20).astype(int)
        for v in np.unique(q):g.add(np.where(q==v)[0].tolist(),float(v)/20,'REPLACE')
        m.vertex_group='k';m.invert_vertex_group=True;m.vertex_group_factor=KF[0]
    bpy.context.view_layer.update();r=meshof(o);drop(o);return r
KF=[1.]
def grad(f,P,e=.0008):
    g=np.stack([pev(f,P+A(*d)*e)-pev(f,P-A(*d)*e) for d in((1,0,0),(0,1,0),(0,0,1))],1).astype(float);return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def edges(F):return np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0)
def lap(w,F,n,k=.5):
    e=edges(F);d=np.maximum(np.bincount(e.ravel(),minlength=len(w)),1)[:,None]
    for _ in range(n):q=np.zeros_like(w);np.add.at(q,e[:,0],w[e[:,1]]);np.add.at(q,e[:,1],w[e[:,0]]);w=(1-k)*w+k*q/d
    return w
def vnormals(P,F):
    x=P[F];n=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);N=np.zeros_like(P)
    for j in range(3):
        a=x[:,(j+1)%3]-x[:,j];b=x[:,(j+2)%3]-x[:,j];an=np.arccos(np.clip((a*b).sum(1)/np.maximum(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1),1e-12),-1,1));np.add.at(N,F[:,j],n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-15)*an[:,None])
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def split(D,F,v,level=0.,snap=.14):
    """cut triangles along v=level; D: dict of per vertex arrays, all interpolated.  returns D,F,v(shifted)"""
    v=v-level;D={k:a.copy() for k,a in D.items()};e=edges(F);a,b=v[e[:,0]],v[e[:,1]];x=(a*b<0);t=np.where(x,a/np.where(x,a-b,1),0)
    for q,o,m in((0,1,x&(t<snap)),(1,0,x&(t>1-snap))):   # nearly on a vertex: move it onto the line
        i,j=e[m,q],e[m,o];tt=(t[m] if q==0 else 1-t[m])[:,None]
        for k in D:D[k][i]=D[k][i]*(1-tt)+D[k][j]*tt
        v[i]=0
    a,b=v[e[:,0]],v[e[:,1]];x=(a*b<0)
    if x.any():
        s=e[x];t=(a[x]/(a[x]-b[x]))[:,None];n0=len(v)
        for k in D:D[k]=np.concatenate([D[k],D[k][s[:,0]]*(1-t)+D[k][s[:,1]]*t])
        v=np.concatenate([v,np.zeros(len(s))]);key={(int(i),int(j)):n0+q for q,(i,j) in enumerate(s)};E=lambda i,j:key.get((min(i,j),max(i,j)),-1);m=np.zeros(n0,bool);sg=np.sign(v);X=(sg[F].min(1)<0)&(sg[F].max(1)>0);out=[F[~X]];add=[]
        for f in F[X].tolist():
            for r in range(3):
                p,q,s_=f[r],f[(r+1)%3],f[(r+2)%3];pq,qs,sp=E(p,q),E(q,s_),E(s_,p)
                if pq>=0 and sp>=0 and qs<0:add+=[(p,pq,sp),(pq,q,s_),(pq,s_,sp)];break
                if qs>=0 and pq<0 and sp<0:add+=[(p,q,qs),(p,qs,s_)];break
            else:add.append(tuple(f))
        F=np.concatenate(out+[np.array(add,int).reshape(-1,3)])
    x=D['P'][F];ar=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1);return D,F[ar>1e-11],v
# ------------------------------------------------------------------ parts
class Bag(list):
    def add(s,part,P,F,N,C,W,met=None):
        """C: rgb+rough per vertex or one colour"""
        P=np.asarray(P,float);F=np.asarray(F,int);N=np.asarray(N,float);x=P[F];b=(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])*N[F].sum(1)).sum(1)<0;F=np.where(b[:,None],F[:,[0,2,1]],F);C=np.broadcast_to(np.asarray(C,float),(len(P),4)).copy();s.append(dict(part=part,P=P,F=np.asarray(F,int),N=np.asarray(N,float),C=C,W=np.asarray(W,np.float32),met=None if met is None else np.broadcast_to(met,len(P)).astype(float)))
    def hard(s,part,P,F,C,W,ang=35,met=0.,tone=None):
        """polygons with split normals: edges sharper than ang stay sharp; C per face or one; W function of points"""
        P=np.asarray(P,float);F=np.asarray(F,int);x=P[F];n=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);l=np.linalg.norm(n,axis=1);k=l>1e-13;C=np.broadcast_to(np.asarray(C,float),(len(F),4))[k];me=np.broadcast_to(met,len(F))[k];F,n=F[k],n[k]/l[k,None];_,w=np.unique(np.round(P/1e-6).astype(int),axis=0,return_inverse=True);w=w.ravel()[F].ravel();o=np.argsort(w,kind='stable');co=math.cos(math.radians(ang));N=np.empty((len(w),3));fi=np.arange(len(w))//3;st=np.r_[0,np.where(np.diff(w[o]))[0]+1,len(w)]
        for a,b in zip(st[:-1],st[1:]):i=o[a:b];g=n[fi[i]];q=((g@g.T)>co)@g;N[i]=q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9)
        Q=P[F].reshape(-1,3);c=np.repeat(C,3,0);c=c if tone is None else np.concatenate([c[:,:3]*tone(Q),c[:,3:]],1);s.add(part,Q,np.arange(len(Q)).reshape(-1,3),N,c,W(Q.astype('f4')),np.repeat(me,3))
def rigid(n):
    def f(P):w=np.zeros((len(P),NJ),np.float32);w[:,ID[n]]=1;return w
    return f
def tube(pts,r,n=6,ends=True,flat=None):
    """pipe round a polyline; r one value or one per point; returns P,F"""
    p=np.array(pts,float);r=np.broadcast_to(r,len(p));t=np.gradient(p,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9);u=np.cross(t[0],[0,0,1.]);u=np.cross(t[0],[1.,0,0]) if np.linalg.norm(u)<.2 else u;P,F=[],[]
    for i in range(len(p)):
        u=un(u-t[i]*(u@t[i]));v=np.cross(t[i],u);P+=[p[i]+(u*math.cos(a)+v*math.sin(a))*r[i] for a in np.arange(n)*2*math.pi/n]
    for i in range(len(p)-1):
        for j in range(n):a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j;F+=[(a,b,c),(a,c,d)]
    if ends:F+=[(0,j+1,j) for j in range(1,n-1)];o=(len(p)-1)*n;F+=[(o,o+j,o+j+1) for j in range(1,n-1)]
    return np.array(P),np.array(F)
def spline(pts,n):
    """Catmull-Rom through points, n samples evenly by length"""
    p=np.array(pts,float);q=np.concatenate([[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]]);o=[]
    for i in range(len(p)-1):
        a,b,c,d=q[i:i+4]
        for t in np.linspace(0,1,12,endpoint=False):o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(p[-1]);o=np.array(o);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))];s=np.linspace(0,l[-1],n);return np.stack([np.interp(s,l,o[:,k]) for k in range(o.shape[1])],1)
def occlude(P,N,trees,r=.09,n=20,seed=3):
    """share of open sky within r of the points (cosine weighted), against BVH trees"""
    from mathutils import Vector as V
    g=np.random.default_rng(seed);u=g.uniform(size=(n,2));ph=2*math.pi*(np.arange(n)*.618%1);z=np.sqrt((np.arange(n)+.5)/n);s=np.sqrt(1-z*z);D=np.stack([s*np.cos(ph),s*np.sin(ph),z],1);out=np.empty(len(P));P=np.asarray(P,float);N=np.asarray(N,float)
    a=np.cross(N,np.where(np.abs(N[:,:1])>.7,[[0,1.,0]],[[1.,0,0]]));a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9);b=np.cross(N,a);W=(D[None,:,0,None]*a[:,None]+D[None,:,1,None]*b[:,None]+D[None,:,2,None]*N[:,None]);O=P+N*.0012
    for i in range(len(P)):
        o=V(O[i]);k=0.
        for d in W[i]:
            for t in trees:
                h=t.ray_cast(o,V(d),r)
                if h[0] is not None:k+=1-h[3]/r;break
        out[i]=1-k/n
    return out
# ------------------------------------------------------------------ skin weights: one field in space for all layers, so that nested layers stay nested
def tri_w(w,ip,ih,ic,s,m):
    """share m of the parent weight moves over s=0..1 to the child through the half joint"""
    a=np.clip(1-2*s,0,1);c=np.clip(2*s-1,0,1);w[:,ip]+=m*a;w[:,ih]+=m*(1-a-c);w[:,ic]+=m*c
def seg(P,a,b):d=b-a;t=np.clip((P-a)@d/(d@d),0,1);return length(P-a-t[:,None]*d)
def field(K,arms=True,legs=True,ride=0.):     # ride: how far a hem at the back stays with the waist instead of going down with the seat
    J=K.J;k=K.k;zs,zc,zp=J['spine'][2],J['chest'][2],J['pelvis'][2]
    def f(P):
        P=np.asarray(P,np.float32);w=np.zeros((len(P),NJ),np.float32);z=P[:,2]+.10*(P[:,1]-Y0);a=sst(zs-.085*k,zs+.070*k,z);b=sst(zc-.080*k,zc+.085*k,z);w[:,0],w[:,1],w[:,2]=1-a,a*(1-b),a*b
        if arms:   # shoulder girdle: chest -> clavicle
            for n,g in SIDE:
                S=J['shoulder'+n];x=P[:,0]*g;cl=sst(.030*k,.150*k,x)*sst(-.20*k,-.02*k,P[:,2]-S[2]+.25*(x-.1));v=w[:,2]*cl;w[:,2]-=v;w[:,ID['clavicle'+n]]+=v
        if legs:
            tot=w.sum(1);kp=np.zeros(len(P),np.float32);ad=[]
            for n,g in SIDE:
                h,q=J['hip'+n],J['knee'+n];x=P[:,0]*g;y=P[:,1]-Y0;sw=.012+.050*sst(h[2]-.105,h[2]-.035,P[:,2]);side=sst(-sw,sw,x);v=h[2]-P[:,2]+.42*(x-K.HX)-.22*np.clip(y,-.08,.12);u=sst(-.062-.02*sst(0,-.06,y),.082+.045*sst(0,-.06,y),v)*(1-ride*sst(-.035,.045,y))
                kp+=side*np.clip(1-2*u,0,1);ad.append((n,side*(1-np.abs(2*u-1))*tot,side*np.clip(2*u-1,0,1)*tot,sst(-.064,.064,q[2]-P[:,2]+.10*y)))
            w*=kp[:,None]
            for n,h,c,lo in ad:w[:,ID['hip'+n+'_half']]+=h;tri_w(w,ID['hip'+n],ID['knee'+n+'_half'],ID['knee'+n],lo,c)
        if arms:
            for n,g in SIDE:
                S,E,R=J['shoulder'+n],J['elbow'+n],J['wrist'+n];U,Fd=K.U[n],K.F[n];t=(P-S)@un(U*.30+A(g,0,0))-.024*k*sst(-.03*k,-.11*k,P[:,2]-S[2]);d=np.minimum(seg(P,S,E),seg(P,E,J['handTip'+n]));near=1-sst(.058*k,.138*k,d);u=sst(-.062*k,.074*k,t)*near;u=np.maximum(u,1-sst(.085,.110,seg(P,E+Fd*.05,J['handTip'+n])));s=w.sum(1);keep=w*(np.clip(1-2*u,0,1))[:,None]
                h=1-np.abs(2*u-1);c=np.clip(2*u-1,0,1);q=h*.62*sst(-.015*k,-.085*k,P[:,2]-S[2]);h=h-q;c=c+q*.5;keep=keep+(w/np.maximum(s,1e-9)[:,None])*(q*.5*s)[:,None];w[:]=keep;w[:,ID['shoulder'+n+'_half']]+=h*s;lo=sst(-.045*k,.045*k,(P-E)@un(U+Fd));tri_w(w,ID['shoulder'+n],ID['elbow'+n+'_half'],ID['elbow'+n],lo,c*s)
                e=w[:,ID['elbow'+n]].copy();w[:,ID['elbow'+n]]=0;tri_w(w,ID['elbow'+n],ID['wrist'+n+'_half'],ID['wrist'+n],sst(-.045,.022,(P-R)@Fd),e)
        return w/np.maximum(w.sum(1,keepdims=True),1e-9)
    return f
# ------------------------------------------------------------------ head.  Local millimetres: origin between the pupils above the ear canal, x to the own left, w forward, z up
def smooth2(a,sz,st):
    for ax,s in((0,sz),(1,st)):
        r=int(3*s)+1;k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum();a=np.apply_along_axis(lambda v:np.convolve(np.pad(v,r,mode='edge' if ax==0 else 'reflect'),k,'valid'),ax,a)
    return a
CONT={90:[(0,72),(25,68),(45,55),(56,36),(62,15),(64,-5),(62,-30),(48,-62),(25,-78),(0,-82)],
 60:[(0,90),(25,87),(45,76),(61,54),(69,27),(73,0),(74,-25),(60,-66),(30,-87),(0,-92)],
 40:[(0,96),(25,93),(46,82),(61,58),(68,29),(73,0),(75,-25),(62,-67),(30,-90),(0,-95)],
 22:[(0,96),(20,94.5),(38,87),(53,71),(62,48),(67,20),(73,-15),(62,-65),(30,-88),(0,-93)],
 8:[(0,88),(15,86),(32,81.5),(48,73),(59,56),(66,25),(71,-10),(60,-61),(30,-84),(0,-90)],
 -8:[(0,86),(15,84.5),(32,81.5),(48,75),(61,58),(68,30),(71,0),(59,-57),(30,-78),(0,-84)],
 -25:[(0,88),(15,87),(32,85),(47,77),(60.5,58),(67.5,32),(69,0),(56,-50),(28,-68),(0,-74)],
 -45:[(0,91),(15,89.5),(30,84.5),(44.5,73),(57,54),(64.5,29),(66,0),(50,-42),(25,-58),(0,-64)],
 -60:[(0,92),(15,90),(28.5,83.5),(41.5,71),(53,52),(60.5,27),(62,2),(45,-34),(25,-50),(0,-56)],
 -75:[(0,89.5),(13.5,87.5),(25.5,80.5),(37,67),(47.5,48),(55,26),(57,4),(42,-30),(20,-46),(0,-50)],
 -90:[(0,91),(13,88.5),(24,80.5),(34,65),(43,45),(48.5,23),(50,2),(38,-30),(20,-44),(0,-50)],
 -103:[(0,92),(12,88.5),(21,79),(30,62),(38,42),(43,21),(45,0),(36,-30),(20,-44),(0,-50)],
 -116:[(0,86),(8,82),(14,72),(20,55),(26,36),(31,18),(35,0),(34,-30),(20,-44),(0,-50)]}
class Face:
    """one head; all numbers in mm of the man's head, the woman's is scaled and reshaped by the options"""
    def __init__(s,K):
        s.K=K;f=not K.m;s.f=f;s.sc=.001*(.930 if f else 1.);s.C=A(0,K.J['head'][1]-.008,K.J['head'][2]+(.0425 if f else .046))
        zs=np.arange(-116,91,1.);th=np.linspace(0,math.pi,181);rows=[]
        for z in sorted(CONT):
            p=np.array(CONT[z],float)
            if f:
                p[:,0]*=np.interp(z,[-116,-90,-60,-25,0,90],[.86,.875,.915,.965,.985,1.]);p[:,1]=np.where(p[:,1]>0,p[:,1]-np.interp(z,[-103,-80,5,22,40,60],[1.0,.0,0,2.2,.5,-1.0]),p[:,1])
            else:p[:,0]*=np.interp(z,[-116,-75,-45,0],[1,.985,.965,1.])
            t=np.arctan2(p[:,0],p[:,1]);rows.append(np.interp(th,t,np.hypot(p[:,0],p[:,1])))
        T=np.array([np.interp(zs,sorted(CONT),[r[i] for r in rows]) for i in range(181)]).T;s.T=smooth2(T,5.0,5.0).astype(np.float32)
        s.eye=(31.3,68.2,0.);s.er=12.4;s.zq=.880 if f else .915;s.tilt=.095 if f else .07
        s.ear=np.array([74.,-6.,-14.]);s.Re=(Rx(-9)@Rz(-26)).astype(np.float32)   # ear frame: x outwards, y backwards, z up
        g=np.linspace(0,1,15);a=np.interp(g,[0,1],[-.35,4.35]);s.hel=np.stack([2.2+2.8*np.sin(np.pi*np.clip(g*1.05,0,1)),-1.5-12.0*np.cos(a)*np.where(np.sin(a)>0,1,.75)*-1*-1,8+19*np.sin(a)*np.where(np.sin(a)>0,1,.95)],1)
    def base(s,p):
        """smooth mask without features; p: x abs, w, z in mm"""
        z=np.clip(p[:,2],-116,90)+116;th=np.arctan2(p[:,0],p[:,1])*180/np.pi;i=np.minimum(z.astype(int),205);j=np.minimum(th.astype(int),179);u,v=z-i,th-j;r=(s.T[i,j]*(1-v)+s.T[i,j+1]*v)*(1-u)+(s.T[i+1,j]*(1-v)+s.T[i+1,j+1]*v)*u
        return smax((np.hypot(p[:,0],p[:,1])-r)*.93,ell(p,(0,-1,29),(79,100,87))-220*sst(66,-20,p[:,2]),8.)
    def loc(s,P):
        h=(P-s.C)/s.sc;z=h[:,2];return np.stack([np.abs(h[:,0]),-h[:,1],np.where(z<0,z/s.zq,z)],1).astype(np.float32)
    def almond(s,p):
        """>0 outside the opening of the lids"""
        e=s.eye;u=(p[:,0]-e[0])/(14.8 if not s.f else 15.3);z=p[:,2]-e[2]-s.tilt*(p[:,0]-e[0])+.5;up=(6.7 if not s.f else 7.7)*(1-np.clip(np.abs(u+.06),0,1.2)**2.3);dn=-(4.7 if not s.f else 5.3)*(1-np.clip(np.abs(u-.10),0,1.2)**2.1);return np.maximum(np.maximum(z-up,dn-z),(np.abs(u)-1)*8)
    def lipline(s,x):return -66.5+.0046*x*x-.9*np.exp(-(x/5.)**2)+(.0012*x*x if s.f else 0)
    def lips(s,p):
        """signed: upper and lower lip fields (<0 inside the red)"""
        x,z=p[:,0],p[:,2];W_=22.4 if not s.f else 20.6;m=s.lipline(x);q=np.clip(1-(x/W_)**2,0,1);up=(7.6 if not s.f else 8.6)*q**.66*(1-.20*np.exp(-(x/3.0)**2)+.05*np.exp(-((x-6.5)/4)**2));lo=(9.4 if not s.f else 11.0)*q**.60;return np.maximum(z-m-up,m-z),np.maximum(m-lo-z,z-m)
    def __call__(s,P):
        sc=s.sc;p=s.loc(P);x,w,z=p.T;f=s.f;E=lambda c,r,R=None:ell(p,c,r,R)
        d=smax(s.base(p),-(z+112.5-np.maximum(82-w,0)*.42-.004*x*x),13.)          # jaw and its underside
        sk=ell(p,(0,-1,29),(75.5,96.5,84));d=smin(d,sk,12.)
        # brow ridge, nose, cheeks
        if not f:d=smin(d,E((24,82.0,20),(20,10,6.0)),16.)
        d=smin(d,limb(p,A(0,75,4),A(0,82.5,-33),[0,.5,1],[9.5,12.0,14.5] if not f else [8.5,10.5,12.8]),14.)
        d=smin(d,limb(p,A(0,82.8,10),A(0,102.0,-31),[0,.45,1],[5.2,5.9,7.0]) if not f else limb(p,A(0,81.0,8),A(0,99.8,-31),[0,.45,1],[4.6,5.0,5.9]),11.)
        d=smin(d,E((0,103.6 if not f else 101.4,-34.5),(8.8,8.4,7.8) if not f else (7.4,7.4,7.0)),7.)
        d=smin(d,E((12.0 if not f else 10.4,92.0,-37.5),(5.9,10.0,6.2) if not f else (5.0,9.0,5.6)),7.)
        d=smin(d,E((0,97,-43),(4.0,8.5,4.5)),4.)                                                                    # columella
        d=smax(d,-ell(p,(6.6 if not f else 6.0,99.5,-43.5),(3.3,5.8,4.0),Rz(-14)),1.6)                                                # nostrils
        d=d+.9*np.exp(-(((x-(18.6 if not f else 16.4))/2.2)**2+((z+37)/6.)**2))*(w>70)                                                 # crease behind the wing
        d=smin(d,E((41,67.0,-23),(16,12.5,13)),22.);d=smin(d,E((36,65.6 if f else 63.5,-45),(18,14.,22)),24.)
        # orbit, eyeball lids
        d=smax(d,-E((30.5,97.6,3.),(17.5,14.2,10.5)),15.)
        e=length((p-A(*s.eye))*A(.80,1,1));d=smin(d,e-(s.er+1.55),5.0);al=s.almond(p)
        cr=al-(3.1 if not f else 3.6)-.10*np.maximum(-(x-30),0);d=d+.42*np.exp(-(cr/.95)**2)*(z>1.5)*sst(13,18,x)*sst(49,43,x)*(w>50)                    # crease of the upper lid
        d=d-.65*np.exp(-((al-2.6)/1.5)**2)*(z<-3)*sst(15,24,x)*sst(46,38,x)*(w>50)                                   # soft fold under the lower lid
        d=smax(d,-np.maximum(np.maximum(al,-(w-52)),-(e-(s.er-1.7))),1.0)
        # mouth
        lu,ll=s.lips(p);m=s.lipline(x);q=np.clip(1-(x/23.6)**2,0,1)
        d=smin(d,E((0,81.5,-64),(25,12.0,15)),18.)
        d=d-2.3*q**.95*np.exp(-((z-m-3.6)/3.4)**2)*(w>60)-(3.0 if f else 2.6)*q**.95*np.exp(-((z-m+4.6)/3.9)**2)*(w>60)+2.6*np.exp(-((z-m)/1.05)**2)*sst(23.5,17,x)*(w>60)
        d=d+.7*np.exp(-((x-(23.2 if not f else 21.6))/2.6)**2-((z-m)/2.8)**2)*(w>55)+1.0*np.exp(-(x/2.2)**2)*sst(-60,-56,z)*sst(-45,-49,z)*(w>70)-.55*np.exp(-((x-4.4)/1.8)**2)*sst(-60,-56,z)*sst(-45,-49,z)*(w>70)     # corners, philtrum
        d=d+1.3*np.exp(-((z+81)/5.)**2-(x/17)**2)*(w>60)
        d=d+.35*np.exp(-((x-(22+.42*(-38-z)))/3.6)**2)*sst(-34,-40,z)*sst(-66,-56,z)*(w>50)                           # smile fold, faint
        d=smin(d,E((0,81.5,-97),(18 if not f else 13,11.5,11.)),13.)
        # ear
        r=(p-s.ear.astype(np.float32));r=np.stack([r[:,0],-r[:,1],r[:,2]],1)@s.Re;nr=length(r)<48
        if nr.any():
            b=r[nr];o=ell(b,(0,2,3),(3.4,14.5,27.5));o=smax(o,-ell(b,(4.6,-.5,2.5),(5.0,9.0,14)),2.5);t=None
            for a_,b_ in zip(s.hel[:-1],s.hel[1:]):q_=limb(b,A(*a_),A(*b_),[0,1],[2.5,2.5]);t=q_ if t is None else np.minimum(t,q_)
            o=smin(o,t,2.5);o=smin(o,limb(b,A(2.6,6.5,-8),A(3.6,5.5,10),[0,1],[2.0,2.2]),2.5);o=smin(o,limb(b,A(3.6,5.5,10),A(3.0,-1,18),[0,1],[2.0,1.4]),2.);o=smin(o,ell(b,(2.6,-9.0,-3),(3.0,3.4,5.0)),2.5);o=smin(o,ell(b,(.6,-3.0,-20),(3.4,6.6,7.5)),4.);v=d.copy();v[nr]=smin(d[nr],o,3.5);d=v
        # neck
        d=smin(d,s.neck(P)/sc,9.);return (d*sc).astype(np.float32)
    def neck(s,P):
        K=s.K;J=K.J;m=not s.f;c0=J['neck']+A(0,.004,-.05);c1=s.C+A(0,.020*s.sc*1000,-.062*s.sc*1000);r=(.0490,.0445,.0450) if m else (.0415,.0368,.0385);d=limb(P,c0,c1,[0,.55,1],r)
        q=np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],1).astype(np.float32);st=J['clavicleL'];a=s.C+A(.054,.022,-.040)*(s.sc*1000);d=smin(d,limb(q,a,A(.012,st[1]-.004,st[2]+.012),[0,.5,1],[.0065,.0075,.0055] if m else [.0050,.0055,.0045]),.018)
        if m:d=smin(d,ell(P,s.C+A(0,-.027,-.138),(.009,.0080,.013)),.024)
        d=smin(d,limb(q,c1+A(.012,.022,-.022),J['shoulderL']*A(.55,1,1)+A(0,.024,-.026),[0,.6,1],[.027,.020,.015] if m else [.022,.016,.012]),.03);return smax(d,(J['neck'][2]-.075)-P[:,2],.004)
def headweights(K):
    J=K.J;k=K.k;body=field(K)
    def f(P):
        w=body(P);n,h=J['neck'],J['head'];z=P[:,2]-.42*(P[:,1]-Y0);b=sst(h[2]-.052*k,h[2]+.020*k,z);c=sst(n[2]-.050*k,n[2]+.020*k,P[:,2]-.25*(P[:,1]-Y0));w*=(1-c)[:,None];w[:,ID['neck']]+=c*(1-b);w[:,ID['head']]+=c*b;return w
    return f
SKIN=dict(m=np.array([.665,.368,.232]),f=np.array([.760,.455,.318]))
def b_head(K,bag):
    F=s=Face(K);fm=not s.f;sc=s.sc;loc=s.loc;lo,hi=s.C+A(-.098,-.125,-.215),s.C+A(.098,.115,.125);P,Q=mesh_sdf(F,lo,hi,.00095)
    q=loc(P);al=s.almond(q);lu,ll=s.lips(q);front=sst(62,74,q[:,1]);keep=np.maximum.reduce([front*sst(9,3,np.abs(al)),front*sst(8,3,np.minimum(np.abs(lu),np.abs(ll))),front*.85*sst(26,18,length(q-A(8,100,-34))),.55*front*sst(60,40,np.abs(q[:,2]+25)),.50*(length(q-A(76,-10,-12))<34),.10*sst(12,4,np.abs(pev(s.base,q)))*sst(-30,-60,q[:,2])*sst(-116,-108,q[:,2])*(q[:,1]>-20),.32*sst(44,30,length((q-A(0,84,-104))*A(.8,1,1))),.12*(q[:,2]<-60),.05*np.ones(len(q))]);cap=(q[:,2]>45)|((q[:,1]<-25)&(q[:,2]>-30));keep[cap]=0
    P,T=reduce_(P,Q,11700,keep);D=dict(P=P)
    for fn,b_ in((lambda q:s.almond(q)-.05,55),(lambda q:np.where(q[:,0]<23.5,q[:,2]-s.lipline(q[:,0]),9.),70)):D,T,_=split(D,T,np.where(loc(D['P'])[:,1]>b_,fn(loc(D['P'])),9.))
    P=D['P'].astype(float)
    for _ in range(2):N=grad(F,P,.0004);P=P-N*np.clip(pev(F,P),-.0006,.0006)[:,None]
    q=loc(P);pl=(sst(30,42,np.abs(q[:,0]))*sst(-34,-46,q[:,2])*sst(-26,-8,q[:,1]))[:,None]      # plain skin of cheek and jaw: normals over a wide step, so that a crease of the field does not show
    N=grad(F,P,.00045);N=N*(1-pl)+(grad(F,P,.003)+grad(F,P,.006))*.5*pl;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);q=loc(P);x,w,z=q.T;al=s.almond(q);lu,ll=s.lips(q);g=lambda c,r:np.exp(-(((q-A(*c))/A(*np.broadcast_to(r,3)))**2).sum(1))[:,None];R=np.random.default_rng(5);nz=Noise(3,(.03,.03,.03))(P)[:,None];nf=Noise(8,(.007,.007,.007))(P)[:,None]
    c=np.tile(SKIN[K.sex],(len(P),1));c=c*(1+.022*nz+.012*nf);red=lambda k,a:1+k*np.array(a)
    c=c*red((1.0 if s.f else .6)*g((44,68,-30),(19,22,15)),(.05,-.20,-.16))*red(.55*g((0,108,-34),(11,12,9)),(.04,-.17,-.16))*red(.55*g((78,-10,-10),(12,24,34)),(.05,-.22,-.20))*red(.35*g((0,92,-100),(16,14,10)),(.02,-.12,-.10))*red(.45*g((30,82,-9),(15,10,4)),(-.05,-.10,-.07))*red(.30*g((31,80,8),(18,10,6)),(-.05,-.14,-.12))
    if fm:c=c*(1-.10*np.clip(g((0,92,-86),(40,40,24))+g((40,50,-70),(26,40,22)),0,1)*np.array([1.2,.9,.55]))
    c=c*(1-.25*g((6.6,99,-44),(3.4,6,3.4)))
    lk=np.maximum(sst(.5,-1.2,lu),sst(.6,-1.4,ll))*(w>62);up=(lu<ll);lc=np.where(up[:,None],[[.52,.185,.155]],[[.60,.235,.195]])*(1 if fm else 1.02);lc=lc*np.array([[1,.86,.88]] if s.f else [[.97,1.04,1.02]]);lk=lk*(.80 if fm else .92);c=c*(1-lk[:,None])+lc*lk[:,None]
    ln=np.exp(-((z-s.lipline(x))/.65)**2)*sst(22.5,15,x)*(w>62);c=c*(1-.58*ln[:,None])
    e=length((q-A(*s.eye))*A(.80,1,1));rim=(w>55)*sst(1.2,.1,al)*sst(-3,-.2,al)*(.35+.65*sst(16,22,x));upl=(z-s.tilt*(x-31.3)>.2);c=c*(1-rim[:,None]*np.where(upl[:,None],.90 if s.f else .80,.30));inn=(al<-.12)&(w>50);c[inn]=np.array([.46,.22,.18])
    crv=al-(3.1 if fm else 3.6)-.10*np.maximum(-(x-30),0);c=c*(1-.30*np.exp(-(crv/.8)**2)*(z>1.5)*sst(13,18,x)*sst(49,43,x)*(w>50))[:,None]
    # soft tone under the brow hairs
    br=s.brow(x,z);c=c*(1-(.62 if fm else .50)*sst(1.2,-1.0,br)*(w>45))[:,None]
    ro=.50-.09*g((0,100,20),(14,30,30))[:,0]-.10*g((0,108,-32),(8,12,9))[:,0]+.05*sst(-40,-80,z);ro=ro*(1-lk)+(.34 if s.f else .42)*lk
    sc_=(z>hairz(s,q)-2)*1.;sk=sst(0,6,z-hairz(s,q))*(1-sst(33,28,length(q-A(77,-8,-12))))*(1-sst(66,69,x)*sst(36,31,length(q-A(80,-8,-6))));c=c*(1-sk[:,None])+np.array([.045,.034,.028])*sk[:,None]                 # scalp under the hair
    from mathutils.bvhtree import BVHTree;ao=occlude(P,N,[BVHTree.FromPolygons(P.tolist(),T.tolist())],.030,24);ao=np.where(al<0,1,ao);c=c*(1-(1-ao)[:,None]*np.array([.62,.80,.84]))
    qk=loc(P[T].mean(1));keepf=~((qk[:,2]>hairz(s,qk)+24)&((length(qk-A(80,-12,-8))>40)|(np.abs(qk[:,0])<66)));T=T[keepf];hw=headweights(K);bag.add('head',P,T,N,np.c_[c,ro],hw(P))
    for g_ in(1,-1):   # eyes
        ce=s.C+A(g_*s.eye[0],-s.eye[1],s.eye[2])*sc;er=s.er*sc;rs=np.array([0,1.2,2.45,2.75,3.6,4.7,5.65,6.15,6.7,8.2,10.2,11.6])*(1.05 if s.f else 1.02);ns=26;look=np.array([-g_*.035,0,.0]);V,C=[],[];rr=np.random.default_rng(3)
        for k_,r_ in enumerate(rs):
            for j in range(ns):
                t=2*math.pi*j/ns;xe=r_*math.cos(t)*(1+.25*float(sst(6.3,11.6,r_)));y=math.sqrt(max(s.er**2-(xe*.8)**2-(r_*math.sin(t))**2,0))+.45*math.exp(-(r_/5.2)**4);V.append(ce+(np.array([xe,-y,r_*math.sin(t)])+look*np.array([10,0,10]))*sc)
                st=1+.35*rr.uniform(-1,1);col=[(.006,.005,.005)]*3+[(.020*st,.012*st,.008*st),(.075*st,.038*st,.019*st),(.058*st,.030*st,.016*st),(.018,.011,.008),(.10,.075,.06),(.60,.56,.53),(.66,.63,.60),(.56,.46,.43),(.50,.36,.32)];cc=np.array(col[k_]);sh=1-.55*sst(1.5,5.5,r_*math.sin(t)+.8)*(1 if k_>2 else .3);C.append(np.r_[cc*sh,.06 if r_<6.5 else .16])
        F_=[(k*ns+j,(k+1)*ns+(j+1)%ns,k*ns+(j+1)%ns) for k in range(len(rs)-1) for j in range(ns)]+[(k*ns+j,(k+1)*ns+j,(k+1)*ns+(j+1)%ns) for k in range(len(rs)-1) for j in range(ns)];V=np.array(V);n=V-ce;bag.add('head',V,F_,n/np.linalg.norm(n,axis=1,keepdims=True),C,hw(V))
        for qx,qz,qr in((-1.9*g_,2.3,1.25),(1.7*g_,-2.0,.55)):     # the sky mirrored in the cornea, on the same side in both eyes
            t=np.arange(10)*2*math.pi/10;L_=np.stack([np.r_[qx*g_,qx*g_+np.cos(t)*qr],np.zeros(11),np.r_[qz,qz+np.sin(t)*qr*1.15]],1);L_[:,1]=-np.sqrt(s.er**2-(L_[:,0]*.8)**2-L_[:,2]**2)-.62;n=np.stack([L_[:,0],L_[:,1],L_[:,2]],1);bag.add('head',ce+(L_+np.array([-g_*.35,0,0]))*sc,[(0,1+j,1+(j+1)%10) for j in range(10)],n/np.linalg.norm(n,axis=1,keepdims=True),(.80,.84,.90,.25),hw(ce+L_*sc))
        # lashes: two rows of tapered hairs on the upper lid, short ones below
        u=np.linspace(-.93,1.0,15 if s.f else 13);W_=15.1 if s.f else 14.4;VV,FF=[],[]
        def hair(p0,d1,L,wd):
            i=len(VV);b_=np.cross(d1,[0,1.,0]);b_=un(b_);p1=p0+d1*L*.55+np.array([0,0,.02*L]);p2=p0+d1*L+np.array([0,0,(.34 if s.f else .10)*L]);VV.extend([p0-b_*wd,p0+b_*wd,p1-b_*wd*.7,p1+b_*wd*.7,p2]);FF.extend([(i,i+1,i+3),(i,i+3,i+2),(i+2,i+3,i+4)])
        for k_,uu in enumerate(u):
            xx=s.eye[0]+uu*W_;zu=s.eye[2]+s.tilt*(xx-s.eye[0])-.5+(7.0 if s.f else 5.6)*(1-min(abs(uu+.06),1.2)**2.5);ww=s.eye[1]+math.sqrt(max((s.er+.9)**2-((xx-s.eye[0])*.8)**2-(zu-s.eye[2])**2,4));fan=uu*.75;hair(np.array([xx,ww,zu-.25]),un([fan,1.,.0]),(4.6+2.2*max(uu,0)) if s.f else 2.6+1.0*max(uu,0),.62 if s.f else .55)
        V=np.array(VV);V=s.C+np.stack([g_*V[:,0],-V[:,1],V[:,2]],1)*sc;n=np.tile([0,-.7,.7],(len(V),1));bag.add('head',V,FF,n,(.012,.009,.008,.6),hw(V))
        # brows: tapered hairs that follow the arch
        VV,FF=[],[];rr=np.random.default_rng(7)
        for i in range(105 if fm else 80):
            t=rr.uniform(0,1)**.9;v=rr.uniform(-1,1);xx,zz,hh=s.browc(t);ang=np.interp(t,[0,.25,.6,1],[1.15,.55,.08,-.35])-v*.35;L=rr.uniform(4.5,7.)*(1-.35*t);p=np.array([[xx,0,zz+v*hh*.8],[xx+math.cos(ang)*L*.5,0,zz+v*hh*.8+math.sin(ang)*L*.5],[xx+math.cos(ang-.25)*L,0,zz+v*hh*.6+math.sin(ang-.25)*L*.95]]);
            b_=np.array([-math.sin(ang),0,math.cos(ang)])*rr.uniform(.20,.32);k=len(VV);VV+=[p[0]-b_,p[0]+b_,p[1]-b_,p[1]+b_,p[2]];FF+=[(k,k+2,k+3),(k,k+3,k+1),(k+2,k+4,k+3)]
        V=np.array(VV);y=np.full(len(V),s.C[1]-.110*sc*1000*1.);X=np.stack([s.C[0]+g_*V[:,0]*sc,y,s.C[2]+V[:,2]*sc],1)
        for _ in range(26):X[:,1]+=np.clip(pev(F,X),-.01,.01)*.9
        n=grad(F,X,.0006);X=X+n*.00035;bag.add('head',X,FF,n,(.082,.058,.044,.7),hw(X))
def browc(s,t):
    """centre line and half height of the brow over t=0..1 (inner to outer end)"""
    if s.f:return 15.+32*t,np.interp(t,[0,.3,.65,1],[15.4,18.0,20.0,17.4]),np.interp(t,[0,.15,.6,1],[1.9,2.5,2.0,.6])
    return 13.5+35*t,np.interp(t,[0,.3,.68,1],[12.6,15.4,17.4,14.6]),np.interp(t,[0,.15,.6,1],[2.3,3.3,2.8,.9])
def brow(s,x,z):x0,_,_=s.browc(0.);x1,_,_=s.browc(1.);t=np.clip((x-x0)/(x1-x0),0,1);_,c,h=s.browc(t);return np.maximum(np.abs(z-c)-h,np.maximum(x0-x,x-x1))
Face.browc=browc;Face.brow=brow
def hairz(s,q):
    """height of the hair border for a point (|x|,w,z)"""
    x,w=q[:,0],q[:,1];fr=62-.0075*np.maximum(x-14,0)**2 if s.f else 60-.012*np.maximum(x-18,0)**2+0*x
    sd=np.interp(w,[-120,-78,-60,-40,-24,-10,2,10,18,26,40,52],[-62,-62,-60,-46,-22,14,16,8,-14,-12,26,40]) if not s.f else np.interp(w,[-120,-78,-60,-40,-24,-10,2,10,18,26,40,52],[-58,-58,-54,-40,-20,14,16,10,-8,2,30,40]);return np.where(w>52,np.maximum(fr,20),sd)
# ------------------------------------------------------------------ hair: a dark close mass, and over it tapered locks that follow a flow over the scalp.  Local millimetres (x signed, w forward, z up)
CS=np.array([0,-1.,25.])
class Scalp:
    def __init__(s,fc):
        s.fc=fc;s.nt,s.np_=91,181;t=np.linspace(0,math.pi,s.nt);p=np.linspace(-math.pi,math.pi,s.np_);T,Pp=np.meshgrid(t,p,indexing='ij');u=np.stack([np.sin(T)*np.sin(Pp),np.sin(T)*np.cos(Pp),np.cos(T)],-1).reshape(-1,3);r=np.full(len(u),95.)
        for _ in range(24):q=(CS+u*r[:,None]).astype(np.float32);q[:,0]=np.abs(q[:,0]);d=smin(fc.base(q),ell(q,(0,-1,29),(75.5,96.5,84)),12.);r=r-np.clip(d,-12,12)*.9
        s.R=r.reshape(s.nt,s.np_)
    def r(s,u):
        t=np.arccos(np.clip(u[...,2],-1,1))/math.pi*(s.nt-1);p=(np.arctan2(u[...,0],u[...,1])+math.pi)/(2*math.pi)*(s.np_-1);i=np.minimum(t.astype(int),s.nt-2);j=np.minimum(p.astype(int),s.np_-2);a,b=t-i,p-j;R=s.R;return (R[i,j]*(1-b)+R[i,j+1]*b)*(1-a)+(R[i+1,j]*(1-b)+R[i+1,j+1]*b)*a
    def at(s,x,h=0.):
        """points straight over/under x (…,3) at height h over the scalp"""
        v=x-CS;u=v/np.linalg.norm(v,axis=-1,keepdims=True);return CS+u*(s.r(u)+h)[...,None]
    def nor(s,x):
        v=(x-CS)/np.array([75.5,96.5,84])**2;return v/np.linalg.norm(v,axis=-1,keepdims=True)
class Locks:
    def __init__(s,rng):s.P,s.F,s.N,s.T,s.R,s.n,s.g=[],[],[],[],[],0,rng
    def add(s,c,nr,w,tk=1.3,tone=1.,strips=4,tip=2.4,root=.5,twist=0.,ring=None,curl=.30):
        """ribbon along c (k,3) with surface normals nr; w half width; dome over the width; w tapers to a point"""
        g=s.g;k=len(c);tg=np.gradient(c,axis=0);tg/=np.maximum(np.linalg.norm(tg,axis=1,keepdims=True),1e-9);nr=nr-(nr*tg).sum(1,keepdims=True)*tg;nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-9);lt=np.cross(tg,nr)
        if twist:a=np.linspace(0,twist,k)[:,None];nr,lt=nr*np.cos(a)+lt*np.sin(a),lt*np.cos(a)-nr*np.sin(a)
        m=strips+1;V=np.linspace(-1,1,m);prof=1-1.75*V*V+g.uniform(-.10,.10,m);jit=g.uniform(-.13,.13,m);sh=(1-.30*np.abs(V)**3)*g.uniform(.80,1.20,m)*tone;t=np.linspace(0,1,k);wd=w*np.minimum(root*.45+(1-root*.45)*sst(0,.32,t),1)*np.maximum(1-t**tip,.02)
        P=c[:,None]+lt[:,None]*(V[None,:,None]*wd[:,None,None])+nr[:,None]*(prof[None,:,None]*(tk*(1-.45*t))[:,None,None])
        N=nr[:,None]+lt[:,None]*(V[None,:,None]*curl+jit[None,:,None]*(1-.5*t)[:,None,None]);T=sh[None]*(.70+.36*sst(0,.40,t)-.08*sst(.7,1,t))[:,None]
        if ring is not None:T=T*(1+ring[:,None])
        i=s.n+np.arange(k*m).reshape(k,m);a,b,c_,d=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel();F=np.concatenate([np.stack([a,b,c_],1),np.stack([a,c_,d],1)]);P=P.reshape(-1,3);x=P[F[0]-s.n]
        N=N.reshape(-1,3);f0=np.cross(P[F[:,1]-s.n]-P[F[:,0]-s.n],P[F[:,2]-s.n]-P[F[:,0]-s.n]);F=F[:,[0,2,1]] if (f0*N[F[:,0]-s.n]).sum()<0 else F
        s.P.append(P);s.N.append(N);s.T.append(T.ravel());s.F.append(F);s.n+=k*m
    def out(s):N=np.concatenate(s.N);return np.concatenate(s.P),np.concatenate(s.F),N/np.linalg.norm(N,axis=1,keepdims=True),np.concatenate(s.T)
def vol(fc,x,helm=False):
    """thickness of the hair mass over the scalp (mm) at points x"""
    q=np.stack([np.abs(x[...,0]),x[...,1],x[...,2]],-1);sh=q.shape[:-1];q=q.reshape(-1,3);o=q[:,2]-hairz(fc,q);top=sst(35,85,q[:,2])
    if fc.f:v=5.0+7.5*top*sst(-95,-20,q[:,1])+2.0*top
    else:v=np.interp(q[:,2],[-60,-20,20,50,80,110],[2.6,4.5,8.0,13.0,19.0,21.5])+4.5*top*sst(20,75,q[:,1])
    if helm:v=np.minimum(v,3.0)
    if fc.f:v=v-17*sst(33,24,np.linalg.norm((q-np.array([80,-4,-6.]))*np.array([1,1.05,.9]),axis=1))
    return (v*sst(-4,16 if not fc.f else 12,o)+.4).reshape(sh)
def root_grid(sc,n,rng,cond,relax=True):
    """about n evenly spread roots over the scalp"""
    m=n*14;i=np.arange(m)+.5;ph=math.pi*(1+5**.5)*i;z=1-2*i/m;u=np.stack([np.sqrt(1-z*z)*np.cos(ph),np.sqrt(1-z*z)*np.sin(ph),z],1);x=CS+u*sc.r(u)[:,None];x=x[cond(x)];x=x[rng.permutation(len(x))]
    keep=[];d=math.sqrt(1.)
    ar=len(x)/m*4*math.pi*88**2;dmin=.74*math.sqrt(ar/n)
    for p in x:
        if not keep or np.min(np.linalg.norm(np.array(keep)-p,axis=1))>dmin:keep.append(p)
    return np.array(keep)
def b_hair(K,bag):
    fc=Face(K);sc=Scalp(fc);H=np.array([.0300,.0200,.0150]) if K.m else np.array([.060,.0350,.0235])
    for part,helm in(('hair',False),('hair_helmet',True)):
        g=np.random.default_rng(11 if K.m else 12);L=Locks(g);tie=np.array([0,-100.,(22. if not helm else -30.)]);hz=lambda x:hairz(fc,np.stack([np.abs(x[...,0]),x[...,1],x[...,2]],-1).reshape(-1,3)).reshape(x.shape[:-1])
        rim=lambda w:np.interp(w,[-110,-80,-45,-15,15,45,75,110],[-18,-14,6,30,34,40,46,50])     # lower edge of the helmet
        # the mass: a cap that ends on the hair border
        nt,npn=(22,66) if K.m else (22,48);T_=np.linspace(0,1,nt);cap=[]
        for j in range(npn):
            a=2*math.pi*j/npn;ts=np.linspace(0,math.pi*.86,150);u=np.stack([np.sin(ts)*math.sin(a),np.sin(ts)*math.cos(a),np.cos(ts)],1);x=CS+u*sc.r(u)[:,None];ok=x[:,2]>hz(x)-1.5;e=np.argmax(~ok) if (~ok).any() else 149;tt=np.linspace(0,ts[max(e-1,1)],nt);u=np.stack([np.sin(tt)*math.sin(a),np.sin(tt)*math.cos(a),np.cos(tt)],1);x=CS+u*sc.r(u)[:,None];cap.append(sc.at(x,vol(fc,x,helm)*(.88 if K.m else .92)))
        P=np.array(cap).reshape(-1,3);i=np.arange(npn*nt).reshape(npn,nt);a,b,c,d=i[:,:-1].ravel(),np.roll(i,-1,0)[:,:-1].ravel(),np.roll(i,-1,0)[:,1:].ravel(),i[:,1:].ravel();F=np.concatenate([np.stack([a,c,b],1),np.stack([a,d,c],1)]);Fk=F
        if helm:Fk=F[(P[F].mean(1)[:,2]<rim(P[F].mean(1)[:,1])+26)]
        N=vnormals(P,F);N=N*np.sign((N*(P-CS)).sum(1,keepdims=True));Cp=np.c_[H*.62*np.ones((len(P),1)),np.full(len(P),.7)];mass=(P,Fk,N,Cp)
        def path(r,L_,flow,h0,h1,lift,k=7,drop=0.,end=None):
            """walk over the scalp from r"""
            x=np.array(r,float);o=[];st=L_/(k-1);pos=x.copy();fr=None
            for i in range(k):
                t=i/(k-1);b=sc.at(pos);v=float(vol(fc,b[None],helm)[0]);h=v+h0+(h1-h0)*t-(2.4 if K.m else 2.2)*(1-float(sst(0,.24,t)))*(not helm)+lift*.7*math.sin(math.pi*min(t*1.1,1))*float(sst(0,.3,t));o.append(sc.at(b,h));d=flow(b,t);n=sc.nor(b);d=d-n*(d@n);d=un(d);pos=b+d*st
            return np.array(o)
        ring=lambda c:.20*np.exp(-((np.degrees(np.arccos(np.clip(((c-CS)/np.linalg.norm(c-CS,axis=1,keepdims=True))@un([.25,.25,1.]),-1,1)))-44)/9)**2)
        if K.m:
            cr=np.array([-10.,-58.,96.])
            def flow(b,t):
                d=un(b-cr);f=float(sst(-35,45,b[1])*sst(35,75,b[2]+25*max(b[1]-70,0)/30));sw=np.array([.34,1.,-.15]);d=d*(1-f)+un(sw)*f
                if b[1]>62:d=d+np.array([.20,.0,-1.0])*float(sst(62,88,b[1]))*1.6
                return d+np.array([0,0,-.35])
            layers=[(95,1.0,-.6,.5,.2,9.0,.80),(140,1.1,.4,1.5,.8,7.4,1.02),(70,1.2,1.4,2.8,1.8,6.6,1.18)]
            for li,(n,ls,h0,h1,li_,w,tn) in enumerate(layers):
                n=int(n*(.75 if helm else 1))
                R=root_grid(sc,n,g,lambda x:(x[:,2]>hz(x)+(2 if li==0 else 6))&((li<2)|(x[:,2]>70)))
                if li:R=np.concatenate([R]+[sc.at(cr+np.array([math.cos(q_+li)*d_,math.sin(q_+li)*d_*.8,2.]))[None] for d_,k_ in((3.,5),(9.,9)) for q_ in np.arange(k_)*2*math.pi/k_])      # the whorl
                for r in R[np.argsort(np.linalg.norm(R-cr,axis=1))[::-1]]:
                    top=float(sst(30,75,r[2]));L_=(17+45*top)*ls*g.uniform(.8,1.2)
                    nape=r[2]<18 and r[1]<8
                    if nape:L_*=1.35
                    c=path(r,L_,flow,h0,h1+g.uniform(-.6,1.8)*(.4+top),li_*g.uniform(.3,1.3)*(.4+.6*top)*(0 if helm else 1),k=5 if top<.3 else 6)
                    e=c[-1]
                    if e[1]>60 and e[2]<27:continue
                    if helm and c[:,2].min()>rim(c[:,1]).min()+4:continue
                    L.add(c,sc.nor(c),w*g.uniform(.75,1.2)*(.74+.26*top)*(.80 if nape else 1),(.5 if nape else .9)+.5*top,tn*g.uniform(.80,1.20),strips=3 if li==0 or nape else 4,tip=2.6 if top>.3 else 3.2,ring=ring(c))
            # the fringe: longer locks from the front, swept to his left, ends free
            for i in range(17):
                t=(i+g.uniform(-.3,.3))/16;x0=-40+80*t;r=sc.at(np.array([x0*.80,70-.010*x0*x0,88.]));ln=(46+9*math.sin(t*9+1))*g.uniform(.88,1.1)
                fl=lambda b,t_,x0=x0:np.array([.30+.012*x0,1.,-.2])*(1-sst(76,92,b[1]))+np.array([.34+.010*x0,.0,-1.])*(.25+t_)
                c=path(r,ln,fl,.8,3.2+g.uniform(0,2.2) if not helm else 1.4,0 if helm else 3.0,k=8)
                if c[-1][2]<25:c=c[:max(4,int((c[:,2]>25).sum()))]
                L.add(c,sc.nor(c),g.uniform(5.0,7.6),1.5,g.uniform(.90,1.22),strips=6,tip=2.2,ring=ring(c))
        else:
            prt=8.
            def flow(b,t):
                d=un(tie-b);a=un(np.array([np.sign(b[0]-prt)*1.,.1,-.2]));f=float(sst(-10,70,b[1])*sst(30,70,b[2]))*.55*(1-t);return d*(1-f)+a*f
            for li,(n,h0,h1,w,tn) in enumerate([(50 if helm else 66,-.8,0,7.4,.85),(60 if helm else 100,.3,.9,5.8,1.05)]+([] if helm else [(48,1.5,1.2,5.6,1.0)])):
                R=root_grid(sc,n,g,lambda x:(x[:,2]>hz(x)+1.5)&((li<2)|((x[:,1]>25)&(x[:,2]>70))))
                for r in R:
                    ds=np.linalg.norm(tie-r);L_=min(ds*.98,78 if li else 62)*g.uniform(.85,1.1)
                    if ds<16:continue
                    c=path(r,L_,flow,h0,h1,.5*g.uniform(0,1.),k=6)
                    if helm and c[:,2].min()>rim(c[:,1]).min()+4:continue
                    if ((np.abs(c[:,0])>58)&(np.hypot(c[:,1]+3,c[:,2]+5)<(30 if not helm else 27))).any():continue
                    L.add(c,sc.nor(c),w*1.30*g.uniform(.75,1.15)*float(np.interp(ds,[15,50],[.55,1.])),.75,tn*g.uniform(.82,1.18),strips=4,root=.55,tip=4,ring=ring(c)*1.1)
            if not helm:      # combed away from the parting
                for sg in(1,-1):
                    for i in range(15):
                        r=sc.at(np.array([prt+sg*(1.2+g.uniform(0,2.)),76-8.*i+g.uniform(-2,2),90.]));c=path(r,58*g.uniform(.85,1.1),lambda b,t,sg=sg:np.array([sg*1.,-.35-.9*t,-.25]) if b[2]>30 else un(tie-b),.6,1.1,.6,k=7);L.add(c,sc.nor(c),g.uniform(6.5,8.5),.8,g.uniform(.85,1.18),strips=4,root=.8,tip=4,ring=ring(c))
            # strands that fall in front of the ears, light fringe
            for sg in(1,-1):
                for i in range(7):
                    r=sc.at(np.array([prt+sg*(5+3.4*i),78-1.5*i,80.]));end=np.array([sg*(61.5+.8*i),55-2.3*i,-52+g.uniform(-13,9)-1.5*i]);m1=sc.at(np.array([prt*.5+sg*(24+2.5*i),86-3.5*i,52.]),7);m2=sc.at(np.array([sg*(50+2.*i),66-5*i,20.]),6);m3=sc.at(np.array([sg*(61+1.4*i),56-4.2*i,-14.]),6.5)
                    pts=[sc.at(r,float(vol(fc,r[None],helm)[0])-2.6),m1,m2,m3,end]
                    if helm:pts=[sc.at(np.array([sg*(46+2*i),68-5*i,44.]),2.5),m2,m3,end]
                    c=spline(pts,11);L.add(c,sc.nor(c),g.uniform(3.6,5.4),1.0,g.uniform(.90,1.25),strips=4,tip=2.2,ring=ring(c)*.6)
                for i in range(6):
                    u0=[.0,.7,1.5,3.1,3.8,4.7][i];x0=prt+sg*(3+5.6*u0);r=sc.at(np.array([x0,80,78.]));c=spline([sc.at(r,float(vol(fc,r[None],helm)[0])-2.6),sc.at(np.array([x0*1.15+sg*2,92,56.]),6.5),sc.at(np.array([x0*1.3+sg*(4+i),92,36.]),4.5),sc.at(np.array([prt+sg*(20+17*(i>2)+1.2*i),90,21.-(i%3)*3.5+g.uniform(-2,2)]),2.8)],9);L.add(c,sc.nor(c),g.uniform(2.2,3.6),.7,g.uniform(.95,1.25),strips=3,tip=2.,ring=ring(c)*.5)
            # pony tail
            S0=tie+np.array([0,6.,0]);lb=235. if not helm else 175.
            for i in range(26 if helm else 38):
                a=2*math.pi*i*.618;q=math.sqrt((i+.5)/(26 if helm else 38));ox,oz=math.cos(a)*q,math.sin(a)*q;ln=lb*g.uniform(.78,1.04)*(1-.10*q);wv=g.uniform(-4,4)
                p=[S0+np.array([ox*6,2,oz*6]),S0+np.array([ox*8,-10,oz*8+1]),S0+np.array([ox*17,-26-6*oz*-1*0+oz*9,oz*13-6 if not helm else oz*10-10]),S0+np.array([ox*22+wv*.3,-34+oz*13,-ln*.32+oz*6]),S0+np.array([ox*23+wv,-33+oz*15,-ln*.62]),S0+np.array([ox*15+wv*1.6,-24+oz*10,-ln*.86]),S0+np.array([ox*5+wv*1.9,-20+oz*5,-ln])]
                c=spline(p,11);n=np.stack([np.full(11,ox),np.full(11,-.25),np.full(11,.0)],1)+np.array([0,oz,0])*1.;n[:3]+=np.array([0,0,oz])*1.;n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6)
                if q<.5 and i%2:continue
                L.add(c,n,g.uniform(6.5,9.5),1.4,g.uniform(.72,1.0)*(.55+.55*q),strips=4,tip=3.0,root=.55,twist=g.uniform(-.5,.5),curl=.7)
        P,F,N,T=L.out();wh=lambda X:np.stack([fc.C[0]+X[:,0]*fc.sc,fc.C[1]-X[:,1]*fc.sc,fc.C[2]+X[:,2]*fc.sc],1);nh=lambda N:np.stack([N[:,0],-N[:,1],N[:,2]],1)
        F=F[:,[0,2,1]];hw=rigid('head');bag.add(part,wh(mass[0]),mass[1][:,[0,2,1]],nh(mass[2]),mass[3],hw(mass[0]))
        W=wh(P);from mathutils.bvhtree import BVHTree;ao=occlude(W,nh(N),[BVHTree.FromPolygons(W.tolist(),F.tolist()),BVHTree.FromPolygons(wh(mass[0]).tolist(),mass[1].tolist())],.014,10);T=T*(.50+.56*ao);w_=np.clip(T-1,0,2)[:,None];C=np.c_[H*T[:,None]*(1+w_*np.array([.25,.10,.0])),np.clip(.50+.06*(1-T),.42,.62)];bag.add(part,W,F,nh(N),C,hw(W))
        if not K.m:   # the hair tie
            S0=tie+np.array([0,-3.,0]);t=np.linspace(0,2*math.pi,29);R_=13.5;c=np.stack([np.cos(t)*R_,np.zeros(29),np.sin(t)*R_*.95],1)+S0;Pt,Ft=tube(np.c_[c],5.0+1.1*np.cos(t*9),8,False);n=vnormals(Pt,Ft);bag.add(part,wh(Pt),Ft[:,[0,2,1]],nh(n),np.c_[np.tile(lin('6d3f8f'),(len(Pt),1))*(1+.22*np.cos(np.repeat(t,8)*18))[:,None],np.full(len(Pt),.7)],hw(Pt))
# ------------------------------------------------------------------ the body under the clothes: drapes and hides, not written itself
class Body:
    def __init__(s,K):
        s.K=K;m=K.m;f=1. if m else .97
        rows=[(.905,.085,.060,.010),(.935,.120,.080,.010),(.98,.155,.098,.012),(1.03,.166,.106,.012),(1.10,.156,.100,.010),(1.17,.141,.091,.003),(1.22,.137,.088,.0),(1.30,.147,.097,.0),(1.38,.157,.107,.002),(1.44,.158,.106,.006),(1.50,.146,.092,.012),(1.55,.112,.072,.016),(1.59,.070,.058,.018),(1.64,.054,.054,.018)] if m else \
             [(.850,.085,.060,.010),(.885,.120,.080,.010),(.93,.157,.100,.012),(.975,.166,.108,.014),(1.04,.152,.099,.012),(1.10,.127,.084,.004),(1.14,.118,.079,.0),(1.22,.128,.085,.0),(1.29,.136,.090,.0),(1.35,.136,.087,.006),(1.41,.120,.074,.012),(1.455,.090,.060,.015),(1.495,.056,.050,.018),(1.54,.044,.044,.018)]
        s.tor=Loft([(z,a,b,Y0+c) for z,a,b,c in rows],.018);s.a=f if m else .84
    def torso(s,P):
        K=s.K;J=K.J;m=K.m;q=np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],1).astype(np.float32);k=K.k;d=s.tor(P)
        if m:d=smin(d,ell(q,(.068,Y0-.072,1.425),(.066,.034,.052)),.03);d=smin(d,ell(q,(.075,Y0+.072,1.42),(.060,.036,.085)),.04)
        else:d=smin(d,ell(q,(.064,Y0-.070,1.290),(.050,.040,.050)),.035);d=smin(d,ell(q,(.065,Y0+.058,1.34),(.050,.032,.075)),.04)
        d=smin(d,ell(q,(.070*k,Y0+.060,K.ZH-.028),(.076*k,.062*k,.086*k)),.03)
        d=smin(d,limb(q,A(0,Y0+.024,J['neck'][2]-.052),J['shoulderL']+A(-.014,.006,-.036),[0,.55,1],[.054*k,.042*k,.037*k] if m else [.044,.035,.032]),.035);return d
    def legs(s,P,n=None):
        K=s.K;J=K.J;m=K.m;d=None
        for o,g in SIDE:
            if n and o!=n:continue
            h,q,a=J['hip'+o],J['knee'+o],J['ankle'+o];bk=A(0,1,0);e=limb(P,h,q,[0,.2,.5,.8,1],[.0870,.0825,.0705,.0600,.0560] if m else [.0840,.0780,.0665,.0555,.0515],off=[.004,-.002,-.006,-.004,-.002],od=bk);e=smin(e,limb(P,q,a,[0,.12,.3,.5,.75,1],[.0560,.054,.0570,.050,.0385,.0365] if m else [.0515,.0495,.0525,.0455,.0345,.0325],off=[-.002,.002,.013,.010,.004,.004],od=bk),.02);d=e if d is None else smin(d,e,.012)
        return d
    def arm(s,P,n):
        K=s.K;J=K.J;S,E,R=J['shoulder'+n],J['elbow'+n],J['wrist'+n];a=s.a;d=limb(P,S+A(0,0,-.024*s.K.k),E,[0,.2,.5,.8,1],np.array([.036,.0455,.0455,.040,.0375])*a);return smin(d,limb(P,E,R,[0,.25,.6,1],np.array([.0385,.041,.034,.0265])*a,flat=(K.N[n],1.10)),.02)
    def arms(s,P):return np.minimum(s.arm(P,'L'),s.arm(P,'R'))
    def low(s,P):return smin(s.torso(P),s.legs(P),.035)
    def __call__(s,P):return smin(s.low(P),s.arms(P),.035)
# ------------------------------------------------------------------ cloth
def newton(f,P,n=3,mx=.004):
    for _ in range(n):P=P-grad(f,P,.0015)*np.clip(pev(f,P),-mx,mx)[:,None]
    return P
def shell(f,lo,hi,h,cuts=(),relax=6):
    """one-layer cloth mesh (quads) on f=0, kept where every cut function is <0, its border drawn onto the cut line"""
    P,Q=mesh_sdf(f,lo,hi,h);P=newton(f,P,2)
    for _ in range(relax):P=lap(P,tri(Q),1,.5)
    P=newton(f,P,2)
    for c in cuts:
        v=pev(c,P);g=np.stack([pev(c,P+A(*d)*.002)-pev(c,P-A(*d)*.002) for d in((1,0,0),(0,1,0),(0,0,1))],1)/.004;N=grad(f,P,.0015);g-=N*(g*N).sum(1,keepdims=True);gl=np.maximum((g*g).sum(1),.05);kp=(v[Q]<.45*h).all(1);Q=Q[kp];b=np.zeros(len(P),bool)
        e=np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1);u,ct=np.unique(e,axis=0,return_counts=True);b[u[ct==1]]=True;b&=np.abs(v)<3.2*h;P[b]-=(g*(v/gl)[:,None])[b]
        for _ in range(4):   # even out along the border
            q=P.copy();s_=u[(ct==1)];s_=s_[b[s_].all(1)];a=np.zeros_like(P);n=np.zeros(len(P));np.add.at(a,s_[:,0],P[s_[:,1]]);np.add.at(a,s_[:,1],P[s_[:,0]]);np.add.at(n,s_.ravel(),1);m=n==2;q[m]=.5*P[m]+.5*a[m]/2;P=q;v2=pev(c,P);P[b]-=(g*(v2/gl)[:,None])[b]
    u,i=np.unique(Q,return_inverse=True);return P[u],i.reshape(-1,4)
def comps(P,Q):
    """keep the largest connected piece"""
    F=tri(Q);l=np.arange(len(P));e=edges(F)
    while True:
        m=np.minimum(l[e[:,0]],l[e[:,1]]);o=l.copy();np.minimum.at(l,e[:,0],m);np.minimum.at(l,e[:,1],m);l=l[l]
        if (o==l).all():break
    c=np.bincount(l).argmax();Q=Q[l[Q[:,0]]==c];u,i=np.unique(Q,return_inverse=True);return P[u],i.reshape(-1,Q.shape[1])
class Grid:
    """a field sampled once on a grid, with its gradient: quick collisions"""
    def __init__(s,f,lo,hi,h=.006):
        s.lo,s.h=np.array(lo,float),h;n=np.ceil((np.array(hi)-s.lo)/h).astype(int)+1;g=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3);s.n=n;d=pev(f,s.lo+g*h).reshape(n);s.D=np.stack([d]+list(np.gradient(d,h)),-1).reshape(-1,4)
    def __call__(s,P):
        q=np.clip((P-s.lo)/s.h,0,s.n-1.001);i=q.astype(int);t=q-i;st=np.array([s.n[1]*s.n[2],s.n[2],1]);b=i@st;o=0
        for a in(0,1):
            for c in(0,1):
                for e in(0,1):o=o+s.D[b+a*st[0]+c*st[1]+e]*((t[:,0] if a else 1-t[:,0])*(t[:,1] if c else 1-t[:,1])*(t[:,2] if e else 1-t[:,2]))[:,None]
        return o[:,0],o[:,1:]/np.maximum(np.linalg.norm(o[:,1:],axis=1,keepdims=True),1e-9)
def drape(P,Q,rest,pin,coll,steps=60,it=30,bend=.25,shear=.45,grav=.02,goal=.035,thk=.0035,fric=.5,push=None,lim=None,seed=1,wrinkle=(1,(.15,.15,.06),.003)):
    """hang the cloth: position based, edge lengths from the rest shape, held outside the field coll; pin 0..1; push(P)->P extra limits"""
    n=len(P);X=np.asarray(P,float).copy();e=np.unique(np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);dg=np.concatenate([Q[:,[0,2]],Q[:,[1,3]]])
    nb=[{} for _ in range(n)];ed={}      # opposite neighbours: across each vertex of valence 4
    for k,q in enumerate(Q.tolist()):
        for i in range(4):ed.setdefault((min(q[i],q[(i+1)%4]),max(q[i],q[(i+1)%4])),[]).append(k)
    vq=[[] for _ in range(n)];vn=[[] for _ in range(n)]
    for k,q in enumerate(Q.tolist()):
        for i in range(4):vq[q[i]].append((q[(i-1)%4],q[(i+1)%4]))
    for a,b in e.tolist():vn[a].append(b);vn[b].append(a)
    bd=[]
    for v in range(n):
        N=vn[v]
        if len(N)==4 and len(vq[v])==4:
            adj={frozenset(p) for p in vq[v]};a=N[0];o=[b for b in N[1:] if frozenset((a,b)) not in adj]
            if len(o)==1:bd.append((a,o[0]));r=[b for b in N[1:] if b!=o[0]];bd.append((r[0],r[1]))
        elif len(N)==3 and len(vq[v])==2:
            adj=[frozenset(p) for p in vq[v]];c=adj[0]&adj[1];r=[b for b in N if b not in c]
            if len(r)==2:bd.append((r[0],r[1]))
    bd=np.array(bd);nx={}
    for a,b in bd.tolist():nx.setdefault(a,[]).append(b);nx.setdefault(b,[]).append(a)
    X0=np.asarray(P,float);b4=[]
    for a,b in bd.tolist():       # and twice as far, for folds of some width
        for u,v in((a,b),(b,a)):
            c=[q for q in nx.get(v,()) if q!=u and np.dot(X0[q]-X0[v],X0[v]-X0[u])>.8*np.linalg.norm(X0[q]-X0[v])*np.linalg.norm(X0[v]-X0[u])]
            if c and u<c[0]:b4.append((u,c[0]))
    b4=np.array(b4);C=np.concatenate([e,dg,bd,b4]);S=np.concatenate([np.ones(len(e)),np.full(len(dg),shear),np.full(len(bd),bend),np.full(len(b4),bend*.6)]);L=np.linalg.norm(rest[C[:,0]]-rest[C[:,1]],axis=1);w=1-np.clip(pin,0,1);wa,wb=w[C[:,0]],w[C[:,1]];ws=np.maximum(wa+wb,1e-6);ii=np.concatenate([C[:,0],C[:,1]])
    cnt=np.maximum(np.bincount(ii,np.concatenate([S,S]),n),1e-6);V=np.zeros_like(X);X=X+vnormals(X,tri(Q))*(np.random.default_rng(seed).normal(size=(n,1))*.0002+(Noise(wrinkle[0],wrinkle[1])(X.astype('f4'))*wrinkle[2])[:,None])*w[:,None];dt=1/60;T0=np.asarray(P,float);N0=vnormals(T0,tri(Q))*(lim[2] if lim else 1)
    for s_ in range(steps):
        O=X.copy();V*=.80;X=X+(V*dt+np.array([0,0,-9.81*grav*dt*dt]))*w[:,None]
        for k in range(it):
            d=X[C[:,1]]-X[C[:,0]];l=np.maximum(np.linalg.norm(d,axis=1),1e-9);g=(S*(l-L)/l/ws)[:,None]*d;dl=np.concatenate([g*wa[:,None],-g*wb[:,None]]);X=X+np.stack([np.bincount(ii,dl[:,j],n) for j in range(3)],1)/cnt[:,None]*1.55
            if k%4==3 or k==it-1:
                sd,sn=coll(X);h=np.clip(thk-sd,0,.03);m=h>0;X[m]+=(sn*h[:,None]*np.minimum(1,w*4)[:,None])[m]
                if k==it-1:t=(X-O)[m];t-=sn[m]*(t*sn[m]).sum(1,keepdims=True);X[m]-=t*fric
                if lim is not None:dn=((X-T0)*N0).sum(1);dl=np.where(dn<0,lim[0]*np.tanh(dn/lim[0]),lim[1]*np.tanh(dn/lim[1]));X=X+N0*(dl-dn)[:,None]
                if lim is not None:dv=X-T0;dl=np.maximum(np.linalg.norm(dv,axis=1),1e-9);X=T0+dv*(.016*np.tanh(dl/.016)/dl)[:,None]     # cloth does not creep along the limb
                if push is not None:X=push(X)
        X=X+(T0-X)*np.maximum(np.clip(pin,0,1)*.35,goal)[:,None]
        V=(X-O)/dt;vm=np.linalg.norm(V,axis=1,keepdims=True);V*=np.minimum(1,1.2/np.maximum(vm,1e-9))
    print('    drape',n,'moved',round(float(np.linalg.norm(X-T0,axis=1).mean())*1000,1),'mm, still',round(float(vm.mean())*1000,1),'mm/s',round(time.time()-t0,1),flush=True);return X
def subdiv(P,Q,V=()):
    """one step of Catmull-Clark on quads (borders kept), attributes with it"""
    X=np.concatenate([P]+[v.reshape(len(P),-1) for v in V],1);n=len(P);e=np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1);u,i,ct=np.unique(e,axis=0,return_inverse=True,return_counts=True);i=i.ravel().reshape(4,-1).T;fc=X[Q].mean(1);em=X[u].mean(1);ef=np.zeros_like(em)
    for j in range(4):np.add.at(ef,i[:,j],fc)
    en=np.where((ct==2)[:,None],(em+ef/2)/2,em);val=np.bincount(u.ravel(),minlength=n);bv=np.zeros(n,bool);bv[u[ct==1]]=True;S=np.zeros_like(X);nf=np.bincount(Q.ravel(),minlength=n)
    for j in range(4):np.add.at(S,Q[:,j],fc)
    R=np.zeros_like(X);np.add.at(R,u[:,0],em);np.add.at(R,u[:,1],em);v=np.maximum(val,1)[:,None];nv=(S/np.maximum(nf,1)[:,None]+2*R/v+(v-3)*X)/v;be=u[ct==1];B=np.zeros_like(X);np.add.at(B,be[:,0],X[be[:,1]]);np.add.at(B,be[:,1],X[be[:,0]]);nv=np.where(bv[:,None],.75*X+.125*B,nv)
    Y=np.concatenate([nv,en,fc]);a=n+i;c=n+len(u)+np.arange(len(Q));F=np.concatenate([np.stack([Q[:,j],a[:,j],c,a[:,(j-1)%4]],1) for j in range(4)]);o=[];k=3
    for w in V:d=int(np.prod(w.shape[1:]) or 1);o.append(Y[:,k:k+d].reshape((-1,)+w.shape[1:]));k+=d
    return Y[:,:3],F,o
def armq(K,Q,n):
    """sleeve coordinates: along, round from the inside of the elbow (metres)"""
    J=K.J;s=slv(K,Q,n);b=(Q-J['elbow'+n])@K.F[n];ax=np.where((b>0)[:,None],J['elbow'+n]+np.maximum(b,0)[:,None]*K.F[n],J['shoulder'+n]+np.clip((Q-J['shoulder'+n])@K.U[n],0,K.UA)[:,None]*K.U[n]);r=Q-ax;return s,np.arctan2(r@K.N[n],r@K.T[n])*.055
def crease(u,v,L,per=0.):
    """folds as drawn lines on the cloth: L rows of (u0,v0,u1,v1,height,width,bow); a round ridge with a tighter valley along one side, fading at both ends.  per: u is a closed loop of this length.  returns height, valley 0..1"""
    h=np.zeros(len(u));w_=np.zeros(len(u))
    for u0,v0,u1,v1,a,w,bow in L:
        d=np.array([u1-u0,v1-v0]);l=np.hypot(*d);d=d/l;du=u-u0
        if per:du=(du-d[0]*l/2+per/2)%per-per/2+d[0]*l/2
        t=(du*d[0]+(v-v0)*d[1])/l;e=-du*d[1]+(v-v0)*d[0]-bow*(1-(2*t-1)**2);e=np.sign(a)*e;a=abs(a);en=sst(-.10,.32,t)*sst(1.12,.55,t);ww=w*(.75+.5*np.clip(t,0,1));r=np.exp(-(e/ww)**2);g=np.exp(-((e-1.45*ww)/(.62*ww))**2);h=h+a*en*(r-.62*g);w_=np.maximum(w_,en*g*min(1,a/.0055))
    return h,w_
def folds(K,Q,kind,zh=0,cu=0):
    """the folds of a garment over its plain shape: height (m) and depth of valley 0..1, functions of where a point lies on the pattern"""
    Q=np.asarray(Q,float);h=np.zeros(len(Q));v=np.zeros(len(Q));m=K.m;J=K.J;R=np.random.default_rng(17 if m else 23);j=lambda a:R.uniform(-a,a)
    def put(m_,c):
        nonlocal h,v
        h=h+m_*c[0];v=np.maximum(v,m_*c[1])
    if kind=='top':
        arm=armpart(K,Q);tr=(arm==0)*1.;x,y,z=Q[:,0],Q[:,1]-Y0,Q[:,2];A_=.0066 if m else .0074;W_=.0098 if m else .0118;E_=K.UA
        for n,g in SIDE:
            s,rr=armq(K,Q,n);on=(arm==g)*1.*sst(cu-.010,cu-.030,s);L=[]
            for k,(ds,sl,ln) in enumerate(((-.030,-.050,.075),(-.004,-.012,.090),(.022,.030,.080))):           # fan from the hollow of the elbow, both ways round
                for q in(1,-1):L.append((q*-.012+j(.006),E_+ds+j(.004),q*ln,E_+ds+sl+j(.012)+.008*q,A_*(1.05-.15*k)*(1 if sl<0 else -1)*(q),W_,.006*q))
            for k in range(5):c=(-.13+.066*k+j(.02));q=1 if k%2 else -1;L.append((c-.05*q,cu-.030-.017*k+j(.004),c+.055*q,cu-.040-.017*k+j(.008),A_*(.95-.10*k)*q,W_*.92,.004*q))      # pushed together over the cuff
            L+=[(-.075,.045,.035,E_-.095+j(.02),A_*.62,W_*1.35,.010),(.060,.075,.135,E_-.060,-A_*.60,W_*1.3,-.008),(-.10,E_+.055,-.02,E_+.135+j(.01),A_*.55,W_*1.25,.006),(.055,E_+.060,.125,E_+.125,-A_*.50,W_*1.25,.0)]
            put(on,crease(rr,s,L,.055*2*math.pi));a=(x-(J['shoulder'+n][0]-g*.020))*-g;b=z-(J['shoulder'+n][2]-.100)
            for back in(0,1):
                f_=.55 if back else .8;L=[(.012,-.010,.105+j(.012),.050+j(.01),A_*f_*.9,W_*1.3,.010),(.014,-.032,.120+j(.012),-.030+j(.01),A_*f_,W_*1.4,.006),(.010,-.052,.080,-.120+j(.015),A_*f_*.9,W_*1.3,-.006)]
                put(tr*(x*g>0)*((y>0)==back)*sst(.0,.02,np.abs(y)),crease(a,b,L))
        w=np.arctan2(x,-y)*.150;op=sst(.052,.085,np.abs(x)) if m else 1.;op=np.where(y<0,op,1.);per=.150*2*math.pi;L=[];u=-.46
        while u<.46:c=j(.014);L.append((u,zh+.010,u+c+(.012 if u>0 else -.012),zh+.058+R.uniform(0,.045),A_*R.uniform(.7,1.05)*R.choice([1,-1]),W_*R.uniform(.8,1.1),j(.004)));u+=R.uniform(.036,.060)      # gathered into the rib
        for q in(1,-1):   # slack hanging from the sides over belly and small of the back
            L+=[(q*.235,zh+.150+j(.01),q*.105,zh+.098+j(.008),-q*A_*1.05,W_*1.25,-.010*q),(q*.225,zh+.205+j(.01),q*.120,zh+.165+j(.01),-q*A_*.8,W_*1.2,-.008*q),(q*.245,zh+.150+j(.01),q*.385,zh+.090+j(.01),q*A_*1.1,W_*1.3,.012*q),(q*.250,zh+.205,q*.415,zh+.150+j(.012),q*A_*.95,W_*1.3,.012*q),(q*.300,zh+.260,q*.440,zh+.222+j(.01),q*A_*.6,W_*1.2,.008*q)]
        put(tr*op*sst(zh+.008,zh+.026,z),crease(w,z,L,per));h=h+tr*(.0060 if m else .0070)*np.exp(-((z-zh-.046)/.030)**2)*sst(zh+.010,zh+.028,z)      # hangs over the rib
    else:
        r0=.060 if m else .070;zc=.215 if m else .150;A_=.0062 if m else .0060;W_=.0098 if m else .0112
        for g in(1,-1):
            x,y,z=(np.abs(Q[:,0])-K.HX),Q[:,1]-Y0,Q[:,2];u=np.arctan2(x,y)*r0;on=(Q[:,0]*g>0)*1.;lg=on*sst(K.ZH-.115,K.ZH-.16,z);k_=K.ZK;L=[]           # u=0 at the back, positive to the outside
            for k,(dz,sl,ln) in enumerate(((.030,.050,.105),(.004,.014,.120),(-.024,-.030,.110))):
                for q in(1,-1):L.append((-q*.008+j(.008),k_+dz+j(.004),q*ln,k_+dz+sl+j(.012),A_*(1.05-.12*k)*q,W_,-.006*q))
            for k in range(6 if m else 5):q=1 if k%2 else -1;c=R.uniform(-.16,.16);dz=(.020+.020*k if m else .024+.027*k)+j(.004);L.append((c-q*.065,zc+dz,c+q*.075,zc+dz+.012+j(.010),A_*(1.1-.10*k)*q,W_*(.95 if m else 1.1),.006*q))       # stacked on the shoe
            L+=[(.150,K.ZH-.16,.185,k_+.10,A_*.55,W_*1.5,.006),(-.130,K.ZH-.19,-.165,k_+.09,-A_*.50,W_*1.5,-.006),(.095,k_-.06,.150,zc+.15,A_*.55,W_*1.3,.008),(-.11,k_-.07,-.06,zc+.16,-A_*.5,W_*1.3,.0)]
            put(lg*sst(zc+.012,zc+.028,z),crease(u,z,L,r0*2*math.pi));a=np.abs(Q[:,0]);b=z-(K.ZH-.112)
            for back in(0,1):
                L=[(.018,.004,.115+j(.01),.052+j(.008),A_*.75,W_*1.1,.006),(.022,-.020,.125+j(.01),.004+j(.01),A_*.70,W_*1.1,.006),(.028,-.045,.105,-.075+j(.012),A_*.55,W_*1.1,.0)] if not back else [(.016,-.004,.100,.026+j(.008),-A_*.75,W_*1.1,-.012),(.022,-.026,.110,-.020+j(.01),-A_*.65,W_*1.1,-.008)]
                put(on*((y>0)==back)*sst(0,.02,np.abs(y)),crease(a,b,L))
    return .0085*np.tanh(h/.0085),np.clip(v,0,1)
class Cloth:
    """a finished garment: dense surface + pattern coordinates (where each point lay before draping); fewer triangles and exact lines on request"""
    def __init__(s,P,Q,pat):
        P,Q,(pat,)=subdiv(P,Q,[pat]);s.P,s.F,s.pat=P,tri(Q),pat;s.N=vnormals(s.P,s.F);s.fold=lambda Q:np.zeros(len(Q))
    def crease(s,fn):
        """fn: pattern points -> height, depth of valley"""
        s.P=s.P+s.N*fn(s.pat)[0][:,None];s.N=vnormals(s.P,s.F);s.fold=lambda Q:fn(Q)[1];return s
    def flipout(s,c):
        if ((s.P-c)*s.N).sum()<0:s.F=s.F[:,[0,2,1]];s.N=-s.N
        return s
    def lod(s,n,keep=None):
        P,F=reduce_(s.P,s.F,n,keep);pat,N=s.near(P);Nc=vnormals(P,F);w=sst(.45,.80,(N*Nc).sum(1))[:,None];N=N*w+Nc*(1-w);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);return dict(P=P,Q=pat,N=N),F
    def near(s,P):
        if not hasattr(s,'t'):
            from mathutils.bvhtree import BVHTree;s.t=BVHTree.FromPolygons(s.P.tolist(),s.F.tolist())
        i=np.empty(len(P),int);L=np.empty((len(P),3))
        for k,p in enumerate(np.asarray(P).tolist()):l,_,j,_=s.t.find_nearest(p);i[k]=j;L[k]=l
        T=s.F[i];a,b,c=s.P[T[:,0]],s.P[T[:,1]],s.P[T[:,2]];n=np.cross(b-a,c-a);A2=np.maximum((n*n).sum(1),1e-18);w0=(np.cross(b-L,c-L)*n).sum(1)/A2;w1=(np.cross(c-L,a-L)*n).sum(1)/A2;W=np.clip(np.stack([w0,w1,1-w0-w1],1),0,1);W/=W.sum(1,keepdims=True)
        N=(s.N[T]*W[:,:,None]).sum(1);return (s.pat[T]*W[:,:,None]).sum(1),N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def seam(D,F,v,w=.0016,deep=.0011,dark=.62,stitch=0.,only=None):
    """a sewn line at v=0 (v in metres on the cloth): a narrow groove, cut exactly; D needs key T (tone, nv x 1)"""
    w=w*1.35;n0=len(v);v=np.where(only(D['Q']),v,np.where(v<0,-9.,9.)) if only is not None else v;ok=only if only is not None else (lambda Q:np.ones(len(Q),bool));D['_v']=v[:,None].copy()
    for l in(-w,0.,w):D,F,_=split(D,F,D['_v'][:,0].copy(),l,.10)
    v=D.pop('_v')[:,0];o_=ok(D['Q']);m=(np.abs(v)<w*.35)&o_;b=(np.abs(v)<w*1.4)&~m&o_;D['P'][m]-=D['N'][m]*deep;D['T'][m]*=dark;D['T'][b]*=.5+.5*dark
    return D,F
def band(L0,L1,out,n,rows,prof,amp,nr=3,k=2):
    """ribbed knit band between two closed loops L0 (top) and L1 (bottom), both (m,3); prof(t) bulge; amp rib height"""
    m=n*k;s=np.linspace(0,1,m,endpoint=False)
    def res(L):
        q=np.concatenate([L,L[:1]]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];return np.stack([np.interp(s*l[-1],l,q[:,i]) for i in range(3)],1)
    a,b=res(L0),res(L1);r=(np.arange(m)%k==0)*1.;t=np.linspace(0,1,rows);P=[];T=[]
    for tt in t:c=a*(1-tt)+b*tt;o=c-out(c);o/=np.linalg.norm(o,axis=1,keepdims=True);P.append(c+o*(prof(tt)+amp*(r*2-1)*(.5+.5*min(1,min(tt,1-tt)*8)))[:,None]);T.append(.78+.30*r)
    P=np.concatenate(P);T=np.concatenate(T);i=np.arange(rows*m).reshape(rows,m);j=np.roll(i,-1,1);F=np.concatenate([np.stack([i[:-1].ravel(),j[:-1].ravel(),j[1:].ravel()],1),np.stack([i[:-1].ravel(),j[1:].ravel(),i[1:].ravel()],1)]);return P,F,T
def ring(f,c,u,v,n=72,r0=.30):
    """section of a field: march inwards from r0 in the plane (u,v) through c"""
    t=np.arange(n)*2*math.pi/n;D=np.cos(t)[:,None]*np.asarray(u,float)+np.sin(t)[:,None]*np.asarray(v,float);r=np.full(n,r0)
    for _ in range(40):r=r-np.clip(pev(f,np.asarray(c,float)+D*r[:,None]),-.02,.02)*.8
    return np.asarray(c,float)+D*r[:,None]
# ------------------------------------------------------------------ clothes
def warp1(z,knots,ext):
    """length added by a rest shape longer than the worn one: integral of (ratio-1) from the top; knots along z, ext = ratio-1 at the knots"""
    zz=np.linspace(knots[0],knots[-1],200);e=np.interp(zz,knots,ext);c=np.r_[0,np.cumsum((e[1:]+e[:-1])/2*np.diff(zz))];return np.interp(z,zz,c)
CL=dict(shell=lin('4b3468'),shell2=lin('392652'),rib=lin('32224a'),lining=lin('8d84a3'),tee=lin('e4e2dc'),jog=lin('34373f'),jogr=lin('2a2d34'),pipe=lin('7a55a8'),hood=lin('e2d9c8'),hoodr=lin('d5cab6'),lilac=lin('8a67b5'),denim=lin('5f7fa6'),denimd=lin('3f5a80'),stitch=lin('c79a5a'),metal=lin('b9bcc2'),dark=lin('24262c'),cord=lin('eceaf0'),sock=lin('efeeea'))
def trousers(K,B):
    """he: slim joggers; she: straight jeans.  returns Cloth, field"""
    J=K.J;m=K.m;zc=.215 if m else .150;zw=K.ZH+(.115 if m else .110)
    def f(P):
        q=P;z=P[:,2];ez=np.interp(z,[.15,.25,.40,K.ZK,.80,.95,1.10],[.004,.012,.020,.0175,.013,.008,.005]) if m else np.interp(z,[.14,.25,.40,K.ZK,.75,.90,1.05],[.036,.031,.022,.0165,.011,.007,.004]);d=None
        for n,g in SIDE:
            e=B.legs(P,n)-ez.astype(np.float32)
            if not m:c=limb(P,J['knee'+n],J['ankle'+n]+A(0,.004,-.05),[0,.4,1],[.064,.066,.074]);e=smin(e,c,.02)
            e=smax(e,.0022-P[:,0]*g,.024);d=e if d is None else np.minimum(d,e)
        t=B.torso(P)-.0045;t=smax(t,(K.ZH-.112)-z+.30*np.abs(P[:,0]),.03);return smin(d,t,.016)
    P,Q=shell(f,A(-.24,Y0-.16,zc-.03),A(.24,Y0+.18,zw+.03),.0085,[lambda P:zc-P[:,2],lambda P:P[:,2]-zw]);P,Q=comps(P,Q)
    z=P[:,2];kn=[.14,.24,.32,.45,K.ZK-.05,K.ZK+.05,.80,K.ZH-.10,K.ZH,1.3];ex=[.01,.05,.08,.04,.08,.06,.01,.03,0,0] if m else [.03,.07,.035,.01,.05,.035,.0,.025,.0,0];c=warp1(z,kn,ex);rest=P.copy();rest[:,2]=z+c-c.max()
    for n,g in SIDE:s=P[:,0]*g>0;w=1+.018*sst(K.ZH-.1,K.ZH-.2,z[s]);rest[s,0]=g*K.HX+(P[s,0]-g*K.HX)*w;rest[s,1]=Y0+(P[s,1]-Y0)*w
    pin=np.maximum(sst(zw-.075,zw-.03,z),sst(zc+.022,zc+.006,z)*(1 if m else .35));co=Grid(B.low,A(-.25,Y0-.18,.08),A(.25,Y0+.19,1.32));sg=np.where(P[:,0]>0,1,-1);lg=(z<K.ZH-.118)&(np.abs(P[:,0])>.004)
    def push(X):x=X[:,0]*sg;X[:,0]=np.where(lg,np.maximum(x,.0025)*sg,X[:,0]);return X
    R=drape(P,Q,rest,pin,co,bend=.6 if m else .8,push=push,lim=(-.0085,.011,1),wrinkle=(31 if m else 33,(.17,.17,.075) if m else (.20,.20,.10),.0030));R=lap(R,tri(Q),2 if m else 4,.45)*(1-pin)[:,None]+R*pin[:,None];lo_=(sst(.36,.30,P[:,2])*(P[:,2]>zc+.004))[:,None];R=lap(R,tri(Q),8,.5)*lo_+R*(1-lo_);C=Cloth(R,Q,P).flipout(np.array([0,Y0,.6])).crease(lambda Q:folds(K,Q,'legs'));C.zc,C.zw=zc,zw;return C,f
def finish(bag,part,D,F,col,W,rough,trees=None,ao=.075,nz=None,met=None):
    """tone, soft occlusion and colour -> part"""
    P=D['P'];k=np.ones(len(P)) if trees is None else occlude(P,D['N'],trees,ao,18);c=(col if callable(col) else (lambda Q:np.tile(col,(len(Q),1))))(D['Q']);t=D['T'][:,0]*(.52+.48*k)
    if nz is not None:t=t*(1+nz(D['Q'].astype('f4')))
    bag.add(part,P,F,D['N'],np.c_[np.clip(c*t[:,None],0,1),np.broadcast_to(rough,len(P))],W(P),met)
def bvh(*a):
    from mathutils.bvhtree import BVHTree;return [BVHTree.FromPolygons(np.asarray(p).tolist(),np.asarray(f).tolist()) for p,f in a]
def facet(D,F,g,cols):
    """colour per zone with hard borders: the mesh must already be split along the borders; zone from the middle of each triangle"""
    z=g(D['Q'][F].mean(1));k=np.stack([F.ravel(),np.repeat(z,3)],1);u,i=np.unique(k,axis=0,return_inverse=True);D={q:a[u[:,0]] for q,a in D.items()};D['Z']=u[:,1:2].astype(float);return D,i.ravel().reshape(-1,3),np.array(cols)[u[:,1]]
def b_legs(K,bag):
    m=K.m;B=Body(K);J=K.J;C,f=trousers(K,B);W=field(K,arms=False);D,F=C.lod(8000 if m else 7500,.85*sst(C.zc+.022,C.zc+.006,C.pat[:,2]));D['T']=1-(.36 if m else .24)*C.fold(D['Q'])[:,None];Zc=.365;fq=lambda fn:pev(fn,D['Q'])
    side=lambda Q:np.where(Q[:,0]>0,1,-1)*1.;lx=lambda Q:np.abs(Q[:,0])-K.HX
    out=lambda Q:np.where(Q[:,2]>K.ZH-.10,Q[:,1]-Y0+.004,(Q[:,1]-Y0+.004));isout=lambda Q:(np.abs(Q[:,0])>K.HX*(1 if True else 0)+.0)   # side seam: plane through the middle of the leg, outer half
    v=out(D['Q']);D,F=seam(D,F,v,only=isout);v=D['Q'][:,1]-Y0-.0;D,F=seam(D,F,v,only=lambda Q:(np.abs(Q[:,0])<K.HX-.02)&(Q[:,2]<K.ZH-.13))
    v=D['Q'][:,0].copy();D,F=seam(D,F,v,only=lambda Q:Q[:,2]>K.ZH-.13)
    fr=lambda Q:Q[:,1]<Y0-.004
    if m:   # slanted pocket mouths, back pocket, piping on the outer seam
        pk=lambda Q:((np.abs(Q[:,0])-.118)*.86+(Q[:,2]-(K.ZH+.055))*.42);D,F=seam(D,F,pk(D['Q']),.0022,.0022,.42,only=lambda Q:fr(Q)&(np.abs(Q[:,2]-K.ZH-.005)<.075)&(np.abs(Q[:,0])>.08))
        for l in(-.0105,-.0045):D['_']=(D['Q'][:,1]-Y0+.004)[:,None]*np.where(isout(D['Q']),1,0)[:,None]+np.where(isout(D['Q']),0,9)[:,None];D,F,_=split(D,F,D['_'][:,0].copy(),l,.12);D.pop('_')
        zone=lambda Q:((Q[:,1]-Y0+.004>-.0105)&(Q[:,1]-Y0+.004<-.0045)&(np.abs(Q[:,0])>K.HX)&(Q[:,2]>C.zc)).astype(int);cols=[CL['jog'],CL['pipe']]
    else:
        cv=lambda Q:np.abs(Q[:,0])-(.150-1.3*np.clip(K.ZH+.075-Q[:,2],0,.10)**1.0*.55-6*np.clip(K.ZH+.075-Q[:,2],0,.1)**2*0);D,F=seam(D,F,-(K.ZH+.030-D['Q'][:,2]+.0-.9*(np.abs(D['Q'][:,0])-.10)-9*(np.abs(D['Q'][:,0])-.10)**2),.0020,.0018,.5,only=lambda Q:fr(Q)&(np.abs(Q[:,0])>.075)&(Q[:,2]>K.ZH-.03))
        yk=lambda Q:Q[:,2]-(K.ZH+.045+.22*(np.abs(Q[:,0])-.06));D,F=seam(D,F,yk(D['Q']),.0018,.0012,.55,only=lambda Q:Q[:,1]>Y0+.02)
        bp=lambda Q:np.maximum(np.abs(np.abs(Q[:,0])-.078)-.052+.10*np.clip(K.ZH+.01-Q[:,2],0,1)*0,np.maximum(Q[:,2]-(K.ZH+.020),(K.ZH-.105+.30*np.abs(np.abs(Q[:,0])-.078))-Q[:,2]));D,F=seam(D,F,bp(D['Q']),.0020,.0014,.52,only=lambda Q:Q[:,1]>Y0+.03);x=bp(D['Q']);ins=(x<-.0008)&(D['Q'][:,1]>Y0+.03);D['P'][ins]+=D['N'][ins]*.0014
        v=D['Q'][:,2]-(C.zc+.020);D,F=seam(D,F,v,.0016,.0010,.6);v=D['Q'][:,0]-.012;D,F=seam(D,F,v,.0016,.0010,.6,only=lambda Q:fr(Q)&(Q[:,2]>K.ZH-.075))
        zone=lambda Q:np.zeros(len(Q),int);cols=[CL['denim']]
    F=F[D['P'][F].mean(1)[:,2]<K.ZH+(.032 if m else .004)];D['P']=D['P']-D['N']*(.0045*sst(K.ZH+(-.010 if m else -.036),K.ZH+(.010 if m else -.018),D['P'][:,2]))[:,None]          # hidden under the hem
    # split the leg where skates and shoes take over
    D['_z']=D['P'][:,2:3].copy();D,F,v=split(D,F,D['P'][:,2].copy(),Zc,.2);D.pop('_z');D,F,col=facet(D,F,zone,cols);D['c']=col
    if m:base=lambda D:D['c'];nz=lambda Q:.05*Noise(21,(.05,.05,.05))(Q)*.5+.05*Noise(22,(.011,.011,.011))(Q)*.6;ro=.92
    else:   # wash: lighter on thigh front, knees and seat, whiskers; darker along the seams
        def base(D):
            Q=D['Q'];an=(Q[:,1]<Y0);g=lambda z0,s:np.exp(-((Q[:,2]-z0)/s)**2);w=.95*an*sst(.075,.02,np.abs(np.abs(Q[:,0])-K.HX))*np.maximum(g(.74,.13),.75*g(K.ZK-.01,.06))+.55*(~an)*g(K.ZH-.06,.08)+.25;w=np.clip(w+.05*Noise(5,(.05,.05,.12))(Q.astype('f4')),0,1)[:,None];return lin('4a6a94')*(1-w)+lin('8fadca')*w
        nz=lambda Q:.055*Noise(22,(.008,.008,.030))(Q);ro=.90
    T_=bvh((D['P'],F));zc=D['P'][F].mean(1)[:,2]
    for part,k in(('body',zc>Zc),('shoes',zc<=Zc)):
        u,i=np.unique(F[k],return_inverse=True);E={q:a[u] for q,a in D.items()};finish(bag,part,E,i.reshape(-1,3),lambda Q,E=E:base(E),W,ro,T_,nz=nz)
    # the end over the skate: gathered cuff (he), short straight hem over the boot (she)
    for n,g in SIDE:
        s=(D['P'][:,0]*g>0);low=(zc<=Zc)&s[F[:,0]];e=np.sort(np.concatenate([F[low][:,[i,(i+1)%3]] for i in range(3)]),1);u,ct=np.unique(e,axis=0,return_counts=True);b=u[ct==1];b=b[(np.abs(D['P'][b][:,:,2]-Zc)<2e-5).all(1)];p=D['P'][np.unique(b)];c=J['knee'+n]*A(1,1,0)+A(0,0,Zc);a=np.arctan2(p[:,1]-c[1],p[:,0]-c[0]);srt=np.argsort(a);p=p[srt];pc=np.unique(b)[srt];kn=rigid('knee'+n)
        if m:
            t=np.linspace(0,2*math.pi,len(p),endpoint=False)
            rr=lambda z,r,p=p,c=c:np.stack([c[0]+(p[:,0]-c[0])/np.linalg.norm((p-c)[:,:2],axis=1)*r,c[1]+.002+(p[:,1]-c[1])/np.linalg.norm((p-c)[:,:2],axis=1)*r,np.full(len(p),z)],1)
            R1=[p,p*.45+.55*rr(Zc-.004,.057),rr(Zc-.010,.0535)];X=np.concatenate(R1);X[len(p):2*len(p),2]=Zc-.005;l=len(p);i=np.arange(l*3).reshape(3,l);j=np.roll(i,-1,1);FF=np.concatenate([np.stack([i[:-1].ravel(),j[:-1].ravel(),j[1:].ravel()],1),np.stack([i[:-1].ravel(),j[1:].ravel(),i[1:].ravel()],1)]);N=X-(c+(X-c)*A(0,0,1));N/=np.linalg.norm(N,axis=1,keepdims=True);bag.add('skates',X,FF,N,np.r_[CL['jog']*.8,.92],kn(X))
            X,FF,T=band(rr(Zc-.009,.0535),rr(Zc-.046,.0525),lambda c_,c=c:c_*A(0,0,1)+c*A(1,1,0),34,5,lambda t:.0015*math.sin(math.pi*t),.0008);bag.add('skates',X,FF,vnormals(X,FF)*np.sign(((vnormals(X,FF))*(X-c)*A(1,1,0)).sum()),np.c_[CL['jogr']*T[:,None],np.full(len(X),.92)],kn(X))
        else:
            dr=(p-c)[:,:2]/np.linalg.norm((p-c)[:,:2],axis=1,keepdims=True);r0=np.linalg.norm((p-c)[:,:2],axis=1);X=[];h=[.012,0,-.02,-.045,-.068,-.070,-.066]
            for q,z in enumerate(h):t=min(max(q-1,0)/3,1);r=(r0-(.004 if q==0 else -.0004))*(1-t)+(.0735+.0020*np.sin(np.arange(len(p))*2*math.pi/len(p)*4+n.count('L')*2))*t;r=r-(.0015 if q==5 else .004 if q==6 else 0);X.append(np.c_[c[0]+dr[:,0]*r,c[1]+.004*t+dr[:,1]*r,np.full(len(p),Zc+z)])
            X=np.concatenate(X);l=len(p);i=np.arange(l*len(h)).reshape(len(h),l);j=np.roll(i,-1,1);FF=np.concatenate([np.stack([i[:-1].ravel(),j[:-1].ravel(),j[1:].ravel()],1),np.stack([i[:-1].ravel(),j[1:].ravel(),i[1:].ravel()],1)]);N=vnormals(X,FF);N*=np.sign((N*(X-c)*A(1,1,0)).sum());tn=np.repeat([.8,1,1,.97,.9,.7,.5],l);bag.add('skates',X,FF,N,np.c_[np.tile(base(dict(Q=D['Q'][pc]))*D['T'][pc]*.96,(len(h),1))*(.55+.45*tn[:,None]),np.full(len(X),.9)],kn(X))
        if m:   # ribbed cuff over the trainers
            c=J['ankle'+n];cf=lambda P,n=n:B.legs(P,n)-.0065;L0=ring(f,A(c[0],c[1],C.zc+.026),(1,0,0),(0,1,0),60,.12);L0=L0*A(.90,.90,1)+.10*ring(cf,A(c[0],c[1],C.zc+.026),(1,0,0),(0,1,0),60,.12)*A(1,1,0);o_=A(c[0],c[1],C.zc+.026);dr=(L0-o_)*A(1,1,0);dr/=np.linalg.norm(dr,axis=1,keepdims=True);bt=bvh((D['P'],F))[0];rr=np.linalg.norm(L0-o_,axis=1)
            for i,d_ in enumerate(dr):     # sewn to the cloth as it lies, not to the pattern
                l_=bt.ray_cast((o_+d_*.11).tolist(),(-d_).tolist(),.10)[0]
                if l_ is not None:rr[i]=(np.array(l_)-o_)@d_
            for _ in range(2):rr=.5*rr+.25*(np.roll(rr,1)+np.roll(rr,-1))
            L0=o_+dr*(rr+.0006)[:,None];L1=ring(cf,A(c[0],c[1],C.zc-.032),(1,0,0),(0,1,0),60,.12)
            X,FF,T=band(L0,L1,lambda c_,c=c:c_*A(0,0,1)+c*A(1,1,0),34,7,lambda t:.0045*math.sin(math.pi*np.clip((t-.25)/.68,0,1))-.004*(t>.99),.0008);N=vnormals(X,FF);N*=np.sign((N*(X-c)*A(1,1,0)).sum());bag.add('shoes',X,FF,N,np.c_[CL['jogr']*T[:,None],np.full(len(X),.92)],W(X))

def slv(K,P,n):
    """along and across a sleeve: distance from the shoulder along the arm, and the unit axis there"""
    J=K.J;a=(P-J['shoulder'+n])@K.U[n];b=(P-J['elbow'+n])@K.F[n];return np.where(b>0,K.UA+b,np.minimum(a,K.UA))
def upper(K,B,ease,arm,hem,top,cuff,armhole=.0):
    """field of a loose upper garment"""
    J=K.J;k=K.k
    def f(P):
        z=P[:,2];d=B.torso(P)-ease(z).astype(np.float32);t=smin(d,limb(P,J['shoulderL']+A(-.018,.004,-.034),J['shoulderR']+A(.018,.004,-.034),[0,1],[.040*k,.040*k]),.05)
        t=smin(t,-(hem-.10-z)*0+t,.001)
        for n,g in SIDE:s_=slv(K,P,n);t=smin(t,B.arm(P,n)-arm(s_).astype(np.float32),.045)
        return t
    return f
def armpart(K,P):
    """+1 / -1 on the left / right sleeve, 0 on the trunk"""
    o=np.zeros(len(P))
    for n,g in SIDE:
        J=K.J;t=(P-J['shoulder'+n])@K.U[n];d=np.minimum(seg(P,J['shoulder'+n],J['elbow'+n]),seg(P,J['elbow'+n],J['wrist'+n]));o=np.where((t>.02)&(d<.095),g,o)
    return o
def stretch(K,P,zk,ze,sk,se,wide=1.03):
    """rest shape of an upper garment: longer along the trunk (zk,ze) and along the sleeves (sk,se)"""
    R=np.asarray(P,float).copy();c=warp1(P[:,2],zk,ze);body=np.zeros((len(P),3));body[:,2]=c-c.max();out=body.copy()
    for n,g in SIDE:
        J=K.J;s_=slv(K,P,n);d=np.minimum(seg(P,J['shoulder'+n],J['elbow'+n]),seg(P,J['elbow'+n],J['wrist'+n]));w=sst(-.02,.09,(P-J['shoulder'+n])@K.U[n])*(1-sst(.085,.12,d));e=warp1(s_,sk,se)[:,None]*np.where(((P-J['elbow'+n])@K.F[n]>0)[:,None],K.F[n],K.U[n]);ax=J['shoulder'+n]+np.minimum(np.maximum((P-J['shoulder'+n])@K.U[n],0),K.UA)[:,None]*K.U[n];b=np.maximum((P-J['elbow'+n])@K.F[n],0)[:,None];ax=np.where(b>0,J['elbow'+n]+b*K.F[n],ax);e=e+(P-ax)*(wide-1);out=out*(1-w)[:,None]+e*w[:,None]
    return R+out
def b_top(K,bag):
    m=K.m;B=Body(K);J=K.J;k=K.k;W=field(K,ride=.5);zh=K.ZH+(.055 if m else .022);cu=K.UA+K.FA-(.035 if m else .026);nz_,ny=J['neck'][2],Y0+.016
    if m:ease=lambda z:np.interp(z,[zh-.02,zh+.03,zh+.10,1.35,1.45,1.52],[.019,.028,.032,.026,.018,.012]);arm=lambda s:np.interp(s,[0,.10,.25,K.UA,K.UA+.12,cu-.03,cu+.02],[.012,.016,.018,.017,.018,.0165,.009])
    else:ease=lambda z:np.interp(z,[zh-.02,zh+.02,zh+.09,1.20,1.32,1.43],[.017,.026,.036,.038,.024,.013]);arm=lambda s:np.interp(s,[0,.10,.25,K.UA,K.UA+.12,cu-.03,cu+.02],[.014,.021,.025,.024,.025,.022,.010])
    f=upper(K,B,ease,arm,zh,0,cu);nr=.066 if m else .062
    nk=lambda P:np.where(P[:,2]>nz_-.16,np.minimum(P[:,2]-(nz_-.022+.46*(P[:,1]-ny)),(.084 if m else .076)-np.hypot(P[:,0],P[:,1]-ny)),-.05).astype(np.float32)
    cuffs=lambda P:np.max([np.where(armpart(K,P)*g>0,slv(K,P,n)-cu,-.05) for n,g in SIDE],0).astype(np.float32)
    gap=lambda z:np.interp(z,[zh,zh+.10,1.35,1.50,1.60],[.052,.050,.047,.048,.050]).astype(np.float32)      # half the open front of the jacket
    op=lambda P:np.where(P[:,1]<ny-.02,gap(P[:,2])-np.abs(P[:,0]),-.05).astype(np.float32)
    lo,hi=A(-.62,Y0-.20,zh-.04),A(.62,Y0+.22,nz_+.06);P,Q=shell(f,lo,hi,.0092,[lambda P:zh-P[:,2],nk,cuffs]+([op] if m else []));P,Q=comps(P,Q)
    # the lower body, for the solver and for hiding
    under=lambda P:np.minimum(smin(B(P),B.low(P)-.012,.01),9);co=Grid(under,lo-.03,hi+.03,.007);s_=np.max([np.where(armpart(K,P)*g>0,slv(K,P,n),0) for n,g in SIDE],0)
    if m:rest=stretch(K,P,[zh,zh+.05,zh+.16,1.32,1.45,1.62],[.13,.11,.06,.02,.01,0],[-.2,.05,.20,K.UA-.02,K.UA+.05,cu-.06,cu,cu+.1],[0,.01,.025,.07,.05,.085,.07,.01],1.02)
    else:rest=stretch(K,P,[zh,zh+.05,zh+.16,1.24,1.36,1.56],[.14,.12,.07,.03,.01,0],[-.2,.05,.20,K.UA-.02,K.UA+.05,cu-.06,cu,cu+.1],[0,.01,.03,.08,.07,.11,.09,.01],1.02)
    pin=np.maximum.reduce([sst(zh+.018,zh+.006,P[:,2]),sst(cu-.018,cu-.006,s_),sst(-.020,-.006,nk(P)),(sst(-.014,-.003,op(P)) if m else 0*s_)])
    R=drape(P,Q,rest,pin,co,60,bend=.55 if m else .8,wrinkle=(41 if m else 47,(.11,.15,.08) if m else (.13,.16,.10),.0035),goal=.03,lim=(-.011,.013,1));R=lap(R,tri(Q),2,.45)*(1-pin)[:,None]+R*pin[:,None];C=Cloth(R,Q,P).flipout(np.array([0,Y0,1.3])).crease(lambda Q:folds(K,Q,'top',zh,cu));C.f=f
    cq=C.pat;ks=np.max([np.where(armpart(K,cq)*g>0,slv(K,cq,n),0) for n,g in SIDE],0);kb=np.maximum(sst(zh+.022,zh+.006,cq[:,2]),sst(cu-.022,cu-.006,ks));D,F=C.lod(10900 if m else 9700,np.maximum.reduce([(.6 if m else .85)*kb,.8*sst(-.018,-.006,nk(cq)),.5*sst(-.02,-.005,op(cq))*m,.25*((np.abs(cq[:,0])<.18)&(cq[:,1]<Y0-.03)&(np.abs(cq[:,2]-zh-.115)<.09))*m,.05*np.ones(len(cq))]));D['T']=1-(.24 if m else .16)*C.fold(D['Q'])[:,None];Qf=lambda:D['Q']
    arm_=lambda Q:armpart(K,Q)
    # armhole, shoulder, side and sleeve seams
    def hole(Q):
        o=np.full(len(Q),9.)
        for n,g in SIDE:o=np.where(Q[:,0]*g>.06,(Q-J['shoulder'+n])@un(K.U[n]*.62+A(g,0,0)*.75)-(.012 if m else .055),o)
        return o
    D,F=seam(D,F,hole(D['Q']),.0018,.0014,.55,only=lambda Q:(np.abs(Q[:,0])>.09)&(Q[:,2]>(1.30 if m else 1.20)))
    D,F=seam(D,F,D['Q'][:,1]-Y0-.004,.0014,.0009,.68,only=lambda Q:(np.abs(D_Q(Q))>0))
    if m:   # raglan-free bomber: chest yoke at the back, slanted welt pockets
        D,F=seam(D,F,D['Q'][:,2]-(1.455-.06*np.abs(D['Q'][:,0])),.0016,.0011,.6,only=lambda Q:(Q[:,1]>Y0+.03)&(hole(Q)<.0))
        wp=lambda Q:np.maximum(np.abs((np.abs(Q[:,0])-.112)*.90+(Q[:,2]-(zh+.115))*.43)-.0085,np.abs((Q[:,2]-(zh+.115))*.90-(np.abs(Q[:,0])-.112)*.43)-.070);D,F=seam(D,F,wp(D['Q']),.0018,.0018,.42,only=lambda Q:(Q[:,1]<Y0-.03)&(np.abs(Q[:,0])<.17))
        zone=lambda Q:((wp(Q)<0)&(Q[:,1]<Y0-.03)).astype(int);cols=[CL['shell'],CL['shell2']];ro=.74;nz=lambda Q:.03*Noise(22,(.05,.05,.05))(Q)+.02*Noise(24,(.009,.009,.009))(Q)
    else:   # kangaroo pocket
        pk=lambda Q:np.maximum(np.maximum(Q[:,2]-(zh+.205),zh-.02-Q[:,2]),np.maximum(np.abs(Q[:,0])-.140,(np.abs(Q[:,0])-.082)*.80+(Q[:,2]-(zh+.205))*.60));on=lambda Q:(Q[:,1]<Y0-.02)&(np.abs(Q[:,0])<.18);D,F=seam(D,F,pk(D['Q']),.0020,.0010,.55,only=on);x=pk(D['Q']);ins=(x<-.0008)&on(D['Q']);D['P'][ins]+=D['N'][ins]*(.0034*sst(0,-.012,x[ins])*sst(zh+.002,zh+.030,D['Q'][ins][:,2]))[:,None];D,F=seam(D,F,pk(D['Q'])+.016,.0013,.0008,.72,only=lambda Q:on(Q)&((np.abs(Q[:,0])-.082)*.80+(Q[:,2]-(zh+.205))*.60>-.030)&(Q[:,2]>zh+.03))
        zone=lambda Q:np.zeros(len(Q),int);cols=[CL['hood']];ro=.93;nz=lambda Q:.03*Noise(22,(.05,.05,.05))(Q)+.035*Noise(24,(.007,.007,.007))(Q)
    D,F,col=facet(D,F,zone,cols);T_=bvh((D['P'],F));finish(bag,'body',D,F,lambda Q:col,W,ro,T_,nz=nz)
    # ribbed hem and cuffs
    rc=CL['rib'] if m else CL['hoodr'];ctr=A(0,Y0,0);cen=lambda c:c*A(0,0,1)+ctr
    e=np.sort(np.concatenate([F[:,[i,(i+1)%3]] for i in range(3)]),1);u,ct=np.unique(e,axis=0,return_counts=True);bv=np.unique(u[ct==1]);bp,bq=D['P'][bv],D['Q'][bv]
    hs=bp[(np.abs(bq[:,2]-zh)<.004)&(np.abs(arm_(bq))<.5)&(np.abs(bq[:,0])<.24)];a=np.arctan2(hs[:,0],-(hs[:,1]-Y0));hs=hs[np.argsort(a)]
    hipf=lambda P:np.minimum(B.low(P)-(.0145 if m else .0135),9)
    r0=ring(hipf,A(0,Y0,zh-.004),(0,-1,0),(1,0,0),160,.32)
    def loop(z,off):r=ring(lambda P:B.low(P)-off,A(0,Y0,z),(0,-1,0),(1,0,0),160,.32);return r
    a0=np.arctan2(hs[:,0],-(hs[:,1]-Y0));rs=np.linalg.norm((hs-ctr)[:,:2],axis=1);ta=np.linspace(-math.pi,math.pi,161)[:-1];r_=np.interp(ta,a0,rs,period=2*math.pi)-.0012;top=np.stack([np.sin(ta)*r_,Y0-np.cos(ta)*r_,np.full(160,zh+(.012 if m else .024))],1);h_=.058 if m else .052
    lowr=loop(zh-h_,.0170 if m else .013);la=np.arctan2(lowr[:,0],-(lowr[:,1]-Y0));lr=np.linalg.norm((lowr-ctr)[:,:2],axis=1);o=np.argsort(la);lr=np.interp(ta,la[o],lr[o],period=2*math.pi);bot=np.stack([np.sin(ta)*lr,Y0-np.cos(ta)*lr,np.full(160,zh-h_)],1)
    X,FF,T=band(top,bot,cen,112 if m else 108,5,lambda t:.0045*math.sin(math.pi*min(1,t*1.05))**.7-(.0045 if t>.99 else 0),.0009)
    if m:c=X[FF].mean(1);ok=~((c[:,1]<Y0-.02)&(np.abs(c[:,0])<gap(np.array([zh]))[0]));FF=FF[ok]
    N=vnormals(X,FF);N*=np.sign((N*(X-cen(X))).sum());bag.add('body',X,FF,N,np.c_[rc*T[:,None]*(.80+.2*occlude(X,N,T_,.04,8))[:,None],np.full(len(X),.93)],W(X))
    for n,g in SIDE:
        ax=K.F[n];c0=J['elbow'+n]+ax*(cu-K.UA);cc=lambda c:J['elbow'+n]+((c-J['elbow'+n])@ax)[:,None]*ax;q=bp[(np.abs(np.where(arm_(bq)*g>0,slv(K,bq,n),0)-cu)<.004)];a=np.arctan2((q-c0)@K.T[n],(q-c0)@K.N[n]);r=np.linalg.norm((q-c0)-((q-c0)@ax)[:,None]*ax,axis=1);o=np.argsort(a);ta=np.linspace(-math.pi,math.pi,49)[:-1];r=np.max([np.interp(ta+s_,a[o],r[o],period=2*math.pi) for s_ in np.linspace(-.22,.22,5)],0);dr=np.cos(ta)[:,None]*K.N[n]+np.sin(ta)[:,None]*K.T[n];h_=.048 if m else .046
        top=c0-ax*.014+dr*(r+.0006)[:,None];wr=c0+ax*h_+np.cos(ta)[:,None]*K.N[n]*(.0300 if m else .0262)+np.sin(ta)[:,None]*K.T[n]*(.0350 if m else .0305);X,FF,T=band(top,wr,cc,40 if m else 38,5,lambda t:.0042*math.sin(math.pi*min(1,t*1.05))**.7-(.007 if t>.99 else 0),.0009);N=vnormals(X,FF);N*=np.sign((N*(X-cc(X))).sum());bag.add('body',X,FF,N,np.c_[rc*T[:,None],np.full(len(X),.93)],W(X))
    if m:front_m(K,B,bag,C,D,F,W,zh,nk,gap,ny,T_)
    else:hood_f(K,B,bag,C,D,F,W,zh,nk,ny,T_);tee_f(K,B,bag,W)
def D_Q(Q):return np.ones(len(Q))
def tuck(P,C,gap,where):
    """push points that come closer than gap to the inner side of the garment C back inside it"""
    m=where(P);i=np.where(m)[0];C.near(P[:1]);o=P.copy()
    for k in i:
        l,_,j,d=C.t.find_nearest(P[k].tolist());
        if d>.03:continue
        a,b,c=C.F[j];n=C.N[a]+C.N[b]+C.N[c];n=n/np.linalg.norm(n);s=float((P[k]-np.array(l))@n)
        if s>-gap and d<.03:o[k]=P[k]-n*(s+gap)
    return o
def front_m(K,B,bag,C,D,F,W,zh,nk,gap,ny,T_):
    """zip, stand collar, T-shirt"""
    J=K.J;nz_=J['neck'][2];z=np.linspace(zh-.050,nz_-.030,70);e=np.sort(np.concatenate([F[:,[i,(i+1)%3]] for i in range(3)]),1);u,ct=np.unique(e,axis=0,return_counts=True);bv=np.unique(u[ct==1]);bp,bq,bn=D['P'][bv],D['Q'][bv],D['N'][bv]
    for g in(1,-1):
        k=(np.abs(gap(bq[:,2])-bq[:,0]*g)<.003)&(bq[:,1]<ny-.02);k&=nk(bq)<-.012;p=bp[k];n=bn[k];o=np.argsort(p[:,2]);p,n=p[o],n[o];z=np.linspace(zh-.050,p[-1,2]+.030,74);c=np.stack([np.interp(z,p[:,2],p[:,i]) for i in range(3)],1);c[:,2]=z;N=np.stack([np.interp(z,p[:,2],n[:,i]) for i in range(3)],1)
        for _ in range(12):N[1:-1]=.5*N[1:-1]+.25*(N[2:]+N[:-2]);N[-1]=N[-2]
        N/=np.linalg.norm(N,axis=1,keepdims=True);e_=z>p[-1,2]-.006;q_=(z>p[-1,2]-.050)&~e_
        for i in(0,1):c[e_,i]=np.polyval(np.polyfit(z[q_],c[q_,i],1),z[e_])     # the end runs straight on under the collar
        below=z<p[0,2]
        if below.any():
            r=pev(lambda P:B.low(P)-.0165,c);
            for _ in range(20):c[below]-=(grad(lambda P:B.low(P),c[below],.002)*A(0,1,0))*np.clip(pev(lambda P:B.low(P)-.0165,c[below]),-.01,.01)[:,None]
        for _ in range(3):c[1:-1,:2]=.5*c[1:-1,:2]+.25*(c[2:,:2]+c[:-2,:2])
        t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);L=np.cross(N,t);L*=np.sign(L[:,0].mean())*-g;L/=np.linalg.norm(L,axis=1,keepdims=True)    # L: towards the opening
        rows=[(-.014,.0012,'shell2'),(-.0135,.0030,'shell2'),(-.001,.0034,'shell2'),(.0004,.0022,'shell2'),(.0004,.0018,'dark'),(.0062,.0012,'dark'),(.0062,.0012,'metal'),(.0066,.0030,'metal'),(.0096,.0030,'metal'),(.0098,.0004,'metal'),(.0066,-.0006,'dark'),(-.012,-.004,'shell2')];m=len(rows);X=np.concatenate([c+L*a+N*b for a,b,_ in rows]);i=np.arange(m*len(z)).reshape(m,-1);FF,CC,ME=[],[],[]
        for q in range(m-1):
            a,b,c_,d=i[q,:-1],i[q,1:],i[q+1,1:],i[q+1,:-1];FF+=[np.stack([a,b,c_],1),np.stack([a,c_,d],1)];k=rows[q+1][2] if rows[q][2]!='metal' else rows[q][2];col=np.tile(CL[k],(2*(len(z)-1),1));tth=(np.arange(len(z)-1)%2==0);tt=np.r_[tth,tth]
            if k=='metal':col=col*np.where(tt,1,.35)[:,None]
            CC.append(np.c_[col,np.full(len(col),.35 if k=='metal' else .6)]);ME.append(np.full(len(col),.85 if k=='metal' else 0.))
        bag.hard('body',X,np.concatenate(FF),np.concatenate(CC),W,40,np.concatenate(ME))
        if g==1:   # the pull tab
            j=14;p0=c[j]+L[j]*.008+N[j]*.004;R=np.stack([L[j],t[j],N[j]],1);tab=lambda s_,h:p0+R@np.array([s_[0],s_[1]-.012,h]);v=[tab(s_,h) for h in(.0,.0022) for s_ in((-.003,.012),(.003,.012),(.0034,-.016),(-.0034,-.016))];bag.hard('body',v,[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)],np.r_[CL['metal'],.3],W,30,.9)
    # collar: ribbed, standing, open at the front
    q=np.abs(nk(bq))<.003;p=bp[q];a=np.arctan2(p[:,0],p[:,1]-ny);o=np.argsort(a);p,a=p[o],a[o];t=np.linspace(a[0],a[-1],117);X,T=[],[];rows=[(0,.0010,.0),(.004,.0050,.0),(.014,.0066,.002),(.028,.0060,.004),(.036,.0046,.0055),(.039,.0015,.0058),(.036,-.0022,.0050),(.020,-.0030,.002),(.002,-.0030,.0)];b=np.stack([np.interp(t,a,p[:,i]) for i in range(3)],1);dr=np.stack([np.sin(t),np.cos(t),0*t],1);en=sst(0,.10,np.minimum(t-t[0],t[-1]-t));rb=np.arange(117)%2
    for h,o_,ln in rows:X.append(b+np.array([0,0,1.])*(h*(.55+.45*en))[:,None]-dr*(ln*1.2+h*.10)+dr*(o_+.0009*(rb*2-1)*(o_>.002))[:,None]);T.append(.78+.30*rb)
    m=len(rows);X=np.concatenate(X);T=np.concatenate(T);i=np.arange(m*117).reshape(m,117);a_,b_,c_,d_=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel();FF=np.concatenate([np.stack([a_,b_,c_],1),np.stack([a_,c_,d_],1)]);N=vnormals(X,FF);mid=(X[i[2]]-A(0,ny,0))*A(1,1,0);N*=np.sign((N[i[2]]*mid).sum());bag.add('body',X,FF,N,np.c_[CL['rib']*T[:,None],np.full(len(X),.93)],W(X))
    # T-shirt: the strip in the opening and a band under the jacket hem
    zt=K.ZH-.034;zh_=lambda P:(zt+.080*sst(Y0-.075,Y0+.010,P[:,1])).astype(np.float32);nt=lambda P:np.where(P[:,2]>nz_-.18,np.minimum(P[:,2]-(nz_-.034+.66*(P[:,1]-ny)),.074-np.hypot(P[:,0]*.92,P[:,1]-ny)),-.05).astype(np.float32)
    def tf(P):z=P[:,2];return smin(smin(B.torso(P),B.low(P),.02),limb(P,J['neck']+A(0,.004,-.05),J['neck']+A(0,-.004,.07),[0,1],[.0500,.0470]),.035)-np.interp(z,[zt,zt+.045,1.2,1.35,1.5],[.0125,.0070,.008,.007,.004]).astype(np.float32)
    P,Q=shell(tf,A(-.22,Y0-.17,zt-.02),A(.22,Y0+.19,nz_+.05),.010,[lambda P:zh_(P)-P[:,2],nt,lambda P:np.abs(P[:,0])-.150-9*np.maximum(1.30-P[:,2],0)]);P,Q=comps(P,Q)
    c=warp1(P[:,2],[zt,1.10,1.25,1.4,1.6],[.03,.07,.07,.03,0]);rest=P.astype(float).copy();rest[:,2]+=c-c.max();rest[:,0]*=1.05
    R=drape(P,Q,rest,np.maximum(sst(-.02,-.004,nt(P)),sst(1.45,1.5,P[:,2])),Grid(lambda P:B.low(P),A(-.25,Y0-.2,zt-.04),A(.25,Y0+.22,nz_+.08),.008),40,bend=.5,thk=.004,wrinkle=(52,(.07,.1,.12),.003),goal=.03,lim=(-.005,.004,1));lw=sst(zh+.002,zh+.050,R[:,2])[:,None];R=lap(R,tri(Q),4,.5)*lw+R*(1-lw);ow=(R-A(0,Y0,0))*A(1,1,0);ow/=np.maximum(np.linalg.norm(ow,axis=1,keepdims=True),1e-6);R=R+ow*.0035*(1-lw);S_=tuck(R,C,.004,lambda P:((np.abs(P[:,0])>.046)|(P[:,1]>Y0))&(P[:,2]>zh+.004));dq=S_-R;dq=lap(dq,tri(Q),3,.5)*.6+dq*.4;R=R+dq*sst(zh-.006,zh+.012,R[:,2])[:,None];T1=Cloth(R,Q,P).flipout(np.array([0,Y0,1.2]));E,G=T1.lod(1900,.2+.8*sst(zt+.03,zt+.005,T1.P[:,2]));E['T']=np.ones((len(E['P']),1));cc=E['Q'][G].mean(1);G=G[(cc[:,2]<zh-.010)|((np.abs(cc[:,0])<np.interp(cc[:,2],[1.30,1.46],[.100,.070]))&(cc[:,1]<ny))]
    E,G=seam(E,G,E['Q'][:,2]-zh_(E['Q'])-.018,.0012,.0007,.74);u,i=np.unique(G,return_inverse=True);E={q:a[u] for q,a in E.items()};G=i.reshape(-1,3);finish(bag,'body',E,G,CL['tee'],W,.92,bvh((E['P'],G),(D['P'],F)),.06)
    hm=ring(lambda P:tf(P),A(0,Y0,zt+.0005),(0,-1,0),(1,0,0),90,.32);
    # neckband
    b=ring(lambda P:np.maximum(tf(P)*0+nt(P)*-1,-9),A(0,0,0),(1,0,0),(0,1,0),4,.1) if False else None
    e=np.sort(np.concatenate([T1.F[:,[i,(i+1)%3]] for i in range(3)]),1);u,ct=np.unique(e,axis=0,return_counts=True);bv=np.unique(u[ct==1]);q=np.abs(nt(T1.pat[bv]))<.003;p=T1.P[bv][q];p=p[p[:,1]<ny+.03];a=np.arctan2(p[:,0],-(p[:,1]-ny));o=np.argsort(a);p,a=p[o],a[o];t=np.linspace(-1.75,1.75,60);b=np.stack([np.interp(t,a,p[:,i]) for i in range(3)],1)
    for _ in range(4):b[1:-1]=.5*b[1:-1]+.25*(b[2:]+b[:-2])
    dr=np.stack([-np.sin(t),np.cos(t),0*t+.55],1);dr/=np.linalg.norm(dr,axis=1,keepdims=True);ou=np.stack([np.sin(t),-np.cos(t),0*t+.6],1);ou/=np.linalg.norm(ou,axis=1,keepdims=True);X=np.concatenate([b+dr*h+ou*o_ for h,o_ in((-.002,.0002),(-.001,.0024),(.008,.0032),(.015,.0022),(.016,-.001))]);i=np.arange(5*60).reshape(5,60);a_,b_,c_,d_=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel();FF=np.concatenate([np.stack([a_,b_,c_],1),np.stack([a_,c_,d_],1)]);N=vnormals(X,FF);N*=np.sign((N[i[2]]*ou).sum());bag.add('body',X,FF,N,np.r_[CL['tee']*.95,.92],W(X))
def hood_f(K,B,bag,C,D,F,W,zh,nk,ny,T_):
    """the hood lying on back and shoulders, its lilac lining in the opening, and the cords"""
    J=K.J;nz_=J['neck'][2];top=B.torso;z0=nz_-.012
    HR=[(0,-.088,-.062,.0125),(.032,-.082,-.040,.0150),(.062,-.052,-.012,.0175),(.080,-.006,.012,.0190),(.076,.042,.026,.0200),(.046,.078,.028,.0215),(0,.092,.026,.0225)]
    HR=[A(x,Y0+.010+y,nz_+z-.008) for x,y,z,_ in HR];rr=[.0125,.0150,.0175,.0185,.0195,.0205,.0210]
    n1=Noise(61,(.10,.10,.10));
    def hood(P):
        q=P.copy();q[:,0]=np.abs(q[:,0]);d=None
        for i in range(6):e=limb(q,HR[i],HR[i+1],[0,1],[rr[i],rr[i+1]]);d=e if d is None else smin(d,e,.010)
        for i in range(1,6):d=smin(d,limb(q,HR[i]+A(.012,.004,-.026),HR[i+1]+A(.012,.010,-.034),[0,1],[rr[i],rr[i+1]]),.016)
        c=A(0,Y0+.104,nz_-.052);p=smin(ell(q,(0,Y0+.094,nz_-.050),(.128,.040,.080),Rx(14)),ell(q,(0,Y0+.112,nz_-.120),(.092,.032,.085),Rx(7)),.05);d=smin(d,p,.035);bk=sst(Y0+.03,Y0+.09,q[:,1]);w=n1(P);an=np.arctan2(P[:,0],nz_+.05-P[:,2])
        d=d-.0036*bk*np.abs(np.sin(an*2.0+.8*w))**1.5-.0012*w
        # the hollow between the two edges: the mouth of the hood
        m=smin(ell(q,(0,Y0+.072,nz_+.034),(.062,.030,.050),Rx(28)),ell(q,(0,Y0+.020,nz_+.02),(.058,.075,.05)),.02);d=smax(d,-m,.008);return d
    P,Q=mesh_sdf(hood,A(-.18,Y0-.14,nz_-.24),A(.18,Y0+.20,nz_+.09),.0036);P,F2=reduce_(P,Q,2900);P=newton(hood,P,2,.0012);N=grad(hood,P,.0012);inn=np.hypot(P[:,0],P[:,1]-ny-.012)<.075;lin_=(N[:,:2]*(P-A(0,ny+.01,0))[:,:2]).sum(1)<-.010*0-.002;D2=dict(P=P,N=N,Q=P.copy(),T=np.ones((len(P),1)))
    D2,F2=seam(D2,F2,D2['Q'][:,0].copy(),.0016,.0014,.6,only=lambda Q:Q[:,1]>Y0+.05);lf=lambda Q:pev(lambda P:ell(np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],1).astype(np.float32),(0,Y0+.055,nz_+.040),(.066,.052,.060),Rx(20)),Q);D2,F2,_=split(D2,F2,lf(D2['P']),.0,.12);D2['Q']=D2['P'].copy();D2,F2,col=facet(D2,F2,lambda Q:(lf(Q)<0).astype(int),[CL['hood'],CL['hood']*.60])
    # only what can be seen: not the side that lies on the body
    lm=sst(.004,-.001,lf(D2['P']))[:,None];col=CL['hood']*(1-lm)+CL['hood']*.62*lm;finish(bag,'body',D2,F2,lambda Q:col,W,.93,bvh((D2['P'],F2),(D['P'],F)),.06,nz=lambda Q:.03*Noise(24,(.007,.007,.007))(Q))
    fs=lambda P:np.minimum(C_near(C,P),pev(hood,P))
    for g in(1,-1):
        pts=[]
        for x,z in((.024,-.070),(.027,-.092),(.031,-.120),(.033,-.152),(.031,-.186),(.033,-.222-.012*g)):
            p=np.array([g*x,Y0-.24,nz_+z])
            for _ in range(60):d=float(min(pev(hood,p[None])[0],pev(C.f,p[None])[0]-.004));p=p+np.array([0,1.,0])*np.clip(d,-.02,.03)*.8
            pts.append(p+[0,-.0036,0])
        c=spline(pts,16);X,FF=tube(c,.0027,7);N=vnormals(X,FF);bag.add('body',X,FF,N,np.r_[CL['lilac'],.8],W(X));X,FF=tube([c[-1]+[0,0,.003],c[-1]-[0,.0005,.010],c[-1]-[0,.0008,.021]],.0036,8);bag.hard('body',X,FF,np.r_[CL['metal'],.35],W,40,.8)
        o=pts[0];X,FF=tube([o+[0,.004,0],o+[0,-.0006,.0]],.0060,12);bag.hard('body',X,FF,np.r_[CL['metal'],.35],W,40,.8)
def tee_f(K,B,bag,W):
    """the neck of a T-shirt, seen inside the hood"""
    ny,nz_=Y0+.016,K.J['neck'][2];tf=lambda P:smin(B.torso(P),limb(P,K.J['neck']+A(0,.004,-.05),K.J['neck']+A(0,-.004,.07),[0,1],[.0455,.0430]),.045)-.0022;nt=lambda P:(P[:,2]-(nz_-.024+.34*(P[:,1]-ny))).astype(np.float32);P,Q=shell(tf,A(-.16,Y0-.16,nz_-.19),A(.16,Y0+.14,nz_+.03),.012,[nt,lambda P:np.hypot(P[:,0],P[:,1]-ny).astype(np.float32)-.145,lambda P:(nz_-.170-P[:,2]).astype(np.float32)]);P,Q=comps(P,Q);N=grad(tf,P,.001);k=sst(-.016,-.012,nt(P));bag.add('body',P+N*(k*.0014)[:,None],tri(Q),N,np.c_[(lin('b9a3d8')*(1-.25*np.exp(-((nt(P)+.015)/.003)**2))[:,None]),np.full(len(P),.92)],W(P))
def C_near(C,P):return np.full(len(P),9.)
# ------------------------------------------------------------------ hands
def hand(K,n):
    """field of a hand and the forearm end, its paint, its weights; local axes: t to the thumb, f along the fingers, i into the palm"""
    J=K.J;h=K.hand/.190;R=np.stack([K.T[n],K.F[n],K.N[n]],1).astype(np.float32);O=J['wrist'+n].astype(np.float32);th=1. if K.m else .87
    L=lambda P:((np.asarray(P,np.float32)-O)@R)/h
    tips=[];seg_=[]
    for t,f,sp,l,r in((.0285,.095,.030,(.045,.024,.020),.0088),(.0093,.098,.004,(.048,.028,.021),.0090),(-.0098,.095,-.022,(.045,.026,.021),.0085),(-.0275,.088,-.060,(.036,.019,.019),.0075)):
        p=A(t,f,-.001);a=0.;s=[]
        for q,(k,c) in enumerate(zip(l,(.05,.05,.04))):a+=c;d=A(math.sin(sp)*math.cos(a),math.cos(sp)*math.cos(a),math.sin(a));e=p+d*k;s.append((p,e,(r*(1.04,.97,.90)[q])*th,(r*(.98,.92,.78)[q])*th));p=e
        seg_.append(s);tips.append((p,d,r*th))
    p0=A(.0215,.026,.008);p1=p0+A(*un([.60,.78,.10]))*.046;p2=p1+A(*un([.36,.93,.06]))*.033;p3=p2+A(*un([.28,.95,.08]))*.025;tb=[(p0,p1,.0140*th,.0112*th),(p1,p2,.0112*th,.0104*th),(p2,p3,.0104*th,.0084*th)];tips.append((p3,A(*un([.28,.95,.08])),.0094*th))
    back=A(0,0,-1);tn=A(*un([.45,-.15,-.88]))
    def parts(q):
        d=None
        for (t,f,r0,r1) in((.024,.092,.0100,.0096),(.0085,.095,.0112,.0102),(-.0085,.092,.0108,.0096),(-.0235,.085,.0098,.0086)):e=limb(q,A(t*.52,.004,-.002),A(t,f,-.002),[0,1],[r0*th*1.06,r1*th]);d=e if d is None else smin(d,e,.016)
        d=smin(d,ell(q,(.0175,.040,.010),(.0165*th,.030,.0125*th),Rz(-22)),.014);d=smin(d,ell(q,(-.0215,.040,.0075),(.0125*th,.034,.0115*th)),.014);d=smin(d,limb(q,A(0,-.06,.001),A(0,.004,.0),[0,.6,1],[.0290*th,.0262*th,.0255*th],flat=(A(0,0,1),1.32)),.018);d=smin(d,ell(q,(-.0255,-.004,-.012),(.0075,.0085,.0065)),.010)      # ulna head
        fg=None
        for s in seg_:
            e=None
            for a,b,r0,r1 in s:c=limb(q,a,b,[0,1],[r0,r1]);e=c if e is None else smin(e,c,.0035)
            for k,(a,b,r0,r1) in enumerate(s[1:]):e=smin(e,ell(q,a+back*.0016,(r0*.93,.0075,r0*.98)),.004)
            fg=e if fg is None else smin(fg,e,.0022)
            d=smin(d,ell(q,s[0][0]+A(0,-.002,-.0035),(.0085*th,.0100,.0088*th)),.007)     # knuckle
        tt=None
        for a,b,r0,r1 in tb:c=limb(q,a,b,[0,1],[r0,r1]);tt=c if tt is None else smin(tt,c,.005)
        return d,fg,tt
    def nails(q):
        o=None
        for i,(p,d,r) in enumerate(tips):b=back if i<4 else tn;b=A(*un(b-d*(b@d)));s=A(*np.cross(d,b));M=np.stack([s,d,b],1).astype(np.float32);e=ell(q,p+d*r*-.05+b*r*.62,(r*.72,r*.95,r*.40),M);e=np.maximum(e,(q-(p+d*(r*1.02)))@d);o=e if o is None else np.minimum(o,e)
        return o
    def F(P):q=L(P);d,fg,tt=parts(q);d=smin(d,fg,.0065);d=smin(d,tt,.011);return (np.minimum(d,smax(nails(q)-.0002,d-.0007,.0003))*h).astype(np.float32)
    def W(P):
        q=L(P);w=np.zeros((len(P),NJ),np.float32);d,fg,tt=parts(q);f=q[:,1]-.10*q[:,2]
        ax=(p1-p0)/np.linalg.norm(p1-p0);m=sst(.006,-.005,tt-np.minimum(d,fg)-.0045*(q[:,1]<.075))*sst(-.006,.024,(q-(J['thumb'+n]-O)@R/h)@ax)*sst(.008,.018,q[:,0]);a=sst(.084,.106,f)*(1-m);b=sst(.129,.150,f)*(1-m);hw=1-m-a;u=sst(-.045,.022,q[:,1]);tri_w(w,ID['elbow'+n],ID['wrist'+n+'_half'],ID['wrist'+n],u,np.maximum(hw,0));w[:,ID['thumb'+n]]=m;w[:,ID['fingers'+n]]=a-b;w[:,ID['fingers2'+n]]=b;return w/w.sum(1,keepdims=True)
    return F,W,L,nails,seg_,tb,h,O,R
def b_hands(K,bag):
    from mathutils.bvhtree import BVHTree
    for n,g in SIDE:
        F,W,L,nails,sg,tb,h,O,R=hand(K,n);c=[O+R@(np.array(p)*h) for p in((.05,-.035,.03),(-.05,-.035,-.03),(.07,.21,.05),(-.05,.21,-.05),(.07,-.035,-.03),(-.05,.21,.05))];P,Q=mesh_sdf(F,np.min(c,0)-.005,np.max(c,0)+.005,.0012);q=L(P);keep=np.where(q[:,1]>.15,.9,np.where(q[:,1]>.085,.6,.35));keep[q[:,1]<.01]=.1;P,T=reduce_(P,Q,2750,keep);D,T,v=split(dict(P=P),T,pev(lambda P:nails(L(P))*h,P)-.0001,0.,.2);P=D['P']
        for _ in range(2):N=grad(F,P,.0004);P=P-N*np.clip(pev(F,P),-.0006,.0006)[:,None]
        N=grad(F,P,.0004);q=L(P);T=T[q[T].mean(1)[:,1]>-.030];c=np.tile(SKIN[K.sex]*(.97 if K.m else .98),(len(P),1));dors=(N@R)[:,2];e=np.zeros(len(P))
        for s in sg:
            for k,(a,b,r0,_) in enumerate(s):e=np.maximum(e,np.exp(-(length(q-(a+A(0,0,-r0*.8)))/(.0085 if k else .0105))**2)*(dors<.2))
            p=s[-1][1];e=np.maximum(e,.8*np.exp(-(length(q-p)/.008)**2))
        c=c*(1+e[:,None]*np.array([.02,-.20,-.19]))*(1+.55*sst(.1,.8,dors)[:,None]*np.array([.05,-.10,-.08]))*(1+.02*Noise(4,(.02,.02,.02))(P)[:,None])
        nl=nails(q)<.0002;c[nl]=SKIN[K.sex]*np.array([1.12,.98,1.02]);ro=np.where(nl,.28,.52);ao=occlude(P,N,[BVHTree.FromPolygons(P.tolist(),T.tolist())],.018,16);c=c*(1-(1-ao)[:,None]*np.array([.55,.74,.78]));bag.add('body',P,T,N,np.c_[c,ro],W(P))
# ------------------------------------------------------------------ trainers
def shank(K):
    def f(P):
        w=np.zeros((len(P),NJ),np.float32)
        for n,g in SIDE:tri_w(w,ID['knee'+n],ID['ankle'+n+'_half'],ID['ankle'+n],sst(.245,.165,P[:,2]),(P[:,0]*g>0)*1.)
        return w
    return f
def b_shoes(K,bag):
    m=K.m;s0=K.sole;k=1. if m else .905;kw=1. if m else .90;W2=shank(K);tj=-(K.J['toeL'][1]-Y0);pal=dict(main=lin('ecebe8') if m else lin('efebe6'),over=lin('c9c9cc') if m else lin('d3c8e0'),acc=lin('5b3a86') if m else lin('a48ccb'),mid=lin('f3f2ef'),out=lin('8f8b86') if m else lin('c9b79a'),tong=lin('dfdee0') if m else lin('e9e4ee'),lace=lin('f7f6f4'),lin=lin('4a4558') if m else lin('b9a8d6'))
    def last(q):
        x=np.abs(q[:,0]);y=q[:,1];d=ell(q,(.0015,.122,.100),(.0425,.092,.0445));d=smin(d,ell(q,(-.010,.168,.099),(.028,.046,.036)),.02);d=smin(d,ell(q,(-.001,.052,.114),(.0365,.098,.057)),.035);d=smin(d,ell(q,(0,-.014,.122),(.0325,.0475,.058)),.03);return smin(d,limb(q,A(0,.000,.130),A(0,-.006,.215),[0,1],[.0345,.0385],flat=(A(0,1,0),.90)),.028)
    zs=lambda f:s0+.0275+.0065*sst(.06,-.04,f)+.0075*np.clip((f-.13)/.09,0,1)**2      # upper edge of the midsole
    top=lambda q:.196+.30*np.clip(-q[:,1]-.030,0,.03)-.55*np.clip(q[:,1]+.012,0,.022)
    thr=lambda q:np.maximum(np.maximum(np.abs(q[:,0])-(.0125+.055*np.clip(.115-q[:,1],0,.10)*.35),.034-q[:,1]),q[:,1]-.122)       # the slit under the laces
    def upperf(q):
        d0=last(q);d=smax(d0,zs(q[:,1])-.006-q[:,2],.003);d=smax(d,q[:,2]-top(q),.003)
        over=np.minimum.reduce([np.maximum(q[:,2]-(zs(q[:,1])+.0135+.020*sst(.165,.215,q[:,1])),.120-q[:,1]),np.maximum(q[:,1]+.030-.35*(q[:,2]-.13),q[:,2]-.176),np.maximum(thr(q)-.013,.030-q[:,1]),np.abs(q[:,1]-.045-.75*(q[:,2]-.13))-.0095]);d=d-.0013*sst(.0012,-.0012,over)
        d=smax(d,-np.maximum(thr(q),-(d0+.0045)),.0016);return smax(d,-smax(limb(q,A(0,-.004,.14),A(0,-.008,.25),[0,1],[.026,.0335],flat=(A(0,1,0),.88)),.150-q[:,2],.01),.004)
    def tongue(q):f,z=q[:,1],q[:,2];return smax(smax(last(q)+.0012-.0030*sst(.06,.02,f),np.abs(q[:,0])-.0225,.004),np.maximum(np.maximum(-.004-f,f-.126),np.maximum(.120-z,z-.209-.4*f)),.0035)
    def plan(q):
        o=None
        for z in(.100,.110,.120):e=last(np.stack([q[:,0],q[:,1],np.full(len(q),z,np.float32)],1));o=e if o is None else np.minimum(o,e)
        return o
    def solef(q):
        o=plan(q);z=q[:,2];f=q[:,1];zb=s0+.013*np.clip((f-.125)/.095,0,1)**2+.005*np.clip((-f-.035)/.035,0,1)**2;bul=.0040+.0030*np.sin(np.clip((z-zb)/.034,0,1)*math.pi)-.0016*np.exp(-((z-zb-.0145)/.0014)**2);d=smax(smax(o-bul,z-zs(f)-.0015,.004),zb-z,.003);gr=np.minimum(np.abs(((f+.3*np.abs(q[:,0]))%.0135)-.00675)-.0017,np.abs(np.abs(q[:,0])-.012)-.0015);return smax(d,-np.maximum(gr,z-zb-.0026),.0008)
    for n,g in SIDE:
        S0=lambda P,g=g:np.stack([(P[:,0]-g*K.HX)*g/kw,-(P[:,1]-Y0)/k,P[:,2]],1).astype(np.float32);inv=lambda p,g=g:np.array([g*(K.HX+p[0]*kw),Y0-p[1]*k,p[2]]);lo=A(g*K.HX-.06,Y0-.235,s0-.005);hi=A(g*K.HX+.06,Y0+.085,.24)
        def wf(P,n=n,g=g):
            w=W2(P);a=w[:,ID['ankle'+n]].copy()+w[:,ID['knee'+n]]+w[:,ID['ankle'+n+'_half']];w[:]=0;t=sst(-.022,.024,-(P[:,1]-Y0)-tj+.25*(P[:,2]-.10));w[:,ID['ankle'+n]]=1-t;w[:,ID['toe'+n]]=t;return w
        def make(f,vox,num,paint,wfn,ao=.02,keep=None):
            fw=lambda P:f(S0(P))*min(k,kw);P,Q=mesh_sdf(fw,lo,hi,vox);P,T=reduce_(P,Q,num);D=dict(P=P)
            for p in paint:D,T,_=split(D,T,pev(lambda P:p[0](S0(P)),D['P']),0.,.12)
            P=D['P']
            for _ in range(2):N=grad(fw,P,.0006);P=P-N*np.clip(pev(fw,P),-.001,.001)[:,None]
            c=np.zeros((len(T),4));qc=S0(P[T].mean(1))
            for p in paint:mk=p[0](qc)<0;c[mk]=np.r_[p[1],p[2]]
            x=P[T];ctr=x+(x.mean(1,keepdims=True)-x)*.12;N=grad(fw,ctr.reshape(-1,3),.0006);Nv=grad(fw,P,.0008)[T].reshape(-1,3);N=np.where(((N*Nv).sum(1)>.80)[:,None],Nv,N);a=occlude(P,grad(fw,P,.0006),bvh((P,T)),ao,14)[T].reshape(-1);cc=np.repeat(c,3,0);cc[:,:3]*=(.45+.55*a)[:,None];X=P[T].reshape(-1,3);bag.add('shoes',X,np.arange(len(X)).reshape(-1,3),N,cc,wfn(X.astype(np.float32)))
        full=lambda q:np.full(len(q),-1.,np.float32);mud=lambda q:np.maximum(q[:,2]-(zs(q[:,1])+.0135+.020*sst(.165,.215,q[:,1])),.120-q[:,1]);heel=lambda q:np.maximum(q[:,1]+.030-.35*(q[:,2]-.13),q[:,2]-.176);eye=lambda q:np.maximum(np.maximum(thr(q)-.013,.030-q[:,1]),-.5);strp=lambda q:np.maximum(np.abs(q[:,1]-.045-.75*(q[:,2]-.13))-.0095,-1.);inner=lambda q:last(q)+.0022;col=lambda q:q[:,2]*-1+.176+0*q[:,0]
        make(upperf,.0017,1500,[(full,pal['main'],.72),(lambda q:-(q[:,2]-.176),pal['tong'],.85),(mud,pal['over'],.70),(eye,pal['over'],.62),(strp,pal['acc'],.55),(heel,pal['acc'],.55),(lambda q:np.where(q[:,2]>.150,inner(q)*1.,1.),pal['lin'],.9)],wf)
        make(tongue,.0020,260,[(full,pal['tong'],.85)],wf);make(solef,.0019,1200,[(full,pal['mid'],.60),(lambda q:q[:,2]-(s0+.0060+.013*np.clip((q[:,1]-.125)/.095,0,1)**2+.005*np.clip((-q[:,1]-.035)/.035,0,1)**2),pal['out'],.72)],wf,.012)
        # laces, eyelets and the bow
        sh=lambda P:np.minimum(upperf(S0(P)),tongue(S0(P)))*k
        def onto(x,f,up=.0012):
            p=inv((x,f,.235))
            for _ in range(60):p=p-np.array([0,0,1.])*np.clip(pev(sh,p[None])[0],-.01,.03)*.7
            return p+np.array([0,0,up])
        fs=np.linspace(.116,.056,6)
        for i,f in enumerate(fs):
            w_=.0165+.0012*i
            for a in(1,-1):
                pts=[onto(a*x*w_,f-.0125*(x+1)/2*(i<5)) for x in np.linspace(-1,1,5)];pts=np.array(pts);pts[1:-1,2]=np.maximum(pts[1:-1,2],(pts[:-2,2]+pts[2:,2])/2)+.0004*(a>0)
                if i==5 and a<0:continue
                X,FF=tube(pts,.0020,4,False);bag.add('shoes',X,FF,vnormals(X,FF),np.r_[pal['lace'],.85],wf(X.astype(np.float32)))
        c=onto(0,.052,.0035)
        for a in(1,-1):
            q=lambda x,f,z:c+np.array([g*x*kw,-f*k,z]);lp=spline([q(0,0,0),q(a*.011,.004,.0035),q(a*.026,.008,-.001),q(a*.034,.015,-.011),q(a*.027,.019,-.012),q(a*.012,.009,-.002),q(0,0,0)],11);X,FF=tube(lp,.0018,4,False);bag.add('shoes',X,FF,vnormals(X,FF),np.r_[pal['lace'],.85],wf(X.astype(np.float32)));lp=spline([q(0,0,0),q(a*.010,.012,.002),q(a*.020,.028,-.008),q(a*.024,.042,-.018)],8);X,FF=tube(lp,.0017,5);bag.add('shoes',X,FF,vnormals(X,FF),np.r_[pal['lace']*.95,.85],wf(X.astype(np.float32)))
        X,FF=tube([c+[-.004,0,0],c+[0,0,.0012],c+[.004,0,0]],.0036,7);bag.add('shoes',X,FF,vnormals(X,FF),np.r_[pal['lace']*.92,.85],wf(X.astype(np.float32)))
        # sock
        zz=np.linspace(.150,.228,5);kk=40;t=np.arange(kk)*2*math.pi/kk;rb=(np.arange(kk)%2)*.0009;X=np.concatenate([np.stack([g*K.HX+np.cos(t)*(r+rb)*.94,Y0+.004+np.sin(t)*(r+rb)*1.08,np.full(kk,z)],1) for z,r in zip(zz,np.interp(zz,[.15,.19,.228],[.0335,.0345,.0360])*(1 if m else .90))]);i=np.arange(5*kk).reshape(5,kk);j=np.roll(i,-1,1);FF=np.concatenate([np.stack([i[:-1].ravel(),j[:-1].ravel(),j[1:].ravel()],1),np.stack([i[:-1].ravel(),j[1:].ravel(),i[1:].ravel()],1)]);bag.add('shoes',X,FF,vnormals(X,FF),np.c_[np.tile(CL['sock'],(len(X),1))*(.80+.22*np.tile(np.arange(kk)%2,5))[:,None],np.full(len(X),.95)],W2(X))
# ------------------------------------------------------------------ skates (the ones of skater.py on this skeleton) and helmet
def b_skates(K,bag):
    import skater as S
    S.HX=K.HX;S.PARTS.clear()
    for n,g in SIDE:
        for i in(1,2,3,4):S.J[f'wheel{n}{i}']=K.J[f'wheel{n}{i}']
    o=S.shell
    if not K.m:S.shell=lambda q:o(q/A(.965,.925,1.))*.93
    p0=S.C['tyre'],S.C['accent'];S.C['tyre']=(lin('b9a6dd') if K.m else lin('cfe3dc'),.35);S.C['tyred']=(lin('7a6b9c') if K.m else lin('88a39b'),.5);S.C['ink']=(lin('5b3a86'),.4);S.C['accent']=(lin('34363b'),.92) if K.m else (CL['lilac'],.5)
    if not K.m:S.C['shell']=(lin('ece8f2'),.34)
    sd=S.sdf;S.sdf=lambda pa,f,lo,hi,h,n,*a,**k:sd(pa,f,lo,hi,h,int(n*(.62 if n>300 else .85)),*a,**k);la=S.lathe;S.lathe=lambda c,pr,n,cols,ph=0.:la(c,pr,16 if n==20 else n,cols,ph);S.skates();S.shell=o;S.sdf=sd;S.lathe=la
    for part,P,F,M,N,w,a in S.PARTS:
        c=np.array([[*S.C[k][0],S.C[k][1]] for k in M]);met=np.array([.9 if k in('alu','steel') else 0. for k in M]);X=P[F].reshape(-1,3);cc=np.repeat(c,3,0);cc[:,:3]*=a[F].reshape(-1,3);w=w[F].reshape(-1,w.shape[1]);W=np.zeros((len(X),NJ),np.float32);W[:,:w.shape[1]]=w;bag.add('skates',X,np.arange(len(X)).reshape(-1,3),N[F].reshape(-1,3),cc,W,np.repeat(met,3))
def b_helmet(K,bag):
    fc=Face(K);sc=fc.sc;hw=rigid('head');c0=A(0,-3.,31.);O,I=A(104,125,113),A(94.5,115.5,103);col=(lin('eceaf0'),lin('5b3a86')) if K.m else (lin('b7a2da'),lin('f1eff5'))
    def f(P):
        h=(P-fc.C)/sc;q=np.stack([np.abs(h[:,0]),-h[:,1],h[:,2]],1).astype(np.float32);x,w,z=q.T;d=smax(ell(q,c0,O),-ell(q,c0,I),2.5);rim=np.interp(w,[-125,-85,-50,-15,15,45,80,130],[-14,-10,8,32,37,42,50,54]).astype(np.float32);rim=.5*rim+.25*np.interp(w-9,[-125,-85,-50,-15,15,45,80,130],[-14,-10,8,32,37,42,50,54])+.25*np.interp(w+9,[-125,-85,-50,-15,15,45,80,130],[-14,-10,8,32,37,42,50,54]);d=smax(d,(rim-z).astype(np.float32),4.)
        d=d-1.5*np.exp(-((z-rim-9)/5.)**2).astype(np.float32)*(ell(q,c0,O)>-4)
        for xc,wc,L_,b,zz in((0,58,24,6.5,95),(0,2,24,7.,100),(0,-56,24,6.5,90),(34,48,25,6.,85),(38,-8,27,6.5,85),(35,-66,23,6.,75),(64,20,20,5.,62),(65,-30,20,5.,62)):
            u=np.abs(w-wc)-(L_-b);v=np.abs(x-xc-.06*(w-wc)*(xc>0));s=np.sqrt(np.maximum(u,0)**2+v*v)-b;d=smax(d,-np.maximum(s,45-z).astype(np.float32),2.)
        return (d*sc).astype(np.float32)
    P,Q=mesh_sdf(f,fc.C-.15*sc*1000,fc.C+.16*sc*1000,.0021);P,T=reduce_(P,Q,2400);D=dict(P=P);loc=lambda P:(lambda h:np.stack([np.abs(h[:,0]),-h[:,1],h[:,2]],1).astype(np.float32))((P-fc.C)/sc);fo=lambda P:ell(loc(P),c0,O-A(3.2,3.2,3.2));bu=lambda P:loc(P)[:,0]-19;bd=lambda P:np.abs(bu(P))-3.
    for v,l in((fo,0.),(bu,-3.),(bu,3.)):D,T,_=split(D,T,pev(v,D['P']),l,.10)
    P=D['P'];N=grad(f,P,.0006);P=P-N*np.clip(pev(f,P),-.001,.001)[:,None];N=grad(f,P,.0006);cm=P[T].mean(1);z=np.where(fo(cm.astype(np.float32))<0,2,np.where((bd(cm)<0)&(loc(cm)[:,2]>66),1,0));k=np.stack([T.ravel(),np.repeat(z,3)],1);u,i=np.unique(k,axis=0,return_inverse=True);c=np.array([np.r_[col[0],.42],np.r_[col[1],.42],np.r_[lin('2b2d31'),.9]])[u[:,1]];bag.add('helmet',P[u[:,0]],i.reshape(-1,3),N[u[:,0]],c,hw(u))
    wh=lambda p:fc.C+np.array([p[0],-p[1],p[2]])*sc
    for g in(1,-1):
        for pts in([(90,18,40),(84,14,16),(80,8,-22),(73,18,-52),(52,34,-88),(24,62,-116),(0,70,-124)],[(86,-52,16),(84,-30,-4),(81,-8,-22)]):
            p=[]
            for q in pts:
                x=wh((q[0]*g,q[1],q[2]))[None]
                for _ in range(14):d=pev(fc,x)[0];x=x+(np.maximum(.0022-d,0) if q[2]>-100 else np.clip(.0022-d,-.01,.01))*grad(fc,x,.001)
                if q[2]<=-100:
                    x=wh((q[0]*g,q[1],-150.))[None]
                    for _ in range(40):x=x+A(0,0,1)*np.clip(pev(fc,x)-.0028,-.01,.01)[:,None]*.8
                p.append(x[0])
            c=spline(p,16);t=np.gradient(c,axis=0);N=grad(fc,c,.002);L=np.cross(t,N);L/=np.linalg.norm(L,axis=1,keepdims=True);h_=.0068;X=np.concatenate([c-L*h_,c-L*h_+N*.0012,c+L*h_+N*.0012,c+L*h_]);m=len(c);F=[]
            for a in range(3):
                for j in range(m-1):F+=[(a*m+j,a*m+j+1,(a+1)*m+j+1),(a*m+j,(a+1)*m+j+1,(a+1)*m+j)]
            bag.hard('helmet',X,F,np.r_[lin('2f3036'),.7],hw,50)
    b=wh((0,69,-150))[None]
    for _ in range(40):b=b+A(0,0,1)*np.clip(pev(fc,b)-.0075,-.01,.01)[:,None]*.8
    b=b[0];R=np.eye(3);X,F=tube([b+[-.016*1,0,0],b+[-.0155,0,0],b+[.0155,0,0],b+[.016,0,0]],[.004,.0075,.0075,.004],8);bag.hard('helmet',X,F,np.r_[lin('1f2024'),.4],hw,40)
    kn=wh((0,-103,-6));X,F=tube([kn+[0,-.004,0],kn+[0,.006,0],kn+[0,.0075,0]],[.0125,.0125,.010],14);bag.hard('helmet',X,F,np.r_[lin('1f2024'),.5],hw,40)
GROUPS={}
def build(K,only=()):
    out=[]
    for g,(names,fn) in ORDER.items():
        c=f'{CACHE}/{K.sex}_{g}.npy' if CACHE else ''
        if only and g not in only and c and os.path.exists(c):out+=np.load(c,allow_pickle=True).tolist();continue
        if only and g not in only:continue
        b=Bag();fn(K,b);print('  group',g,'tris',sum(len(p['F']) for p in b),round(time.time()-t0,1),'s',flush=True)
        if c:np.save(c,np.array(list(b)+[None],object)[:-1],allow_pickle=True)
        out+=list(b)
    return out
ORDER=dict(head=('head',b_head),hair=('hair',b_hair),legs=('legs',b_legs),top=('top',b_top),hands=('hands',b_hands),shoes=('shoes',b_shoes),skates=('skates',b_skates),helmet=('helmet',b_helmet))
if __name__=='__main__':
    av=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if av and av[0]=='test':test(av[1],av[2:] or list(SHEETS))
    else:
        for sex in([av[0]] if av else'mf'):K=Skel(sex);write(K,build(K,av[1:]))
