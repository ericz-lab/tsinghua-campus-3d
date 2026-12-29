# 紫荆园 2F 基本大伙 Basic Meals. Colour of this floor: LEMON YELLOW. Verdict: GOOD (shell shared with the other floors)
Photos: ref/in_zijing_f2/ (8). State since Nov 2021. **Read "Common shell / ceiling / counters / furniture" in in_zijing_f1.md first**; only the differences are here.
Marks: [X] outside model, [C] counted, [E] estimated, [G] inferred.

## Photos
T = https://www.thepaper.cn/newsDetail_forward_15485032 (清华大学, 2021-11-21, all rights reserved)
- 01 T: high tables with yellow and white stools, amber lamps, tray return at the right edge (floor not written in the picture; 2F by colour)
- 02 T: high tables beside a wood-slat screen, full-height glass front; S side near the frontispiece
- 03 T: counters 涮羊肉 and 小铁板, looking along the line. BEST for the counters
- 04 T: white rounded column with the cutlery sign. 05 T: yellow and white units, glass to the escalators, slat screen beyond
- 06, 07 bilibili BV1eb4y1B7Xe (清芬的西瓜, 2021-11), preview frames 480x270, evening: 06 high tables before the curved windows; 07 long aisle to the counters, caption 二楼"基本大伙"
- 08 bilibili BV1xu411W795 (进击的诺诺酱, 2023-06), preview frame: overall view across units and planter to the yellow fascia. BEST for the whole

## Plan and size
- Floor at z 5.0, height 5.0 to the next floor [X]; ribbon of windows z 6.17-9.13, so sill 1.15 and head 4.1 above the floor [X]
- Same hall as 1F: about 54 m E-W inside radius about 27, counters straight along the N side. The front centre (opening 7.3 m, flanks 16.2 m over all) holds the escalators; next to it the zone with slat screen and glass front (02, 05) [E]

## Ceiling
- Exposed, all sprayed white, as 1F; ducts and beams with a dark strip above the counter soffit (07)
- Lamps: white LED bars; dome pendants, amber #BA710B to #E0A020 over the high tables, white ones between; small white cylinders
- Frontispiece zone only: ceiling of light-wood slats (about 0.04 wide, gap 0.06) with flush LED strips, framed in white, at about 3.0 m (02)

## Walls
- N: counter line (below). S and ends: curved ribbon in black frames; round white columns
- Frontispiece zone: full-height black mullioned glass (panes about 1.3 wide, one transom at about 2.1 m), black railing before the glass; view to the dormitories
- Screen of vertical wood slats, floor to ceiling, warm oak #B98348, slats about 0.05 x 0.08, gap 0.05 (02, 05)
- Escalator glass: white frames, frosted logo band 紫荆园 ZIJINGYUAN at about 1.1 m (05)
- Column sign, dark grey on white: "餐具已消毒，请放心使用。 / 请在此按需取用餐具 Please pick up your cutlery here" (04)

## Counters
- Fascia lemon yellow #EDCF37 (lit) with white letters: 涮羊肉 Instant-boiled Mutton, 小铁板 Skillet Stir-Fry, 精品菜 Traditional Stir-fries; hanging sign on 1F lists for 2F 中式炒菜, 特色铁板, 中式主食, 名厨推荐, 水吧
- Black tilted screens, white brick tile, white stone counter with lit tray niches, glass shelf, two grey floor strips parallel to the counter

## Floor and furniture
- Cream polished tiles 0.8 m
- 4-seat units: white tops, seats lemon yellow #EDCF37 and white in pairs, black frame with cone feet; rows N-S of tables with aisles E-W; pitch about 2.1 m along the hall, 1.7 m across (measured on 3F) [E]
- High tables: light wood on black frame, yellow and white bar stools, 3-4 on a side; at the ends of the hall and in the frontispiece zone; round wooden stools at the window
- Planter partition with pothos as on 1F (08)
- Tray return: stainless line under a white box "请把托盘放到这里，谢谢! Please leave your tray here, thank you!" (see 3F photo 05), at the window side

## Way in
From the 1F foyer by the escalator (up only) in the front centre; arrives behind the glass partition, facing N to the counters [E]. No outside door on this floor.

## Not visible in any photo
Both end walls in full, full order of the counters, rear stairs, kitchen side doors except through the counter, column positions (take the 8 m grid of 3F), number of seats

## Model (blender/in_zijing_f2.py, Dec 2026)
Frame: x east, y north, y=0 the glass front between the towers, z=0 the floor of 2F; centre of the round front (0,27.5) = house frame y+27.5. Textures and signs: run the module with a Python that has pillow and no bpy.
Solved from the photos (lens and standpoint fitted by hand, about +-0.3 m):
- 05: f 1200 px of 1024, eye 1.4, at (8.0,20.3), view 25 deg W of S. The glass runs in one line with the columns, three panes of 2.4 between two columns 8 m apart; partition at y 13.0. Far escalator lane rises to the W at 35 deg, foot at x 5.5; near lane rises to the E, foot at x -4.1 (second check; -2.9 before)
- 02: f 950 px of 1080, eye 1.22, at (4.4,7.05), view 42 deg W of S. Slat screen at y 5.5, its free end at x 2.85; ends of the two high tables at x 2.5 and 2.25; the black "railing" at the glass is a narrow shelf with round stools under it
- 03: f 990 px of 1080, eye 1.33, 4.35 m in front of the counter, 8.7 m from its W end, view 39 deg W of N. From the W end: 涮羊肉 2.7, 小铁板 6.2, hood 3.0-4.7, window 0.8-1.9, steel doors 5.8-7.4
- 05, 07, 08: units stand with the long side E-W, lines run N-S towards the counters (3F is turned the other way); every unit is all yellow or all white, colour changes from line to line
Inferred: which columns are fully yellow, column grid origin (0, +-8, +-16, +-24; y 13, 21.4, 29.8), distance of the counter line (y 33.4), counters E of 小铁板 and their order, zoning of units and high tables, planters between the columns at y 21.4, both N corners (plain walls with double doors), landing of the lower flight, tower walls, place of the tray return (E end) and of the hanging signs. Escalator risers are 0.25 so that a walker cannot leave upwards. Covid table screens left out (gone in the 2024 pictures).

### Second check (another modeller, Dec 2026)
Found in the photos and corrected:
- 05: a SECOND glass wall stands S of the escalators, white posts 2.8 m apart (x 7.2, 4.4, 1.6), y about 7.7 (+-0.3), same frosted band, its logos seen from behind. The frosted band is about 0.17 m high, centre 1.26. Ceiling of the escalator hall at about 3.25, its opening reaches both glass walls. Near truss 1.7 m wide and further W than first built
- 1F photo 03: the round columns stand AT the window wall and the shelf runs past them; they had stood 0.6 m out in the aisle (now centre r 28.5, diameter 0.62)
- 02: the hind legs of the bar stools run up into the sides of the back; dormitory outside the front glass; 03: panel joints of the fascia lie between the names, tray niches without a lamp strip, wall tile almost without visible joints, duct over the cupboards at the W end
- 08: view 绿植 stands in a comparable place (planter with a ZIJING column at its end, yellow and white units, fascia behind); not fitted, the frame is too blurred
Inferred: posts of the second glass wall W of x 1.6 and the open doorway in it (x -1.2..1.6); the dormitory is a generic facade at about 1:2.2 scale, 6 m outside the glass (real one is across the road), its storeys, balconies and windows are not copied from a survey
Weak: curved windows still show a plain bright sky (1F photo 03 shows trees and houses there); fascia letters in Yuanti Bold and Arial Rounded, near but not the canteen's face; lemon yellow turns paler where the spots hit it (AgX); steel doors, cupboards and hood look flatter than the reflecting steel in 03; floor reflects less than in 02
