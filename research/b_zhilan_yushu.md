# 玉树园餐厅 (OSM 226936600) and 芝兰园餐厅 (226936599)

Two canteens of the 紫荆 quarter, twins of one design (architects of the quarter: 同济). Each has two storeys and about 2500 m2. 玉树园 stands between dormitories 18 and 19, 芝兰园 between 21 and 22. Builder: `blender/b_zhilan_yushu.py`; ground: `blender/patch_zhilan_yushu.py`, `blender/patch_yushu.py`; pictures and sources: `ref/zhilan_yushu/CREDITS.txt`.

## How it was measured

Ten photos (five per building) were solved together: both buildings share one shape, each photo has its own camera. Residuals are mostly 1 to 5 px at 1080 px width; two points reach about 10 px (corner R in A and B, column S in F). Scale comes from the satellite plan and storey heights, so lengths may be off by about 3 percent.

Local frame: origin P = outer corner of the tip column on the terrace, u east along the south beam, v north, z = 0 on the terrace (.5 m above the ground at 玉树园, .8 m at 芝兰园), turned 2.8 degrees. World position of P: 玉树园 (622.3, 890.7), 芝兰园 (760.8, 729.1), read off the satellite, about 1 m uncertain. The OSM outlines stand 3 to 4 m too far east.

| | photo | camera u, v, z | world x, y, z | yaw / pitch / roll | focal / width |
|---|---|---|---|---|---|
| A | bjd2026_a | -21.65, -5.71, 0.13 | 739.5, 722.3, 0.6 | 28.6 / 16.7 / 1.9 | 0.91 |
| B | sina2012_3 | -14.90, -17.39, 0.97 | 746.8, 711.0, 1.5 | 53.9 / 13.6 / -1.5 | 0.86 |
| C | sohu2018_zhilan | -26.02, -10.97, 0.34 | 735.3, 716.9, 0.8 | 34.0 / 7.4 / 1.3 | 1.35 |
| D | paper2021_zhilan | -21.65, -2.47, 0.59 | 739.3, 725.6, 1.1 | 18.1 / 7.2 / 0.0 | 0.96 |
| E | zhilan_2020_full | -24.34, -5.68, 0.96 | 736.8, 722.2, 1.5 | 17.4 / 9.0 / -1.1 | 0.79 |
| F | bjd2026_b | -10.36, -8.82, 1.06 | 612.4, 881.4, 1.6 | 48.2 / 17.1 / 1.0 | 0.78 |
| G | sina2012_10 | -5.95, -1.69, 1.38 | 616.4, 888.7, 1.9 | 37.3 / 21.7 / 1.4 | 0.86 |
| H | sohu2018_yushu | -14.83, -14.90, 0.90 | 608.2, 875.1, 1.4 | 54.4 / 3.4 / 0.3 | 1.49 |
| I | paper2021_yushu | -5.43, -5.60, 1.10 | 617.1, 884.8, 1.6 | 50.8 / 11.2 / -1.8 | 0.66 |
| J | yushu_2020_full | -9.49, -15.67, 0.84 | 613.6, 874.6, 1.3 | 60.3 / 6.9 / -2.1 | 0.83 |

Roll: turn the camera by plus roll about its own z axis (`Matrix.Rotation(+roll, 4, 'Z')`). With the other sign the renders lean against the photos; that was the case in the first comparison sheet. The world z of A to E in the table was written for a terrace of .5; add .3.

## Shared facts

- **White concrete frame**, top 11.0, beams .55 high and .5 wide. It runs from the tip P north-west to R (-9.7, 13.9), from R east along v = 13.9, from P east along v = 0, and round the roof as a ring beam. Full-height columns at P, Q (beside the stair), R and one in the north beam. Posts stand on the roof parapet. [A B C F J]
- **High part**: west wall at u = 6.2, 13.9 m deep, white render, parapet top 9.2, thin grey groove at 7.8 to 8.0, dark plinth to .45. [A C D I]
- **Pergola**: rafters under the ring beam, dark brown slatted panels lying on it over the west bays and along the north side. [A B G, satellite]
- **South-west fronts**: glazing on two storeys behind horizontal grey blades, stepped at 45 degrees, slab edge at 3.75. [F G H I, satellite]
- **Glass bridge**: tube of radius 1.5, axis u = 2.94, z = 4.95, rings every 1.955 m from v = 10.95 to the south, into dormitory 19 (玉树园) or 22 (芝兰园). Whole bays alternate with bays that carry two small windows. Smooth metal underside. Pairs of round posts with a crossbar. [all; the south end from the interior photo of 2012]
- **Glass stair**: rounded ends of radius 1.5, front plane v = 11.45, dark frames, sloping glass roof from about 5 m in the west to 8.4 m in the east, steel stair inside, landing at 4.1 to the bridge. [A B D F G I]
- **Terrace** (.5 m at 玉树园, about .8 m at 芝兰园, where the way climbs by two steps and one riser more) with three risers parallel to the slanted beam and on the south side, dark stone plinth round the tip column, ramp with steel rails at the west wall. [D F I J]

## 玉树园, state of April 2026 [F]

- Tip column clad in sheets, pale blue at the top through blue to violet at the foot. White letters 玉树园餐厅 one below the other, then YU / SHU / YUAN / RESTAURANT; on the south side 风味餐厅（二层） and SPECIALTY RESTAURANT (2F). [F J]
- Films in the bridge, from the north: violet below, teal above, violet below, teal above, teal below, teal above, violet below, violet above, teal below, violet above, teal below. Later bays repeat (inferred). The bay behind the tip column is hidden.
- Porch of light grey panels with bronze edges under the bridge, green glass, double door to the west; south door with a padded curtain in 2026. Red film letters 二层风味快餐, 一层点餐包桌 on the south glass [J, 2020].
- Menu board on the stair glass.

## 芝兰园, state of April 2026 [A]

- The violet cladding and the vertical sign of 2018 to 2021 are gone; the tip column is bare cream white.
- New white panelled entrance round the tip: flat canopy with its top at 3.93, a funnel cut into it, sloping soffit, double door with white frames, orange line on the glass, side door to the south with its leaf open.
- Gold letters 芝 兰 园 standing on the canopy edge, about .9 m high.
- Yellow film letters on the stair: 2F, 清青小火锅, arrows.
- Films in the bridge faded: grey green, olive, blue grey, one clear blue.
- Low skirt of white brick under the stair. Three field stones south-west of the entrance. Way of grey pavers with stone kerbs to 明德路.

## What the old model got wrong

- The coloured pylon stood free beside the house, turned by 62 degrees and 8.4 m high. It is the tip column of the frame, 11 m high.
- Columns Q and R, the pergola and the louvred fronts were missing or in other places.
- The stair was a square box; it has rounded ends and a sloping roof.
- The bridge had another height, size and rhythm of bays.
- Red letters on a flat canopy at 玉树园 were not in any photo.
- 芝兰园 still showed the violet pylon, which is gone.
- The outline followed OSM, 3 to 4 m too far east.

## Inferred

- East and north walls and the rear wing: outline and roof plant from the satellite, plain white walls with two rows of windows, back doors.
- Second pair of bridge posts, colours of the films south of the eleventh bay, connection from the bridge to the first floor, stair inside the glass (direction seen, steps counted by rule).
- The front panes of the stair are left open in the model because the page has no transparent glass; coloured films and the rear panes are solid.
- 芝兰园: heights of the forecourt (way, two steps, one riser, banked lawns, stones) from rays through points seen in A, C, D and E, good to about .1 m; the far southern part of the lawn is inferred. Sign board and electric cabinet are from the photo of 2020 (the cabinet also in 2018); not confirmed for 2026.
- Trees: places from the photos within about 1.5 m, kinds judged from the leaves; the two southern yards are mostly inferred. The dark conifers of 2012 to 2021 before the stair of 芝兰园 do not appear in the photo of 2026 and were left out.

## Second review, 23 December 2026

A second pass compared renders with the ten photos from the solved cameras. Changed: film and glass colours (darker), stair with light rear panes and open lowest rows, yellow letters moved so that all are seen, entrance of 芝兰园 (open doorway with a dark lobby, soffit joints), forecourt of 芝兰园 (no longer flat), bedded field stones, textured concrete, pavers and steps (`b_zhilan_yushu_tex.py` makes `tex/zyt_*`), denser pergola slats, thinner bridge rings, flower pots and poster at 玉树园.

**Dormitories 18 to 23 behind the canteens** (`blender/b_zijing_slab.py`, picked up by `z_zijing.py`). Seen in A, B, C, F and G: 12 storeys, ten white rows over two of brick orange, storey height 2.85 m, pairs of windows 2.35 m apart every 5.7 m, perforated white galleries, uprights every 2.85 m, and a glazed stair bay with horizontal blades, 6 m wide, whose near edge is 32.6 m from the south-west corner; the break in the roof on the satellite lies at the same place. Measured on 18 and 21; the same design is assumed for 19, 20, 22 and 23. North fronts and end walls are inferred.
