# 蒙民伟楼 多功能厅 (multi-function hall / small theatre) — OSM 80341746. Verdict: GOOD (dimensioned plan)

State since the refit of 2015-16, unchanged in 2024. 233 fixed seats, 300+ with loose ones (hall.tsinghua.edu.cn; one older text says 282).

## Photos, ref/in_mmwl_mfh/ (rights reserved, reference only)
Sources: A = arts.tsinghua.edu.cn/en/info/1125/1624.htm; H = hall.tsinghua.edu.cn/column/cgjs_dgnt; M = hall.tsinghua.edu.cn/column/cdzl_mmylxshdzx
- 01 A, 15 June 2016, 王建一 (name in the file: WangJianyi). BEST. Top of the stepped floor at the side, looking across: seats, stage, far side wall, ceiling, rear wall with control windows. Strong HDR colours, use 02/03 for tone.
- 02 M, 2016. On the stage, on the axis, looking at the seats.
- 03 H, tech sheet of 2024. Same direction, brighter: ceiling, rear corners.
- 04 H, 2016. From the control room, looking at the stage, blue light.
- 05 clip of 2024 (thepaper.cn/newsDetail_forward_29796708, 91 s). From the stage side; amber light on the side wall panels.
- 06 tsinghua.edu.cn/info/1183/38689.htm, Jan 2018: front rows. 07 arts.tsinghua.edu.cn/info/1073/1460.htm, Jan 2018: stage corner, curtain, side wall.
- 08 M PLAN 舞台机械平面示意图 with axes, dimensions, levels, every seat. 09 H TECH SHEET.

## Size (plan 08; 72 px = 1 m when enlarged ×4)
- Axes 5-6-7-8-9: 6.0 + 6.0 + 6.0 + 3.0 = 21.0 m wide. Axes K-J-2/I-H-G-1/F: 6.0 + 2.4 + 3.6 + 6.0 + 3.0 = 21.0 m deep. Clear width between side panels about 19.8 m. Columns about 0.6 m square on the axes.
- Floor of stage and front +3.900 (one level, NO raised stage). Rows at 4.140, 4.380, 4.620, 4.860, 5.100, 5.340, 5.580: rise 0.24 m, pitch 0.92 m, seats 0.58 m.
- Opening of the stage about 12 m wide, 5 m high; depth about 10 m without the fore-stage (tech sheet).
- Ceiling not dimensioned: open black ceiling about 6 m above the stage floor; the tall block outside ends at 10.6-12.1.

## Seats (plan)
Centre rows from the front: 17 (+1 desk place), 19, 19, 20, 19, 20, 19, 20. Photos 02/03 show 18 seats in the front row and 8 rows. Rows 7 and 8 have 2-3 more at each end beyond a narrow aisle. Side blocks left and right, turned about 14° towards the stage: 5, 5, 5, 5, 3 each. Between them stepped aisles.
Seat: narrow tip-up theatre seat, orange-red cloth `#C8361E`, light beech-ply back shell with a rounded beech top rail, black side frames; when closed a flat upright pad.
Step edges: yellow-beech strips `#D9B45A`; floor of the steps dark grey-brown vinyl boards; small beech plates with row numbers.

## Walls
- Side walls: saw-tooth panels in plan (3 per side beside the seats, more beside the stage, about 1.5 m each), full height, matt grey-brown `#6E625A`, warm spots from above; black cast-iron radiators at the foot; speaker boxes.
- Rear wall: black acoustic boards with visible joints; high up 4 control-room windows with sliding panes, about 1.4 × 0.8 m, warm light inside; clock, small bracket.
- Both rear corners cut at 45°, dark louvre grille high up; below them the entrance: stairs down/up between walls, 1.5 m double door (M1521), railing of dark bars with a stepped yellow rail, green exit signs.
- One more 1.5 m double door in the left wall before the stage and a single door behind.
- Windows of the right-hand wall (LC16, 1.5 m) are boarded over.

## Stage
Dark brown-black boards, joints across the hall, scratched, glossy. Crimson velvet curtain and valance; black backdrop with white star lights 星光幕布; light bars with many moving heads; line-array speakers left and right; floor monitors, white lectern. Red curtain hand-drawn. LED strip 12 × 0.8 m can be lowered.

## Ceiling
Black-painted concrete beams, square bays, large rectangular ducts with round swirl outlets (about 0.5 m), pipe bars with spots; round white work lights in three rows: 4, 5-6, 5-6. Projector in the middle.

## Where it is, and its door
On the upper floor (+3.9), reached from the entrance hall by the main stair; control room above the rear wall. Because the building has only one part that is 21 × 21 m and high enough, it must be the tall west block (u about -28…-7). Which way the stage looks in the building is NOT certain: windows on plan-right and plan-top are outside walls and the chamfer at plan-bottom-right would fit the north-west corner, giving stage = south, seats = north. Inferred.
For a separate scene enter by one of the two rear-corner doors, at +4.86 between the seats.

## Not visible
Wings beside the stage, the way from the stair to the doors, ceiling height in numbers, floor of the control room.

## Model (blender/in_mmwl_mfh.py; textures from tex/in_mmwl_mfh_make.py)
Frame: x = plan x - 10.5 (middle of the hall), y from the inner face of the rear wall (axis 1/F), z = level - 3.900. Photos 01 and 03 were solved again in the check round, against nosing corners of the plan and the 18 lamps: 01 to about 5 px of 2000 (near half-step corners 20-30 px, rail end 50 px), 03 to about 3 px of 1000. Cameras: 01 (-8.35, 3.47, 2.80), vertical angle 86.9, heading 70.7 degrees; 03 (-.33, 12.84, 1.31), 74.6 degrees, tilted up 21.2.
Corrections to the notes above:
- Seats counted in 02/03: middle rows 18, 20, 20, 21, 20, 21, 20, 29 (row 8 runs through, no aisle), pitch .538 m; two more beside rows 6 and 7 on each side; side blocks 6, 6, 6, 6, 3. Total 231; the hall's own number is 233, two are not found.
- The two doors M1521 are at +3.900; seven steps lead up between walls to the landing at +4.860. The platforms of rows 6-8 reach the stairs; the stepped rail follows them.
- Half steps of .12 m in the aisles before every level 1-7. Seat rail about .79 above the floor, shell down to about .25; feet only every 1.47 m under a beam; number plates just behind the nosing. Cut corner from (9.87,3.17) to (7.19,.49), lintel 3.07 above the stage floor.
- Heights from both photos: concrete beams on a 3 m grid (soffit about 6.65, slab about 7.35, not measured directly), 18 lamps on rods (6 x 3, y 2.87/5.87/8.87, lens z 5.58), swirl outlets z 5.68 under ducts at y 3.42, 6.41, 9.46, spot bars y 2.62 and 6.03 at z 5.90, middle steel frame y 7.8-9.4, z 6.0, second frame on the left z about 5.65; side panels to 5.60, girder 5.42, valance 4.58; control windows 2.06 x 1.25 m, sill 4.80, middles at x -3.04, -.04, 2.98, 5.94.
- Opening between two built columns 12 m; star cloth in three parts, about 12 m behind the front row.
Inferred: closed wings behind the columns, entrance door leaves, control room inside, how far the left steel frame reaches, radiators and wall lamps of the left wall (mirror image), girder depth, stage ceiling. State mixed: 2016 (curtain, speakers, monitors), 2024 (clock, rear bracket, lectern, table). Which way the stage looks in the building stays open.
Weak: two seats missing (231 of 233). Centre loudspeaker as in the 2016 photos (01, 02, 04); it is not in 03 (2024). Photo 01 shows a dark cabinet behind the right curtain and stands by the wall, photo 07 (2018) a second red curtain up to the side wall: neither built, the wings are closed with black cloth. The strong blue light and glare of 01 and the near-dark hall of 04 are only hinted at; control windows always lit (dark in 03). Loose things (lectern, table, monitors) are approximate.
Outside door: main entrance on the east side (doors in the plane u=13.4 of b_mengmw.py). They stand under the porch inside the footprint and inside the walls that block walkers (SOLIDS in patch_mengmw.py), so one comes out at the foot of the steps: u 22.6, v .275 = campus (-231.96, 57.64), heading 86.5, the same point as in_mmwl_lobby.
