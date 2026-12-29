# Carved ornament of the old buildings (sc_orn.py)

Pieces: `data/sculpt/mon_orn_*.npz`, made by `blender -b -P blender/sc_orn.py -- spandrel lintel rings console volute capital queti` (19 s for all). `blender/sc_orn_fit.py` shows them on the building without the old ornament; `--world` prints the table below.
Sheets (photo beside render): `out/sc_orn_xt_cmp.jpg` (last row = far level), `sc_orn_gate_cmp.jpg`, `sc_orn_aud_cmp.jpg`, `sc_orn_gz_cmp.jpg`.

## 1. Places
World metres, rotation in degrees counter-clockwise (piece front = -y), same order as data/props.json. z is absolute, on the building as `bake.py` places it (PLACE at z 0). 24 copies.

| asset | triangles near / far | x | y | z | rot | scale |
|---|---|---|---|---|---|---|
| mon_orn_xt_spandrel_l | 12000 / 300 | 53.06 | -163.987 | 0.0 | 319.93 | 1 |
| mon_orn_xt_spandrel_r | 11999 / 300 | 53.06 | -163.987 | 0.0 | 319.93 | 1 |
| mon_orn_xt_lintel | 9999 / 300 | 51.43 | -162.616 | 3.65 | 319.93 | 1 |
|  |  | 54.69 | -165.358 | 3.65 | 319.93 | 1 |
| mon_orn_xt_rings | 11939 / 284 | 52.392 | -163.359 | 6.03 | 319.93 | 1 |
|  |  | 53.792 | -164.537 | 6.03 | 319.93 | 1 |
| mon_orn_xt_console | 6000 / 300 | 50.557 | -161.882 | 10.07 | 319.93 | 1 |
|  |  | 50.175 | -161.56 | 10.07 | 319.93 | 1 |
|  |  | 55.562 | -166.092 | 10.07 | 319.93 | 1 |
|  |  | 55.945 | -166.414 | 10.07 | 319.93 | 1 |
| mon_orn_gate_volute_e | 1824 / 300 | 6.586 | -303.875 | 4.432 | 4.0 | 1 |
|  |  | -5.586 | -304.125 | 4.432 | 184.0 | 1 |
| mon_orn_gate_volute_w | 1824 / 300 | -5.544 | -304.723 | 4.432 | 4.0 | 1 |
|  |  | 6.544 | -303.277 | 4.432 | 184.0 | 1 |
| mon_orn_aud_capital | 7500 / 296 | -3.173 | -21.915 | 9.44 | 3.1 | 1 |
|  |  | 0.622 | -21.71 | 9.44 | 3.1 | 1 |
|  |  | 4.416 | -21.504 | 9.44 | 3.1 | 1 |
|  |  | 8.211 | -21.299 | 9.44 | 3.1 | 1 |
| mon_orn_gz_queti_r | 9420 / 80 | -118.674 | -154.695 | 3.05 | 3.9 | 1 |
|  |  | -115.631 | -154.488 | 3.05 | 3.9 | 1 |
|  |  | -112.039 | -154.243 | 3.05 | 3.9 | 1 |
| mon_orn_gz_queti_l | 9420 / 80 | -115.89 | -154.505 | 3.05 | 3.9 | 1 |
|  |  | -112.298 | -154.26 | 3.05 | 3.9 | 1 |
|  |  | -109.255 | -154.053 | 3.05 | 3.9 | 1 |

For props.json:
```json
{"mon_orn_xt_spandrel_l":[[53.06,-163.987,0.0,319.93,1.0]],"mon_orn_xt_spandrel_r":[[53.06,-163.987,0.0,319.93,1.0]],"mon_orn_xt_lintel":[[51.43,-162.616,3.65,319.93,1.0],[54.69,-165.358,3.65,319.93,1.0]],"mon_orn_xt_rings":[[52.392,-163.359,6.03,319.93,1.0],[53.792,-164.537,6.03,319.93,1.0]],"mon_orn_xt_console":[[50.557,-161.882,10.07,319.93,1.0],[50.175,-161.56,10.07,319.93,1.0],[55.562,-166.092,10.07,319.93,1.0],[55.945,-166.414,10.07,319.93,1.0]],"mon_orn_gate_volute_e":[[6.586,-303.875,4.432,4.0,1.0],[-5.586,-304.125,4.432,184.0,1.0]],"mon_orn_gate_volute_w":[[-5.544,-304.723,4.432,4.0,1.0],[6.544,-303.277,4.432,184.0,1.0]],"mon_orn_aud_capital":[[-3.173,-21.915,9.44,3.1,1.0],[0.622,-21.71,9.44,3.1,1.0],[4.416,-21.504,9.44,3.1,1.0],[8.211,-21.299,9.44,3.1,1.0]],"mon_orn_gz_queti_r":[[-118.674,-154.695,3.05,3.9,1.0],[-115.631,-154.488,3.05,3.9,1.0],[-112.039,-154.243,3.05,3.9,1.0]],"mon_orn_gz_queti_l":[[-115.89,-154.505,3.05,3.9,1.0],[-112.298,-154.26,3.05,3.9,1.0],[-109.255,-154.053,3.05,3.9,1.0]]}
```
The garlands (spandrel) keep the building's height in their own coordinates, so their z is 0 although they hang at 4.45-5.05 m: cull and switch level by the middle of the box, not by the origin.
Near triangles in view: 清华学堂 91875, 二校门 3648 per side, 大礼堂 30000, 工字厅 56520.

## 2. Old ornament to take out (line numbers of 23 December)
All edits were applied to copies of the four modules and built: the face counts equal the fit test (清华学堂 301398 -> 287232, 二校门 25859 -> 24091, 大礼堂 213537 -> 196249, 工字厅 gate 61135 -> 60859 faces).

**blender/xuetang.py**, all in `tower()`:
- line 453: delete the whole line `for u in(3.27,3.77):triglyph(b,s*u,-.0)`
- line 461: keep `surround(b,do,.045,-.075,0)`, replace the rest `q=off(do,.07);surround(b,q,.36,-.055,0);surround(b,off(do,.43),.035,-.085,0)` by `band(b,do)`. The crown of the arch band is .15 m lower in the photo (4.73 m); with the old band the garland would overlap it.
- line 466: delete `cartouche(b,s);scrollbracket(b,c);` (lantern and emblem stay)
- line 482: delete the whole line `for a,e in rp:ringpanel(b,a,e,5.76,6.30)` (the parapet with its two openings in line 481 stays)
- add before `def tower(b):`
```python
def band(b,do,m='stucco'):
    """arch band of the door with the measured crown (ref/sculpt/orn_xt2006.jpg): replaces  surround(b,q,.36,-.055,0);surround(b,off(do,.43),.035,-.085,0)  in xuetang.tower"""
    zs=do[2][1];h0=max(p[1] for p in do)-zs;w0=(do[1][0]-do[0][0])/2
    g=lambda dx,dh:[(p[0]*(w0+dx)/w0,p[1] if p[1]<=zs+1e-9 else zs+(p[1]-zs)*(h0+dh)/h0) for p in do]
    def strip(A,ya,C,yb):
        A=A[1:]+A[:1];C=C[1:]+C[:1]
        for p,q,r,s in zip(A,A[1:],C,C[1:]):b.face([(p[0],ya,p[1]),(r[0],yb,r[1]),(s[0],yb,s[1]),(q[0],ya,q[1])],m)
    a,c,d,e=g(.07,.07),g(.43,.285),g(.435,.29),g(.465,.32)
    strip(a,0,a,-.055);strip(a,-.055,c,-.055);strip(c,-.055,d,-.075);strip(d,-.075,e,-.070);strip(e,-.070,e,0)
```
The functions cartouche 314, scrollbracket 335, ring 360, ringpanel 369, triglyph 384 are then unused; b_tongfang.py uses only capline and tiles of this module.

**blender/gate.py**, in `wing()`:
- lines 314-315: delete `for r in(0,180):` and `with b.at(0,0,0,r):spiral(...)`. `spiral()` 277 is then unused.
- line 313, recommended: `out=[(5.70,4.20)]+e` -> `out=[(5.70,4.15)]+e`. Not ornament: today a 4 cm slit is open between the drum and its pad beside the wall. Checked, it closes.

**blender/auditorium.py**, in `portico()`:
- line 290: delete `;capital(b,x,YC)` at the end (base and shaft stay). `capital()` 147 and `volute()` 134 are then unused.

**blender/z_gongzi.py**, in `gate_hall()`:
- line 669: delete the line `if sd==0:queti(...);queti(...)`; line 670 `elif lv>0:fretwork(` becomes `if sd==1 and lv>0:fretwork(`. `queti()` 295 is then unused (the painted cell `_QT`, line 266, is something else and stays).

## 3. What was compared and changed
Second round, after the critic's list (out/crit/orn.md). Origins, places and outer sizes are unchanged (boxes compared with the first round: at most 2 mm; the capital is 2 cm lower only because the old flower stood above the abacus).
- **清华学堂 balcony rings** (ref/sculpt/orn_xt2006.jpg, both panels levelled to 1 px = 1 mm): every ring keeps its full outer edge across its neighbour (half axes .2175 x .273 m, exponent 2.4, pitch .2935), so an opening is cut at the sides by the neighbours' outer edges (.152 m wide in the middle, .20 at the corners) and by its own inner edge only at top and bottom. The two bands fill the lens between the openings, with a faint seam in the middle as in the photo.
  S leaves traced anew: fan of four strands reaching into the corners, separate outer lobe with a free round end, buttons with rim, ring and boss. End flower: one leaf of three broad notched lobes; C scrolls follow the ring.
  Critic not followed: the S stem is not slimmer. It measures .050-.055 m in the photo and has that width (.051 m); it looked fat because the openings were wrong.
- **Garlands**: leaf at the foot = four notched leaves laid like shingles; wing beside the shield = one body with a notched lower edge and shallow veins instead of parallel strands; shield with one narrow fillet; stems with one incised line; end tassel = one fluted body and one falling leaf.
- **Window heads, consoles**: unchanged (the critic calls them good).
- **二校门** (ref/gate12.jpg, gate09.jpg): one turn more. Radii at the outer side 1 / .59 / .32 / .16 of the oval, read off both photos; step .019 m; small blunt cone of 3.4 cm radius.
- **大礼堂** (ref/sculpt/orn_aud13f.jpg, column at px 1262-1378, 1068-1138): eye halved, two and three quarter turns, channel half as deep, more segments; flower = flat square block .18 m wide from the abacus top over the rim; a roll under the eggs with a knob below each scroll, both visible in the enlarged photo and missing before; colour lifted to the shaft's tone with cloudy variation and streaks.
  Critic followed only in part: the egg row. Enlarged, the photo shows three upright tongues between the scrolls, .15 m apart, each in a dark shell with a dart between them, not a denser row of eggs. So: narrower eggs, shells and darts, which together give the dense upright look.
- **工字厅** (ref/sculpt/gongzi_full.jpg, crop from px 1182,1042): colours sampled in the photo and lifted to its white: gold b5a364, lowest cell a5b0a8 with a darker stroke along the middle, small cell grey-brown, green, blue and red greyer; outlines thinner and grey instead of white.

## 4. Inferred or weak
- Capital: at the limit of the photo (98 px wide); the flower's petals and the shell profile are guesses, the three other sides follow the type.
- Garlands: the leaf at the foot is still a little more regular and feathery than the worn original; the finest teeth (under 8 mm) are left out.
- Back of the balcony rings and of the 工字厅 brackets: mirror image of the front, no photo.
- The brackets of the two side bays repeat those of the middle bay.
- Beam painting above the brackets and the buildings' walls: not part of these pieces.
- Far levels: rings show five crossing ribbons with plain S shapes and a lozenge for the end flower; garlands are blank. Change no nearer than about 25 m (30 m for the capital).
