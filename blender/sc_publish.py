"""Puts sculptures into a side folder first (out/sc_pub), nothing live is touched.
blender -b -P blender/sc_publish.py -- props            out/sc_pub/props.glb from the asset caches, every data/sculpt/mon_*.npz named in data/sculpt/accepted.txt in place of the old asset
blender -b -P blender/sc_publish.py -- tile:-1,-1       out/sc_pub/n_-1_-1.glb from the module caches (after bake.py z_x 1)"""
import sys,os,glob;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,export_campus as X,sckit,kit,preview
OK=open(kit.ROOT+'/data/sculpt/accepted.txt').read().split()     # only pieces that passed the critic
X.OUT=kit.ROOT+'/out/sc_pub';os.makedirs(X.OUT,exist_ok=True);a=sys.argv[sys.argv.index('--')+1];preview.reset()
if a.startswith('tile'):
    t=[int(v) for v in a[5:].split(',')];n=100003;i=(t[0]*7+t[1]*3)%n;X.near(f'{i}/{n}');os.remove(f'{kit.ROOT}/out/own_{i}.json')
else:
    import numpy as np
    from sc_tone import soften
    L0=X.load;N=[os.path.basename(f)[:-4] for f in sorted(glob.glob(sckit.DIR+'mon_*.npz')) if os.path.basename(f)[:-4] in OK]
    def load(mod,lv):
        r=L0(mod,lv)
        if mod!='a_monuments':return r
        k=[]
        for o in r:
            if o.name.split('.')[0][3:] in N:bpy.data.objects.remove(o)
            else:k.append(o)
        for n in N:o=sckit.load(n,lv);o.name='as_'+n;soften(o,n);k.append(o)
        bpy.context.view_layer.update();return k
    import inspect                                                    # finer than the eye sees, a quarter smaller: 13 bit positions (1 mm on 8 m), 8 bit normals and colours
    q=inspect.getsource(X.dump);assert 'export_draco_position_quantization=15,export_draco_normal_quantization=9' in q
    exec(q.replace('export_draco_position_quantization=15,export_draco_normal_quantization=9','export_draco_position_quantization=13,export_draco_normal_quantization=8,export_draco_color_quantization=8'),X.__dict__)
    X.load=load;X.assets(False);print('SCULPTED',len(N),N)
