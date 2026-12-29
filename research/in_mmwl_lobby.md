# 蒙民伟楼 (学生文化活动中心) 门厅 — entrance hall. OSM 80341746. Verdict: GOOD (four sides, ceiling, floor; sizes partly inferred)

State after the refit of 2015-16; same in December 2024.

## Photos, ref/in_mmwl_lobby/ (rights reserved, reference only)
- 01 arts.tsinghua.edu.cn/en/info/1125/1624.htm, ~2016. BEST. Under the east gallery, looking W-NW, wide lens: niche, skylight, stair, gallery, wooden door.
- 02-05 frames of the clip 清华园里的宝贝·蒙民伟楼, 人文清华讲坛 2024, thepaper.cn/newsDetail_forward_29796708 (times 24, 28, 141, 145 s).
- 02 (Dec 2023-24) from near the stair foot looking W: niche with standing board, stair in detail.
- 03 looking up and E from the middle: skylight, stair wall at left (north), east gallery with planter, round column, entrance doors with daylight below.
- 04, 05 (photo of 2016) looking W along the south side: folding partitions open to the dance room, corridor, niche at right.

## Orientation (frame of b_mengmw.md: origin (-254.5,56), u east, v north, turned 3.4594°)
Niche = west, stair wall = north, gallery + entrance = east, folding partitions = south. Derived: the skylight strip runs E-W on the satellite picture and in 01 and 03; the doors with daylight stand under its east end, where the outside model has the canted entrance (15.6,3.3)-(18.79,6.15).
- Skylight: 8 × 2 cells, u -2.9…8.6, v -4.3…-1.4 (outside model). Cell opening about 1.2 m, ribs 0.25 m.
- Niche wall just west of the last cell: u ≈ -3.5. Glass front u = 15.6, v -12.65…1.5, so the hall is about 19 m long E-W.
- North wall (stair) v ≈ +2 (the light court begins at 2.7). South edge of the high part v ≈ -7, line of the partitions about 2 m further south, v ≈ -9. These three ±1 m.
- Floor 0. Upper floor +3.90 (levels on the plan of the 多功能厅). Ceiling of the high part about 6.8 (fascia outside 6.83-8.42). Low parts: soffit about 3.2.

## West side
Stage-like niche with 8-9 nested square frames that step inwards, all matt white; outer opening about 5.5 × 5.5 m, back panel about 2.5 × 3.3 m, depth about 1.5-2 m. White polished platform one step (0.15 m) high. Concert grand piano, black, lid closed, and a bench on it (01, 05); in 02 instead a dark blue board with white lettering 艺教中心 / 三十而立 / 发扬传统 / 再创辉煌 (downwards, columns from the right), logo 30, 2023年12月·北京, and white pots with red poinsettias. Use the piano.
Right of the niche, under the stair, a passage with a green exit sign.

## North side: stair
- First flight goes north from the floor: 6 risers of 0.15 m, about 2 m wide, dark grey-brown marbled stone, solid stone cheeks; landing at +0.9; then the main flight turns left (west) and climbs along the north wall, about 20 risers to +3.9, behind a white smooth parapet.
- Rails: light oak square bars `#D9B25C` on clear glass at the first flight; on the wall a dark brown band with an oak rail, lit from below; amber light under each step at the wall side.
- North wall: pale cream travertine-like stone in large upright slabs with level joints about 1.2 m apart. Small purple no-smoking plate.
- Palms in blue-white porcelain pots at both sides of the stair.
- Right of the stair, under the gallery: red-brown wood wall `#8E3F1C` with a double door of light beech, two narrow dark glass strips, plate 10x; right of it a big black LED/board surface about 4 × 2 m, wood below.

## East side
Gallery at +3.9 with angular outline: solid parapet about 1.1 m of the same cream stone, joint half-way, white soffit edge; it steps forward in facets like a bay. In the bay a piece of glass balustrade with oak rail, planter with hanging ivy and red anthuriums. A round column about 0.8 m, cream stone below, white above, passes through the bay to the skylight. Behind the gallery dark red-brown doors and white 0.6 m tile ceiling. Under it dark walls with notices, glass entrance doors in dark frames with transom lights and two green exit signs.

## South side
White lower soffit edge about 1 m high with long air grilles, height of the opening 3.0 m. Folding acoustic partitions in light oak, 1.2 m leaves with upright steel handles, parked in two packs beside a red-brown pier; behind them the dance room (in_mmwl_dance.md). Left of the niche a dark corridor to the west with wooden doors, dark red wall.

## Ceiling
White plaster, flat; skylight strip with white splayed shafts and small glass pyramids (pinkish frames); lamp recess on both long sides, flat panels, two rows of cylindrical surface spots, single warm downlights near the walls.

## Floor
Polished grey-brown marble with strong pale veins `#8D8A80` (greenish in 01, brownish in 02), slabs about 0.8 × 0.8 m, thin joints, clear reflections.

## Entrance
Main porch on the east side (black steel pergola, six steps up), canted wall north of the glass front. The visitor enters under the gallery and looks west to the niche.

## Not visible
Glass front from inside and the south-east corner; the top of the stair; reception desk, if any; exact depth between glass front and gallery; numbers on the doors.

## Model (blender/in_mmwl_lobby.py; textures from tex/in_mmwl_lobby_make.py)
Cameras of photos 01, 02 and 03 were solved together with the room (skylight grid, stair, door, niche, gallery; fixed scale: riser .15, door 2.1 high, satellite length of the skylight). Residual about 3 px of 1264-1920, about 1 m or less in absolute position. This replaces several estimates above:
- Skylight pitch 1.54 m, openings 1.18, ribs at +7.04, ceiling +6.81. Recess u -2.67…9.32, v -4.53…-1.06. Spot lamps 1.54 m apart on v .15 and -5.80, downlights every 3.05 m on v 2.10.
- Niche wall u = -2.67, stair wall v = +2.81. Niche opening 5.6 × 5.9 m (v -5.64…-.04), about 4.8 m deep (not 1.5-2 m): first a straight part with grooves, then six frames stepping inwards to a back panel 2.7 × 4.8 m. The piano, 2.74 m, stands less than 1 m inside, tail turned about 14° towards the hall.
- First flight 2.48 m wide, u 3.71…6.19, 6 risers from v -1.37; landing +.90; main flight 20 risers of .1525 from u 3.74 to +3.95, parapet v .46-.78.
- Gallery: stone 3.18-5.05, soffit +2.92, edge (6.08,2.81) (9.26,-.35) (9.26,-1.45) (7.86,-2.85) (9.26,-4.25) (9.26,-6.42), all 45° turns, then west along v = -6.42 over the partitions. Column Ø .84 at (9.50,-2.85).
- South side: see the check below. Corridor to the west v -8.2…-6.6, 2.70 high.
- Inner glass doors u = 11.2; the outer doors of the outside model stand at u = 13.4, so there is a wind lobby 2.2 m deep between them.
Check by a second modeller (cameras of 01 and 02 solved again with free stair points; 04 and 05 are one photo, shifted by 333 px, solved with a free picture centre, f 1920 px, camera u 10.1, v -4.19, z 1.67, residual mostly under 8 px, worst 16):
- Partition leaves are about .81 m wide, not 1.2; three in each stack; track v = -8.6, leaves v -9.03…-8.22; pier u 2.97-3.34, north face v -8.28, so its plates and exit sign are seen from the hall. Marble ends at v -9.10, grey strip to -9.35, then the wood floor.
- Air grilles on the soffit edge .98 m long, 3.4 m apart (u 4.27, .93, -2.52; a fourth at 7.70 inferred). Diffusers .4 m, 3.2 m apart. Banner to v -9.2, z 2.23-2.88; radiator v -10.80…-9.97; hose cupboard behind the last stack.
- Outside door point: the terrace and the steps lie inside the walls that block walkers (SOLIDS in patch_mengmw.py, to u 21.9), so one comes out at the foot of the steps, u 22.6, v .275 = campus (-231.96, 57.64), heading 86.5.
Inferred: wind lobby, second pier and east end of the partitions, back walls and doors of the upper floor, head of the stair (closed with plain doors), end of the passage under the stair, south glazing and east wall of the dance room, brightness at night. State mixed from 2016 (piano, boards, banner, palms) and 2024 (planter with ivy, no-smoking plate, lit stair skirting).
Weak: small print on boards and notices is only coloured lines; clear glass (in_glass) looks milky, so the steps behind it are paler than in 02; floor and stair marble are procedural; anthurium flowers come out pink rather than red under the skylight; no sun patches; the banner's middle part, hidden in the photo, is left plain; pier width and leaf spacing ±.1 m, dance room beyond the first radiator only roughly placed.
