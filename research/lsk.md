# 李兆基科技大楼 (OSM 10327870) and its surroundings

Zone x 330..600, y -880..-650 (world). "Frame" = frame of the building: origin (426.3,-770.3), x along the walls to the east, turned 1.967 deg. Photos: ref/lsk/ (20, sources in ref/lsk/CREDITS.txt) and ref/bld_axis/ (web_lsk.jpg, 清華大學機械工程學院院樓.jpg, 清華大學李兆基科技大樓.jpg, 清華大學李兆基科技大樓2.jpg). Reference only.
Cameras solved from corners and window grids: north-east 2 px, west summer 1.8 px, west 2017 3 px, east 2.2 px, court .8 px, south-west 3 px (one far corner 11 px). Published: 113,574 m2, six storeys 27.80 m and ten storeys 44.45 m to the parapet above +-0.00, "回" plan, hall over the road to FIT, passages north and south, planted sunken garden under the entrance bridge, skylights with seats in the court, U-glass kiosk.

## What the photos show
- **Heights**: +-0.00 is 1.45 m above the street. Window heads 4.1 m apart (5.0, 9.7, 13.8, 17.9, 22.0, 26.05). Parapets 24.6 (front strips), 29.5 (six storeys), 45.9 (ten storeys).
- **Plan** (plan_site.jpg): 151.2 x 86.3 m, OSM is 4.5 m too short. West recess 42.2 x 17.2 m between two arms. Ten storeys only over the middle of the south bar. Court 73.2 x 41.9 m. Passages 20.8 m wide, two storeys high, with pairs of columns. Two ramps 7.3 m wide south of the building. Hall 34 x 27 m on columns up to FIT.
- **West** (6 photos): steel porch 17.7 m deep, 8.8 m wide, eaves 6.5 m, ridge 8.4 m (solved from the summer and the 2017 photo together); platform; flights of 4 + 4 + 2 risers, 13.6 m wide, wide landings between; low granite walls carry on the lines of the steps to both sides with lawn between; roses at the top; clipped balls left and right of the porch; purple-leaved plums with several stems in pairs; square dark litter bins at the ends of the landings; slab path to the south with long grass; name stone of 机械工程系, 4.7 m long, grey with white veins, red letters, facing 学堂路; pines in the north garden, conifers and small trees in the south garden; clipped hedge, pavement, row of 国槐 along the road.
- **North** (4 photos): louvred glass bands over an open dark ground floor, sloping glazing over a light well at the foot of the wall, set-back glass attic with slatted canopy; bicycles in one dense row; kerbed verge with iris and trees; the road is wider than its OSM line tells (kerb 8.5 m south of the centre line); two zebra crossings at the corner. West part: door of iCenter, seven granite steps, steel and glass canopy, ramp with rail.
- **East** (3 photos): stone portal 9 m wide, 10.8 m high, black soffit, green glass, five steps; six-storey middle part, five storeys at the corner; bed with young trees and a hedge; two louvred shafts with pale roofs; bicycles behind a low white fence; asphalt road 4.7 m wide with a zebra before the door; on the FIT side square dark lamp columns 10.5 m apart and dark timber flower boxes; to the south the glass hall with steel frames 2 m apart.
- **Court** (2 photos): deep balcony grid of the ten-storey part, six flush storeys on the other sides, wide railed bands over the passages; skylight boxes 3.3 m wide with dark boards, timber decks between them, slabs beside, lawn with staked young trees; square lamp columns; striped glass kiosk and, later, a grey chiller enclosure; bicycles near the passages. Court floor about 1.2 m above the street.
- **South** (2 photos): passage with bronze letters 车辆与运载学院, fluted stone courses, grey brick floor; ramp shelter with steel trusses and white panels; two rows of planes, parked cars (satellite). No photo of the south front itself.

## What the model had (out/lsk_cmp0_*.jpg) - differences, most visible first
1. Court a plain lawn with two trees; no passages, skylights, decks, kiosk. East side of the court closed by an invented glass infill 9.5 m high.
2. No hall to FIT, no portal on the east side (a small invented block instead), no fence, columns, flower boxes, crossing.
3. West: arms seven storeys instead of six; steps 30 m wide with plain planters; lawn instead of terraces, path, stone, balls, purple trees; poplars instead of 国槐 along the road here.
4. North-east corner: lawn and big trees where the photo has road, crossings and bicycles; no verge, no shafts, no glazing at the foot of the wall.
5. South bar eight storeys over its whole length; no ramps, no plane rows, no cars.
6. iCenter door missing. East front rows and parapets up to 2 m off; building 2.6 m short in the east and 2.4 m in the west.

## Inferred or left out
- Windows of the south front: same grid as the sides that are seen. North front west of the court: bay-wide windows from one painted-over photo (icenter_door_painted.jpg). East wall of the court: same as the west wall.
- Garden courts beside the entrance bridge: published and green on the plan, no photo looks into them; the steps in them are inferred, their planting is plain grass.
- Trees of the 日新路 verge west of x 490, bed of the north side west of the passage: deep shade on the satellite, row carried on.
- Ramp slope, inside of the kiosks, roof plant: plan and satellite only. East door boxes at frame y 33..44 are on the plan but not in any photo: left out.
- The coloured boards, banners and cars seen in single photos of events are left out.
- Steps with rails at the two outer corners of the south passage: only a glass rail going down is seen (south_passage.jpg).
- Baidu street view: the road panoramas here are of September 2013 (building not finished); those of June 2017 stand in the science park and do not show the building. The south front stays without a photo.

## What was done (blender/z_fit.py lsk(), blender/patch_lsk.py), by proving photo
- West (west_forecourt_summer, 清華大學機械工程學院院樓, west_garden_path, west_boulder, west_front_pano, southwest_corner): new massing, porch, flights 4+4+2 with landings, terraces, low walls, path, long grass, roses, balls, purple plums, bins, name stone, plates at the door, name on the south-west arm, hedge and 国槐 8.1 m apart.
- North (清華大學李兆基科技大樓2, ne_corner_2015, icenter_door): road to its real kerb, two crossings, corner, bicycles, shrubs, iris verge, trees, sloping light-well glazing, shafts, attic behind the parapet, iCenter door with wing wall, ramp, canopy.
- East (east_front, east_door): portal, hall over the road with a clear way under it, white fence, crossing, columns, flower boxes, bed.
- Court (court_to_west, court_kiosk_chillers, plan_site): open passages, boards, slabs, grass strips, 36 skylight seats, trees, columns, kiosks, chiller enclosure, bicycles. South (south_passage, plan, satellite): passage with letters, ramps with shelters, planes, parked cars.
