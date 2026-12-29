"""Places of the resculpted works (sc_*.py -> data/sculpt/mon_*.npz): [x,y,z,rot,scale], metres, rot counter-clockwise. Evidence per piece in research/sculptures.md.
Read by lay_props.py (PROPS_OUT, PROPS_IN).   venv python blender/patch_sculpt.py IN.json OUT.json   puts the same places into a props.json or place.json (OUT may be another file: the page's live file is moved over last)."""
SCULPT={
 'mon_shihuang':[(340.385,-102.2,0.,272.3)],     # on the face of the blank bay (was 1.8 m inside the wall)
 'mon_ding':[(72.,-224.,-.012,4.3)],
 'mon_lianda':[(228.4,165.9,.05,-15.)],
 'mon_mayuehan':[(-247.3,100.,0.,105.)],
 'mon_confucius':[(-325.41,-212.93,.05,-14.)],
 'mon_wuhan':[(-427.,-191.,.05,13.)],
 'mon_drum':[(-572.2,-446.5,0.,105.)],
 'mon_lotus':[(987.6,-237.5,0.,0.)],
 'mon_ren':[(75.,-60.1,.05,260.)],
 'mon_fountain1919':[(588.99,-38.5,.05,180.)],
 'mon_fenjin':[(712.,12.,.05,322.7)],           # medium: gymnasium forecourt, 8 m
 'mon_tutors':[(915.3,-252.3,.05,1.)],
 'mon_moonlight':[(-26.,-884.,.05,57.)],         # by the school's name wall, 6 m
 'mon_angel':[(148.7,298.4,.05,3.)],            # 7.8 m beyond the photographer's GPS point, compass 19 deg
 'mon_houyi':[(1038.5,-211.,0.,40.)],          # stone base with a shadow on the satellite, 6 m from the camera solution
 'mon_rider':[(1043.,-183.,0.,40.)],           # weak: on the lawn nearest to the camera solution
 'mon_lion_gz_w':[(-119.5,-159.16,0.,6.9)],'mon_lion_gz_e':[(-107.83,-158.37,0.,.9)],
 'mon_lion_wg_n':[(-772.2,-415.45,0.,-90.)],'mon_lion_wg_s':[(-772.2,-431.35,0.,-90.)],
 'mon_orn_xt_spandrel_l':[(53.06,-163.987,0.,319.93)],'mon_orn_xt_spandrel_r':[(53.06,-163.987,0.,319.93)],
 'mon_orn_xt_lintel':[(51.43,-162.616,3.65,319.93),(54.69,-165.358,3.65,319.93)],
 'mon_orn_xt_rings':[(52.392,-163.359,6.03,319.93),(53.792,-164.537,6.03,319.93)],
 'mon_orn_xt_console':[(50.557,-161.882,10.07,319.93),(50.175,-161.56,10.07,319.93),(55.562,-166.092,10.07,319.93),(55.945,-166.414,10.07,319.93)],
 'mon_orn_gate_volute_e':[(6.586,-303.875,4.432,4.),(-5.586,-304.125,4.432,184.)],
 'mon_orn_gate_volute_w':[(-5.544,-304.723,4.432,4.),(6.544,-303.277,4.432,184.)],
 'mon_orn_aud_capital':[(-3.173,-21.915,9.44,3.1),(.622,-21.71,9.44,3.1),(4.416,-21.504,9.44,3.1),(8.211,-21.299,9.44,3.1)],
 'mon_orn_gz_queti_r':[(-118.674,-154.695,3.05,3.9),(-115.631,-154.488,3.05,3.9),(-112.039,-154.243,3.05,3.9)],
 'mon_orn_gz_queti_l':[(-115.89,-154.505,3.05,3.9),(-112.298,-154.26,3.05,3.9),(-109.255,-154.053,3.05,3.9)]}
DROP=[('car_sedan_silver',-572.8,-445.74,'mon_drum'),('car_suv_white',712.09,14.35,'mon_fenjin'),('mon_plate',640.4,10.2,'mon_graduation')]     # (kind, x, y, for which work): parked where the work stands; the graduates bring their own plate
_old=[(72.0, -224.0), (231.0, 168.0), (-246.0, 101.0), (-325.41, -212.93), (-427.0, -191.0), (-560.0, -448.0), (992.0, -242.0), (1013.12, -234.78), (1024.18, -204.0), (-572.8, -445.74)]     # where they stood before; only the old copies go
PROPS_OUT=[[(x-.1,y-.1),(x+.1,y-.1),(x+.1,y+.1),(x-.1,y+.1)] for x,y in _old+[(147.,291.),(-38.,-884.),(927.,-247.),(342.23,-103.),(78.,-58.),(588.99,-38.5),(660.,-18.)]]
PROPS_IN=[(k,*q,1.) for k,v in SCULPT.items() for q in v]
TREES=[('magnolia',588.6,-35.65,583.2,-33.5,'mon_fountain1919'),('ginkgo',73.95,-58.83,71.3,-56.8,'mon_ren'),('elm',-44.08,-29.17,-49.3,-30.5,'mon_wenyiduo'),('bamboo',-42.504,-31.968,-38.6,-28.6,'mon_wenyiduo'),('bamboo',-45.177,-31.313,-50.2,-27.6,'mon_wenyiduo'),('plane',-125.41,-682.81,-129.6,-683.4,'mon_xieshou'),
 ('peach',-84.33,20.1,-81.,21.2,'mon_318'),('peach',-136.03,7.78,-142.4,8.4,'mon_heroes'),('cedar',1038.5,-211.,None,None,'mon_houyi')]     # (kind, x, y, new x, new y, for which work): moved out of the front of a work, as its photos show it free; the cedar stood where the archer stands
TREES_OUT=[[(x-.9,y-.9),(x+.9,y-.9),(x+.9,y+.9),(x-.9,y+.9)] for _,x,y,_a,_b,_w in TREES]
TREES_IN_H=[(k,x,y,4.,.05) for k,_a,_b,x,y,_w in TREES if x is not None]
def trees(T,ok):
    for k,x,y,u,v,w in TREES:
        if w not in ok:continue
        for t in [t for t in T if t['k']==k and abs(t['x']-x)<.9 and abs(t['y']-y)<.9]:
            if u is None:T.remove(t)
            else:t['x'],t['y']=u,v
def place(props):
    n=0
    for k,v in SCULPT.items():props[k]=[[x,y,z,round(r%360,2),1.] for x,y,z,r in v]
    for k,x,y,w in DROP:
        a=props.get(k,[]);b=[q for q in a if abs(q[0]-x)>.6 or abs(q[1]-y)>.6];n+=len(a)-len(b);props[k]=b
    return n
if __name__=='__main__':
    import sys,json,os
    if len(sys.argv)==3 and sys.argv[1].endswith('.json'):
        ok=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../data/sculpt/accepted.txt')).read().split()
        for k in [k for k in SCULPT if k not in ok]:del SCULPT[k]
        DROP[:]=[q for q in DROP if q[3] in ok]
        raw=open(sys.argv[1]).read();d=json.loads(raw);n=place(d.get('props',d));trees(d.get('trees',[]),ok);t=sys.argv[2]+'.tmp'
        json.dump(d,open(t,'w'),separators=(',',':'),ensure_ascii=False);os.replace(t,sys.argv[2]);print('placed',len(SCULPT),'dropped',n,len(raw),os.path.getsize(sys.argv[2]))
