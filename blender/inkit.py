"""Interiors: one module blender/in_<id>.py per room (or connected set of rooms), a scene of its own behind a door.
    from inkit import *
    PLAIN['aud_plaster']=((.72,.70,.64),.8,0)        # plain material: linear colour, roughness, metallic (prefix your names)
    EMIT['aud_lamp']=((1,.86,.66),6.)                # glowing material: linear colour, strength (what the eye sees; the light itself comes from R.lamp)
    def seat(lod=1): b=B('seat'); ...; return b.build()      # furniture asset: ONE object at the origin on z=0
    ITEMS={'seat':seat}
    def build():
        R=Room('auditorium','大礼堂',spawn=(0,1.2,0,0))        # stand here on entering: x,y,z, heading (degrees, 0 = +y, clockwise)
        b=B('walls'); ...; R.add(b)                        # shell: any number of builders or objects
        R.put('seat',x,y,z,rot)                            # repeated furniture: rot degrees counter-clockwise about z
        R.lamp((x,y,z),power=60,size=.3,kelvin=3500)       # warm lamp; kinds: point, area (sx,sy), spot
        R.window([(x,y,z)x4])                              # daylight coming in through this opening, 4 corners, seen from INSIDE counter-clockwise
        R.exit(x0,x1,y0,y1,z)                              # standing here leaves the room
        R.view('全景',(x,y,z),(lx,ly,lz),fov)               # same standpoint as a photo; fov = VERTICAL degrees
        return R
Frame: metres, z up, the entrance door in the wall y=0 and the visitor walks in along +y; the floor at the door is z=0."""
import bpy,math,os,sys,json
import numpy as np
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
import kit
from kit import *
EMIT={'in_sky':((.80,.90,1.),5.)}      # panes of outside windows: bright by day, dark at night
PLAIN['in_glass']=((.62,.70,.68),.04,0)   # clear glass: railings, doors, partitions (thin boxes or single faces)
_mat=kit.mat
def mat(name):
    b=name.split('@')[0]
    if b not in EMIT:
        if b.startswith('ins_') and b not in kit._m:
            m=bpy.data.materials.new(b);m.use_nodes=True;nt=m.node_tree;s=nt.nodes['Principled BSDF'];kit._m[b]=m;n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(f'{TEX}{b}.png',check_existing=True);nt.links.new(n.outputs[0],s.inputs['Base Color']);nt.links.new(n.outputs[1],s.inputs['Alpha']);return m
        r=_mat(name)
        if b=='in_glass':r.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.16
        return r
    if name in kit._m:return kit._m[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;s=m.node_tree.nodes['Principled BSDF'];c,p=EMIT[b];s.inputs['Base Color'].default_value=(0,0,0,1);s.inputs['Emission Color'].default_value=(*c,1);s.inputs['Emission Strength'].default_value=p;m.cycles.emission_sampling='NONE';kit._m[name]=m;return m
kit.mat=mat
def kelvin(k):
    """linear rgb of a lamp, brightest channel 1"""
    t=k/100;r=255 if t<=66 else 329.7*(t-60)**-.1332;g=99.47*math.log(t)-161.12 if t<=66 else 288.12*(t-60)**-.0755;b=255 if t>=66 else 0 if t<=19 else 138.52*math.log(t-10)-305.04
    c=[(max(0,min(255,q))/255)**2.2 for q in(r,g,b)];m=max(c);return tuple(q/m for q in c)
class Room:
    def __init__(s,id,title,spawn=(0,1,0,0),ev=0.,door=None):
        s.id=id;s.title=title;s.spawn=spawn;s.ev=ev;s.door=door;s.objs=[];s.items={};s.lamps=[];s.windows=[];s.exits=[];s.views=[];s.src={}
    def add(s,*bs):
        for b in bs:s.objs.append(b.build() if isinstance(b,B) else b)
        return s.objs[-1]
    def put(s,name,x,y,z=0,rot=0,scale=1):s.items.setdefault(name,[]).append((x,y,z,rot,scale))
    def lamp(s,pos,power=60,size=.3,kelvin=4000,kind='point',dir=(0,0,-1),color=None,angle=60):s.lamps.append(dict(pos=pos,power=power,size=size,color=color or globals()['kelvin'](kelvin),kind=kind,dir=dir,angle=angle))
    def window(s,pts,strength=1.):s.windows.append(([tuple(p) for p in pts],strength))
    def exit(s,x0,x1,y0,y1,z=0):s.exits.append((x0,x1,y0,y1,z))
    def view(s,name,cam,look,fov=60):s.views.append((name,tuple(cam),tuple(look),fov))
    # ---- what the tools use
    def place(s,items):
        """puts the furniture in as linked copies"""
        s.copies=[]
        for n,L in s.items.items():
            o=items[n](1) if items[n].__code__.co_argcount else items[n]();o.name='item_'+n;s.src[n]=o;o.location=(0,0,-500);o.hide_render=True
            for x,y,z,r,k in L:
                c=bpy.data.objects.new('c_'+n,o.data);bpy.context.collection.objects.link(c);c.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(r),4,'Z')@Matrix.Scale(k,4);s.copies.append((n,c))
        bpy.context.view_layer.update()
    def light(s,lamps=True,day=True):
        out=[]
        if lamps:
            for l in s.lamps:
                k=l['kind'];d=bpy.data.lights.new('lamp',{'point':'POINT','area':'AREA','spot':'SPOT'}[k]);d.energy=l['power'];d.color=l['color']
                if k=='area':
                    q=l['size'];d.shape='RECTANGLE';d.size,d.size_y=q if isinstance(q,(tuple,list)) else (q,q)
                else:d.shadow_soft_size=l['size'] if not isinstance(l['size'],(tuple,list)) else l['size'][0]
                if k=='spot':d.spot_size=math.radians(l['angle']);d.spot_blend=.5
                o=bpy.data.objects.new('lamp',d);bpy.context.collection.objects.link(o);o.location=l['pos'];v=V(l['dir']);o.rotation_euler=v.to_track_quat('-Z','Y').to_euler();o.visible_camera=False;out.append(o)
        if day:
            for p,k in s.windows:
                p=[V(q) for q in p];c=sum(p,V())/4;ax=(p[1]-p[0]);ay=(p[3]-p[0]);n=ax.cross(ay).normalized();d=bpy.data.lights.new('sky','AREA');d.shape='RECTANGLE';d.size=ax.length;d.size_y=ay.length;d.color=(.80,.90,1.);d.energy=30*k*ax.length*ay.length
                o=bpy.data.objects.new('sky',d);bpy.context.collection.objects.link(o);x=ax.normalized();y=n.cross(x);M=Matrix((x,-y,-n)).transposed().to_4x4();M.translation=c+n*.05;o.matrix_world=M;o.visible_camera=False;out.append(o)
        return out
    def soup(s):
        """all triangles: vertices, faces"""
        VV=[];F=[];n=0
        for o in s.objs+[c for _,c in s.copies]:
            me=o.data;me.calc_loop_triangles();v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);M=np.array(o.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];t=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',t);VV.append(v);F.append(t.reshape(-1,3)+n);n+=len(v)
        return np.concatenate(VV),np.concatenate(F)
    def nav(s,cell=.12,r=.21):
        """where one can stand: up to 4 levels per cell; cm; a floor is an even number, a blocked spot is the odd number near floor+.9 (web/interior.ts reads it as a wall)"""
        P,F=s.soup();bv=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True);x0,y0=P[:,:2].min(0)-.1;x1,y1=P[:,:2].max(0)+.1;w,h=int((x1-x0)/cell)+1,int((y1-y0)/cell)+1;top=float(P[:,2].max())+1;G=np.full((h,w,4),-9999,'i2');dn=V((0,0,-1));area=0
        for j in range(h):
            for i in range(w):
                x,y=x0+(i+.5)*cell,y0+(j+.5)*cell;z=top;k=0;L=[];g=0
                while g<40:
                    g+=1;q=bv.ray_cast(V((x,y,z)),dn)
                    if q[0] is None:break
                    z=q[0].z-.004
                    if abs(q[1].z)>.75 and q[0].z>-60:L.append(q[0].z)
                for f in reversed(L):   # from below
                    if k>=4:break
                    if bv.ray_cast(V((x,y,f+.02)),V((0,0,1)),1.75)[0] is not None:continue
                    ok=all(bv.find_nearest(V((x,y,f+a)),r)[0] is None for a in(.5,.95,1.45));
                    if k and f*100-(G[j,i,k-1])<20:continue
                    v=2*round(f*50)
                    G[j,i,k]=v+(0 if ok else 91);k+=1;area+=ok
        return G,(float(x0),float(y0),cell),area*cell*cell
def reach(G,O,spawn,step=24):
    """cells one can walk to from the spawn point, as {(i,j,k)}"""
    x0,y0,c=O;h,w,_=G.shape;i,j=int((spawn[0]-x0)/c),int((spawn[1]-y0)/c);z=round(spawn[2]*100);st=[(i,j,k) for k in range(4) if 0<=j<h and 0<=i<w and abs(G[j,i,k]-z)<30];seen=set(st)
    while st:
        i,j,k=st.pop();z=G[j,i,k]
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            p,q=i+a,j+b
            if not(0<=p<w and 0<=q<h):continue
            L=[int(v) for v in G[q,p]];
            if any(z+24<v<z+150 for v in L):continue
            e=[n for n,v in enumerate(L) if -9000<v<=z+step and v>z-60]
            if e:
                n=max(e,key=lambda n:L[n])
                if L[n]%2:continue   # a blocked spot of a lower floor
                if (p,q,n) not in seen:seen.add((p,q,n));st.append((p,q,n))
    return seen
