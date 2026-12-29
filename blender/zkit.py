"""Shared base for the whole-campus building modules (z_*.py). `from zkit import *` gives kit.py + context.py (Bld, mass, roofs, styles, stairs, doors...) with every campus footprint loaded.
A zone module defines  SPEC={osm_id: f(s)}  and calls  build=zone(SPEC, extra)  at the end.  s is a context.Bld: s.b builder in the BUILDING frame (origin = OSM centroid,
x along the walls, angle s.A), s.fp footprint CCW in that frame, s.courts inner courts, s.lv detail level, s.rng seeded random.  Everything is returned in world coordinates."""
import context,os,json,math,random
from context import *
_C=json.load(open(ROOT+'/data/campus.json'));CAMPUS=_C
for q in _C['buildings']:BLD.setdefault(q['id'],q)
LV=int(os.environ.get('LV',2))   # 2 close-up stills, 1 web near / normal, 0 web middle distance, -1 far (one quad per window)
PLAIN.update(brick_red_p=((.235,.075,.045),.85,0),brick_brown_p=((.16,.075,.05),.85,0),render_white=((.68,.67,.63),.85,0),render_cream=((.56,.50,.39),.85,0),render_grey=((.36,.36,.35),.85,0),render_pink=((.50,.30,.23),.85,0),
  tile_white=((.62,.62,.59),.35,0),tile_beige=((.47,.38,.27),.45,0),alu_white=((.66,.67,.67),.35,.3),alu_grey=((.30,.31,.32),.35,.6),alu_dark=((.06,.065,.07),.35,.6),copper_green=((.13,.30,.24),.6,.1),roof_green=((.055,.17,.115),.55,0),
  glass_green=((.03,.075,.06),.05,0),glass_blue=((.025,.06,.10),.05,0),solar=((.012,.018,.035),.15,.2),travertine=((.58,.50,.39),.6,0),redstone=((.33,.12,.075),.75,0),membrane=((.78,.78,.76),.5,0),stone_grey=((.40,.39,.37),.75,0),stone_beige=((.55,.49,.40),.75,0),conc_dark=((.20,.20,.19),.85,0))
_win=context.win
def win(b,xc,z,S,m,lv,rng,w=None,h=None):
    """far version: one framed dark pane, no reveal"""
    if lv>=0:return _win(b,xc,z,S,m,lv,rng,w,h)
    w=w or S['w'];h=h or S['h'];r=S['rev'];x0,x1=xc-w/2,xc+w/2;G='glass_c' if rng.random()<S['curt'] else 'glass'
    b.face([(x0,0,z),(x1,0,z),(x1,0,z+h),(x0,0,z+h)],G)
context.win=win
def curtain(b,x0,x1,z0,z1,nx,nz,y=0,glass='glass_b',fr='alu_grey',mull=.06,dep=.10,spandrel=None,sp_h=.9,floor=None,lv=None):
    """glazed curtain wall facing -y at depth y: nx columns, nz rows; optional opaque spandrel band of height sp_h at every `floor` metres"""
    lv=LV if lv is None else lv
    b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],glass)
    if floor and spandrel:
        z=z0+floor-sp_h/2
        while z<z1-.1:b.box(x0,x1,y-.03,y,z,min(z+sp_h,z1),spandrel,'n');z+=floor
    if lv<0:return
    for i in range(nx+1):
        x=x0+(x1-x0)*i/nx
        if lv>0:b.box(x-mull/2,x+mull/2,y-dep,y,z0,z1,fr,'nbt')
        else:b.face([(x-mull/2,y-.02,z0),(x+mull/2,y-.02,z0),(x+mull/2,y-.02,z1),(x-mull/2,y-.02,z1)],fr)
    for j in range(nz+1):
        z=z0+(z1-z0)*j/nz
        if lv>0:b.box(x0,x1,y-dep*.7,y,z-mull/2,z+mull/2,fr,'nwe')
        else:b.face([(x0,y-.021,z-mull/2),(x1,y-.021,z-mull/2),(x1,y-.021,z+mull/2),(x0,y-.021,z+mull/2)],fr)
def edge(b,p,q):
    """context: frame of a wall from p to q of a CCW outline: x runs along it, -y is outside. Use: with edge(b,p,q) as L: ..."""
    return b.at(p[0],p[1],0,math.degrees(math.atan2(q[1]-p[1],q[0]-p[0])))
def edges(poly):return [(p,q,math.dist(p,q)) for p,q in zip(poly,poly[1:]+poly[:1])]
def to_frame(i,ring):
    """OSM ring (world) -> frame of building i"""
    cx,cy=BLD[i]['c'];A=angle(BLD[i]['outer'][0]);c,s=math.cos(A),math.sin(A);r=[((x-cx)*c+(y-cy)*s,-(x-cx)*s+(y-cy)*c) for x,y in ring];return r[:-1] if r[0]==r[-1] else r
def world(i,x,y):
    cx,cy=BLD[i]['c'];A=angle(BLD[i]['outer'][0]);return cx+x*math.cos(A)-y*math.sin(A),cy+x*math.sin(A)+y*math.cos(A)
_ins={}
def text(b,s,xc,y,z,h,m='gold',font='/System/Library/Fonts/Supplemental/Songti.ttc',dep=.06,sp=1.08):
    """solid lettering centred on xc, facing -y, front face at y-dep; m is the material"""
    k=(s,font,h)
    if k not in _ins:
        c=bpy.data.curves.new('t','FONT');c.body=s;c.font=bpy.data.fonts.load(font,check_existing=True);c.size=h;c.align_x='CENTER';c.space_character=sp;c.resolution_u=3;c.extrude=dep/2;o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update()
        me=bpy.data.meshes.new_from_object(o);_ins[k]=[[tuple(me.vertices[v].co) for v in p.vertices] for p in me.polygons];bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    for f in _ins[k]:b.face([(xc+p[0],y-dep/2-p[2],z+p[1]) for p in f],m)
def zone(SPEC,extra=None):
    def build():
        only=os.environ.get('Z_ONLY');L=[int(x) for x in only.split(',')] if only else list(SPEC);O=[]
        for i in L:
            try:
                s=Bld(i,LV);s.b.name=s.name=f"b_{i}_{BLD[i]['name'] or ''}"[:60];s.courts=[to_frame(i,r) for r in BLD[i]['inner']];SPEC[i](s);O.append(s.done())
                if os.environ.get('Z_STAT'):print('STAT',i,BLD[i]['name'],len(s.b.f),flush=True)
            except Exception:
                import traceback;print('FAILED building',i,BLD[i]['name']);traceback.print_exc()
        if extra and not only:O+=[o for o in (extra() or []) if o]
        return O
    return build
