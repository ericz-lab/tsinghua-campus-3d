# 逸夫馆 (Yifu Library, west wing of the old library) and its entrance court

Code: `blender/b_yifu.py` (house, north wing, west front of the east wing, south pavilion, southern tiled wings, raised court), `blender/patch_yifu.py` (levels, ground, trees, fountain, benches, what stops a walker), `blender/b_yifu_tex.py` (materials), `blender/a_trees_yifu.py` (the junipers and cypress cones of this court; the size table in patch_yifu.py must match it).
Architect Guan Zhaoye, Tsinghua University; built 1987-1991. Photos in `ref/yifu/` are reference only, sources in `ref/yifu/CREDITS.txt`; none is used as a texture.

## How it was measured
Frame: OSM building 20779764, origin (-63.3, 137.9), turned 4.076 deg, x = axis of the court to the east, y north, z = 0 on the walk before the east wing.
- [A] view from the gallery of the east wing (3840 px): camera solved at (80.96, 10.98, 6.5), 3.6 px rms over 40 points. Gives nearly all heights and bay widths of the main front and of the north wing.
- [B] from the lower walk along the pool, [C] pavilion front, [F] north-east corner with the passage, [U] court from the south-east at 8.5 m: cameras solved with the same points.
- [T] through the middle arch (1990s), [K] court looking east, [N] portal and cones, 1990s photos of the pool, of the pavilion from the south and of the name stone.
- [plan] the architects' ground floor plan and [elevation]: bay count, pool, steps, planters, position of the passage. OSM outlines of the tiled wings are eave lines, not walls (1.1 m overhang).
- Satellite picture: only for the roof layout; it is shifted by about 6 m here.

## Facts
| part | measured |
|---|---|
| levels | lower walk 0, middle court 0.65, terrace before the door 1.20, pool rim 1.10 |
| main house | 4 storeys; low windows 2.0-3.2, tall windows 4.75-8.1 under white scalloped precast lintels, third row 9.65-11.4, top row 13.5-15.25; precast parapet 16.1-17.2, on the corner towers to 17.85 |
| front | 24.7 m between the towers; two window pairs, then a block 16.2 m wide 2.6 m forward: two brick piers 4.05 m wide with pale caps, glass wall 8.1 m wide set back between them, three separate concrete blocks 8.45-9.55 above it, ribbon window with mauve curtains 9.6-11.4, blank precast band 11.4-13.75 |
| arch | free-standing round brick arch, redder than the wall, 3.17 m wide outside, top 8.0, in the middle of the glass wall |
| sign | 逸夫館, three dark raised characters (clerical script) on the right pier, 2.8 m long, glyphs .70 m, bottom at 4.13 m; the last one half behind the juniper |
| towers | chamfer with a dark slot window .8 m wide from 3.4 to 15.5 m; on the south and east faces of the two eastern towers the middle of the top floors stands .75 m forward with a corner window at each end, and the parapet follows; frieze under the parapet with small squares of herringbone brick |
| brick | courses of stretchers and headers in turn on the walls, running bond on the round arches |
| roof | dark ribbed metal band 18.3-20.6 over a strip of small openings, ribbed slope to 24.6 round a skylit well; dark plant box to 21.3 on its right |
| north wing | 3 storeys, 57 m to the passage: 8 groups of three at 4.85 m pitch and one single window; low wide lights, tall lights 5.25-8.1 with white scalloped lintels, small triplets 9.75-11.7; soffit 12.1, precast fascia .5 m, overhang 1.1 m with dark cross ribs; grey-brown tiles |
| passage | two small towers, between them 6.7 m open at ground level, a gallery at the middle floor, a bridge with a triplet above |
| east wing, court side | open gallery with five round arches 2.8 m wide at 3.8 m pitch, eave 9.0; stone porch with two flights in the middle |
| south pavilion | 10 x 13.2 m, one tall storey over a low one, soffit 9.3, hip roof to about 13.9; recess 5.2 m wide with glass and a free-standing arch, white concrete box over the door; triplets on the sides |
| court | red tiles 380 x 205 mm, sixteen to a field, in a pale granite grid 1.08 x 1.80 m; upper flight 5 risers 14.7 m wide, octagonal concrete planters at both ends; T-shaped pool 7.8 x 8.6 m with a 3.7 m wide arm to the lower flight (5 risers, both sides of the arm); white tiles over grey tiles inside; bronze fountain of 1922 at (48.2, 7.2): slate pedestal 1.23 m with cut corners, bronze 2.44 m, nearly black; beds are bare soil with low juniper |
| lamps | granite block, four dark posts 2.95 m, one globe at 4.85 m; one before the pavilion, two on the cheeks of the south steps |
| garden court | two free-standing round brick arches 1.9 m wide and 3.1 m high at right angles to each other, planters with box balls, benches [arch_courtyard]; sizes by the bench height, places approximate |
| planting | big deodars south-west and south-east, a row of junipers along the north wing with box balls and granite benches before it, blue spruce at the lower steps, four cypress cones 5.2-5.6 m high and 3 m wide before the gallery, two leaning junipers 5-6 m wide and 4 m high before the piers (the right one hides part of the sign), a clipped juniper on a bare stem and a magnolia by the upper steps |

Colours (neutral light, sRGB of the albedo used): brick #ac7e5d (orange tan, single bricks from #c19a76 to #a66b4c), arch brick #995f4d, precast #aba89d, granite copings #a89e8c, court with grid #9f8072, mansard band dark brown, slope pinkish grey-brown.

## What the old model got wrong
- No court: lawn with one grey path, a sophora on the axis that hid the door, the fountain on the grass 24 m too far south.
- North wing and gallery were the old library's 1931 walls (arched windows, two storeys, eave 9.0 m) carried round; the real wing of 1991 has three storeys and is 3 m higher.
- Portal: piers too wide, glass too narrow, flat brick caps, no separate concrete blocks.
- South pavilion: small door with a flat canopy, plain windows on every side; the recess with the arch was missing.
- Mansard about 2 m too low; brick too pink (#ac795f, now less red).
- The passage under the north wing was a solid wall.

## Added beside the court
Name stone 清华大学图书馆 (granite slab of four pieces 5.5 x 1.78 m before a wall of red glazed brick, engraved gilt running script as in the 2018 photo, slanting relief plan before its right end) from the 1990s photo: camera solved on the pavilion and the north tower, stone at (57.3, -54.4), good to about 3 m along the line of sight. The three lines of dates under the title are rows of small marks, not text; the relief is simplified.

## Triangles
LV 2 about 130 000, LV 1 68 000, LV 0 24 000, LV -1 2 800, for house, wings, gallery, garden and court together.

## Inferred, no photo
- North front and east end of the north wing (rhythm of the south front carried on; the two stair towers with canted ends come from the plan), the tiled wings round the southern garden court except their north-west part, the places of the arches, planters and benches in the garden court (one old photo), the flight from the south square up to the court (number of steps), the walls of the porch flights.
- West side of the main house: taken over from the earlier model (aerial photograph of the main library).
- Height of the back of the gallery and its doors.
- Magnolia, lilac beside the pavilion and the blue spruce (a small deodar stands in) are the nearest species in the asset list.
- The two globe lamps on the porch parapet of the 1990s photo are not in the later photo [A] and were left out. Palms in tubs of the 1990s left out too.
- Tree sizes from the photos.
