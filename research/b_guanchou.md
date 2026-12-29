# 观畴园餐厅 = 万人食堂 (OSM 33432033)

Module: `blender/b_guanchou.py`, brick texture `b_guanchou_tex.py`, ground `patch_guanchou.py`. SPEC line in `z_sci_north.py`.

## Facts
- Formerly 清华大学饮食广场 ("万人食堂"), north of the 西大操场; 13,250 m2, three storeys and a basement, about 3000 seats (www.tsinghua.edu.cn/ysfwzx/info/1004/1008.htm). The 2008 photo still has the old name on the pylon; since then 观畴园.
- The name front faces EAST. Second front SOUTH with a white first-floor terrace and two outdoor stairs. Service court WEST.

## Photos
39 pictures in `ref/guanchou/` (28 street views of 2013 from 22 places, 11 web photos 2008-2025) and one Commons photo. By place of the camera: east and south-east 25, north and north-east 5, west and south-west 10. The north front is seen only from its east end, the terrace only from the south-east, the roof only from the satellite.

## Frame and cameras
Frame: origin (-185.6,349.4), turned 3.83 deg; u east, v north. Cameras of nine pictures solved together from building corners (rms 2-4 px in the east pictures, 4-5 px in the west); scale fixed by the satellite.
World camera positions (x,y,z; yaw is clockwise from north): Commons (-127.0,329.3,1.6), web_zhihu_south_east (-127.8,323.8,1.8), sv13_e297 (-127.4,297.5,2.3), sv13_e344 (-131.0,344.9,1.9), sv13_e376 (-132.1,376.7,2.3), sv13_w350 (-237.1,349.4,1.8), sv13_w366 (-238.2,364.2,2.0), sv13_w334 (-237.9,331.9,2.2).

## Measured (metres)
| what | value |
|---|---|
| pylons | 4.4 wide, front u=38.6, south one v -19.9..-15.5, north one v 20.9..25.3; top 15.8, coping .75; stand 6.5 in front of the main wings |
| main block | u -32.2..32.1, v -23.3..28.3; parapet about 16.6; white string lines 6.05 and 10.95, a third under the coping |
| plinth, terrace | granite 1.48 with a thin cap course, slabs about .95; terrace .65 with 4 risers of .37 tread, foot of the steps at u 43.9, square corners, side at v -17.4; steps v -17.4..-.5 and 14.5..23.3; between them the terrace runs out to a granite wall at u 45.4 |
| fascia between the pylons | .8 behind their fronts, z 8.0..11.85, pale edge above (.4) and below (.33), dark gap at both ends |
| glass wall | 5.15 deep and straight for the first 9 m, then an S: depth 4.6 at 10.7 m from the pylon, 3.5 at 13.6, 2.05 at 16.1, 1.3 at 19.3, then straight at 1.25; 24 panes of equal arc (1.55), joints at 3.35 and 5.95; pale green glass fins; soffit boards run from the fascia to the glass, one row of lamps 1.93 apart |
| doors | three groups of two double doors, 3.2 high, at 1.6-6.2, 9.4-14.0 (oblique, along the curve) and 30.1-34.7 m from the south pylon |
| column | white stone in courses of about 1 m, diameter 1.1, straight, small moulded foot of 1.55, at (36.4,-8.5) |
| canopy | glass below white steel, 8.85 long (1.8 m past the column), front edge .5 behind the pylon face, back edge at the glass wall, z 4.1; four rods from the column at 6.1 down to gusset boxes 1.3 m either side |
| forecourt | red bands .2 wide, 1.55 x 1.7 m grid, in red-grey brick; white lines of the bicycle places; narrow bed (2 m) before the terrace wall, much deeper in 2013 |
| south and north bays | eight, pitch 7.04, window 5.1 wide between brick piers; first floor one window z 6.57..9.47 (6 lights over 3), top floor two windows of 2.2 z 11.5..13.7 with a white transom bar, under a continuous white lintel line |
| south terrace | deck 5.8, bowed in the middle, three-rail white balustrade, white square columns; at each end a flight along the wall to a landing at about 2.95 and a second flight towards the lawn |
| west wings | tops 19.2, recess wall 18.6 (string lines repeat at 6.05, 10.95 and 16.0, so the service part stands one half storey above the hall) |
| recess | 22.3 long; four rows of perforated brick panels in three groups of three, in a concrete frame; open loading bays below; one more column of panels on each wing |

The cameras of Commons, Zhihu, sv13_e344, e353 and e376 were solved again one by one (position, turn, tilt, roll, focal length); canopy, doors, glass line, steps and paving come from points seen in two or more of them (.1-.3 m).

## Materials (sunlit, neutral)
Orange-red brick about (196-200,114-131,86-96) with thin lighter joints, brick on end above and below every white line and under the copings; copings warm white concrete; granite plinth grey-beige; frames dark brown to black; downpipes cream.
Lettering: 观 / 畴 / 园 in running script, gold-bronze, one below the other, right of the middle of the south pylon's east face, glyph centres at 9.4, 8.2, 6.95, clear of the string line. Black plaque on the plinth.

## What the model before this got wrong
South front generic, with a flat bowed canopy instead of the terrace and stairs; west side a flat wall with boxes instead of stepped wings, perforated brick and the walled court; north front with the wrong bays; main block lower than the pylons; no slit windows, downpipes or courses on end; one door group; no north steps; letters too small.

## Inferred
- West half of the south front and its stair: mirrored from the east half (street view and satellite show the same outline). Ground-floor windows of the north front (hidden by shrubs). West five bays of the north front repeat the visible ones.
- Wall above the foyer terrace: only its parapet is seen; the windows there are inferred.
- Roof plant: places and sizes from the satellite, heights guessed. What stands in the sunken court is simplified.
- What shows behind the foyer glass is reduced to flat shapes (upper floor, stair, column, painted boards). The people, tents and boards of 2020-23 are left out.
- Heights carry about 4 % of uncertainty (no measured drawing was found). Height of the west wings rests on street views alone.
- Notice board on the terrace beside the south pylon: place and size from e344 and e376, its content is left out. Plants in the narrow bed: only the bush at its corner is seen in recent photos.
- Purple-leaf plums before the terrace and red maples at the south-east corner stand as green trees: the project has no red-leaved tree yet.
