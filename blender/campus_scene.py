"""Assemble the whole campus from out/cache. blender -b -P blender/campus_scene.py -- --shots a,b [--res 1600x1000] [--spp 96] [--out full] [--cam x,y,z --look x,y,z --lens 35 --sun az,el --ev -.6]
Per building the detail level follows the distance to the camera. Trees: data/trees.json [{k,x,y,s,r,v}] with k an asset name stem (k_0,k_1..); props: data/props.json {asset:[[x,y,z,rot,scale],..]}
--season sp|su|au|wi: mid-April, summer (default, the scene as modelled), early November, mid-January with snow; season_scene.py does it. Without --sun the hour of the summer light is kept
and the sun stands where it is at that hour in the season; --sun 15.5 = clock time in Beijing, --sun az,el = as given. Warm clothes: out/cache/season_*.blend from season_people.py"""
import sys,os,math,json,argparse,time,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
from mathutils import Vector as V
import kit,preview,scene as S
R=kit.ROOT;CA=R+'/out/cache/'
RING={True:(95,300),False:(22,140)}   # metres: full detail, then middle, then far; trees / other things
OWN=['auditorium','gate','xuetang','science','teach','library']
def load(mod,lv,want=None):
    """append the meshes of one baked module; want(name,centre)->bool"""
    f=f'{CA}{mod}_{lv}.blend'
    if not os.path.exists(f):print('NO CACHE',mod,lv);return []
    with bpy.data.libraries.load(f) as (a,b):b.objects=list(a.objects)
    r=[]
    for o in b.objects:
        if o is None:continue
        if o.type!='MESH' and o.type!='EMPTY':bpy.data.objects.remove(o);continue
        bpy.context.collection.objects.link(o);r.append(o)
    bpy.context.view_layer.update();k=[]
    for o in r:
        if o.type=='MESH' and want:
            c=sum((o.matrix_world@V(q) for q in o.bound_box),V())/8
            if not want(o,c):bpy.data.objects.remove(o);continue
        k.append(o)
    return k
def near(cam,d0,d1):
    return lambda o,c:d0<=math.hypot(c.x-cam[0],c.y-cam[1])<d1
def wedge(cam,look,lens,pts,extra=25):
    """points that can matter for a view: inside the field of view plus everything close to the camera"""
    d=np.array([look[0]-cam[0],look[1]-cam[1]],float);l=np.hypot(*d);p=pts[:,:2]-np.array(cam[:2]);r=np.hypot(p[:,0],p[:,1])
    if l<1:return np.ones(len(pts),bool)
    a=(p@(d/l))/np.maximum(r,.01);h=math.atan(18/lens)*1.25;return (a>math.cos(min(h,3.1)))|(r<extra+60)
def zones():return sorted(os.path.basename(f)[:-3] for f in glob.glob(R+'/blender/z_*.py') if 'test' not in f)
def assemble(cam,look,lens,trees=True,props=True,se=None):
    """se: a season_scene.Season, None = summer"""
    t=time.time()
    for m in OWN:
        d=math.dist(cam[:2],dict(auditorium=(0,0),gate=(0,-304),xuetang=(70,-140),science=(-36,-96),teach=(-40,-190),library=(90,130))[m]);load(m,2)
    for z in zones():
        if z=='z_ground':load(z,2);continue
        load(z,2,near(cam,-1,330));load(z,0,near(cam,330,9e9))
    print('buildings',round(time.time()-t,1),flush=True)
    if se:se.begin(cam,look)
    A={};IX={}
    for f in sorted(glob.glob(CA+'a_*_2.blend')):
        with bpy.data.libraries.load(f) as (x,_):IX.update({n.split('.')[0][3:]:(os.path.basename(f)[:-8],n) for n in x.objects})
    def asset(name,lv):
        """one asset mesh, loaded when first needed"""
        if (name,lv) not in A:
            o=None
            if name in IX:
                f=(se and se.people(name,lv)) or f'{CA}{IX[name][0]}_{lv}.blend'
                if os.path.exists(f):
                    with bpy.data.libraries.load(f) as (x,y):y.objects=[n for n in x.objects if n.split('.')[0]=='as_'+name][:1]
                    o=next(iter(y.objects),None)
            A[(name,lv)]=o
        return A[(name,lv)]
    def put(name,rows,var=None):
        """rows n×(x,y,z,rot deg,s); three rings of detail"""
        P=np.asarray(rows,float);P=P[wedge(cam,look,lens,P)]
        if not len(P):return
        d=np.hypot(P[:,0]-cam[0],P[:,1]-cam[1])+max(0,cam[2]-15);r=RING[var is not None]
        for lv,q in((2,P[d<r[0]]),(1,P[(d>=r[0])&(d<r[1])]),(0,P[d>=r[1]])):
            if not len(q):continue
            o=asset(name,lv)
            if o and se and var:                          # variants of the season, chosen by place
                L=[(lambda c:(setattr(c,'data',v.data),c)[1])(v.copy()) for v in se.asset(name,lv,o)];S.scatter(f'{name}_L{lv}',np.c_[q[:,:3],np.radians(q[:,3]),q[:,4],(np.abs(q[:,0]*7.3+q[:,1]*3.1).astype(int)*7//3)%len(L)],L)
            elif o:ob=o.copy();ob.data=o.data;S.scatter(f'{name}_L{lv}',np.c_[q[:,:3],np.radians(q[:,3]),q[:,4],np.zeros(len(q))],[ob])
            else:print('NO ASSET',name,lv,len(q))
    if trees and os.path.exists(R+'/data/trees.json'):
        T=json.load(open(R+'/data/trees.json'));V_={}
        G=json.load(open(R+'/data/ground2.json'))
        def level(x,y):
            """water level under a water plant"""
            for w in G['water']:
                v=np.asarray(w['o'])
                if v[:,0].min()-1<=x<=v[:,0].max()+1 and v[:,1].min()-1<=y<=v[:,1].max()+1:return w['z']
            return .02
        st=lambda q:q.get('a',q['k']);n={k:len([1 for a in IX if a.rsplit('_',1)[0]==k and a.rsplit('_',1)[1].isdigit()]) for k in {st(q) for q in T}}
        for q in T:
            k=st(q)
            z=se.tree(k,q) if se else 1.
            if n[k] and z:V_.setdefault(f"{k}_{q['v']%n[k]}",[]).append((q['x'],q['y'],level(q['x'],q['y']) if k in('lotus','reed') else q.get('z',.02),q['r'],q['s']*z if se else q['s']))
        for k,v in V_.items():put(k,v,True)
        print('trees',len(T),'missing kinds',[k for k,v in n.items() if not v],flush=True)
    if props and os.path.exists(R+'/data/props.json'):
        P=json.load(open(R+'/data/props.json'));P=se.props(P) if se else P
        for k,v in P.items():
            if v:put(k,v)
        print('props',sum(map(len,P.values())),flush=True)
    if cam[2]<25:
        import z_ground
        if hasattr(z_ground,'blades'):
            try:z_ground.blades(cam,35)
            except Exception:import traceback;traceback.print_exc()
    if se:se.finish(cam,look)
    print('ASSEMBLED',round(time.time()-t,1),flush=True)
SHOTS=dict(S.SHOTS)
if __name__=='__main__':
    f=lambda s:tuple(float(x) for x in s.split(','));a=argparse.ArgumentParser();a.add_argument('--shots',default='');a.add_argument('--res',default='1200x750');a.add_argument('--spp',type=int,default=48);a.add_argument('--out',default='full');a.add_argument('--cam',type=f);a.add_argument('--look',type=f);a.add_argument('--lens',type=float,default=32);a.add_argument('--sun',type=f);a.add_argument('--season',default='su',choices=('sp','su','au','wi'));a.add_argument('--ev',type=float,default=-.62);a.add_argument('--cover',type=float);a.add_argument('--notrees',action='store_true')
    A=a.parse_args(sys.argv[sys.argv.index('--')+1:]);L=[(s,)+tuple(SHOTS[s]) for s in A.shots.split(',') if s]
    if A.cam:L.append(('cam',A.cam,A.look,A.lens,(232,36),A.ev))
    if A.season!='su' or (A.sun and len(A.sun)==1):import season_scene as SS
    for n,c,l,lens,sun,ev in L:
        se=SS.Season(A.season) if A.season!='su' else None;k=se.LOOK[A.season] if se else dict(cover=.47,ev=0.,haze=3200.)
        if A.sun and (A.cam or len(A.sun)==1):sun=A.sun if len(A.sun)>1 else SS.solar(SS.DAY[A.season],A.sun[0])
        elif se:sun=SS.sun_for(A.season,sun[0])
        print('SUN',[round(q,1) for q in sun],flush=True)
        preview.reset();kit._m.clear();assemble(c,l,lens,not A.notrees,se=se);w,h=map(int,A.res.split('x'));preview.cycles(w,h,A.spp);wd=preview.world(*sun)
        if se:se.sky(wd);bpy.context.scene.cycles.transparent_max_bounces=32
        S.clouds(wd,k['cover'] if A.cover is None else A.cover);S.haze(k=k['haze'],**(dict(col=k['col']) if se else {}));bpy.context.scene.view_settings.exposure=ev+k['ev'];preview.camera(c,l,lens);preview.render(f'{R}/out/{A.out}_{n}.jpg')
