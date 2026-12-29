# bld_center: buildings of the middle and the east strip

Coordinates: world metres (x east, y north, origin 大礼堂). Pictures: `ref/bld_center/…` (short names below; credits in its CREDITS.txt). "sat" = `research/sat.jpg`, read through crop.py.
Marks: **seen** = in a photo or the satellite picture of this campus; **published** = source URL; **measured** = off the satellite picture (±1 m) or off shadows (±10 %); **est.** = scaled from a photo (±15 %); **P2** = published, but read only in a search engine's summary of the page, not on the page itself; **assumed** = guess, no picture.

## 0. Read first
1. **Heights.** `h` in campus.json is a raster value and is wrong for anything new or narrow. Do not use it for: 蒙民伟科技大楼 (28.8, real 45, P2), 电子工程馆 (29, real 11 storeys), 百川楼 (9.7), 文北楼 (8.5, real 6 storeys), 新土木馆 (6.3), 北体育馆 (4.4), 供热中心, 四教, 自强科技楼 and 吕大龙楼 (None). Use the heights below.
   Shadow rule used here: at the photo's hour the sun stands at azimuth about 160°, shadow north component = 2.05 × height (theory for December, 24° sun altitude; checked against 蒙民伟科技大楼 = 45 m (P2), gives 43-47).
2. **Outlines are off the picture.** OSM footprints sit 2-8 m from the roofs seen in the satellite picture (tall buildings lean). Worst: 综合体育馆 (roof is 7 m west and 5-10 m north of the OSM outline), 陈明游泳馆, 北体育馆. Building SIZE is right in OSM; take roof parts from the numbers here, relative to the roof outline.
3. **Grid.** Everything here is turned about 2-3° anticlockwise from east (long axis 1-4°), except 六教 (48° diagonal street).
4. **Mislabelled Commons photo.** `_civil_engineering_building_of_Tsinghua_University_20190709093148_.jpg` ("New civil engineering building", 2019) shows the EAST END of 蒙民伟人文楼. The building site in front of it is 新土木馆. Proof: the round library stands right behind it, and `建造中的清華新土木館.jpg` (2021) shows 新土木馆 still unfinished east of the same facade.
5. **Colour families, so the area reads right:** terracotta red = 新清华学堂 group, 六教; beige-pink stone = 图书馆, 人文楼, 工物馆/刘卿/英士/伟清; pale grey-pink stone = 百川/吕大龙/自强; dark red brick = 蒙民伟科技 outer sides, 供热中心 office; raw grey-beige concrete and render = 焊接馆, 泥沙, 文南, 三教, stands.

Colours: median samples from the photos, then corrected BY EYE to a sunlit neutral value (many walls were photographed in shade or with a warm cast). Treat them as ±10 %; compare with the photo when it matters.

| surface | sRGB |
|---|---|
| terracotta panel 新清华学堂/音乐厅/校史馆 | #B4664A sunlit, #8A4A3A shade |
| terracotta panel 六教 | #A9513E |
| stone 图书馆 | #A98C7C |
| stone 人文楼 (mixed panels) | #B9A596, varied ±8 % per panel |
| timber-orange fins 人文楼 | #B5571C |
| white render 何善衡馆 | #D9D5CC |
| concrete/render 焊接馆 | #A79F8D |
| precast 文南楼 | #C9BFB0, brick #A3604A |
| brick 文北楼 | #AD6450 |
| concrete 泥沙实验室 | #A8A192 |
| roof metal 综合体育馆 | #ADA79E, arches #C9CCCB |
| stone 陈明游泳馆 | #CDBBA5 |
| stone 刘卿/英士/伟清 | #D8C0A8 |
| stone 工物馆 | #D3C6AE |
| stone 百川/吕大龙/自强 | #CFC8CB |
| brick 蒙民伟科技 | #A5563F street sides, white #D6D4CB court sides |
| concrete panel 北体育馆 | #B4B6B5, timber screens #B39A80 |

---
## 1. 新清华学堂 group (terracotta, 2011)
Three buildings round a raised plaza that opens WEST to 学堂路. Published: 李道增 designed it; opened April 2011, in use since April 2012; 2011 seats (https://www.hall.tsinghua.edu.cn/column/cgjs_xqhxt); 音乐厅 491 seats (https://www.hall.tsinghua.edu.cn/column/cdzl_mmwyyt).
Cladding of all three: smooth terracotta panels in level courses about 0.45 m high (est.), thin open joints. **seen**

### 新清华学堂, OSM 158112141, centre (429,-235)
- **Form, seen** (`新清華學堂.jpg`, `New_Tsinghua_Auditorium_2.JPG`, `web_xuetang_front.jpg`): a drum whose wall leans OUT as it rises, then steps in at a smooth crown ring. West half round, east side square to the stage house.
- **Plan, measured:** drum west tip x 396, y -203 to -267 (64 m); roof centre (430,-236). Fly tower roof x 447-469, y -218 to -250, a row of about 11 steel beams over it. East service strip x 469-481 with AC units.
- **Height:** drum about 18.5-20 m above the plaza (campus.json 18.45, est. 19.6); fly tower assumed 26 m.
- **Facade from the bottom, seen, heights est. from the photo:**
  0-4 m: plain wall with groups of 3 tall narrow dark door-windows (each about 0.9 × 3 m) between piers;
  4.5-7 m: ribbon of glass cut by a zigzag of red triangles, points up AND down (about 2 teeth per diamond above);
  7-11.5 m: plain red band, bulging;
  11.5-17 m: row of tall **diamond windows** (about 1.9 m wide × 5 m high), dark green-grey glass, spaced about 5.5-6 m on centre, 17-18 visible from the front; between diamonds the wall folds outward like pleats, so the upper edge is a scallop;
  17-19.5 m: smooth ring, set back about 1 m.
- **Entrance, seen:** faces WEST-NORTH-WEST onto the plaza. Stepped portal of brass/bronze (#A08A4E to #6E5C35), about 20 m wide × 5.5 m high, three nested frames, 3 groups of glazed bronze doors. Lettering **新清華學堂** in gold brush characters, centred on the lintel, about 0.8 m high.
### 校史馆, OSM 226671389, centre (409,-186)
- **sat, measured:** flat pale roof x 368-469, y -177 to -198. Five boxed skylights/plant boxes about 9 × 9 m, centres x 389, 405, 421, 437, 453 at y -187. Height 13-15 m (shadow 12.7, raster 15.5).
- **Seen:** its north side recedes at the left of `North_side_of_Mong_Manwai_Concert_Hall_in_Tsinghua_University.JPG`: terracotta, a long band of dark horizontal louvres on the upper storey, and at the north-west corner a raised entrance under a deep square canopy box on tall piers with a broad outside stair (white-edged parapet, about 25 steps) rising from the road. South side: louvred link seen between 音乐厅 and 学堂 (`新清華學堂.jpg` left edge).
- Three storeys **assumed**. No straight front photo found; lettering not found.
### 蒙民伟音乐厅, OSM 226671400, centre (345,-201)
- **sat:** main hall roof x 332-366, y -193 to -212; lower strips north and south (south one y -213 to -219).
- **Seen, south front** (`蒙民偉音樂廳.jpg`, `Mong_Manwai_…_University.JPG`): flat terracotta wall about 15 m high; near the top a row of 12-13 inverted-trapezoid windows (about 1.6 wide at the top, 2.2 high), and under each a long tapering triangular groove running down about 7 m; at plaza level a row of 6-7 dark door openings behind a glass-railed terrace.
- **West end:** taller block, its wall broken by vertical pleats whose top steps up in 4 teeth; one dark vertical glass slot (5 storeys) between it and the south wall.
- **North wall:** blind terracotta with a scattered grid of small square windows (about 0.5 m; 8 rows, columns about 3 m apart), a dark glass slot and a cable-hung glass canopy over a red door.
- **Lettering:** 蒙民伟音乐厅, vertical, gold (#C9B26A) brush characters at the west end of the south wall, about 0.9 m each.
### Plaza and lanterns
- Wide stair of pink-grey granite from 学堂路 level up to the plaza: about 15-18 risers in two flights, about 2.5-3 m rise (est.). Paving #E0D3BE granite with pink bands (#D9A98F). **seen** (`New_Tsinghua_Auditorium.JPG`)
- A row of **lantern pillars** along the stair: square terracotta shafts (about 1.3 m wide, 6 m high) with a flaring dark-steel cage holding a green glass box (about 2.2 m). Sat shows about five of them in a north-south line at x 338-342, y -222 to -262. **seen**

## 2. Teaching buildings
### 第三教学楼 (三教)
OSM 79701125 (sections 1 and 2, centre (370,-117)) and 79701097 (section 3, centre (347,-73)). Three east-west bars. Rebuilt inside 2021, outside kept (published, https://www.tsinghua.edu.cn/info/1370/87051.htm).
- **sat, measured:** sec. 3 roof x 319-383 (main) + lower east end to 397, y -62 to -81; sec. 2 x 341-399, y -100 to -112; sec. 1 x 341-399, y -127 to -143, joined on the west by a link x 341-351 round an open court. Flat pale roofs, low parapet, AC racks. West of it a low glazed-court building at x 312-335, y -100 to -147.
- **Height:** 14.6 m sec. 3 (shadow), raster 14-15.4. Four storeys at 3.6 m.
- **Seen** (`web_sanjiao_wall.jpg`; right edge of `三教與六教之間松樹.jpg`): beige smooth render/precast panels with thin joints (#CFC2AF); long sides have deep full-height vertical piers with recessed dark windows; end walls blind. **Motto in dark bronze brush characters, two vertical columns, 严谨勤奋 / 求实创新** on the west end wall. East ends show projecting concrete boxes. A relief head of 施滉 is on an outside wall (published, same page).
- Windows: dark frames, pairs of 2-light casements about 2.4 m wide, bays about 3.6 m (interior photos of the same page).
### 第四教学楼 (四教), OSM 79700261, centre (258,-139)
- 5 storeys (floor board shows 1F-5F, **seen** on https://www.tsinghua.edu.cn/info/1181/34167.htm); built in the 1980s, facade kept (published, https://www.tsinghua.edu.cn/info/1368/81772.htm). Height about 18 m (5 × 3.6, est.); raster 13.3 is too low.
- **sat:** main bar x 226-263, y -126 to -142 with AC rack; east block x 263-281, y -134 to -155 stands taller and forward. Glazed link bridge west to 五教 at y -134 to -140, x 206-224; an outdoor corridor with white folding glass panels exists (published photo, same page).
- **Seen, probably this building** (`web_sijiao_square1.jpg`, `…square2.jpg`, behind ginkgo trees from the plaza to the east): tan precast tower of 5 storeys, 2-light dark windows in pairs, projecting horizontal bands, dull red brick panels on the side. Use: render #BDAE9B, brick #A0614C.
### 第五教学楼 (五教), OSM 79701105, centre (193,-124)
- **No photo found.** sat: cluster of 6 pale flat-roofed pavilions with cut corners along a north-south spine at x 183-190: roofs about 17-20 × 12-14 m at (208,-108), (187,-114), (175,-125), (195,-136), (177,-151), (188,-157), and a small lantern box turned 45° at (217,-111). Raster 12 m = 3 storeys.
- **Assumed:** beige render as 四教, 3 storeys at 3.7 m, window strips between piers.
### 第六教学楼 (六教, 裕元楼)
OSM A 79701106 (477,-110); B 83690464 (462,-68); C 79701107 (438,-101); bridges …89879, …89880, …89881. Gift of 裕元集团, opened 2003, over 7000 seats (P2, https://www.tsinghua.edu.cn/info/1966/76622.htm).
- **Plan, sat:** an open diagonal street about 8 m wide runs SW-NE (48°) from (435,-142) to (512,-55). B is a right triangle north of it, C a quarter disc west (curved wall to the west), A the large triangle south-east. A second alley about 6 m wide between B and C.
- **Roofs, measured:** A: courtyard-drum open to the sky, centre (478,-100), inner radius about 9 m, cut by the street; round it a sloping **blue-green glass roof** in a three-quarter ring, outer edge a square corner at x 503, y -128; brown flat roofs beyond; hexagonal block at (508,-125) at the south-east corner. B: V-shaped roof about 12 m wide round a triangular glazed atrium. C: pale flat quarter disc behind a curved parapet wall.
- **Height:** 24 m (raster), 6 storeys at 3.9 m; C about 20 m (est.; raster 16).
- **Seen** (`THU6TB.jpg`, `web_liujiao_bridges.jpg`, `清華六教圓弧.jpg`, `三教與六教之間松樹.jpg`): terracotta panels in level courses 0.6 m high; storey-high ribbon windows on the street side with dark red-brown frames, irregular mullions, and white horizontal sunshade louvres on brackets; **two bridges, each of two storeys, over the street at 3rd-4th floor**, on red columns, same irregular glazing, open gap between them; C's curved west wall with pairs of small square windows on the top floor and larger 2-light windows below, ribbon of glass at one end; drum wall smooth red with square holes in 3 rows.
- B atrium roof is dark glass on white round columns (`清華六教B区的穹顶.jpg`, interior).
- **Lettering seen:** small white "A区" on the blind east wall of A, about 4 m up (`清華大學五彩奇石.jpg`); wood plaque 第六教学楼 with gold characters by the street door of a wing.
- South side of A: six white projecting frames/fins at y -143, x 450-490 every 8 m (sat; probably bicycle or basement canopies, **assumed**).

## 3. 焊接馆, OSM 83805169, centre (507,-214), 100 × 19 m
- 3 storeys, 11.6 m (raster), 12.5 m (shadow). Long axis north-south, **main front EAST** towards 新民路 trees. Flat roof with thin projecting cornice; sat: dark grey felt, few vents.
- **Seen** (`Welding_Building_of_Tsinghua_University.JPG`, `清華大學焊接館.jpg`): grey-beige pebble render; plinth 1 m; flat pilaster strips between bays; one window per bay (about 1.3 × 1.9 m, bay about 3.3 m), old steel or aluminium 3-light, white burglar bars on the ground and 1st floor, AC boxes under many windows, painted downpipes. Centre bay projects slightly with a wide 4-light window on each floor; porch with 2 square columns and a balcony with crossed steel railing above it; 4 granite steps. Brass plates beside the door, no large name letters.
- White-barked poplars (trunks painted white to 1.2 m) stand 3-5 m from the wall.

## 4. 人文社科图书馆 / 凯风楼, OSM 226671429, centre (343,55)
- Mario Botta, project 2008, built 2009-2011; 20 000 m², 16 000 above ground; straight volume with an overturned cone inserted, large skylight, stone cover (published, https://archilovers.com/projects/238959/library-of-the-tsinghua-university.html).
- **Measured:** cone roof is a full circle, diameter **55.6 m**, centre **(340,50)**; round glass skylight diameter 25 m at the same centre, shallow cone with about 16 radial ribs; two faint concentric rings on the grey roof. Straight wing x 311-411, y 65-87, flat dark-grey roof; the cone cuts into its west part; square roof notch with dark opening at (337,81), 20 × 7 m.
- **Height:** wing 17.6 m (shadow), raster 19.6; use 19 m for both, tops flush. Cone base diameter about 47.5 m (est.), so the wall leans out about 14°.
- **Cone facade, seen** (`web_library_botta.jpg`, `Streetview_of_Tsinghua_University_20240707142711_.jpg`): recessed glazed ground floor about 3 m high behind round columns; then brown-pink stone in courses (alternate darker and lighter, about 0.35 m) with **three rows** of deep rectangular openings, each about 2 m wide × 3.3 m high, 3.9 m on centre (about 44 round the circle), rows ONE ABOVE ANOTHER leaning with the wall, dark window set back about 1.2 m; blank parapet band 2.5 m.
- Wing: same stone, large rectangular openings in a regular rhythm (its east end is seen at the right of the 2019 photo named in section 0.4).
- **Ground, seen:** curved grass terraces with stone edges (4-5 steps) fall from the cone's south-west side to the 学堂路 pavement; square garden with cross paths at x 368-411, y 20-62 (sat).
- No name lettering found in photos.
## 5. 蒙民伟人文楼, OSM 80717723, centre (348,-14)
- **Measured roof:** x 313-413, y 3 to -34; the west third bends (corner at (346,3)); grey roof full of plant, a dark open court 14 × 9 m at (396,-13), glass skylight at (363,-12).
- 4 storeys, about 17 m (est.; raster 14.1, shadow 13 over rising ground).
- **West end, seen** (`蒙民偉人文樓.jpg`): the two upper storeys are a stone box that overhangs a tall glazed entrance hall; 7 deep vertical slots with splayed sides, each about 1.6 m clear, 8 m high, with full-height glazing; vertical joints, stone panels in mixed tones about 0.6 × 1.8 m laid upright. Below: curtain wall with **orange timber-coloured fins** (0.8 m wide) and a slanting stone pier. Lettering **蒙民伟人文楼**, gold brush, vertical, at the right (south) corner of the upper box, about 0.8 m each.
- **East end, seen** (`_civil_engineering_…`): sheer stone wall with 8 full-height glass strips, each about 1.3 m, 2.6 m on centre, 4 storeys, wide blank margins; to the south a lower projecting box with sloping frame.
- **South side, seen** (`建造中的清華新土木館.jpg`, dusk): long cantilevered box with close vertical fins, timber-orange recess under it.
- North side (`Streetview…`): same stone, long row of deep slots on the upper floors, orange fins below. A stair ramp rises east between it and the library.
## 6. 新土木馆, OSM 1178099039, centre (435,45), 118 × 55 m
- **No photo of the finished building found.** Under construction 2019-07 (piling) and 2021-03 (structure topped out, green nets): `建造中的清華新土木館.jpg`. That shows a south block as high as 人文楼 and a flat roof with a large rectangular steel-framed skylight.
- **Measured roofs:** hall x 436-469, y 13-91, pale flat metal roof (north 25 m lighter), dark gutters along both sides; west low wing x 420-435, y 5-82; south block x 418-474, y 4 to -26 with a blue glass atrium roof 17 × 11 m at (438,-12).
- Height: hall 16.6 m (shadow). South block 17 m (**assumed** equal to 人文楼, from the 2021 photo).
- **Assumed facade:** same stone as 人文楼 (#B9A596), deep vertical slots 1.3 m glass at 2.6 m on the south block; hall with large vertical glazing strips.
## 7. 何善衡馆 (土木馆), OSM 83799497, centre (492,24), 85 × 31 m
- 4 storeys, 15 m (raster; photo fits). **Main entrance at the south-east corner**, south front to 至善路, east front to the poplar road.
- **Measured roofs:** north block x 480-511, y 22-70; link x 497-511, y -5 to 22; south head x 485-514, y -4 to -14.
- **Seen** (`Ho_Sin_Hang_…102723_.jpg`, `…092846_.jpg`, `清華大學何善衡樓.jpg`): white render upper floors over a red-brick ground floor. South front: 4th-floor box projects with 12 narrow windows separated by white fins; below, projecting white balcony panels stepped back to the left and 2-light dark windows. South-east corner: 2-storey dark window wall (6 × 3 panes) over the entrance, ribbon window on the 4th floor, thin grey concrete canopy round the corner, a full-height red-brick pier at the north side of the corner window. East side: red brick with ivy, strips of windows.
- **Lettering:** 土木馆 dark, vertical, high on the brick pier; 何善衡楼 small, vertical, dark, at door height on the same pier.
- **In front (south), seen:** yellow scholar's rock about 3.2 m high on a black stone base (about 3 × 2 × 0.8 m) in a paved, iron-fenced yard with parked cars and scooters (`清華大學五彩奇石.jpg`), near (495,-32).

## 8. West side of 学堂路 (x 185-300)
### 文南楼 (黄松益楼), OSM 79700258, centre (267,-199), 69 × 24 m
- 4 storeys + a higher stair block, about 15.5 m (raster 14). Main entrance at the EAST end, facing 学堂路. Taller part at the east: x 268-288, y -186 to -210.
- **Seen** (`Wennan_Building_of_Tsinghua_University.jpg`, `清華大學文南樓.jpg`): precast concrete upper floors with slender vertical ribs; 6 bays of about 1.9 m on the entrance bay, each a 2-light dark window 1.5 × 2 m over a panel about 1.2 m; ground floor and one full-height pier of red-brown brick; blank concrete tower with vertical joints right of the pier. AC boxes on the panels.
- **Lettering:** 黄松益楼, gold brush, vertical on the brick pier, 1.5-4 m above ground. Brass plates by the door.
### 文北楼 (松山金炯珠楼), OSM 84727246, centre (203,24)
- **6 storeys above a raised basement, about 22 m** (counted; raster 8.5 is wrong). Tall part probably y 5-22; the north part (y 22-40) is a low wing with a brown pitched or tiled roof (sat).
- **Seen** (`清華大學文北樓.jpg`, `清華大學文北樓西側.jpg`): smooth red brick, almost blind end wall with ONE window bay of three 2-light dark windows per floor at the side; top floor bay is a white balcony with a round-arched white gable (Dutch style); 2nd-floor windows in a white panel over the porch; grey stone frame to the door; terrace of brown stone slabs with 7 steps. West side: open concrete escape stair stacked over 5 floors, white corner strip; low wing of 2-3 storeys in red brick with white panels, big outside stair; willows, stone balustrade and black iron fence to the river road.
- **Lettering:** 松山金炯珠楼 gold vertical left of the door; small dark plaque 文北楼.
### 泥沙实验室, OSM 80341870, centre (246,-61), 127 × 42 m
- **Measured roofs:** hall x 241-271, y -83 to 0, dark flat roof; south end x 241-266, y -87 to -116 lower; west strip x 226-240, y -20 to -92 pale metal; north head y 1-12.
- **Seen** (`Sediment_Laboratory_…JPG`, `清華大學泥沙實驗室.jpg`): east side to 学堂路. North-east head: 3 storeys, about 11 m, concrete panels, horizontal ribbon windows about 9 m long, white corner piers; entrance with a sloped white cantilever canopy (about 9 × 2.5 m), bronze lattice double door, 4 steps. South of it a long 2-storey wing, about 8 m high, with **slanting concrete fins** every 6 m (wider at the top), dark windows set back 1.2 m, thin roof slab projecting over them.
- Brass plates only, no large letters.

## 9. Sports
### 综合体育馆, OSM 83799756, centre (674,64) (roof centre in sat (675,80))
Commons calls it 曹光彪体育馆.
- Published: site 18 300 m², floor area 12 600 m², 113 m north-south × 100 m east-west, silver-grey, "like a rugby ball", built 1999-12 to 2001-04 (https://www.tsinghua.edu.cn/info/2030/78851.htm); **two variable-section concrete arches of 108 m span** carry trusses and an aluminium-alloy roof (https://www.tsinghua.edu.cn/info/2028/78487.htm); design by the university's own 建筑设计研究院 (its head 庄惟敏 presented it in 2001, same page).
- **Measured:** podium/terrace roof x 625-726, y 29-127; elliptical ring wall 81 m (east-west) × 70 m, centre (681,80); arches run EAST-WEST, parallel, centre lines y about 89 and 72 (17.5 m apart), feet at x 620 and 734 beyond the podium edge.
- **Height:** arch crown about 28-29 m (shadow on the track), eaves ring about 14 m, podium about 5 m (est.).
- **Seen** (`web_gym_aerial_south.jpg` best, `清華大學綜合體育館.jpg`, `清華大學曹光彪體育館.jpg`): roof is two half-shells of ribbed grey-beige metal, north and south, falling from the arches to the ring; **between the arches a flat strip of blue-green glazing** crossed by 11 light beams, two bays with X-bracing; dark truss line under each arch. Arches: smooth light-grey boxes about 2.2 m deep at the crown, deeper at the feet.
  Ring: eaves with about 40 projecting concrete brackets round the ellipse, dark ribbon window with railings below, beige panel wall, then storey-high glazing under a thin white steel canopy at the south door.
  South front: two broad granite stairs (about 30 risers) each side of a central tunnel entrance (white slab hood, dark glass doors) up to the podium; glass balustrades; pergola-like louvre canopies at both south corners (sat (632,33), (720,37)).
  North front: seating terrace facing the track, two glass corner boxes, very large black LED screen on a frame at the north-west (`清華大學曹光彪體育館.jpg`), white concrete pergola by the west stand at (612,122).
- Lettering: small dark characters on the hood and gable of the south entrance, not legible.
### 东大操场
- Blue apron (#4A6076 in sat, deep blue-green in the photo), brick-red running track, grass centre (covered with grey sheet in the winter sat). Field x 620-725, y 125-315. **seen** (`清華大學東區操場.jpg`)
- **East stand,** OSM 80716194 (射击馆/维学馆 under it) and 1341534350, measured x 728-752, y 138-317 (180 × 23 m). Faces WEST. Sloping bare-concrete seating of about 14 rows above a white wall 3 m high with small dark openings, vomitories with side walls about every 25 m; 10 orange square panels with white characters: **为祖国健康工作五十年** across the upper rows. Top about 9 m (est.; raster 5.5). Light grey ribbed cover on the back half and 8 masts along it (sat).
- **West stand = 东区体育馆,** OSM 84832395 and 1341534349, measured x 585-612, y 132-309 (178 × 21 m). Its WEST side is a street front (`Gymnasium_of_Tsinghua_University.JPG`): concrete, about 9 m; the centre part (y 203-240) rises to 12.9 m with a flat slab roof on 9 slanting brackets, ribbon window under it, gold letters **为祖国健康工作五十年** along the wall (about 1.1 m high, spread over 35 m), slim vertical windows in groups of 4 below. East side: seating with red seats in the centre box (sat).
- In front of the centre: bronze standing figure on a grey stone base about 2 m high at about (560,221), axis steps, rose beds and clipped hedges. **seen**; identity 马约翰 **assumed**.
### 陈明游泳馆, OSM 79699801, centre (577,410)
- Steel space frame with an aluminium-alloy roof, flowing curves (published for the 跳水馆 of 2001, https://www.tsinghua.edu.cn/info/2028/78487.htm). That 跳水馆 is taken to be this building: **assumed**, the page does not use the name 陈明. Floor area 9700 m² (P2).
- **Measured roof:** barrel arched along x; parts x 531-548, 548-614, 614-630; y 409-460; glass strip 4 m wide at x 581; louvre pergolas at both ends (x 529 and 631). A bowed glass front at (567,406), 32 m wide, below the south eave, car park canopy with bars at x 545-592, y 390-398.
- **Height:** crown about 20.5 m (raster), 24 m from the shadow into a dug-out site; use 21.
- **Seen** (`清華大學陳明游泳館.jpg`, `陳明游泳館.jpg`, `Natatorium_of_Tsinghua_University.JPG`): south front: thin curved roof with a wide overhang of white louvre blades on brackets; below it tall windows divided by white steel posts, each bay with stone infill cut in a **curved (hourglass) shape**; bulging bluish glass wall on a steel space frame in the middle; stone podium.
- **Lettering:** 清华大学陈明游泳馆 (grey-black in 2023, gold in 2019) with THE CHEN MING NATATORIUM OF TSINGHUA UNIVERSITY below, on the beige stone wall at the south-east, letters about 0.5 m; purple sign 游泳馆入口 with an arrow; door at the right. South-west: curved low stone wing with half-round piers and a stepped planter. Ball-clipped box shrubs in front.
### 北体育馆, OSM 1128216279, centre (678,439)
- Published: about 38 000 m², 2 storeys above ground (part 3), 2 below (part 4), opened 2023-04-29, finished end of 2022 (https://www.tsinghua.edu.cn/info/2965/105213.htm; https://www.tsinghua.edu.cn/info/1183/103258.htm).
- **Measured:** east hall roof x 698-792, y 422-467, white metal barrel arched north-south, with louvred strips at both ends, on a grey flat rim; **tent over the outdoor roller rink**: white membrane, 8 ridges to a centre point at (662,431), oval 41 × 52 m, on a round terrace; paved terraces all along the south, y 397-422, with boat-shaped planters at x 750-785.
- **Height:** eave of the east hall about 15 m (shadow), crown 17 m (est.); tent mast about 10 m (est.).
- **Seen** (`web_north_gym_1.jpg`, `web_north_gym_2.jpg`, `web_north_gym_rink.jpg`): light grey concrete panels (about 1.2 × 2.4 m), side walls leaning in; huge thin roof slab with a pale soffit projecting 4-6 m; long side with 10-12 bays between concrete posts, each a dark-framed window with a **box screen of vertical timber-look slats** in 5 panels; one vertical strip of blue glass near the corner. South side: glazed colonnade, white upper band, **grey climbing wall** (folded planes about 11 m wide × 12 m high, coloured holds). Terrace of pale granite with brown timber bench-blocks (truncated pyramids about 3 × 1.5 × 0.5 m).
### 气膜体育馆, OSM 83892658, centre (586,972), 50 × 29 m (sat roof 53 × 32)
- **Seen** (`清華大學氣膜館.jpg`): air-supported dome, cream membrane with broad vertical blue-green stripes, behind a black iron fence and a row of trees on the south side (road y 950). Entrance box at the south-west: timber slats, glass door with white frame, vertical white letters **气膜馆** about 0.8 m; a white-blue 中国电信 shop sign beside it.
- Height about 9-10 m (**assumed** from its span; raster 4.2 is too low). Sat: smooth white pillow with rounded edges.

---
## 10. East strip, south part
### 工物馆, OSM 79699802, centre (778,-56), 85 × 83 m ring
- Older building round a court. **Measured:** south bar y -84 to -100; west bar x 730-750; north bar y -14 to -34; east side in two parts with a gap at y -55; grey flat roofs, many AC units; north-east corner block higher.
- **Main front SOUTH, seen** (`清華大學工程物理館.jpg`): 4 storeys (17.3 m raster) above a high plinth: about 15 rough granite steps, full front width; engaged square piers of beige stone rising through all floors, bay 3.3 m, 3-light dark green-grey windows with small transom, narrow panels between floors, balcony railings on the 3rd; three glazed doors in stone surrounds, black lanterns on the piers. Black vertical plates with gold characters 化学工程系, 工程物理系 on the piers.
### 刘卿楼, 英士楼, 伟清楼 (化工电大楼, in use since 2009)
OSM 662609741 (972,-38); 757329010 (989,-65); 757329011 (1016,-92). P2: 化工电大楼 in use by the end of 2009 (https://www.tsinghua.edu.cn/info/1846/73943.htm).
- **One design, seen** (`清華大學化工電大樓.jpg` best, `…劉卿樓`, `…英士樓`, `…偉清樓`): beige-pink stone frame, square grid: **bay 3.9 m, storey 3.9 m** (est.), stone posts and beams about 0.8 m wide, windows set back 0.4 m; each window dark-framed with 3 lights, one of them a projecting blue-green glass box or fin; some bays are open loggias with two vertical translucent fins and a thin railing. Flat top without cornice. Blind end walls with small square stair windows; one side with a full column of dark ribbon glazing.
- 10 storeys. Heights: 刘卿 40.6, 英士 about 39, 伟清 about 39 (raster 34 for both, count fits 10 floors at 3.9).
- **Measured roofs:** 刘卿 x 932-994, y -31 to -54 (main) and a lower east part to x 1031; 英士 x 975-1012, y -58 to -82, full of plant; 伟清 x 1004-1037, y -87 to -109, 4 white tanks; OSM 1190946803 (949,-72) is a low (about 8 m) hall in the court; raster 28.8 is wrong.
- **Ground:** a frame colonnade 3 storeys high (roof slab with open bays, square posts) closes the court on the west and south (x 943-1000, y -87 to -112): **seen**. Bamboo hedges and brown slat benches on the way to 刘卿楼.
- **Entrances:** double-height recess 2 bays wide with a glass canopy hung from two steel rods. 刘卿 faces SOUTH; 英士 WEST; 伟清 SOUTH.
- **Lettering:** 刘卿楼 and 伟清楼 grey metal seal/clerical style, centred on the beam over the recess (about 0.7 m); **英士楼** gold brush, larger (about 1 m), on the beam left of the entrance, with a small red seal.
### 加速器实验室, OSM 915703015, centre (887,-102), 60 × 51 m
- **No photo found.** sat: west bar x 859-884, y -100 to -115 tan flat roof; octagonal roof 14 m across at (891,-82); east shed x 899-917, y -73 to -115 with bright white folded metal roof (hip and valley lines). Raster 7.3 m.
- **Assumed:** 2 storeys, grey-beige render, small windows, high blind wall on the shed.

## 11. 自强科技楼 group (OSM 2号 1478832598, 3号 1478832600, 5号 1478832601, 吕大龙楼 = 东南楼 1478832599, 百川楼 1211983171, garden canopy 1472764075)
- Published: 吕大龙楼 opened 2024-04-08 (https://www.tsinghua.edu.cn/info/1177/110672.htm); 百川楼 opened 2025-12-20, home of 计算机系 (https://www.tsinghua.edu.cn/info/1177/123402.htm).
- **Layout, measured:** two towers north (2号 x 860-915, y 95-124; 3号 x 920-968, y 98-117), two south (百川 x 865-920, y -3 to 24; 吕大龙 x 924-973, y 7-26), low block 5号 between them on the east (x 912-970, y 35-88) round a glass atrium roof 28 × 11 m at (939,62), garden on the west (x 850-905, y 37-85) with an axis fountain or pool 17 × 6 m at (888,61).
- **Height:** towers 2号 and 3号 **about 52 m** (shadow, two agreeing readings), 14 storeys incl. a double-height top; 吕大龙 and 百川 same (photo shows equal tops). 5号 about 24 m, 5-6 storeys (est. from the photo; it is the lower wing right of the tower).
- **吕大龙楼 and 百川楼, seen** (`web_lvdalong_lou.jpg`, taken from the south-east): pale grey-pink stone; regular grid of upright windows about 1.5 × 2.6 m, bay about 2.7 m, each with a sloped grey sill and side reveal, dark frame; **top row twice as high** (about 6 m) with glass set back; south front about 16-17 windows wide, east side about 6-7; blank corner strip 4 m wide. Between the towers a recessed dark glass link. One-storey stone podium in front with a row of narrow louvred openings and a glazed porch.
- **Lettering:** 吕大龙楼, dark metal, vertical on the blank corner strip at the 5th-7th floor, about 1.6 m each, small Latin line beside it. The entrance side has a black steel canopy on the ground floor (`web_lvdalong_entrance.jpg`).
- 2号 and 3号: no close photo; **assumed** the same facade (their tops are partly visible behind in the photo, same grid). West ends of 2号 and 百川 have a stepped slatted roof x 852-862, 5 fins (sat).
## 12. 供热中心 (修缮校园管理中心), OSM 757477174, centre (1007,94), 93 × 33 m
- **Measured:** boiler hall roof x 992-1022, y 55-122, grey flat roof with 9-10 roof vents in 3 rows; steam plumes at (1023,72) and (1020,100) mark the flues; south part x 995-1025, y 36-55; annex OSM 1060943344 (1009,19): pale metal roof 33 × 16 m.
- Height 14.5 m (raster), office part about 20 m, 5-6 storeys (**est.** from the photo edge).
- **Seen only at the right edge of `web_lvdalong_lou.jpg`:** dark red brick with bands of windows (#8E4A3C, grey bands). Chimneys not seen.
## 13. 电子工程馆 (罗姆楼), OSM 155287911, centre (1002,186)
- Published: 11 storeys above ground, 3 below, 33 000 m², finished April 2011 (https://www.tsinghua.edu.cn/en/info/1245/4501.htm).
- **Measured:** L plan: west wing x 953-1000, y 158-176; north wing x 1004-1022, y 190-230; joined by a round tower at the corner, centre (1008,178), radius 17 m; **blue-green glass dome** 17 m across at (1007,177). Round forecourt with a curved ramp at (1025,163): the entrance is at the SOUTH-EAST.
- Height: 45 m (11 × 4.1, **assumed**); shadow proves at least 32 m.
- **No exterior photo found** (Commons has two interiors only). **Assumed:** beige-grey stone or aluminium panels with ribbon windows, curved glass front at the corner, letters 罗姆楼 over the entrance.
## 14. 蒙民伟科技大楼 (综合科研1号楼), OSM 451335314, centre (976,285)
- Published: 45 450 m²; 北京市建筑设计研究院; finished 2013-06, in use 2014-01 (https://www.tsinghua.edu.cn/info/1363/81005.htm). P2: **45 m high**, 10 storeys above, 3 below (https://www.tsinghua.edu.cn/info/1182/37280.htm and sister pages).
- **Measured:** two parallel slabs, x 948-1021, y 305-327 and y 241-263; roof of each: pale walkway strip on the south half, open steel grid over plant on the north half. Between them a green court and at the east a low curved wing with a round roof garden, 27 m across, centre (1006,287).
- **Seen** (`web_mmw_tech.jpg` from the street, `清華大學蒙民偉科技大樓.jpg`): outer long sides **dark red brick** with narrow upright windows (about 0.9 × 2.2 m, 1.8 m on centre, 10 rows), top floor an open brick frame; the sides to the court **white render grid**, bay about 3 m, dark window + brick-red infill alternating; end walls: brick strip with a column of 10 square **pierced-brick screens**, a full-height glass slot, white wall with horizontal grooves; low red drum (2 storeys) at the entrance; a round glass vestibule at the ground.
- **Lettering:** 蒙民伟科技大楼, white, vertical, on the brick corner pier near the top of one slab.
## 15. 编教中心, 印刷厂, 大五金库
No exterior photos found.
- **编教中心** OSM 451335318 (874,317): 62 × 33 m; sat: L of grey flat roofs, south bar x 850-912, y 298-311, west end x 846-855; raster 12.7 m. **Assumed** 4 storeys, light render or brick, bay 3.6 m, front to the south.
- **印刷厂** OSM 451335315 (875,258): west bar x 849-866, y 236-275; south bar x 867-917, y 236-252; low sheds in the yard; raster 11.6 m. **Assumed** 3 storeys, brick or render, bay 3.6 m.
- **大五金库** OSM 451335317 (865,189): 79 × 25 m, one flat dark-grey roof with a pale strip at the north; raster 13.7 m but in the towers' shadow. **Assumed** a store hall of 2-3 high storeys, blind walls, high windows. Around it 8 sheds (OSM …98789 to …98797), two with bright blue metal roofs (#4A74B4) at (926,214) and (922,149): **seen** in sat.

## 16. East strip, north part (labs)
**No exterior photo of any of these was found; walls are assumed, roofs are seen in sat.**
- **高电压及绝缘技术研究所** OSM 451318334 (845,413): west part x 835-860, y 417-433; tall hall x 844-861, y 388-416; dark flat roof. Shadow 11.7 m (raster 7.5). East of it an open **outdoor test yard** x 892-938, y 400-435: gravel, steel gantries, insulators on stands and a black cage tower 8 × 8 m at (926,410), about 10 m high (est. from its shadow). Assumed: brick or render hall, few windows.
- 1379298802 (877,414): bar 52 × 10 m, 2 storeys (assumed). 1177716108 (909,371): 46 × 19 m, dark flat roof, 10.3 m.
- Two aircraft stand on the ground at (907,393) and (925,393): one white, one dark, about 12 m long: **seen** in sat.
- 1177716099/…100/…101 (983,405): L-shaped complex with a grey-green ridged metal roof, 7.6 m.
- **汽车碰撞实验室** OSM 915703010 (928,458), 100 × 26 m: four boxes in a row, west x 882-908 (12 m, est.), then x 908-933, x 933-955 low, east x 956-982; flat dark roofs, pale strip in front (y 451-457). Raster 9.9 m. Assumed: grey metal or render sheds, roller doors to the south.
- 915703011 (912,491): 76 × 16 m; pale blue metal roof on the west 19 m, felt roof beyond, 8 m.
- **汽车研究所** OSM 83892807 (857,545), 71 × 62 m: three east-west bars at y 565-577, 542-555 and 511-523, joined at the east; dark flat roofs, the south bar with 3 long light skylight ridges; blue canopy at its south. Raster 11.5 m = 3 storeys. Assumed: brick or render, bay 3.6 m.
- **工程力学系** OSM 915703013 (910,574), 32 × 13 m, 10.7 m = 3 storeys; **流体力学实验室** 915703014 (916,548), U plan, 6.7 m = 2 storeys; **化学工程实验楼** 915703012 (914,519), 32 × 13 m, two white ridged roofs, 8.4 m. Assumed: red-brown brick, flat roof, bay 3.3 m.
- 1177716107 (980,539): trapezoid hall x 967-1002, y 512-557, pale roof with 3 roof boxes, 13.7 m.
- East edge: bus park with about 20 dark-red buses at x 1005-1037, y 362-412: **seen** in sat.

## 17. Not found
- Outside photos: 五教, 新土木馆 (finished), 罗姆楼, 自强 2/3/5号, 百川楼 close up, 供热中心, 加速器实验室, 编教中心, 印刷厂, 大五金库, 高电压, 汽车碰撞, 汽车研究所, 力学 labs. Front view of 校史馆 and of 四教.
- Published heights, except 蒙民伟科技大楼 (P2). Architects of 人文楼, 新土木馆, 六教, 吕大龙/自强, 罗姆楼.
- Year of 三教, 五教, 焊接馆, 文南, 文北, 泥沙.
- Lettering of 校史馆, 图书馆, 罗姆楼, 百川楼 and 自强 2/3/5号.
