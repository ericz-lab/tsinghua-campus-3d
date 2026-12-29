# 第一教学楼 (清华大学第一教室楼), OSM 79701306

Builder: `teach1()` in `blender/b_xijie.py`; ground, beds, trees, bicycles: `blender/patch_xijie.py`.

## Sources
- `ref/z_old/yijiao_n.jpeg` (Nov 2022): NORTH end, unlit, hill and iron fence on the right. Solved with a half width of 6.79 m (OSM outline less the eaves): residuals under 6 px of 1280.
- `yijiao_step.jpeg`, `yijiao_det.jpeg`, `yijiao_site.png` (heritage plate), `ref/tb01.jpg` = `ref/xijie/No.1_Teaching_Building…JPG`: SOUTH end and the east front in perspective (bay pitch 4.0 m, 14 bays).
- `ref/xijie/yijiao_vr2024.jpg` (Oct 2024): east front with the entrance.
- Satellite: hipped roof 59.6 x 16 m, annex on the west side about 30 x 4 m.

## Facts
Three storeys, brick and concrete, 1950s, listed 北京市历史建筑.
- Levels: plinth 1.68; windows 1.71–4.34, 5.85–8.57, 10.21–12.87; string lines 4.86 and 9.22; soffit 13.05, dark-red eave board 12.72–13.46 hanging below it; the soffit is plain and pale, there are no rafters.
- Walls of warm beige render with fine horizontal joints, narrow corner strips, slim string lines, recessed aprons under the upper windows; reveals about half a metre deep; dark brown frames, three lights, blue curtains in many; upper lights two tall rows and one low row, ground floor two equal rows. Middle windows of the ends 2.5 m wide with four lights.
- Plinth of large pale blue-grey speckled granite blocks in three courses.
- Both ends: brown double door at 1.55 m, lantern on each side, landing with a double flight (ten risers each way), parapet of washed concrete slabs with one opening each between square posts with stepped heads.
- East entrance in the 7th and 8th of 14 bays: two tall glazed doors 2.2 m wide with side lights, thin slab canopy 10 m long at the string line, lanterns, orange-brown name board, notice board, three low steps between brownish pink granite blocks; blue P board for bicycles.
- West annex: three storeys, flat roof just under the eaves; string lines run on. Iron fence at the north-west corner.
- East side: raised lawns with rounded stone kerbs, opening before the entrance, rows of bicycles along the plinth; old 国槐 along the road, dark conifers with clear stems nearer the house. South end: tall conifers on both sides of the stair, a raised bed with a multi-stemmed tree, paving up to the road corner (yijiao_site.png, yijiao_step.jpeg). North end: big lacebark pine on the left, forsythia in front of the stair.

## What the old model got wrong
15 bays instead of 14; entrance in the wrong bay, as a porch on two posts with a high stair; no door and stair at the north end; flat blue panes; plinth in the wrong stone; thick projecting bands; eaves about 1 m too low; annex one storey instead of three; no beds or bicycles before the east front.

## Corrected in the second pass (23 Dec 2026)
Eave with rafters; smooth wall, granite and parapet (now textures `y1_wall`, `y1_gran`, `y1_perron`); light frames, red door; entrance too narrow; round leafy trees hiding the front; hedge blocks in the path at the south-east corner; lawn where the south forecourt is paved.

## Inferred
West side of house and annex (windows as on the other fronts), exact shape of the beds (about 1 m), how many bicycles. The lettering of the name board is not legible, so the board is left plain. The south forecourt lies a few steps above the road (yijiao_site.png); the model ground is level there and has no steps.
