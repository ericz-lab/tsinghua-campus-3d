# 西阶梯教室 (高田芳行馆), OSM 80716732

Builder: `lecture()` in `blender/b_xijie.py` (called by `teach.py`); ground, trees, bicycles: `blender/patch_xijie.py`; brick: `blender/b_xijie_tex.py`.

## Sources
- `ref/xijie/xijie_vr2024.jpg` (Oct 2024, straight on), `清華大學西階.jpg` (May 2021, close, left flank with the ivy cut back), `ref/bld_west/West_Lecture_Hall…JPG` (2015, from the south-east): cameras and front solved together, residuals under 12 px at full size (arch crown in the 2015 picture 18 px).
- `xijie_2019may.jpg`, `xijie_2019winter.jpg`: ivy. `xijie_inside_2022.jpg`, `xijie_inside_dps.jpg`: windows of the room, seen from inside.
- Text on all four fronts: alumni article by 盖世杰 (tsinghua.org.cn/info/1954/13933.htm); dates also zh.wikipedia and tsinghua.org.cn/info/1759/11362.htm.
- Satellite: roof length 26.5 m, central ridge, brown-grey tiles.

## Facts
First hall 1952 (周维权), pulled down 2005, rebuilt 2007 by 关肇邺; about 1130 m2, one basement and two storeys. Interior redone 2020/21, outside the same in 2021 and 2024.
- East front (solved, metres above the ground): gable fascia apex 10.4, tips 6.4 at 9.0 either side; three bands of pale render, 1.0 high, tips cut square to the slope; lightning wire on short posts. Dark brown purlin ends every 1.04 under a pale soffit.
- Brick flanks from 4.05 to 7.68 either side of the middle, granite plinth 0.84. Between them a dark green steel and glass wall up into the gable: middle plane 2.19 behind the fascia, canted fields at 2.78–3.70, narrow fields at the jambs. Bars at 1.99, 2.88–3.10, 4.16, 5.26, 6.35, 7.42; louvre in the point. Pale green frosted band 3.4–4.6. Purple stripe with the school motto at 1.7 on the doors and the canted fields. Double glass door 1.77 wide.
- Free red brick arch before the glass: 3.93 wide outside, 3.31 inside, springing 6.46, crown 8.43, two stepped rings.
- Four granite steps on three sides, platform 0.54 high and 8.6 wide.
- Both flanks and the first metres of the long sides under creeper (2019, 2024): thick, ragged at the edges, hanging over the brick jambs, lighter yellow-green runners over dark leaves. The north wall and the eave of 科学馆 next door carry the same creeper (2019, 2021, 2024): object `ivy_kexue`, textures `xj_ivy`.
- Glass reflects the sky and the trees; panes of the lower canted fields look dark maroon. Doors slide, no handles. Notice stand 教学场所 / 谢绝参观 beside the door, folding no-parking board, striped cone.
- Row of brick piers 2.3 high, 0.75 apart, towards 科学馆.
- Forecourt: pale brick with grey granite strips every 3.4 m, concrete lane, large grey slabs; bed with clipped hedge at the north flank; young 国槐 in a pit at each side; blue 公共卫生间 sign; camera pole. To the north a paved passage, then low grey stone walls with hedges and tall old trees; between the hall and 科学馆 a paved passage with a lawn strip.
- North side (text): ground floor row of deep arched windows with one blind arch bay at the east end, ordinary windows above. West (text): arcade open on three sides under the upper room that projects 3 m; upper wall without windows, patterned brick; toilets behind the arcade.

## What the old model got wrong
Closed brick gable with a stone door frame and small windows; no glass wall, no free arch, no creeper; thin roof edge; brick piers up the flanks; high plinth; a balcony slab over the door; long sides with buttresses that no source mentions.

## Corrected in the second pass (23 Dec 2026)
Flat pale ivy with oversized leaves; bare north wall of 科学馆; white steps and fascia; flat navy glass, bright red panes; door handles; missing notices; hedge standing in the north passage; no trees behind the hedges, so open sky to the right.

## Inferred
Windows of 科学馆 left free by the creeper, tree positions behind the front row (1-2 m). Size and rhythm of the openings on the north and west sides (3.7 m bays fit the text and the interior photographs), the whole south side, the number of arches of the arcade, the relief of the patterned brick, rain pipes, the side eaves. The escape stair in the south-west corner is not modelled.
