"""Fit test for the ornament pieces of sc_orn.py: builds the old building without the calls that have to go, loads the pieces at their places, renders.
blender -b -P blender/sc_orn_fit.py -- BUILDING OUT.jpg --cam x,y,z --look x,y,z [...] [--lens 50] [--res 800x700] [--old] [--world]     BUILDING: xt | gate | aud | gz
Camera coordinates are in the piece frame of the building (xt: tower frame, u along the front, -v outwards; others: module frame). --old = building as it is today. --world prints the world places."""
import sys,os,math,argparse;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,kit,sckit,preview
from mathutils import Matrix,Vector as V
_c=9.25/2-1.87*.5**.5   # xuetang.tower: with b.at(c,c,0,-45)
FR=dict(xt=(_c,_c,-45),gate=(0,0,0),aud=(0,0,0),gz=(0,0,0))
PUT=dict(
 xt=[('mon_orn_xt_spandrel_l',0,0,0,0),('mon_orn_xt_spandrel_r',0,0,0,0),('mon_orn_xt_lintel',-2.13,0,3.65,0),('mon_orn_xt_lintel',2.13,0,3.65,0),('mon_orn_xt_rings',-.915,.05,6.03,0),('mon_orn_xt_rings',.915,.05,6.03,0)]+[('mon_orn_xt_console',s*u,0,10.07,0) for s in(-1,1) for u in(3.27,3.77)],
 gate=[('mon_orn_gate_volute_e',6.08,-.30,4.432,0),('mon_orn_gate_volute_w',-6.08,-.30,4.432,0),('mon_orn_gate_volute_e',-6.08,.30,4.432,180),('mon_orn_gate_volute_w',6.08,.30,4.432,180)],
 aud=[('mon_orn_aud_capital',x,-22.54,9.44,0) for x in(-5.7,-1.9,1.9,5.7)],gz=[(n,.7+x+e*.13,-77.0,3.05,0) for a,b in((-4.85,-1.8),(-1.8,1.8),(1.8,4.85)) for n,x,e in(('mon_orn_gz_queti_r',a,1),('mon_orn_gz_queti_l',b,-1))])
MOD=dict(xt='xuetang',gate='gate',aud='auditorium',gz='z_gongzi')
def band(b,do,m='stucco'):
    """arch band of the door with the measured crown (ref/sculpt/orn_xt2006.jpg): replaces  surround(b,q,.36,-.055,0);surround(b,off(do,.43),.035,-.085,0)  in xuetang.tower"""
    zs=do[2][1];h0=max(p[1] for p in do)-zs;w0=(do[1][0]-do[0][0])/2
    g=lambda dx,dh:[(p[0]*(w0+dx)/w0,p[1] if p[1]<=zs+1e-9 else zs+(p[1]-zs)*(h0+dh)/h0) for p in do]
    def strip(A,ya,C,yb):
        A=A[1:]+A[:1];C=C[1:]+C[:1]
        for p,q,r,s in zip(A,A[1:],C,C[1:]):b.face([(p[0],ya,p[1]),(r[0],yb,r[1]),(s[0],yb,s[1]),(q[0],ya,q[1])],m)
    a,c,d,e=g(.07,.07),g(.43,.285),g(.435,.29),g(.465,.32)
    strip(a,0,a,-.055);strip(a,-.055,c,-.055);strip(c,-.055,d,-.075);strip(d,-.075,e,-.070);strip(e,-.070,e,0)
def drop(k,m):
    no=lambda *a,**q:None
    if k=='xt':
        m.cartouche=no;m.scrollbracket=no;m.triglyph=no;m.ringpanel=no;_s=m.surround
        def sur(b,o,d,y0,y1,*a):
            if (d,y0)==(.36,-.055):band(b,m.off(o,-.07))      # the two outer rings of the arch: crown at 4.73 m instead of 4.88
            elif (d,y0)!=(.035,-.085):_s(b,o,d,y0,y1,*a)
        m.surround=sur
    if k=='gz':m.queti=no
    if k=='gate':m.spiral=no
    if k=='aud':m.capital=no
def place(k):
    fx,fy,fr=FR[k];o=[];M0=Matrix.Translation((fx,fy,0))@Matrix.Rotation(math.radians(fr),4,'Z')
    for n,x,y,z,r in PUT[k]:o.append((n,M0@Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(r),4,'Z')))
    return o,M0
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('b');a.add_argument('out');t=lambda s:tuple(float(x) for x in s.split(','))
    a.add_argument('--cam',type=t,action='append');a.add_argument('--look',type=t,action='append');a.add_argument('--lens',type=float,default=50);a.add_argument('--res',default='800x700');a.add_argument('--old',action='store_true');a.add_argument('--world',action='store_true');a.add_argument('--sun',type=t,default=(250,45));a.add_argument('--roll',type=float,default=0);a.add_argument('--spp',type=int,default=24);a.add_argument('--fast',action='store_true')
    A=a.parse_args(sys.argv[sys.argv.index('--')+1:]);preview.reset();os.environ['Z_ONLY']='1059165167';m=__import__(MOD[A.b])
    if A.b=='gz':FR['gz']=(*m.GC,m.GA);W=Matrix()
    L,M0=place(A.b)
    if A.b!='gz':W=Matrix.Translation((m.PLACE[0],m.PLACE[1],0))@Matrix.Rotation(math.radians(m.PLACE[2]),4,'Z')
    if A.world:
        for n,M in L:q=W@M;print('WORLD',n,[round(v,3) for v in q.translation],round(math.degrees(q.to_euler().z)%360,2))
    if A.cam:
        if not A.old:drop(A.b,m)
        m.build()
        if not A.old:
            for n,M in L:
                if sckit.has(n):sckit.load(n).matrix_world=M
                else:print('MISSING',n)
        g=kit.B('ground');g.box(-300,300,-300,300,-.5,-.005,'paving','b');g.build();preview.SUN=A.sun;preview.world(*A.sun);w,h=map(int,A.res.split('x'));preview.cycles(w,h,A.spp,-1.)
        if A.fast:preview.eevee(A.spp)
        for i,(c,l) in enumerate(zip(A.cam,A.look)):
            o=preview.camera(tuple(M0@V(c)),tuple(M0@V(l)),A.lens);o.rotation_euler.rotate_axis('Z',math.radians(A.roll));preview.render(A.out if len(A.cam)==1 else A.out.replace('.jpg',f'_{i}.jpg'),82)
