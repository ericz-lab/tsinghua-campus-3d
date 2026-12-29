"""Warm clothes for the figures of a_people_walk.py and a_people_ride.py: jackets and long trousers in early November (au), padded coats in January (wi). The two modules stay as they are, only what
they are asked to put on is changed. blender -b -P blender/season_people.py -- walk|ride au|wi [first last]  -> out/cache/season_<walk|ride>_<au|wi>_<lod>.blend (read by season_scene.py)
ride drapes real cloth (about 10 s a figure): bake it in portions first (first last = numbers of the figures, results are kept in out/people_ride_cache), then once without numbers."""
import sys,os,math,time
a=sys.argv[sys.argv.index('--')+1:];os.environ.setdefault('LV','2')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,kit,preview
WHAT,SE=a[0],a[1];WI=SE=='wi';OUT=kit.ROOT+'/out/cache/'
def save(L,lv):
    keep=set(L)
    for o in list(bpy.data.objects):
        if o not in keep:bpy.data.objects.remove(o)
    bpy.context.preferences.filepaths.save_version=0;f=f'{OUT}season_{WHAT}_{SE}_{lv}.blend';bpy.ops.wm.save_as_mainfile(filepath=f,compress=True);print('BAKED',f,len(L),'figures',round(os.path.getsize(f)/1e6,1),'MB',flush=True)
def walk():
    import a_people_walk as W
    F=W.Figure;old={n:getattr(F,n) for n in('top','pants','armskin','legskin','shoes','hat','skirt')}
    COAT=('black','navy','dark','black','burg','grey2','navy','offwhite','olive') if WI else ('navy','grey','denimd','beige','olive','burg','offwhite','dark','ltblue')
    def top(s,c='white',**k):
        r=np.random.default_rng(s.seed+(5 if WI else 9));s.coat=COAT[int(r.integers(len(COAT)))]
        if c in('guard','vest') or getattr(s,'gowned',0):s.coat=c
        q=dict(sl=1.95,loose=(.043 if WI else .019),hem=(.40 if WI and r.random()<.55 else .47),neck='crew',belly=k.get('belly',0.),paint=[(lambda q:np.where(q[:,1]<0,np.abs(q[:,0])-.0045,.05),'grey' if s.coat in('black','dark','navy') else 'grey2',.008)])
        t=old['top'](s,s.coat,**q)
        if not getattr(s,'gowned',0) and c!='guard' and r.random()<(.6 if WI else .35):s.hood_down(s.coat)
        else:s.collar(s.coat if r.random()<.6 else ('burg' if WI else 'grey'));return t
    def pants(s,c='denim',to=1.93,fit=1.,**k):
        k.pop('rolled',None);k.pop('hem',None);s.long=1;return old['pants'](s,{'offwhite':'beige','mint':'navy','peach':'dark'}.get(c,c),1.93,max(fit,1.02)*1.02)
    def armskin(s,upto=0.,c=None):return s.hands(c)
    def legskin(s,z0=0.,sock=None,top=.45):
        if getattr(s,'long',0):return                       # covered by the trousers
        k=s.skin;s.skin='dark';old['legskin'](s,z0,None,top);s.skin=k
    def shoes(s,kind='sneaker',c='shoew',c2='sole',c3=None):
        return old['shoes'](s,'leather' if kind=='leather' else 'sneaker',c if kind in('sneaker','leather') else 'shoeb','sole' if kind!='leather' else c2,c3 if kind=='sneaker' else None)
    def hat(s,kind,c='offwhite',c2=None):
        return old['hat'](s,kind,c,c2) if kind in('cap','peak') else None
    def skirt(s,c,hem=.30,waist=.60,*z,**k):return old['skirt'](s,'dark' if c in('white','yellow','pink') else c,min(hem,.27),waist,.30)
    for n,f in dict(top=top,pants=pants,armskin=armskin,legskin=legskin,shoes=shoes,hat=hat,skirt=skirt,text=lambda s,*a,**k:None,umbrella=lambda s,*a,**k:None,neckfan=lambda s,*a,**k:None).items():setattr(F,n,f)
    import inspect,textwrap
    for n in('tote','crossbody'):                            # bags hang outside the thicker coat
        q=textwrap.dedent(inspect.getsource(getattr(F,n)));assert '+.030)' in q;d={};exec(q.replace('+.030)','+.068)' if WI else '+.044)'),W.__dict__,d);setattr(F,n,d[n])
    N=[n for n in W.ASSETS if n not in('person_walk_03','person_walk_10','person_walk_11','person_walk_12','person_stand_07','person_stand_10','person_stand_11')]   # sunshades, gowns and the summer dress stay at home
    for lv in([int(a[2])] if len(a)>2 else (2,1,0)):
        preview.reset();kit._m.clear();L=[]
        for n in N:
            t=time.time()
            try:o=W.ASSETS[n](lv);o.name='as_'+n;L.append(o)
            except Exception:import traceback;print('FAILED',n);traceback.print_exc()
            if lv==2:print(n,round(time.time()-t,1),flush=True)
        save(L,lv)
def ride():
    import a_people_ride as P
    COAT=('2b2f38','23303f','3d3a34','5a2a2e','6d6a5e','1c1c1f','4a5340','8a8478') if WI else ('34507a','6f747c','8a8478','2f3b33','7a3b34','b9ae93','26304d','4b4f57')
    def warm(spec,i):
        L,b,B=spec();M=[]
        for j,(body,p) in enumerate(L):
            p=dict(p);t=p.get('top') or {};q=p.get('bottom') or {};dark=q if q.get('mat') and q.get('kind','long')!='none' else P.T('2b2d33')
            p['top']={**P.T(COAT[(i*3+j)%len(COAT)],sleeve=1.94,ease=.034 if WI else .022,sl_ease=.017 if WI else .010,hang=.55),**{k:v for k,v in t.items() if k in('hem','n2','n1') and not t.get('dress')}}
            p['bottom']={'mat':dark['mat'],'ease':.012,'flare':1.1,**{k:v for k,v in q.items() if k in('n2','n1')}};s=dict(p.get('shoes') or {});s.pop('sockh',None)
            if s.get('kind')=='slide' or s.get('col')=='efe6da':s=dict(col='3a3632',sole='e9e9e6')
            p['shoes']=s
            if p.get('hat') and p['hat'][0]=='straw':p.pop('hat')
            M.append((body,p))
        return M,b,B
    A={};i=0
    for n,f,c in(('rider',P.rider,10),('sit_bench',P.bench,4),('jog',P.jog,4),('push_bike',P.push,2)):
        for k in range(c):A[f'{n}_{k:02d}']=P.asset(f'{SE}_{n}_{k:02d}',(lambda f=f,k=k,i=i:warm(lambda:f(k),i)));i+=1
    N=list(A)
    if len(a)>3:
        for n in N[int(a[2]):int(a[3])]:
            t=time.time()
            try:A[n](0);print(n,round(time.time()-t,1),flush=True)
            except Exception:import traceback;print('FAILED',n);traceback.print_exc()
        return
    for lv in(2,1,0):
        preview.reset();kit._m.clear();L=[]
        for n in N:
            try:o=A[n](lv);o.name='as_'+n;L.append(o)
            except Exception:import traceback;print('FAILED',n);traceback.print_exc()
        save(L,lv)
walk() if WHAT=='walk' else ride()
