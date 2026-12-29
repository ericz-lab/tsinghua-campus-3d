# bld_west: buildings of the west / north-west science area and gardens, and what is wrong in the old-campus model

Pictures are in `ref/bld_west/` (short names below, `R/` = that folder). Commons credits: `CREDITS.txt`; official / gooood pictures: `CREDITS_web.txt`.
Marks: **seen** = I looked at a photo of it; **sat** = measured on `research/sat.jpg` (±1 m; roofs lean 1-3 m north); **osm** = footprint in `data/campus.json`; **published** = URL given; **assumed** = guess.
"Local" coordinates = building frame of `context.frame(id)`: origin OSM centroid, x along the long wall, y to the back/north; "rot" = CCW rotation of that frame. Where no word stands before a number, the coordinate is world.

## 0. Rules for all of them
- `h` in campus.json is **not** a wall height. It is far too low (大礼堂 12.7, 新水利馆 14.7 with four storeys + roof; 天文台 5.1 for a ~27 m tower; 李文正馆 10.9). Use the heights below.
- Height basis: storeys counted in photos × 3.4-4.2 m, checked with shadows. Satellite shadows run NNW; northward shadow length × ~0.45-0.47 ≈ height. That factor is itself **estimated** (理科楼 court shadow 40 m, 新水利馆 29-32 m); only 物理楼 (18 m limit) has a published height. Treat every height as ±1.5 m unless marked published.
- Colours: hex values are my albedo suggestions after correcting the patches I sampled in sun and shade; photo white balance differs by ±10 %.
- The "red zone" recipe (seen on 理科楼, 生命科学馆, 医学科学楼, 逸夫馆, 李文正馆, 何添楼): orange-red face brick `#b5714f`, pale grey exposed-concrete / precast bands and parapets `#b9b7b0`, dark bronze-grey aluminium windows `#3a3d3f`, green standing-seam metal roofs `#5fae8c` (sunlit slope bleaches to `#9fb88a` in the satellite; NOT green tile). Heavy Boston ivy (爬山虎) on 理科楼, 西体育馆, 化学馆, 西阶: full green in June.
- Split air-conditioner outdoor units hang in dozens on 理科楼, 生命科学馆, 校医院, 荷二楼 (seen). They belong in the model.

## 1. 理科楼 (蒙民伟理科馆; 数学/物理), OSM 20710857, c (-421.5,152.0), rot 3.0°, 148×108 m
Photos: `R/off_likelou.jpg` (best: aerial from NNW), `R/清華大學理科樓.jpg`, `R/清华大学数学楼.jpg`, `R/清华大学物理楼.jpg`, `R/清華大學蒙民偉理科館.jpg`, `…全景圖.jpg`, `R/Physics_Building_of_Tsinghua_University.jpg` (this is the OLD physics half, not the new physics building).
- Guan Zhaoye (关肇邺), finished 1999, 15,147 m², U-shaped with continuous outdoor arcade round a sunken lawn; with 化学馆 to the north it closes the court (**published** https://www.tsinghua.edu.cn/info/1661/55991.htm, https://www.tsinghua.edu.cn/zjqh/xyfg/xyjg.htm).
- Main block = U open to the NORTH with two 45° cut corners (seen, sat). Wing depth ~10-14 m. Roofs (sat, world): west wing x -464…-454, y 152…188.5; south bar y 144.5…152.5 (ridge ~150), x -450…-374; east wing x -376.5…-366, y 152…194. Hipped ends to the north.
- Storeys: ground floor behind the arcade + 3 brick floors + attic dormers in the metal roof (seen). Storey ~3.8 m → parapet ~16 m, ridge ~19 m (estimated).
- Court façade above the arcade: brick, 3 rows of dark windows in groups of 3 (narrow) or 2 (wide) per bay, windows ~1.3×1.8 m; small recessed brick panels between; plain concrete parapet band ~1.4 m high along the whole top; white downpipes at bay lines (seen).
- Arcade: one storey, ~4 m deep, segmental brick arches on square brick piers with stone bases, flat roof with AC units, completely covered with ivy (seen). It continues north beyond both wings as a free arcade and ends in small square pavilions: west (-458,208.5), east (-379.3,214.8), ~7 m square (sat), each with a brick arch on every side and concrete coping (seen in 全景圖).
- South bar centre: open archway through the building on the axis x≈-411, a wide low segmental arch (~9 m) with two smaller openings beside it; above it a three-storey-wide glazed bay (dark frames, concrete sill balcony), flanked by two small bays with ivy-covered concrete balconettes (seen).
- Cut corners = the two entrances, each a projecting brick frontispiece rising above the parapet with stepped shoulders:
  - SE corner (left in the aerial; seen from the court to the left) = **物理**: segmental concrete arch crest.
  - SW corner = **數學**: angular (house-shaped) concrete crest with an open hole.
  - Both: stone plaque with two dark characters (both read left to right: 數學, 物理), 2-storey glass bay between two white round engaged columns, concrete sill, below an ivy-covered 3-opening porch with ~5 steps.
- Dormers (sat): on the south bar three + three on both slopes, centres x -437.3, -431.3, -425.2 and -401, -395.3, -389.5, each ~3.3 m wide box with flat-sloped green roof and a dark louvred/glazed front. On each wing 4 pairs facing each other across the ridge, spacing ~6 m.
- Hipped green corner roofs over the cut corners rise ~1.5 m above the main ridge (seen).
- West annex: flat roof x -488…-465, y 157…192, 2 storeys, black membrane; a large flat blue-grey glazed roof with fan pattern at x -480…-465, y 162.7…179.7 (sat, seen). Walls ivy covered.
- East annex: flat, 2-3 storeys, x -370…-339, y 151…200.6 round an open court x -366…-348, y 166.6…186.5. SE L-wing: flat, x -372…-336, y 111.6…127 plus the N-S arm x -375…-365, y 127…146.
- Octagonal lecture hall SW: centre (-473.4,128.9), 15.9 m across flats, green 8-sided low pyramid roof with a flat green octagon on top (~9 m), narrow concrete eave; brick; one tall storey ~6 m eave (estimated); short glazed link to the SW corner (sat; roof seen in `R/off_observatory.png` lower right).
- Sunken amphitheatre (seen, sat): lawn + tiers x -444.5…-393, y ~157…205. Five grass terraces with pale granite risers on W, S and E sides with 45° corners, granite stair flights at the corners; clipped hedge ~0.8 m along the rim; stage at the NORTH edge x -429…-409, y 199.5…208, pale pink-beige paving `#cbb8a2`, cut south corners; brick walls with pale coping behind the stage. Depth ~2 m (estimated: 5 risers × 0.4).
- Paving around it: dark red pavers `#9b5148` in ~1.6 m squares set in a pale granite grid `#c4bbb0`, diagonal where the ring turns 45° (seen). Lamps: ~4 m black posts with flat disc heads. Square planter pots, clipped box balls and wooden benches along the west arcade.
- South side: two flat-roofed 1-storey porticoes with stone balustrade (x -445.5…-424, -403…-380, y 139…145) either side of the axis, funnel-shaped pale paving to a straight N-S path along x≈-412 (sat).

## 2. 天文台, OSM 1070554922, c (-453.9,79.0)
Photos: `R/off_observatory.png`, `R/清華大學天文台.jpg` (base, looking up from the south), `R/Tsinghua_University_Observatory.jpg`, `R/Tsinghua_Observatory.jpg`, `R/清华大学天文台.jpg`.
- Built summer 1931 as the weather station (气象台), Yang Tingbao; renamed after 1997, Guan Zhaoye added one storey under the new dome (**published** https://www.tsinghua.edu.cn/info/1360/1393.htm, https://www.tsinghua.edu.cn/info/1182/102711.htm).
- Tapering octagonal tower, off-white rendered / stone-jointed `#cfc6b4` (seen). Corner pilaster strips, slightly projecting, with stepped caps; every other face has one vertical slot of windows (4 levels visible, ~1.0×1.6 m, dark frames) and at the top storey a small semicircular balcony with iron rail. Ring moulding, then the added storey (smaller octagon, small windows), then a projecting round gallery with thin rail, then silver ribbed hemispherical dome `#b9bcc0` with a slit shutter.
- Sizes (estimated from the photo ratio, shaft 8 m wide at the upper balcony, ~9.5 m at the base): dome Ø 7 m, gallery Ø 8.5 m, total ~27 m above its terrace. 
- Stands on a tree-covered mound (evergreen: juniper/pine) x -495…-420, y 45…115 (sat). Base: a battered grey stone-faced basement block with an arched doorway to the SOUTH; over it a sunk panel with golden characters **天文台** (left to right) (seen).
- The white blob in the satellite at (-456,74) is the dome.

## 3. 生命科学馆, OSM 226666846, c (-355.6,59.2), rot 3.8°, 54×71 m
Photos: `R/清華大學生命科學館.jpg` (west front, from (-407,62)), top right of `R/off_likelou.jpg`. Guan Zhaoye, first building after 1992 (**published** info/1365/81271).
- Main front WEST. Octagonal tower at the NW corner of the front, centre (-373,58.8), ~14 m across (sat); height ~21 m to the parapet, plus green low pyramid roof and a thin mast (seen).
- Tower: ground floor open porch with square brick piers on pale granite bases (openings ~3 m high), 5 steps; above, on each face, one tall panel of open brick lattice (claustra: square holes ~20 cm in 25 cm grid, 9×17 holes) for two storeys, a pale concrete band, another lattice panel (9×7), concrete band; recessed row of 4 small square windows; tall sloping concrete parapet ring. Letters 館倫偉 (= 伟伦馆, right to left) in dark metal over the NW opening.
- South wing (x -379…-364, y 22…52): green metal roof, 3 storeys + attic; façade is a sawtooth: 5 projecting brick bays ~3.4 m wide, spacing ~6.4 m, each with a blank front, slit windows in its sides, brick lattice panel on the ground floor, concrete cap; above every bay a gabled brick dormer with thick pale concrete frame (house shape) (seen; 5 counted on sat).
- Two soldier-course brick bands (dentil texture) at each floor line. Brick `#b9774f`, pale concrete `#cbc7bb`. Eave parapet of wing ~13 m, dormer tops ~16.5 m (estimated).
- Rear: flat-roofed 3-storey brick blocks to the N/E (x -376…-326, y 72…90 with a light court) and SE (y 19…33), lower west façade part left of the tower repeats the sawtooth on 3 storeys.
- Sign: five separate rough granite blocks on the lawn edge W of the porch with red characters 生命科學館, staggered up/down (seen).

## 4. 医学科学楼, OSM 226667035, c (-560.1,115.6), rot 3.2°, 89×174 m
Photos: `R/清華大學醫學科學樓2.jpg` (entrance court from the SE, camera (-541,95)). Guan Zhaoye, 医学院 phase 1; the English page gives 34,000 m² for the Medical Science Building (**published**, search result only, https://www.tsinghua.edu.cn/en/).
- Entrance at the octagon (-573,126), front faces SOUTH-EAST into a court open to the road; white plaque with dark characters **醫學科學樓** (right to left) on a flat brick wall under a shallow concrete gable.
- Three storeys, ~4.2 m each, concrete parapet ~1.2 m, top ~14 m (estimated). Façade: regular concrete-and-brick frame: bay ~4 m; each bay is one big window ~3.2×2.6 m (2 lights: narrow opening sash + wide pane), with a low spandrel light under it on the upper two floors; brick mullion piers ~0.7 m; small square cream stone at every frame crossing (seen). Dark window frames `#2f3234`.
- Roof: parapet band, then green metal roof set back, on it silver ball vents (seen).
- Octagon drum: brick, 23.5 m across (sat), rises one storey above the wings; lantern roof: steep glazed/pale green metal slopes with ribs, a second small step, flat pale top (Ø ~13 m). Top ~22 m (estimated).
- Porch: dark steel and glass canopy with folded (hipped) shape on two brick piers, ~11 m wide.
- Roof parts (sat, world): N bar x -605…-529, y 192…206 (green gable with gabled dormer on the north slope at x -539); middle bar x -603…-526, y 155.5…170 (dormer x -536.6); S bar x -606…-524.6, y 119…133 (dormer x -533.4); pale blue-grey metal/glass spine over the atrium x -585…-570.5, y 148…186.5; N-S bar x -581…-567, y 64…112; south bar x -574…-529, y 47…65.5, with return at x -537…-529. Everything between is flat with plant and light courts. East gable ends face the road.
- Court paving: dark grey brick pavers between pale granite strips; lawn with 8-10 low glass pyramids on concrete kerbs (rooflights of the basement), ~3 m square; slim white cylinder lamps; wooden benches along the façade; bicycles along the S bar (seen).

## 5. 郑裕彤医学楼, OSM 757329008, c (-553.2,24.5), rot 2.7°, 74×44 m
Photo: `R/清華大學醫學科學樓.jpg`: the Commons title is wrong; the porch lettering reads **鄭裕彤醫學樓** (seen). Camera (-501,5), so this is the EAST / SE front.
- 医学院 phase 2, given by 周大福慈善基金 (**published** https://www.tsinghua.edu.cn/info/1181/53478.htm, search extract).
- 4 storeys + set-back plant floor, ~18 m (estimated). Orange-red brick with darker brown-red horizontal brick bands every ~1.5 m, thin pale coping (seen).
- Entrance: ~8 m wide full-height curtain wall, black and bright-blue frames, brick spandrel strips, and a small white triangle motif; projecting brick portal with green-glass gable roof and stone lintel with reddish-gold letters; 4 steps. Left: tall narrow slit windows; far left: a two-storey round concrete column under an overhang and a curved (scroll) concrete parapet. Right: a faceted wing at 45° (the cut SE corner of the footprint) with vertical slits and strip windows.
- Roof (sat): flat, densely covered with ducts and louvred plant; a clean pale terrace strip along the south edge y 0…7.

## 6. 生物技术馆 (老留学生楼), OSM 255748953, c (-687.0,150.6), 124×85 m
**No photo found.** Sat: a cluster of flat grey-brown roofs round two courts, 3-4 parallel E-W bars. Guess (assumed): 3 storeys, 3.3 m, ~11 m, plain brick or render, 1970s-80s windows 1.8×1.5 m in 3.6 m bays.
Unnamed 226936293 (-581,233), 90×14 m: flat roof full of ducts, laboratory annexe of the medical building; no photo; assumed 3 storeys, brick. 太平间 226625357: hipped green roof, single storey (sat).

## 7. 化学馆 (old), OSM 83801034, c (-414.5,246.9), rot 3.6°, 72.6×20.5 m
Photos: `R/清華大學化學館.jpg` (portal), `R/清華大學老化學館.jpg`, `R/Chemistry_Building_of_Tsinghua_University.jpg`.
- Front SOUTH. High basement + 3 storeys. 1931-33 period: 施嘉炀 supervised its building 1931-34 (**published** https://www.tsinghua.edu.cn/info/1925/75838.htm). Architect 沈理源: from memory, not confirmed.
- Central pavilion ~9 m wide, projecting, Art Deco, higher than the wings with stepped shoulders and flat parapet; brick pale pink-orange `#c08a72`; in the middle 3 narrow bays: two rows of 3 multi-pane windows between brick pilasters; above, a tall sunk stone panel with a carved shell/drop finial (seen).
- Portal: beige granite surround, stone lintel with white panel and dark characters **化學館 written right to left (館學化 as seen from the left)**, carved small square blocks, door dark red, recessed ~1 m, brass boards on both sides, two black lanterns.
- Stair: ~14 granite steps, 6 m wide, between sloping granite cheek walls. Door sill ~2.1 m above ground.
- Wings: windows ~1.5×2 m, brown multi-pane, ~3.7 m storeys; parapet ~14 m, pavilion ~16.5 m (estimated). Walls mostly ivy.
- Roof (sat): hipped, warm grey tile like the library, long ridge y≈250, flat service strip with skylights on the north slope.
- Two big junipers (圆柏, ~11 m) stand directly left and right of the stair (seen): they hide half the front.

## 8. 何添楼 (化学馆新馆), OSM 85480383, c (-358.6,277.0), rot 4.3°, 34×57 m, C-plan open to the west
Photo: `R/清華大學何添樓.jpg`, camera (-325,229) looking at the cut SE corner.
- Entrance on the 45° SE corner: 2 brick piers, projecting concrete band with gold characters **何添樓** (left to right), glass doors, 3-5 granite steps, steel handrail ramp; above it a two-storey dark-framed bay window. On the brick pier to the right vertical dark characters **化學系**. Brick `#b07a5c`, grey granite plinth 1.2 m, louvre panels between windows (seen).
- 4 storeys ~15 m (estimated). Roof (sat): dark warm-grey tiled hips around the C plan, flat well with skylight at the south leg; glazed bridge west to 新化学馆 at y≈296 and to 化学馆 at y≈254 (80382).

## 9. 新化学馆, OSM 1337324769, c (-415.6,286.8), rot 3.4°, 84×32 m, levels 4 (osm)
**No photo found.** Sat: flat roof covered by rows of silver fume ducts, L with a leg at the west end going south, two cut corners at NW. Guess (assumed): 4 storeys, 17 m, orange-red brick with vertical window strips like 生物医学馆.

## 10. 生物医学馆 A, OSM 757329007, c (-337.1,371.0), rot 4.5°, 76×88 m; 人环楼 (B), OSM 451335316, c (-404.1,357.9), rot 5°, 36×71 m
Photo: `R/清華大學生物醫學館.jpg`, camera (-318,313): SOUTH front of A.
- A: at least 4 storeys (photo cuts the top; h 14.4 in the data is too low; assume 5 levels, ~19 m). Brick `#b36a52`, joints and window sills white: under every window group a white precast sill panel ~0.7 m. Bay ~5 m: a tall narrow window pair (each ~0.8×2.2 m) at the edges and a field of twisted/projecting brick texture between; brick floor bands; bays shift from floor to floor. Ground floor: brick lattice panels (square holes) in front of glass.
- Entrance: two-storey white-framed recess; inside it a separate brick portal with white plaque, black characters **生物醫學館** (left to right); columns of gold boards at both sides; low brick planters with white coping, ornamental grasses; 3 steps (seen). Entrance x ≈ -318 on the front y ≈ 333.
- A roof (sat): flat, plant, two long silver skylight strips on the NW part (y 383 and 402), terracotta-coloured lower roofs near the NE.
- B (no photo): sat shows a long N-S gabled roof in **red-brown tile/metal** `#a8674f`, x -405.6…-387, y 323…382, ridge N-S; flat grey blocks W and at the south end. Assumed 4 storeys, brick.

## 11. 清华大学物理楼 (new), OSM 20823205, c (-210.2,476.9), rot 3.4°, 131×47 m (site 152×68)
Photos: `R/phys_001.jpg` (SE corner), `phys_003.jpg` (whole south front), `phys_010.jpg` (entrance), `phys_020.jpg` (court, looking west between the wings), `phys_016.jpg` (atrium), `phys_007.jpg` (site plan), `phys_012.jpg` (section), `phys_014.jpg` (floors).
- BIAD Li Yinong Studio, design 2012-22, completed 2023, 42,000 m² (mostly 3 basements), **height limit 18 m**, 4 storeys, south façade module **3.3 m**, 700 mm opening sashes, atrium 33×17×18 m (**published** https://www.gooood.cn/physics-building-tsinghua-university-by-biad-liyinong-studio.htm).
- Front SOUTH to the road y≈445. Two brick boxes: west box x local -79…+5 (84 m), east box local 36…51 (15 m), joined by a set-back fully glazed 4-storey link; paved court between them.
- Each box: recessed dark glass ground floor ~3.9 m high; above it 3 floors framed by continuous brick horizontals ~0.55 m; brick fins ~0.5 m wide, ~0.8 m deep, in front of glass. Fin rhythm per 6.6 m on the south front: positions 0, 1.1, 2.2, 4.4 m, shifted from floor to floor (measured on phys_010 with the 3.3 m module). Floor heights (from the same picture): fins 4F ~4.8, 3F ~3.7, 2F ~3.7 m. Top beam ~0.6 m, thin dark coping, flat roof.
- East front: fins evenly close, each turned a little more than the last (parametric rotation).
- Entrance in the west box, about one third from its east end: 28 m long glazed box on the 2nd floor flush with the fins, recessed glass lobby below, solid brick wall to its right with a perforated brick field and a splayed reveal; an orange-red metal reveal left.
- Brick: warm orange, long thin format `#c07a52` sun / `#a5765a` average; glass dark blue-grey `#36434b`.
- Forecourt: red-pink pavers with pale granite diagonal lines, row of Ø 0.5 m granite ball bollards at the kerb; lawn in front of both boxes.
- Roof (sat): silver plant in the W half, atrium skylight x -265…-235, y 465…487; dark open court around (-190,478) and terracotta-paved terraces E.

## 12. 西体育馆, OSM 226623363, c (-267.0,142.7), rot 4.5°
Photo: `R/off_westgym.jpg` (whole EAST front, 1920 px, excellent); west hall behind it in `R/off_likelou.jpg` (left, long gabled roof). Front building 1916-19, Murphy; back building 1931-32 (**published** https://www.tsinghua.edu.cn/info/1366/81489.htm). (`R/Gymnasium_of_…JPG` shows another gym with 为祖国健康工作五十年; do not use it here.)
- East building, three parts (sat + photo scale):
  - Centre: y 128…159 (31 m), x -258…-233 (21 m deep incl. walls). Tall gabled roof, ridge N-S, between two parapet gable walls with stone coping that stand ~0.6 m above the roof and end in stepped blocks. On both slopes next to the ridge a long skylight strip ~25×3 m, greenish glass, under a dark flat ridge monitor.
  - North wing y 159…178 and south wing y 107…128: 2 storeys, 17.5-18 m deep, tiled HIP roofs, wide eaves ~1 m, ridge at the height of the centre's shoulder, no skylight.
- Centre front wall: brick, eave ~9.9 m, the top rises in **three shallow pointed gables** (peaks ~11.8 m, spacing 9.4 m, stone coping with knob on top). In each: one big **semicircular lunette window** ~5.0 m wide, 2.9 m high, sill 6.6 m, green steel grid (8×5 panes), red-painted frame; red horizontal band at springing level; four diamond stones with dark loudspeaker/lamp funnels between. A flagpole ~16 m in front of the middle gable.
- Portico: granite Doric colonnade over the whole centre, 30.2×4.4 m (osm local x 30.6…35, y -12.1…18.1): **14 column shafts across the front, spacing 2.5 m, the two outermost at each end coupled**; plain shafts Ø ~0.42 m, height ~3.2 m, square caps, two steps; plain entablature ~0.75 m; flat roof terrace with **13 stone posts and thin iron rails** between, solid stone end blocks. Stone colour grey `#9a958d`, stained.
- Behind the columns: dark central double door, two stairs left and right rising along the wall.
- Wings: two rows of windows ~1.6×2.4 m (upper) and 1.5×1.6 m (lower), stone sills/spandrel under the upper ones; S wing half and N wing almost fully covered in ivy; side door in each wing next to the centre.
- Brick `#8a5a4c` dark red-brown. Tile: pale warm grey-pink roman tiles `#a89487` with visible horizontal courses.
- Back (west) hall 1931: x -314…-278, y 126…164, one large gabled roof, pale brown-grey tile, parapet gables with stone coping, brick, ridge N-S, ~12 m; connecting block with white skylight x -271…-256, y 143…147.
- In front: road, black pipe barriers on the kerb of the blue track, parked cars.

## 13. 学生文化活动中心（蒙民伟楼）, OSM 80341746, c (-254.5,56.0), rot 3.5°, 56×47 m
Photo: `R/清華大學蒙民偉樓.jpg`, camera (-223,41), looking W/NW: SE part.
- Dark red brick `#7d4237` wall block with a strongly **sloping concrete coping** (roof line climbs to the left/south-west), a dark glazed slot with a black steel lattice tower on the far left; right of it a 2-storey mirror-glass curtain wall (~1.2×1.0 m panes) under a deep concrete fascia with a cut (chamfered) corner on a cruciform concrete column; black steel pergola porch at the right. Dark characters **蒙民偉樓 written right to left** on the brick, about 3 m up (seen).
- ~9 m at the glass part, brick block up to ~14 m (estimated). Roof (sat): flat grey, open concrete beam grid (pergola, 6×3 fields) over the south terrace x -262…-245, y 33…45, one salmon-coloured roof x -274…-262, y 33…39, dark light court x -264…-250, y 58…70.
- Bicycles: rows of 50+ in front behind a white low fence.

## 14. 生物学馆 (1929-30), OSM 84106845, c (-401.7,-53.4), rot 4.1°, 69.3×17.7 m + porch 14.4×7.6 m to the SOUTH
Photo: `R/清华大学生物学馆.jpg` (portal), roof and top at right in `R/off_likelou.jpg`. Yang Tingbao; with 明斋, 气象台 and the library extension one of the "新四大建筑" (**published** info/1182/102711).
- Granite-faced semi-basement (~2.2 m, small square windows), 2 main storeys (rows of tall windows ~1.4×2.4 m in groups, rendered beige spandrel panels between the floors, brick piers), centre block one storey higher with rendered upper band.
- Portal: two massive pinkish-beige granite piers with sunk discs at the top and carved vertical twisted-rope lines, urn on each pier (one is a flattened granite ball), lintel with dark characters **館學物生 as seen left to right (reads 生物學館 from the right)** on scroll brackets; cream door with small panes, white double wall lamps, blackboards with gold text.
- Stairs: broad lower flight of ~11 granite steps projecting on three sides, then ~8 narrower steps between sloping granite cheeks.
- Brick `#a86e45` orange-brown, granite `#b9a898`. Eave ~11 m, centre ~14 m, ridge ~13.5 m (estimated + shadow 29 m).
- Roof (sat, seen): hipped, pale beige-grey tiles, each wing with 2+2 flat rooflights; centre 10 m flat with equipment. Lawn with circular desire paths south of it, axis path to the bridge/pond.

## 15. 校医院, OSM 80716519, c (-520.7,-105.1), rot 3.2°, 59×83 m
Photo: `R/清華大學校醫院.jpg` (its GPS is wrong). Entrance court opens EAST, centre (-505,-94), ~20 m wide (osm).
- White/pale grey tile-render panels `#dedfdc` with scored joints. Left wing 2 tall storeys, centre 2 storeys + sign wall, right wing 3 storeys (~11.5 m). White sliding windows 1.6×1.5 m, many AC units, outside cables.
- Centre: big white sign board across the full top with red octagonal cross logo, red **清華大学医院** and TSINGHUA UNIVERSITY HOSPITAL; over the door a white canopy band with red "Outpatient Department" and red free-standing **门诊**; brass double doors; 5 steps. Court: red brick pavers with grey stripes.
- Roof (sat): flat, grey; three E-W bars.

## 16. 近春园宾馆 (近春楼) + 近春园餐厅, OSM 80716523, c (-555.7,-184.3), rot 2.8°, 56×62 m
Photos: `R/近春樓.jpg`, `R/清華大學近春園樓.jpg` (main front, EAST, camera ~(-499,-182)), `R/清華大學近春園餐廳.jpg` (SOUTH side, camera (-557,-224)).
- 1980s-90s hotel: cream roughcast concrete `#cdbd94`, battered (sloping) roof-walls of **maroon small tiles** `#6e3b38` cut by projecting cream fins; white-framed small windows in the tile slopes.
- East front: 1st storey: maroon granite wall with gold characters **近春園** (left), glass doors, big shop window; cream beam; above it a sloping tile storey with 3 deep white-framed windows between 4 fins; behind it another 2 storeys with 6 small square windows and fins. 4 storeys total at the back, ~14 m.
- Granite steps, clipped shrubs; car park with grey pavers, red-white bollards.
- Restaurant entrance south: glass vestibule under a red corrugated roof, big gold/bronze characters **近春园餐厅** on the wall, red wooden lattice doors, cream wall with bronze window bands.
- Roof (sat): brown terraces (E part x -547…-532, y -218…-175), stepped flat roofs, white conservatory in the SW corner.

## 17. 近春园西楼 (丘成桐数学科学中心), OSM 226625358, c (-637.1,-207.8), rot 5.1°, 41×33 m
Photo: `R/清華大學丘成桐數學中心.jpg` (entrance detail, camera (-616,-227), SE corner).
- Blue-grey thin face brick `#83868a` with pale joints, laid in header courses around a concrete canopy slab; gold characters **近春園西樓** beside a brass board (Yau Mathematical Sciences Center); bronze windows, steel-glass canopy.
- Roof (sat): one big shallow **barrel vault** in pale cream metal, axis E-W, x -661…-618, y -226…-193. ~12 m, 3 storeys (assumed).

## 18. Gardens: 临漪榭, 零零阁, 荷塘月色亭, 近春园遗址
- **零零阁** 1070554929 (-416.9,-298.4) `R/零零閣.jpg` (from the south, camera (-418,-311)): two-tier pavilion on a high stone terrace with carved marble balustrade (cloud-head posts) and central stair of ~8 steps. Lower tier octagon ~8 m between columns (osm 11 m incl. eave), 8 red columns, green-glazed tile roof with raised corners; board with green characters **零零閣** (right to left) on wood; inside a red spiral stair; upper deck: white octagonal rendered balcony with balustrade; small round pavilion of 8 red columns with a **round** dark-green tiled roof. ~10.5 m above the terrace (estimated).
- **荷塘月色亭** (-331,-164) `R/荷塘月色亭.jpg`: hexagonal, single eave, **grey** tiles with strongly raised corners and a stone vase finial, 6 red columns, green painted fretwork, red seat railings, dark board with gold **荷塘月色** right to left; stone base 2 steps. ~5.5 m. It is not in the OSM building list.
- **近春园遗址** stele `R/近春園遺址.jpg` near (-388,-160): ~2.6 m white-grey marble, dragon cap, dark green characters, Sumeru base.
- **临漪榭** 1059178271 (-431.9,-236.6), L-shape 21.7×21.2 m. **No photo found.** Sat: waterside hall 17.7×7.2 m at the SW shore with pale grey hipped/xieshan roof, gallery 4.2×16 m running north, white balustrade. Assumed: single-storey, red columns, grey tiles, eave 3.2 m, ridge 5.5 m, white marble railing to the water.
- Unnamed 47314 (-385,-223) 12×10 m on the island: dark shape among ruins (sat), low; the photos call this area the preserved remains (stone parts).

## 19. 荷二楼, 荷园, 工会俱乐部, 熙春园, 强斋
- **荷二楼** 84274080 (-318.2,-45.9), 51.4×12.2 m, rot 3.9°. `R/清華大學荷二樓.jpg`, SOUTH front: **3 storeys**, orange-tan brick `#a9805c`, rendered floor bands and vertical strips dividing 2-bay groups, brown aluminium windows 1.7×1.6 m, bay ~3.8 m, concrete canopy on brackets over dark glass doors, slightly projecting centre; low gabled roof with grey-beige tiles, exposed boxed eave and small brick ventilator dormer. Eave ~10.5 m.
- **荷园教工餐厅** 84273997 (-283.0,-75.5), 36×34 m. `R/清華大學食堂_荷園.jpg`, EAST entrance, camera (-254,-84): dark expanded-metal panels, blue-grey brick frame, white-framed "moon gate" (round) door with lattice, wood plaque with gold **荷园**, steel pergola above, white rendered cubes behind. 2 storeys, ~8 m, flat roof with plant (sat).
- **工会俱乐部** 226666911 (-283.5,-103.6), 37×17 m. **No photo found.** Sat: dark low gabled roof, ridge E-W. Assumed: one tall storey, 4.5 m eave, grey brick.
- **熙春园餐厅** 84273995 (-257.2,-202.4), 12.3×51 m. `R/熙春園餐廳.jpg`, EAST front, camera (-232,-192): one storey, **flat roof** ~5.2 m; grey brick `#8d8a85` with dark lattice windows, entrance zone in white render ~12 m wide with stepped wing walls (grey copings), glazed vestibule under a separate dark grey curved-tile canopy roof (6.5 m wide), 5 granite steps, two potted trees, black plinth; steel pergola left (S).
- **强斋** 84273996 (-261.6,-152.7), 13.3×25.4 m. `R/清華強齋.jpg`: 2 storeys, **orange-red brick** `#a8755a`, recessed white entrance with red-tile balcony band, dark board with green characters 强斋, barred brown windows, thin projecting eave.

## 20. 甲所, 丙所 (乙所 is gone)
Built 1917-19 as single brick-and-timber western houses; only 甲所 and 丙所 remain (**published** xyjg.htm). What stands there now is later rebuilding (seen).
- **甲所** 937833947 (-170.4,-306.8), rot 3.5°, 70×60 m. `R/清華大學甲所.jpg`, camera (-134,-288): entrance on the EAST side of the N-S wing (world x≈-150, y -312…-284). 2 storeys, **grey brick** `#868680`, white window surrounds on the upper floor, dark full-width shop-like windows below, concrete floor band with slate skirt; heavy concrete porch roof with grey tiled hip on two black-granite piers, vertical board 甲所 at the right; 4 steps, stone slab and pebble paving. Roof pale grey tile, low hips. ~7.5 m eave.
  Roofs (sat): N-S wing x -165…-155, y -306…-285 (gable); N block -182…-165, y -293…-280; S range E part x -160…-135, y -326…-312; W range two parallel gables x -204…-186, y -329…-308; dark hipped small block x -167…-150, y -340…-328.
- **丙所** 937833948 (-87.8,-292.8), rot 3.3°, 40×41 m. `R/清華大學丙所.jpg`, camera (-108,-300): entrance on the WEST side, x≈-100, y≈-297. **One storey** on a plinth, dark grey brick `#6f7175` with granite rock-faced base course, beige concrete bands and deep eaves `#b3a68f`, grey-beige roman tiles; gabled concrete porch with two square columns, bronze lanterns, carved square stone relief (university seal) on the wall; 4 granite steps + ramp with blue-grey rail; white flower urns with red flowers.
  Roofs (sat): N block x -86…-63, y -291…-274; NW N-S block x -99…-89, y -289…-274; hipped W block near (-97,-298); S range x -95…-60, y -312…-305 (in shade).
- **乙所**: do not model.

## 21. 工字厅, 水木清华, 古月堂
- **Main gate** OSM 1059165167 (-117.4,-149.0), 30.7×9.2 m. `R/off_gongziting.jpg`, `R/工字廳正門.jpg`: three open bays, 2 red front columns in the middle (plus piers), grey tube-tile gabled roof without glazed ridge (juanpeng), blue-green-gold painted beams, green/gold sparrow braces; the door wall stands ~3 m behind the columns, dark wood double door; **black board with gold 清華園 (right to left: 園華清) is above that inner door**, not at the eave. Whitened framed panels on the inner grey-brick walls. On both sides splayed grey-brick screen walls (八字影壁) with tiled coping and framed brick fields. Two white-marble lions, ~2.5 m incl. carved plinth. Two terracotta pots.
- **Halls**: name from the I-shape: front and back hall joined by a short link; 4 rows of halls, 3 courts (**published** https://www.tsinghua.edu.cn/info/2116/81135.htm). OSM 659826161 (-119.9,-77.6): N hall 27.3×10.6, S hall 26×10.2, link 8 m wide. Only the back hall has 8 purlins with rolled (juanpeng) hard gable (published, info/1661/92466): it must be a **硬山卷棚 roof, not xieshan**.
- **水木清华 front** (N side of the back hall): `R/off_shuimu.png`, `R/水木清華.jpg` (from the north bank): long low grey-tiled hall, 5 bays: centre 3 bays set back behind a veranda with red columns and brown-red lattice doors, two white couplet boards on the middle columns, board 水木清华 above; end bays grey brick. In front a white-marble platform ~24×5 m with balustrade on the water, central stair of ~5 steps going down to the pond. To the west a white/grey garden wall with fan and round openings and then the next hall (1059165154, x -187…-156) with a row of red windows and grey brick. Rockery (湖石) edge everywhere else; weeping willows both sides.
- Courts from the satellite (k = roof strips, pale south slopes): ranges at y -61…-64 (x -187…-156 / -132…-105 / -99…-76), y -85…-90, y -113…-122, west ranges at x -130…-124 (y -150…-125) and x -108…-102; east long N-S range x -80…-73 from y -65 to -148. All single-storey grey tile. East edge: straight hedge/juniper line x≈-65.
- **古月堂** 856849934 (-211.4,-133.4), 51.5×29 m. `R/guyue_1.png`, `R/off_guyuetang.jpg`. Built 1822, ~670 m² (published xyjg.htm). Main hall 5 bays, faces south, north side of the **EAST (main) court**; middle 3 bays with front veranda, 2 end bays walled in with own doors; east and west wings 5 bays each with the same scheme; 垂花门 in the south wall (kept); two small white stone lions. The **WEST cross-court** has a narrower row west of the main hall and an L-shaped building of 1973 (~200 m²) along its west and south sides (**published** https://www.tsinghua.edu.cn/info/1661/92466.htm).
  Look (seen): bright red columns and door, green lattice windows, dado of **blue-grey painted brick** `#76899c`, grey tiles, red round rafters; board with gold 古月堂 right to left (black in guyue_1, weathered grey in the official photo; use black).

## 22. 新水利馆, OSM 85379557, c (91.2,-28.6), rot 3.4°, 108×65 m
Photo: `R/清華大學新水利館.jpg`, camera (84,-27): inside the U court looking north at the main (SOUTH) front of the north block.
- **FOUR storeys** (count the window rows right of the entrance), storey ~3.6 m, granite-faced plinth/base ~1.3 m, eave ~15.5 m; hipped tile roof with ~1.3 m wooden/boxed bracket eave.
- Centre bay (flush, brick, not a stone block): 3 doors under **three tall round arches** spanning ground + 1st floor: arched windows, stone spandrel with rosette, brick piers with carved stone impost capitals, stone archivolts; above, 3 single windows, then 3 windows with bracketed stone balcony sills. Beside it a column of small square stair windows (5). Then bays of **window pairs** (each ~1.1×2.1 m, 2×3 panes, dark frame) with rendered beige spandrels between floors, brick piers between bays (~4.4 m).
- 5 granite steps, stone lamp posts with 5 cream globes on both sides, bronze sconces; brick `#c98f68` pale orange, stone `#bfae98`.

## 23. 机械工程馆, OSM 83810378, c (97.3,-275.2), rot 3.4°, 94×53 m
Photo: `R/清華大學機械工程館.jpg`, camera (74,-300): SOUTH front on 清华路. Built 1931-34 (Shi Jiayang supervised, published info/1925/75838).
- 1930s building: **2 storeys** of grey brick `#8a8578` on a 1.3 m pinkish granite plinth `#b58d72`; white-painted cornice with block modillions at ~9.6 m; walls step forward/back every 2-3 windows. Tall narrow steel windows 1.0×3.2 m (ground) and 1.0×2.1 m (upper), red-brown bars.
- Central pavilion ~6.5 m wide projecting, 3 storeys, ~12.5 m: white cornice and stepped white parapet with red relief panels (seal characters), red fluted strips on the pilasters. Portico: 2 white columns on high pedestals, white entablature with **機械工程館 (right to left)**, stepped blocking with a half disc; teal double door; 7 granite steps.
- Main block flat white roof x 38.6…104, y -294…-275; pavilion x 68…81; brown link x 104…114; E wing flat x 113…130, y -280…-239 (sat).

## 24. 旧水利馆, 旧土木馆, 文西楼, 动振小楼, environment
- **旧水利馆** 83990425 (105.6,-214.7), 53×21.5 m: no usable photo. Sat: one gable roof, ridge E-W at y≈-216, no dormers, dark N slope with one small vent at (99,-213), pale S slope; porch in the middle of the S side near x 104. 1930s, grey brick assumed.
- **旧土木馆** 83990426 (72.4,-248.6): no photo. Sat: single very dark, almost flat roof x 36…106, wider centre x 61…88; low lean-tos S. Assumed 2 storeys.
- `清华世纪鼎.jpg` on Commons (not downloaded) stands on the square in front of both, position (72,-226): a bronze tripod is missing in the model.
- **文西楼** 85379553 (139.1,-79.3), 20×60.5 m, **动振小楼** 1337329588: no photo in the index. Satellite agrees with the model's plan and roofs.
- **清华-苏伊士环境 lab** 80716744 (146.7,95.4). `R/清華大學環境工程實驗樓.jpg`, camera (184,66): the part near the river is **one storey**, brick painted red `#b04a42`, wide concrete corner pilasters with sunk fields, projecting concrete eave, brick parapet on top, barred windows; wooden pergola with lattice and benches in front, rock-faced low wall to the road. The main hall behind: big dark slightly pitched roof (sat).

## 25. Libraries and archive
- **逸夫馆** 20779764 (-63.3,137.9): 1991, Guan Zhaoye, 20,000 m² (published info/1661/55991). `R/off_library.png` = EAST front seen from the 老馆 court.
  - 4 storeys, brick `#a5614a`; top edge a ~1.9 m plain precast concrete parapet, corner towers with chamfered edges.
  - Entrance recess: 5 bays: on the 3rd-floor level a 13 m wide **blank concrete panel frieze** over a continuous dark ribbon window; below, dark glass wall with a **free-standing tall brick round arch** as portal (~2.2 m opening, 5 m high), two solid brick piers left and right; characters **逸夫館** on the right pier. Windows in pairs/triplets ~0.9×1.6 m, dark frames.
  - Ground floor window heads: white precast lintels with **scalloped lower edge** (groups of 2-3 small arcs). White downpipes.
  - Roof: metal mansard with ribs, sunlit slope **pale pinkish beige** `#b39a8c`; under it a tall near-black vertical metal band with a strip of small openings; not rust red.
  - Court: 5 steps, then red pavers with pale granite grid; octagonal concrete planter; Atlas/deodar cedar left, clipped junipers.
- **李文正馆** 852646108 (-53.1,191.5), rot 3.4°: 2016, 15,000 m², Guan Zhaoye; highest point not above 逸夫馆 (**published** https://www.tsinghua.edu.cn/info/1177/24071.htm, info/1181/44133). `R/清華大學圖書館北館.jpg`, camera (-35,245): the **NORTH front is the main entrance**.
  - Regular frame of slim brick piers and beams: base floor, tall 2-storey order, bay rhythm wide-narrow; big dark glass; pale parapet band; behind it a set-back 4th floor with sloping pale precast fascia and dark glass in the middle.
  - Entrance ~11 m wide black-framed glass box, 2 storeys high; left (E) of it on a low brick wall dark **李文正馆** + MOCHTAR RIADY LIBRARY.
  - Bridge/plaza 20 m wide of red pavers with pale longitudinal strips, black iron railings (sunken courts both sides), black lamp clusters with one cream globe.
  - Front parapet ~13.5 m, set-back top ~17 m, metal/glass top ~19 m (estimated).
- **档案馆** 80917040 (49.3,167.3): no photo; flat L roof (sat). Existing guess is fine.

## 26. 西门 area
- `R/View_near_west_gate_of_Tsinghua_University.JPG` only shows the bus-stop/bicycle park inside the gate: hundreds of bicycles on both kerbs, brown brick pavement with granite strip, gooseneck black lamps, purple campus bus. West gate posts themselves: **no photo found**. Published: the present west gate replaced 二校门 as main gate in 1933 (xyjg.htm). Buildings at x<-690 (1058893168, 1058893171, 1065783257, 接待服务中心 1065783254): no photo; assumed 1-2 storey grey-roofed service buildings.

## 27. What the photos contradict in the present model (`blender/context.py`)
| function | model now | evidence |
|---|---|---|
| `xiti` 西体育馆 | one hip roof 71 m long over all; small arched windows; 10 columns spaced 3.2 m; flat link | three parts: high centre with parapet gables + skylights, hipped wings; 3 pointed gables with 5 m lunettes; 14 columns at 2.5 m, terrace with 13 posts; ivy; flagpole; tile paler |
| `shuili` 新水利馆 | 3 storeys, 11.9 m; 2-storey marble box in the court with rectangular bays | 4 storeys, eave ~15.5 m; centre is brick with three 2-storey arches; paired windows with rendered spandrels |
| `jixie` 机械工程馆 | "modern block": 3 storeys, ribbon windows, stucco stair tower 17 m wide with canopy, plain parapet | 1930s: 2 storeys, tall narrow windows, white modillion cornice, 3-storey central pavilion with red reliefs, white 2-column portico |
| `jiasuo` 甲所 | orange brick | grey brick, white window surrounds, concrete floor band, tiled porch on black piers |
| `bingsuo` 丙所 | N block 2 storeys, doors N and S | one storey, dark grey brick, gabled concrete porch on the WEST |
| `yifu` 逸夫馆 | rust-brown mansard `roof_rust`; plain curtain-wall entrance | pale beige ribbed metal over black band; concrete frieze, ribbon window, free brick arch, scalloped lintels |
| `liwz` 李文正馆 | door in the E side; plain windows; four full floors 17.3 m + 5.4 m mansard = 22.7 m | main front and 2-storey glass entrance NORTH, brick grid; total must stay below 逸夫馆 (~19 m) |
| `mengmw` 蒙民伟楼 | flat 4-storey box with ribbon windows | sloping coping, blank dark-red brick, mirror curtain wall, steel lattice, chamfered fascia |
| `huanjing` | all orange brick | low part is red-painted with concrete pilasters |
| 84273996 强斋 | grey brick | orange-red brick |
| 84273995 熙春园餐厅 | pitched grey-tile roof | flat roof, white entrance with separate tiled canopy |
| 84273997 荷园 | red brick, 2-storey flats | dark metal mesh, grey brick, white render, moon gate |
| 荷二楼, 生物学馆 and everything x<-290 | not modelled | sections 1-18 |
| `gongzi` 工字厅 halls | xieshan roofs for both main halls (`xie`), no platform | back hall is hard-gable juanpeng; needs veranda, marble platform and steps to the pond |
| `gate_hall` | xieshan; name board at the eave front | gabled roof; board over the inner door 3 m behind; splayed screen walls; lions |
| `gutang` 古月堂 | bigger hall in the WEST court | main 5-bay court is EAST, W court has the 1973 L building; 垂花门; blue-grey dado, green lattice |
| `jiushuili` | louvred dormer + chimney | not visible on the satellite (only one small vent) |

## 28. Not found
Photos of: 生物技术馆, 新化学馆, 人环楼 (B), 临漪榭, 工会俱乐部, 旧水利馆, 旧土木馆, 文西楼, 动振小楼, 档案馆, west gate, rear sides of nearly all buildings (including 西体育馆 back hall at ground level). Published heights exist only for 物理楼. Baidu Baike answers with a captcha and was not used. No year/architect source for 新化学馆, 人环楼, 近春园宾馆, 荷二楼.
