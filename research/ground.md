# Ground surfaces 地面铺装 (topic "ground")

World frame: x east, y north, metres, origin 大礼堂. Pictures: `ref/ground/` unless another folder is given (credits in each folder's CREDITS.txt).
**Size of evidence.** Most street photos are from Aug 2015, some from 2019-2024. The satellite picture `research/sat.jpg` is a winter shot; it already shows the new 西大操场 surface (reopened 17 Oct 2025), so it is probably winter 2025-26 (inferred).
Tags: **seen** = in a picture of this campus; **published** = source URL; **assumed** = my guess. "est." = size estimated by eye or by perspective, ±20 % unless stated.
Hex values are medians or eye-corrected values under daylight. They are albedo targets, not measured reflectance.

## 0. Correct these in the current model first
1. The sundial stands on its own pale stone-slab tongue that projects north INTO the lawn. Grass touches the slab on its north, east and (almost certainly) west sides. No bench is in any of the frames that show it.
2. South of the lawn there is no road edge or hedge: there is a pale paved yard about 16 m deep with big trees standing in it, then the grove and the avenue to 二校门.
3. 学堂路 at 清华学堂's latitude and north of it is pale CEMENT CONCRETE in big slabs (2024), not black asphalt. OSM's `asphalt` tag is wrong there.
4. 二校门 forecourt is plain dark asphalt with a yellow painted lattice, not stone paving.
5. The canal beside 二校门 lost its stone walls in 2022 and is now a shallow stream with grass banks and rockery. All photos before 2022 are out of date there.
6. 西大操场 is blue/purple with turf, 紫荆操场 is a RED RECTANGULAR track, 东大操场 is red with a blue apron.

## 1. South edge of the 大礼堂 lawn (close study)
Sources: `ref/aud30.jpg` (= `ref/ground/雨后的清华大礼堂和日晷.jpg`, 2006, the only frame that shows the slab clearly), satellite, `2021年清華日晷的雪景.jpg`, `2021年清華日晷霧景.jpg`, `Lawn_of_Tsinghua_University_20240707113406_.jpg` (taken near the south edge, 2024), OSM ways 1378022596, 83980122, 83789644.
`ref/aud25.jpg` is NOT the south edge: it is a wet asphalt yard with bicycles, seen towards the hall from another side. `ref/aud19.jpg` is taken from inside the lawn (no edge visible).

**Orientation.** The quad is turned: going south its axis drifts east about 0.08 m per metre (4.5°). Axis runs from the portico (2.6, -21) to about (15, -180). All edges, slab joints and the sundial follow this turn (seen, satellite).

**Lawn polygon** (seen, satellite, ±1 m; tree crowns hide parts of the long sides):
`(-22.8,-57.5) (25.5,-55.0) (31,-100) (37.5,-150) (41.5,-179.8) (38,-182.5) (18.7,-185.5) (-3.2,-186.0) (-11.5,-184.3) (-18,-129)`
So it is ~48 m wide at the north, ~53 m at the south, ~127 m long, and ends at y = -184 (west) to -180 (east). The south edge is straight and perpendicular to the axis.

**Sundial 日晷 position** (seen, satellite: a white spot with a hard 4 m shadow to the NNW): centre **(12.6, -184.9)**, ±0.5 m; about 2-3 m west of the axis. It is about 1 m NORTH of the plaza line, i.e. inside the lawn's outline.
Size by perspective in aud30 (camera height ~1.0 m solved from the 0.6 m tile module): plinth ~1.0 x 1.0 m, total height ~2.0 m (±0.25), centre 1.5 m from the slab's north edge. Satellite shadow gives ~2.2 m. No published size found.

**The slab ("tongue")** (seen in aud30, 2006; sizes est.):
- Pale warm-grey stone or stone-like square slabs **0.60 x 0.60 m**, stack bond, joints aligned with the hall axis. Joints are tight (3-5 mm), slightly darker than the stone.
- One border strip **0.14 m wide**, same stone, cut in ~0.6 m lengths, along the edge. It lies flush: no raised kerb. The grass blades stand 3-5 cm above it and lean over the edge.
- Width: sundial centre to east edge 2.6 m, so about **5.1-5.2 m** in total (8 tiles + 2 borders) if symmetric. The west edge is just out of the frame, so symmetry is **assumed**.
- North edge ~1.5 m north of the sundial centre = y ≈ **-183.4**. The east edge runs south at least 2.2 m with grass outside it, until the photo ends.
- Suggested polygon before the 4.5° turn: x 10.0..15.2, y -183.4..-186.0, joined to the plaza on its south side. The joint to the plaza itself is **not seen**.
- Colours: sunlit `#d9d3bf`, weathered `#c4bda9`, shaded `#a39d8e`, joint `#8d8778`. Light dust, a few hairline stains, no moss. Sundial stone `#b9ae98` with darker weathering `#8c8271`.
- The current slab may have been relaid since 2006; no newer picture of its top was found.

**Behind it, to the south** (seen, satellite + OSM polygon):
- OSM pedestrian area 1378022596: `(-3.2,-186.5) (-2.8,-192.8) (-2.2,-202.6) (45.4,-199.5) (48.1,-195.9) (49.9,-193.7) (50.1,-183.7) (45.8,-181.3) (44.7,-180.7) (38,-183) (18.7,-185.5)`. Satellite shows the same pale paving continuing west to about x = -12, y -185..-193, where it meets the shaded lane.
- Even pale beige-grey surface, `#c9c0ad` in sun, ~`#b8b09e` mean. Unit size cannot be read from the satellite; use the same 0.6 m slab or grey 200x100 paver (**assumed**).
- Large bare trees stand IN the paving: at least 6-8 long trunk shadows between x 0 and 38, y -187..-200, with low evergreens behind y -192. Give them square pits (see §6).
- South of y -200 is a dense grove (evergreen + deciduous) over bare earth and litter. The avenue (OSM 83789644) leaves it at (-3.9,-192.9), passes (-1.5,-246.7) and reaches 二校门 at (0.2,-281.8).
- `gate17.jpg` (in ref/) looks north through 二校门: the avenue is a flat pale-grey paved lane between big tree trunks with the hall at its end.
- The east lane (quad's east road) passes the SE corner at (46,-181) and turns to (58.6,-209).

**North edge** (seen, satellite): straight at y -55..-57.5 against the hall square. **West edge** (seen, `ref/aud11.jpg`): lamp posts stand in the grass just inside a kerb; see §4.

## 2. Surface catalogue (codes used by the table in §9)
| code | what | module and pattern | colours | evidence |
|---|---|---|---|---|
| ASPH_MAIN | main-road asphalt, fairly new, fine grain | - | dry `#6b6a69`, worn wheel paths `#7d7a76`, wet `#35363a` | seen `East_Main_Street…`, `Main_Street…`, `Street_in_front_of_former_gate…` |
| ASPH_OLD | old lane asphalt, greyed and dusty, cracks, square patches | cracks every 3-6 m | `#8f897f`, patches `#5b5a58`, dust at edges `#b0a690` | seen `Dormitory_area…_3.JPG`, `ref/aud25.jpg` |
| CONC_ROAD | cement slabs | see §3 | `#c4beb4`, joints `#6f6a62`, tyre-dark `#a8a298` | seen `Streetview_of_Tsinghua_University.jpg` |
| PAVER_GREY | grey concrete / permeable brick 透水砖 | 200x100 or ~300x150 (est.), running bond | `#9a978f`, `#86857c`, light `#b1ada3` | seen `Dormitory_area…_5.JPG`, `ref/seats/g19_qingtong_granite.jpg`, `th_river2.jpg` |
| PAVER_BROWN | older grey-brown brick under trees, damp, mixed red units | 200x100, rows + herringbone patches | `#8a7f74`, `#7a6d62`, red `#94685a` | seen `Rest_area…JPG`, `ref/lib15.jpg` |
| PAVER_REDBAND | red-brown brick panels in a pale granite grid | brick 200x100 basket weave; bands 0.3-0.4 m, panel ~1.5-1.8 m | brick `#8f6156`, wet `#5e4038`, band `#c3bbae` | seen `Main_gate…inner_side.jpg`, `View_near_west_gate…JPG` |
| GRANITE_AXIS | 主楼 square and axis | see §5 | `#cfc1ab`, bands `#7b7770` | seen `清華大學主樓前廣場.jpg` |
| GRANITE_XQT | 新清华学堂 square | see §5 | `#cfc0a9`, pink `#c99f88` | seen `New_Tsinghua_Xuetang_20190709092306_.jpg` |
| GRANITE_PINK | 莲桥 deck and approach | ~0.9 x 0.45 m (est.), rough, running bond | `#b9a08c`, `#a68d7b` | seen `清華大學蓮橋.jpg` |
| GRANITE_STEP | steps, kerbs, seat walls | - | `#a9a7a2`, speckle `#6f6e6c` | seen `ref/seats/g19_qingtong_granite.jpg`, `ref/lib01.jpg` |
| SLATE_PATH | bluestone / rock-slab garden path 青石板 | random slabs 0.4-1.2 m between rocks | `#8e948f`, `#a9a69a`, rust `#b08a5c` | seen + published `th_river4.jpg` |
| CRAZY_PAVE | dark irregular slate, wide pale mortar | stones 0.2-0.5 m, joint 20-40 mm | stone `#3f4a50`, mortar `#a89f8e` | seen `ref/seats/news19_shijilin_bench.jpg` (世纪林) |
| RESIN_BEIGE | bound fine-gravel path 主楼 east garden | seamless | `#c6b294` | seen `ref/seats/g19_mainE_wave.jpg` |
| GRAVEL_GREY | loose grey gravel round seats, 主楼 west garden | 10-30 mm stones | `#8f9496`, light `#b9bcbb` | seen `ref/seats/g19_mainW_curved.jpg` |
| GREY_BRICK_OLD | 工字厅 court: old large grey slabs / 青砖 | slabs ~0.4-0.8 m, worn, uneven | `#8d8a80`, `#76746c` | seen `工字廳正門.jpg` |
| LAWN | main lawns | see §7 | `#56791f`-`#6c8132` | seen |
| GROUND_WOOD | earth and litter under trees | - | earth `#9a8464`, dry `#b7a17c`, litter `#7c6244` | seen `ref/seats/g19_river2_tree_ring.jpg`, satellite |
| TURF_ART | artificial turf, mown-stripe look, 4-5 m stripes | - | `#3f7a3c` / `#4f8d47` | seen `Playground…jpg`, `th_westfield2.jpg` |

雨花石 pebble mosaics: **not found** in any picture. Do not add them without evidence.

## 3. Roads
**清华路 (E-W main road)** - seen `Street_in_front_of_former_gate…JPG` (-6,-322, 2015), `ref/gate00.jpg`, `2019年清華路與校河橋秋景.jpg`.
- ASPH_MAIN, one lane each way, ~9-10 m wide at 二校门 (est.). Yellow `#c98a2e` dashed centre line, ~4 m dash / 4-6 m gap, 0.12-0.15 m wide. White barrier 京式护栏 and yellow-black rubber cones along the middle in front of 二校门.
- Wide zebra crossing at 二校门 (`gate00.jpg`): white bars, ~0.45 m bar / 0.6 m gap, ~4 m long (est.).
- North kerb by the bridge ~0.15 m, grey-brown concrete stones ~0.5-0.75 m long. South/north path has ginkgos whose trunks are lime-washed white to ~1.2 m.
- 2022: the pavers round the ginkgos on the river side were removed; trunks now stand in a planted strip between road and path (published https://www.tsinghua.edu.cn/info/1660/98477.htm; seen `th_river2.jpg`).

**学堂路 (N-S main road, x 280-340)**
- Near (287, 10), 2024: CONC_ROAD. ~7-8 m wide, a longitudinal joint in the middle, cross joints about every 5 m, tar-less cracked joints 10-20 mm wide with dark dirt, small corner breaks. No lane markings. Kerb: tall pale granite, face ~0.25-0.30 m, stones ~1 m; painted yellow `#e8a317` for ~1-2 m at openings. Slotted iron gully at the kerb (0.7 x 0.4 m). Then clipped hedge 0.6-0.7 m high, 1.2 m deep, poplars behind it (seen `Streetview_of_Tsinghua_University.jpg`).
- Same area, crossing apron: 4 rectangular slotted drain grates in a row on the concrete (seen `Streetview_of_Tsinghua_University_20240707142711_.jpg`; this photo carries the same GPS tag, so its exact place is uncertain).
- Pale road without markings under plane trees, brick-faced low kerb, bare earth either side: `清華學堂路春夏之交.jpg` (seen).
- North of 至善路, about (260,300), 2015: asphalt, yellow dashed centre line, white solid edge lines, low kerbs, planted strips of broad-leaf groundcover (seen `West_Main_Street…_2.JPG`). Whether it is still asphalt now: not known. The change point is unknown; use y ≈ 270 (**assumed**).

**新民路 (x 495-540)** - seen `Main_Street…JPG` (495,348), `2019年清華新民路坡道秋景.jpg`.
- ASPH_MAIN ~7-8 m; yellow dashed centre line; white solid edge lines 0.3 m from the kerb; inverted-triangle yield marks; double white dashed give-way lines; zebra crossing.
- **Speed hump 减速带**: rubber/cast segments across each lane just before the crossing, black with yellow blocks alternating ~0.25 m, ~0.35 m deep, ~4-5 cm high, stops short of the centre line (seen `Main_Street…JPG`).
- Pavements 2-2.5 m, grey-beige brick with a yellow **tactile strip** ~0.3 m wide in the middle, `#b79a52` faded (seen `Main_Street…JPG`, both sides). Kerb ~0.15-0.18 m high, grey concrete.

**至善路 (E-W, y 220-340)** - asphalt, seen near (399,456)/(518,…): `East_Main_Street…JPG` shows fresh black asphalt, yellow dashed centre line, white edge line 0.12 m, kerb 0.15 m high x ~0.12 m top in ~0.5-0.6 m stones, pavement of grey-brown 200x100 bricks in straight rows, square tree pits. `ref/seats/news19_zhishan_road.jpg`: grey asphalt, two-step kerb, paved ledge with planting against the red-brick wall.
(The GPS tag of `East_Main_Street…JPG` is (399,456), north of 至善路; treat the road's name as uncertain.)

**明德路 cycle track** (published https://www.tsinghua.edu.cn/info/1182/44522.htm, 2016): from near the art museum north to the 东北门, ~1 km, 4-5 m wide, two-way. Yellow dashed centre line; WEST half painted BLUE with arrows south, EAST half painted RED with arrows north; white bicycle symbols; silver steel bollards at intervals. By the tennis courts it bends west round a kept pine grove. No picture found; colours **assumed** `#3f6f9e` / `#a4483d`, worn. OSM segments tagged in the table are my best match, not confirmed. On the satellite no strong red/blue line is visible there, so it is probably faded: keep saturation low.

**二校门 forecourt** (0,-305): dark asphalt continuous with the road; painted yellow-orange lattice (no-stopping box) of 0.15 m lines at 45°, cells ~1.5-2 m (seen `ref/gate03.jpg`, `ref/gate00.jpg`). White stone flower urns stand on it. Behind the gate, north side: smooth pale paving, low granite-topped planter walls ~0.45 m round the big trees (seen `二校門內側雪景.jpg`).

**Parking bays**: white lines, ~2.5 x 5 m, on old asphalt at (62..68, -205..-215) by 旧水利馆 (seen, satellite). Bays are also seen as car rows at 学堂路/至善路 car park (560-600, 340-370).

**Manholes and gullies** (seen in many frames): round cast-iron covers 0.7 m, dark brown-grey `#4c4843`, in roads and in pavers (`Dormitory_area…_3.JPG`, `…_5.JPG`); one red-painted fire cover `#a03a35` in dormitory paving (`…_5.JPG`). Use 1 cover per 25-40 m of road, off centre (**assumed** density). A round cover also lies in the axis lawn (`Lawn…20240707143852_.jpg`).

## 4. Kerbs and lawn edging
| place | kerb | evidence |
|---|---|---|
| 学堂路 | granite, 0.25-0.30 m face, ~1 m stones, `#b9b5ac`, yellow ends | seen 2024 |
| asphalt main roads | concrete, 0.15 m face, 0.12 m top, 0.5-0.75 m stones, `#a39c8f` | seen 2015 |
| 大礼堂 lawn west side | narrow edging stone ~0.10-0.12 m wide, reddish-brown concrete `#8c6f60` to grey, 3-6 cm above the grass; a line of green bins and lamps at it; outside it a strip of red-brown 200x100 bricks laid lengthwise, dirty, gaps with soil | seen `ref/aud11.jpg` |
| 大礼堂 lawn sundial slab | flush 0.14 m strip | seen `ref/aud30.jpg` |
| 主楼 axis paths | dark grey granite strip ~0.25-0.3 m, flush | seen `清華主樓前旱噴泉.jpg` |
| river path 2022 | white concrete/stone edging 0.10 m wide, 2-5 cm up | seen `th_river2.jpg` |
| dormitory planters | rubble-stone wall 0.4-0.6 m with pale mortar, flat cap | seen `Street_in…JPG`, `Dormitory_area…_3.JPG` |

## 5. Squares
**大礼堂 square**: x -37..28, y -34..-57 at the axis (turned 4.5°); walkway to the portico x -5..9, y -22..-34. Even mid-grey, slightly rougher than the walkway, no pattern visible: `#afad98` on satellite. In June light use `#a5a196`. Material reads as asphalt or fine-joint grey paver: **not resolved**. The strip in front of the steps is a lighter beige stone `#cbbfa6` (seen, satellite). Bicycles and people cross it, no markings seen.

**主楼 square and central axis** (seen: satellite + `清華大學主樓前廣場.jpg`, `清華主樓前旱噴泉.jpg`, `Lawn_in_front_of_main_building…JPG`, `Lawn…20240707143852_.jpg`; ±2 m):
| zone | x | y | surface |
|---|---|---|---|
| front square | 655..735 | -240..-297 | GRANITE_AXIS, large square grid of darker lines ~4-5 m |
| semicircle apron | centre (690,-298), r 17 | to -316 | GRANITE_AXIS: 0.6 x 0.6 m tiles; dark grey concentric band 0.2 m and radial dark bars 0.3 m every ~2.5 m |
| twin paths | 679..685 and 699..705 | -300..-355 | pale granite 0.6 x 0.6 (est.), spreading southward |
| middle lawn | 685..699 | -316..-355 | LAWN |
| side lawns | 628..678, 705..760 | -300..-355 | LAWN, quarter-ellipse outline |
| pine grove | 678..708 | -362..-415 | GROUND_WOOD + hedges |
| cross band | 672..716 | -417..-428 | pale paving |
| lawn A | 685..707 | -430..-508 | LAWN |
| fountain court | 680..714 | -510..-553 | pale granite; black basin 692..706, -529..-544, ~0.4 m high rim |
| cross bands | 680..716 | -508..-515, -553..-563 | pale paving |
| lawn B | 688..711 | -563..-674 | LAWN |
- Path to the fountain: ~4 m; from outside in: dark granite strip 0.25 m, pale granite tiles ~0.6-0.7 m x 2 columns, centre field ~1.4 m wide with alternating cross bars: red-brown brick (3-4 courses) and dark stone, 0.3-0.5 m each, separated by pale stone. Pale `#cdbda6`, brick `#7d5140`, dark `#4c4a49` (seen `清華主樓前旱噴泉.jpg`).
- Lawn edges carry block hedges 0.5-0.6 m high in cubes with gaps, green and dark red (seen `View_near_main_building…JPG`).

**新清华学堂 square** (x 325..400, y -270..-300, est.): warm granite, mixed tones laid at random: cream `#d8c8b0`, beige `#cbb99f`, grey-beige `#b8ac9a`; bands of pink-red granite `#c99f88` ~1.2 m wide crossing at right angles, spacing ~8-10 m. Tiles ~1.2 x 0.6 m (est.). Fine joints, clean (seen, 2019).

**综合体育馆** front: pale granite terraces round the oval, `#d5cbb8` (seen, satellite only; no ground photo). **北体育馆/东操 west front**: strip of concrete slabs between road and rose beds, then a central stone path ~1.5 m (seen `Gymnasium…JPG`, `東操.jpg`).

**图书馆 forecourt** (old library, about (-20..0, 60..135)): dark grey-brown 200x100 pavers in running bond, `#77706a`, white painted bicycle symbol and white parking lines, yellow lines at the steps; bicycles along the wall (seen `ref/lib15.jpg`, `ref/lib14.jpg`). Path to the court x -26..-16, y 70..145 is pale beige-pink in the satellite.

**紫荆 C楼 front**: asphalt road `#8d867c`, a ~1.5 m strip of broken grey pavers with grass in the joints, then the red track; low clipped hedge blocks (seen `清華大學C樓.jpg`).

**青桐林广场** (along 学堂路; road-side grove plaza): long straight walk of pale grey brick pavers in running bond with flush pale stone strips ~0.3 m; tree pits with grass, flush stone frame, black lamp posts in a row (seen `ref/seats/news19_qingtong_plaza.jpg`, plan `news19_qingtong_plan.jpg`). ~2600 m² of paths and plaza (published, tsinghua.edu.cn 三处校园景观提升 info/1177/22268). Position: see `research/seats.md` if present.

**主校门 (南门) inside** (734,-740): pavement PAVER_REDBAND, white hoop fence, grey asphalt road (seen, 2015). **西门 inside** (-747,-415): red brick basket weave with pale bands, 1.0-1.2 m panels (seen, 2015). **东门**: nothing found.

**Dormitory yards (north and south)**: concrete lanes with cracks and a manhole, rubble kerb walls (`Dormitory_area…_3.JPG`); around the newer blocks grey-green pavers in running bond, two tones, with a flush white stone line and square pits (`Dormitory_area…_5.JPG`). Dormitories 1-4 yard: sealed grey concrete with granite seat walls (`ref/seats/g19_dorm1-4_long_L.jpg`).

**紫荆 student area plaza near (233,643) / 休闲长廊 (235,233)**: PAVER_BROWN under trees with stains (seen `Rest_area…JPG`).

## 6. Tree pits, strips, bare earth
- Pavement tree pits: 1.0-1.2 m square, edged by one row of brick or a flush 0.1 m stone, earth 2-4 cm below, trodden, few weeds, litter (seen `East_Main_Street…JPG`, `Rest_area…JPG`).
- Large trees by the river: ring seat of granite, inside bare brown earth `#9c8666` (seen `ref/seats/g19_river2_tree_ring.jpg`).
- Under pines and groves almost no grass: trodden earth and brown needles. Satellite shows ochre to brown in all groves. In June add sparse ground cover, 30-40 % (**assumed**).
- Pavers under trees: dark damp patches, leaf litter along kerbs; joints green-brown (seen `Rest_area…JPG`).

## 7. Lawn quality (June)
大礼堂 lawn: dense, even, 4-6 cm, no mowing stripes; yellow-green `#6c8132` in overcast, `#5a7d22` in sun, slightly patchy with thin spots near the edges and under lamps (seen `Lawn_in_front_of_grand_hall…JPG`, `ref/aud11.jpg`, `Lawn…20240707113406_.jpg`). Known worn places (seen as pale patches on the winter satellite): (0,-157) 7 m, (15,-65) 9x18 m, (8,-95) 6 m, (18,-177) 14x10 m just NE of the sundial, i.e. where people stand; use as light thinning only in June. A few branches and leaves lie on it.
主楼 axis lawns: darker and shorter, `#517120` (seen 2024), one manhole and a brown patch.

## 8. Sports grounds (satellite extents ±2 m)
| ground | extent x / y | surface |
|---|---|---|
| 西大操场 | turf x -213..-142, y ≤ 203; oval outside it | 2024: lanes royal blue `#2c4a86`, ends light blue `#6b91a8`, turf green. **Renewed autumn 2025** (Nike, 264 000 recycled pairs, published https://www.tsinghua.edu.cn/info/1177/121927.htm): lanes violet-blue `#5358a6` (~6 lanes, white lines), north D filled with big curved shapes in violet `#6f78b8`, slate blue `#7b90b7`, mint `#bfe0d6`, salmon `#e9b4ac`; NW corner pad mint; striped turf (seen, satellite; blue edge also in `th_westfield2.jpg`) |
| 东大操场 | outer red x 614..721, y 148..298, infield x 631..706, y 168..280 | brick-red track `#8e4a38` with white lines and yellow stagger marks; field-event areas red; surrounding apron slate-blue `#5f7391` x 600..728, y 132..318; infield natural grass, dry-ish `#777047` in July 2021. The white sheet in the satellite is a winter cover: do not model it |
| 紫荆操场 | turf x 388..470, y 619..767; red out to x 478, y 605..787 | striped artificial turf; **rectangular** red surface with rounded-line lanes, 475 m outer lap (published https://news.ifeng.com/c/7faRUnVrz0p); `#96513f` worn, wet patches (seen) |
| 紫荆篮球场 | x 508..563, y 626..694 | 6 courts 2x3: play area navy `#2f4f96`, surround light blue `#6fa9d3`, keys light blue, white lines; pink pad `#f0968f` x 566..582, y 673..694 |
| 紫荆网球场 | x 503..630, y 715..797 | 14 courts in 2 rows: olive-green surround `#8f9670`, grey-blue courts `#7f8792`, dark fences |
| 紫荆 small football | x 641..680, y 716..782 | dark turf `#3a6b36`, white lines |
| 东操 west courts | x 560..581, y 127..320 | faded pink-violet `#d9a5cc` courts, lilac bands `#a78bb5` |
| courts N of 东操 | x 617..716, y 338..373 | green `#3f7d5a` with red ends `#c4513f` |
| 东棒垒球场 | x 765..818, y 265..325 | green turf, clay-red infield `#b5563f`; south of it x 768..820, y 190..265 bare tan sand `#c2a176` |
| hard court | x 772..822, y 140..175 | grey, red-brown margins (OSM calls it 沙滩排球场; satellite shows grey hard surface) |
| 东 tennis | x 773..812, y 50..120 | 6+ courts blue `#4a66a8` on pale cyan `#8fc0cf` |
| 新民路 court | x 542..576, y 15..93 | dark navy `#363f6e`, orange circles and keys `#c0674f` at the south end |

## 9. Canal 校河, ponds, bridges
- **South branch by 二校门, x ~ -10..200, y -325..-335** (published: 230 m from 二校门 to 问询处, finished summer 2022, https://www.tsinghua.edu.cn/info/1660/104767.htm). Flood flow now runs in a buried culvert. Above it a curving stream, water ~0.5 m deep (design section `th_river6.jpg`), width ~3-8 m (est.). North bank: lawn slope ~1:4, groups of white-grey boulders 0.4-1.5 m `#b9b4aa`, yellow iris, reeds, cattail; path ~2 m of pale grey pavers `#cfcac0` with a white edging; benches along the road side. South bank: steep wooded hill held by yellow-grey boulders, stepping path of rock slabs. No railing on this stretch (`th_river1..5,7.jpg`, seen).
- **Bridge at 二校门**: flat single span, pale concrete, low solid parapet with granite-like cap (seen `th_river3.jpg` 2023, `Bridge_in_front…JPG` 2015).
- **Older canal, west and south of there (2015 state)**: vertical random-rubble walls `#8c8478` with pale mortar, ~2.5-3 m above water; parapet 0.4-0.5 m wide with pebble-dash (水刷石/exposed aggregate) top `#8d7e77` (seen `Bridge_in_front…JPG`).
- **清华路 bridge railing**: cream-yellow stone/concrete balustrade ~1.0 m, square posts, two slots per panel, `#c9ae7a` in evening light, neutral ~`#c8bfa8` (seen `2019年清華路與校河橋秋景.jpg`).
- **North branch near (177,254)**: vertical walls completely covered in creeper, ~3 m, narrow concrete ledge at water level, willows on both banks, dark green water `#3d4a33` (seen `River_in_Tsinghua_University_3.JPG`).
- **Confluence (170,58)**: plain grey concrete walls `#8a857c` ~4 m high, 10-12 m apart, low weir, rubble in the bed, footbridge (seen `清華校河匯流.jpg`, winter). Bed is tan silt, clear shallow water in winter (`清澈見底的清華校河.jpg`).
- **荷塘 (荷花池)**: natural edge with irregular yellow-white boulders 0.5-2 m, `#b5a88c`, grass or reeds behind, willows; water olive `#4e5b34` with floating pads; west arm is seen iced or drained in winter (seen `清華大學荷塘.jpg`, satellite). Shore path: pale pavers/slabs along the north shore y -100..-125 (satellite; OSM paving_stones).
- **水木清华**: low rockery edge of flat grey stones 0.2-0.6 m high all round, terrace of 工字厅 in grey stone with white balustrade and steps into the water (seen `水木清華與工字廳.jpg`).
- **莲桥 (-309,-245)**: white marble railing: square posts 0.2 x 0.2 x ~1.2 m, panels ~1.5 m with cloud openings, red characters; deck pinkish granite (seen). **望桥 (-478,-271)**: same type **assumed**.

## 10. Machine-readable mapping
Full table for 1060 OSM ways: **`ref/ground/ways_surface.json`** = `{way_id: {surface, basis, name, c:[x,y]}}`, made by `ref/ground/make_surface_table.py` (edit rules there and rerun). `basis`: seen 46, published 4, osm 53, **assumed 957** (rule by road class). Court codes: extents and colours in §8. Main rules:
```
name,surface,basis
清华路,ASPH_MAIN,seen
新民路,ASPH_MAIN,seen
至善路,ASPH_MAIN,seen
学堂路,CONC_ROAD (y<270) / ASPH_MAIN (y>270),seen 2024 / seen 2015 (one OSM way: split it)
日新路,ASPH_MAIN,osm
明德路 紫荆路 近春路 光华路,ASPH_MAIN,assumed
熙春路,CONC_ROAD,osm on one segment only (-227,2)-(-223,25); rest assumed
service with no tag,ASPH_OLD,assumed
parking_aisle,PAVER_GREY,assumed
footway/path/cycleway with no tag,PAVER_GREY,assumed
footway inside x -560..130 y -340..0,PAVER_BROWN,assumed
path inside the same box,SLATE_PATH or PAVER_GREY,assumed
steps,GRANITE_STEP,assumed
莲桥 望桥,GRANITE_PINK,seen / assumed
83980122 (S edge of lawn),PLAZA_LAWN_S,seen (satellite)
1378022596 (S plaza),PLAZA_LAWN_S,seen (satellite)
81813448 (主楼 square),GRANITE_AXIS,seen
```
Polygons not in OSM (world metres):
```
LAWN_HALL     (-22.8,-57.5)(25.5,-55)(31,-100)(37.5,-150)(41.5,-179.8)(38,-182.5)(18.7,-185.5)(-3.2,-186)(-11.5,-184.3)(-18,-129)
SLAB_SUNDIAL  (10.0,-183.3)(15.2,-182.9)(15.4,-185.9)(10.2,-186.1)        # flush, inside LAWN_HALL
HALL_SQUARE   (-37,-36)(28,-33)(29,-55)(-22.8,-57.5)(-37,-58)
GATE2_FORECOURT (-16,-303)(18,-303)(18,-314)(-16,-314)                    # est., asphalt + yellow lattice
AXIS_LAWN_A   (685,-430)(707,-430)(707,-508)(685,-508)
AXIS_LAWN_B   (688,-563)(711,-563)(711,-674)(688,-674)
FOUNTAIN      (692,-529)(706,-529)(706,-544)(692,-544)
```

## 11. Dirt and wear recipe (from the photos above)
Roads: darker 0.3 m gutter line with dust; oil-dark band in lane centres; asphalt patches with straight cut edges. Concrete: brown-black joints, pale cement repairs. Pavers: 5-10 % single units lighter or darker, a few sunk units, soil and moss in joints beside planting. Granite squares: almost clean, slightly darker walking lines. Kerb faces: tyre scuffs up to 0.1 m.

## 12. Not found
- A photo of the paving south of the sundial, or the joint between slab and plaza; any post-2006 view of the slab; a published sundial size.
- A ground photo of 大礼堂 square good enough to tell asphalt from pavers.
- A ground-level photo of 西大操场 after 2025, of 明德路's red/blue cycle track, of 东门, 综合体育馆 front, and of 丁香园/近春园 paths.
- Exact paver sizes: all are estimates except the 0.6 m sundial tile, which is an inference from perspective.
- Where 学堂路 changes from concrete to asphalt today; whether 2015 asphalt sections were relaid.
- 雨花石 and 胜因院 paving were not verified. A 500-700 / 460-600 block (x 510..700, y 480..590) is an open construction pit in the satellite.
