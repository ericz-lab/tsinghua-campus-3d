"""Outlines for sc_stele.py: the short headings of the three stones and the waist ornament, drawn as chisel strokes over the photos, cut into outer (stone face) and inner (floor of the cut) loops.
Run with a python that has shapely (not Blender): python blender/sc_stele_shapes.py  ->  data/sculpt/sc_stele_shapes.npz  {name: json}"""
import os,json,numpy as np
from shapely.geometry import Point,Polygon,LineString,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));O={}
def spl(p,n=7):
    p=np.array(p,float)
    if len(p)<3:return np.array([p[0]+(p[-1]-p[0])*t for t in np.linspace(0,1,5)])
    q=np.concatenate([[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]]);o=[]
    for i in range(len(q)-3):
        a,b,c,d=q[i:i+4]
        for t in np.linspace(0,1,n,endpoint=False):o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
def stroke(p,w,curve=True):
    """brush of width w (one or several along the line)"""
    q=spl(p) if curve else np.array(p,float);t=np.linspace(0,1,len(q));W=np.interp(t,np.linspace(0,1,np.size(w)),np.atleast_1d(w))/2
    return unary_union([MultiPolygon([Point(a).buffer(r,6),Point(b).buffer(s,6)]).convex_hull if 1 else 0 for a,b,r,s in zip(q,q[1:],W,W[1:])])
def _rings(g):return [r for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and not p.is_empty for r in [p.exterior,*p.interiors]]
def add(name,area,f,inset,tol):
    """area in drawing units; f(x,y)->metres; inset, tol in metres after mapping"""
    g=affinity.affine_transform(area,f).simplify(tol);i=g.buffer(-inset,2).simplify(tol*1.2);O.setdefault(name,[]).append([[[[round(x,5),round(y,5)] for x,y in r.coords[:-1]] for r in _rings(k) if len(r.coords)>4 or 1] for k in(g,i)])
# ---------------- front of the Wang Guowei stone, clerical script; square of 136 units = 136*1.70 mm around each character
C=[(128,244),(256,384),(388,486),(502,622),(634,750),(760,874),(884,990),(998,1112),(1122,1236),(1246,1360)];w=7.6
F=[
 [([(17,40),(27,48)],8),([(13,76),(20,70),(32,67)],(9,7,6)),([(19,108),(27,98),(35,84)],(9,7,6)),([(67,30),(62,38),(45,53)],(9,6,7)),([(48,47),(94,45)],6.5),([(52,62),(88,60)],6),([(52,62),(46,84),(42,103)],6.5),([(88,60),(87,84),(83,108),(76,122)],(6,6.5,6)),([(32,82),(70,81),(104,81),(122,75)],(6.5,6.5,7.5,8.5)),([(42,104),(72,106),(98,113)],(6,6,7)),([(68,67),(69,73)],7),([(67,91),(69,96)],7)],
 [([(59,25),(61,30)],9),([(25,80),(24,56),(34,38),(62,36),(94,37),(106,45),(108,73)],w),([(38,52),(54,48)],6),([(72,49),(92,51)],6),([(43,61),(94,61)],6),([(44,61),(47,77)],6),([(92,61),(88,76)],6),([(60,61),(60,76)],5.5),([(76,61),(75,76)],5.5),([(46,77),(90,76)],6),([(33,95),(42,90),(102,89)],(9,7,8)),([(69,90),(69,106),(60,118),(42,124),(24,128)],(7.5,8,8,8,9))],
 [([(28,55),(34,47),(98,47)],(9,7.5,8)),([(26,76),(98,76)],(9,7.5)),([(60,47),(60,103)],8),([(18,114),(23,104),(80,103),(106,106),(128,95)],(10,8,8.5,12,8))],
 [([(42,28),(42,68)],7),([(22,42),(62,41)],7),([(17,54),(62,53)],7),([(15,69),(66,67)],7),([(28,78),(28,100),(20,112),(7,114)],(7,7,8,9)),([(28,78),(57,78)],7),([(57,78),(57,122)],7.5),([(30,90),(55,90)],6),([(30,103),(55,103)],6),([(73,38),(105,37)],6.5),([(74,38),(77,57)],6.5),([(105,37),(100,56),(77,57)],6.5),([(70,72),(108,69)],6),([(68,84),(104,84),(127,85)],(6,7,9)),([(70,97),(100,95)],6),([(100,70),(98,95)],6),([(84,58),(85,112),(78,124),(63,127)],(7,7.5,7.5,8))],
 [([(56,28),(61,35)],9),([(27,68),(32,49),(60,46),(86,44),(94,62)],(8.5,7.5,7,7.5,8.5)),([(12,92),(15,83),(40,80),(100,79),(120,78),(132,70)],(9,8,7.5,8,10,7)),([(61,54),(48,78),(62,94),(84,121)],(7,7,7.5,10)),([(66,58),(76,68),(72,88),(56,107),(31,118)],(7,7,7,8,10))],
 [([(39,34),(34,62)],(7,9)),([(36,54),(94,51)],7.5),([(62,25),(62,74)],8),([(24,82),(32,74),(104,72)],(9,7,8)),([(55,82),(44,100),(17,118)],(7.5,8.5,11)),([(68,76),(68,104),(76,112),(98,114),(114,111),(125,97)],(8,8,8.5,12,12,7))],
 [([(33,38),(27,66)],(7,8)),([(32,57),(94,57)],7.5),([(60,29),(60,103)],8.5),([(24,94),(32,80),(94,78)],(8,7.5,8)),([(16,113),(21,103),(80,102),(106,106),(128,96)],(10,8,8.5,12,8))],
 [([(42,33),(28,49),(48,59)],7),([(58,42),(46,60),(24,79)],7),([(24,79),(56,82)],7),([(56,66),(62,82)],7),([(30,90),(20,113)],(7,9.5)),([(43,88),(43,121)],(7,8)),([(54,90),(63,115)],(7,9.5)),([(62,45),(104,45)],7.5),([(104,45),(100,68)],7.5),([(70,69),(100,68)],7),([(70,69),(68,95),(76,109),(98,114),(114,110),(125,96)],(8,8,8.5,12,12,7))],
 [([(60,27),(44,46),(9,73)],(7.5,8,10)),([(60,29),(84,50),(119,71)],(7,8.5,12)),([(43,64),(83,63)],7.5),([(41,79),(85,78)],7.5),([(37,92),(32,113)],(7,9)),([(54,92),(54,112),(63,120),(92,120),(97,109)],(7,7.5,8,9,7)),([(70,91),(73,107)],(7,9)),([(87,96),(95,107)],(7,9))],
 [([(20,45),(58,43)],7),([(30,45),(24,74),(3,97)],(7,8,11)),([(38,59),(53,58),(50,78),(39,78),(38,59)],6.5),([(80,30),(80,74)],7),([(62,40),(100,39)],6.5),([(62,40),(65,63)],6.5),([(100,39),(97,62)],6.5),([(64,51),(98,51)],5.5),([(65,64),(97,63)],6.5),([(66,65),(64,80),(54,93)],(6.5,7,8)),([(62,82),(104,82),(125,80)],(7,8.5,11)),([(80,82),(80,123)],(8,9))]]
sx,sz=.93/555,2.3/1337
for (y0,y1),S in zip(C,F):
    a=unary_union([stroke(p,q,not(len(p)==5 and p[0]==p[-1])) for p,q in S]).buffer(-.6).buffer(.9);c=(y0+y1)/2;add('wang_front',a,[sx,0,0,-sz,-68*sx+3.5*sx,2.3-(c-68-68)*sz],.0030,.0011)
# ---------------- waist ornament (kui dragons), millimetres; half drawn, mirrored
def blob(p):return Polygon(spl(p+[p[0]],5)).buffer(0)
tail=blob([(-305,259),(-325,261),(-340,254),(-349,236),(-343,217),(-325,204),(-303,200),(-283,207),(-268,224),(-261,248),(-259,277),(-280,279),(-287,257),(-295,242),(-311,230),(-319,238),(-316,250)])
L=lambda p,w:LineString(p).buffer(w/2,cap_style=2,join_style=2)
half=[tail,Point(-277,286).buffer(8.5),Point(-265,297).buffer(8.5),L([(-268,288),(-180,288)],15),L([(-178,300),(-178,214)],16),Point(-183,303).buffer(8.5),Point(-164,296).buffer(12).difference(stroke([(-164,303),(-170,296),(-163,291)],3)),L([(-182,227),(-92,227)],14),Point(-200,205).buffer(8),Point(-187,206).buffer(8),Point(-179,214).buffer(8),
  L([(-222,250),(-193,250)],13),L([(-216,256),(-216,220)],13),L([(-222,226),(-180,226)],13),L([(-208,238),(-186,238)],6),Point(-216,272).buffer(6),L([(-216,272),(-216,256)],6),
  blob([(-122,284),(-117,299),(-107,305),(-97,300),(-86,292),(-62,293),(-45,286),(-36,272),(-41,257),(-53,251),(-62,258),(-60,270),(-75,268),(-85,262),(-89,246),(-93,232),(-93,216),(-108,212),(-114,224),(-114,262)]).difference(stroke([(-60,264),(-52,266),(-49,259)],3)),
  Point(-124,291).buffer(13).difference(stroke([(-124,299),(-131,291),(-122,286)],3)),Point(-104,214).buffer(8),Point(-88,223).buffer(9),Point(-143,271).buffer(9),L([(-140,258),(-112,258)],8),stroke([(-143,270),(-150,256),(-138,246),(-122,243)],8)]
h=unary_union(half);cen=[stroke([(-42,309),(-22,315),(0,316)],(15,14,14)),stroke([(-42,224),(-32,212),(-14,206),(0,205)],(10,13,12,11)),Point(0,279).buffer(8.5),Point(0,239).buffer(8.5)]
al=unary_union([h,affinity.scale(h,-1,1,origin=(0,0)),*cen,*[affinity.scale(c,-1,1,origin=(0,0)) for c in cen]]).buffer(.8).buffer(-.8)
al=al.simplify(.8);gr=al.buffer(6.5,3).buffer(-1).difference(al)      # a sunk line all round; the ornament itself stands 3 mm proud
for g in gr.geoms:add('dragon',g,[.001,0,0,.001,0,0],.0016,.0009)
for g in al.buffer(1).geoms:add('dragonb',g,[.001,0,0,.001,0,0],.0016,.001)
# ---------------- 318: regular script from the system Kai fonts, sized and placed as in the photos
import glob
from PIL import Image,ImageDraw,ImageFont
def march(m,lv):
    m=np.pad(m,1,constant_values=lv-1.);seg={};I=m>lv;c=I[:-1,:-1]*1+I[:-1,1:]*2+I[1:,1:]*4+I[1:,:-1]*8;T={1:[(3,0)],2:[(0,1)],3:[(3,1)],4:[(1,2)],5:[(3,0),(1,2)],6:[(0,2)],7:[(3,2)],8:[(2,3)],9:[(2,0)],10:[(0,1),(2,3)],11:[(2,1)],12:[(1,3)],13:[(1,0)],14:[(0,3)]}
    K=lambda y,x,k:{0:(0,y,x),1:(1,y,x+1),2:(0,y+1,x),3:(1,y,x)}[k]
    for y,x in zip(*np.where((c>0)&(c<15))):
        for a,b in T[c[y,x]]:seg[K(y,x,a)]=K(y,x,b)
    def P(k):t,y,x=k;a=m[y,x];b=m[y,x+1] if t==0 else m[y+1,x];e=(lv-a)/(b-a);return (x+e-1,y-1) if t==0 else (x-1,y+e-1)
    L=[]
    while seg:
        k=next(iter(seg));l=[]
        while k in seg:l.append(P(k));k=seg.pop(k)
        if len(l)>3:L.append(l)
    return L
def font(name,ch,x,z,h,f,bold,inset,tol):
    fo=ImageFont.truetype(sorted(glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font8/*/AssetData/'+f))[0],400);im=Image.new('L',(520,520));ImageDraw.Draw(im).text((60,40),ch,font=fo,fill=255);a=None
    for l in march(np.asarray(im,float),127):
        g=Polygon(l).buffer(0);a=g if a is None else a.symmetric_difference(g)
    x0,y0,x1,y1=a.bounds;add(name,a.buffer(bold),[h/400,0,0,-h/400,x-h/400*(x0+x1)/2,z+h/400*(y0+y1)/2],inset,tol)
for i,ch in enumerate('本校學生會同人立'):font('duan_a',ch,(3.5-i)*.1345,.377,.108,'BiauKai.ttc',9,.0021,.0008)
for i,ch in enumerate('韋杰三君死難紀念碑'):font('duan_b',ch,(4-i)*.0700,.608,.062,'BiauKai.ttc',9,.0011,.0006)
for ch,v in (('『',.300),('三',.268),('一',.236),('八',.198),('』',.160),('断',.118),('碑',.072)):font('duan_c',ch,.186+(.008 if ch=='『' else -.004 if ch=='』' else 0),v+.032,.046,'Kaiti.ttc',9 if ch in '『』' else 15,.0012,.0007)
# ---------------- back of the Wang Guowei stone: seal script heading, clean lines in millimetres (x to the right seen from the back, z above the foot of the slab)
import sys
t=os.environ.get('STELE_TRACES')
if t:
    for n,d in json.load(open(t)).items():
        for p in d:
            g=Polygon(p[0],p[1:]).buffer(0);add(n,g,[1,0,0,1,0,0],.0016 if n=='wang_back' else .0020,.0008)
else:
    old=np.load(ROOT+'/data/sculpt/sc_stele_shapes.npz')
    for n in old.files:
        if n not in O:O[n]=json.loads(str(old[n]))
if __name__=='__main__':
    np.savez_compressed(ROOT+'/data/sculpt/sc_stele_shapes.npz',**{k:json.dumps(v) for k,v in O.items()});print({k:(len(v),sum(len(r) for s in v for l in s for r in l)) for k,v in O.items()})
