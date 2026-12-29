# bld_axis: east main axis and south-east buildings (for modellers)

Pictures: `ref/bld_axis/` (written below as bare file names; sources in its CREDITS.txt). World metres, x east, y north.
Tags: **seen** = I looked at a photo of it; **sat** = measured on `sat_north.jpg` / `sat_south.jpg` (crops of research/sat.jpg); **pub** = published; **est** = calculated from a photo or a shadow; **assumed** = guess.
Colours are eyeballed/sampled from photos and corrected for light: ±10 %.

## 0. Read first
- **Grid**: all these buildings are turned about +2° (long sides at 1.5..2.3° counter-clockwise from east). Exceptions: 9003大楼 (its OSM rectangle is 5.9°, but the walls run at the 2° grid with stepped offsets), 能科楼BC (curved).
- **Roof lean**: the satellite is not a true ortho. Tall roofs are drawn shifted about 5 m south (and 1-2 m west/east) of their feet. OSM outlines = feet. Take plan from OSM, roof layout from sat, and move roof items back by about 0.12 m per metre of height to the north.
- **`h` in campus.json is too low for most of these** (it looks like an average). Heights to use are in the table. Shadow method: shadow length north ≈ 1.6-1.75 × height (calibrated on 中央主楼, wings published 40 m); error ±15 %.
- Axis line: from the main gate (711,-800) to the centre of 中央主楼 (691,-233). Lawn and paving in front are not in this file.

| Building | OSM id | storeys | h in data | **height to use** | basis |
|---|---|---|---|---|---|
| 中央主楼 wings / centre | 79699845 | 9-10 / 11 | 36.0 | **40 / 50** above plaza | pub 40 m + photo ratio |
| 西主楼, 东主楼 | 79699846, 84653294 | 4, corner tower 5 | 18.4 / 16.9 | **18.5, tower 22.5** | storeys pub; est photo |
| 西配楼, 东配楼 | 743595593, 84653292 | 4 | 12 | **17.5** | storeys pub; est |
| road bridges 过街楼 | 743595592, 79699858 | 1 band over 2-storey gap | 7.8 / 11.9 | **11.5** | est photo |
| links to 中央主楼 | 79699857, 79699868 | over a passage | - | 12 | assumed |
| 主楼后厅 (round) + 2 low blocks | in 79699845; 1312433511/12 | 2-3 | - | 14 / 6 | assumed, form seen |
| 经管新楼 | 937482182 | 5 + glass 3 on top of podium | 7.0 | **29** (podium box 18) | shadow 28-32 + photo |
| 舜德楼 + 伟伦楼 | 84653293 | 6 (OSM), 4-5 | 19.1 | **22 / 20** | est |
| 法律图书馆 廖凯原楼 | 817157928 | 7 | 26.1 | **26** | pub storeys; photo ratio 25.5 |
| 明理楼 | 80341983 | 5 | 14.1 | **20**, ring to 24 | est |
| 公共管理学院 | 226667976 | 5 | 18.9 | 19 | data; storeys assumed |
| 微电子所 | 85553379 | 3 | 13.6 | 14 | data; storeys assumed |
| 纳米科技楼 | 80916524 | 5 | 19.4 | **24** | seen storeys; shadow ≥22 |
| 9003大楼 | 80320310 | 5 (OSM) | 14.8 | **24** | shadow; weak |
| 能科楼A | 84720894 | 4 | 15.1 | 15 | data; storeys assumed |
| 李兆基科技大楼 | 10327870 | 6-10 | 20.6 | **26 / 34** | pub storeys; est |
| FIT | 15536989 | 6 | 18.2 | **24** | OSM storeys; shadow 20-24 |
| 建筑馆 | 80342017 | 5 | 12.8 | **21** | shadow; seen storeys |
| 建筑馆报告厅 | 1113711563 | 1 tall | 6.6 | **12** | shadow |
| 技术科学楼 | 81151484 | 5 | 21.3 | 21 | data; storeys assumed |
| 环境节能楼 SIEEB | 158134858 | 10 | 21.2 | **40** | pub |
| 建筑设计中心 | 226667897 | 4 | 12.7 | **15** | est |
| 美术学院大楼 | 19719020 | 4-5 | none | **25** | shadow |
| 艺术博物馆 | 451335313 | 4 | 19.9 | **28** | shadow 28-31 (no published height found) |
| 主校门 piers / side beams | 1128051495/96 | - | 5.3 | **10 / 5.3** | shadow 10 m; photo ratio |

## 1. 主楼 group (1956-66; storeys, dates and areas pub: tsinghua.edu.cn/zjqh/xyfg/xyjg.htm)
Design by students and staff; 关肇邺, 高亦兰 and others are named (pub, tsinghua.edu.cn news). Soviet-type symmetrical ensemble around the plaza; total 76,871 m². West 1956-57, east 1957-58, centre 1960-66; two storeys were added to the centre around 1999-2001 (pub; sources differ).
**Common skin (seen)**: smooth ashlar-look cladding in warm beige-cream `#D9CDB9` (sunlit `#E9DECB`, shaded `#A79B8A`), rain streaks under cornices, large joints about 1.2 × 0.9 m, base slightly greyer `#BFB3A0`. Flat roofs, dark grey felt `#6B6A66` with raised ribs. Windows are tall rectangles in very dark green-grey frames `#2F3A38`, glass greenish `#7D938F`.

### 1.1 中央主楼 (front faces south to the plaza)
Photos: web_m2.jpg (best front), 清華大學主樓夏天.jpg, Main_building_…JPG, …20190709103617_.jpg, 清華大學自動化系系館中央主樓.jpg (portico close), 清華大學主樓後面.jpg (rear roofs).
- **Plan (OSM)**: front line y -232..-235, x 637..746. Three-part front, symmetric about x=691: end wings (each 4 window bays wide, x 637-654 and 728-746, project forward), recessed links (3 bays each), centre block (13 bays, about 52 m, x 665-717). **seen/sat**
- **Bay module 4.0 m, storey 3.76 m** (est: 8 window rows, facade scaled on the 109 m width).
- **Centre, bottom to top (seen)**: stair flight; white portico; 8 identical rows of windows, one window per bay, about 2.1 wide × 2.2 m high, split into three vertical lights with one transom; bays separated by flat full-height pilasters about 1.3 m wide standing 0.25 m proud; spandrel panels set back, a little pinker `#CDB69E`. A plain flat band at +40 m. Then the **glass crown**: one double-height row, 13 openings about 7 m tall between slim pilasters; the 3 outer panes on each side are pale reflective, the 7 middle ones dark green-grey `#5F7672`. Projecting cornice slab, overhang about 1.2 m, thin green-grey edge, top +50 m.
- **Wings and links**: same windows without the crown; 9 rows visible; cornice with 1 m overhang at +40 m; links are about 1.5 m lower.
- **Portico (seen)**: off-white stone `#EDE8DD`, single storey, about 6.5 m to the top of its flat entablature. Frontal photo: 6 round columns left and 6 right at one-bay (4 m) spacing with a centre gap of about 4 bays; lower one-storey side extensions beyond, with open external stairs visible behind the columns at both ends. Columns plain, diameter about 0.9 m. Dark glazed doors in the gap. Roof terrace behind a low parapet; 6 small white skylight tents near the south edge (sat x 670-678 and 701-710, y about -231).
- **Terrace and stairs (seen/sat)**: portico stands on a terrace about 3.5 m above the plaza; one broad straight flight, about 22 risers, 55 m wide (x 665-717), warm stained granite `#B7A48C`, between y -240 and -247. Curved car ramps on both sides: concave light-paved quarter circles sweeping from (634,-258) and (748,-258) up to the terrace. Two large cedars stand at (656,-255) and (722,-255).
- **Roof (sat, already lean-shifted)**: centre: inner raised penthouse x 680-703, y -211..-221 with a white radar dome (diameter 5 m) at (705,-217) and an antenna mast at (683,-218). East wing: two dishes at (735,-222), (735,-229). West wing: stair box 8 × 12 m at (650,-217).
- **Rear (seen in 主樓後面)**: 主楼后厅, a D-shaped hall (x 672-711, straight sides from y -207 to -166, semicircle to -154); black felt roof, low parapet, plant boxes; between it and the tower a sunk roof with 4 glazed pyramids and blue-tinted barrel skylights (x 681-694, y -187..-206). Low blocks 1312433511 (x 640-672, y -178..-207) and 1312433512 (x 710-732).
- No name lettering on the facade: none visible in any photo.

### 1.2 西主楼 / 东主楼 (mirror pair)
Photos: 清華大學西主樓.jpg, 清華大學西主樓正門_01.jpg (door detail), West_wing_…JPG, West_wing_…_2.JPG, 清華大學東主樓.jpg, East_wing_…JPG, 清華大學東主樓與東配樓.jpg.
- **Plan (OSM)**: long north-south bar about 18 m deep (west x 595-616, east x 763-785), with return wings at both ends turning away from the plaza: south wings y -260..-278 and -252..-270, north wings y -148..-175, about 17 m deep.
- **Wings (seen)**: 4 storeys, storey 4.1 m, base plinth 1 m. One window per bay, about 2.3 × 2.5 m, four vertical lights with a transom; flat pilaster strips between bays; bay about 3.8 m (est). Ground-floor windows barred. Thin cornice, about 0.8 m overhang. Many white air-conditioner boxes under the sills.
- **Corner towers (seen)**: at the plaza corner (west tower x 600-616, y -254..-277; east tower x 767-783, y -250..-270, sat) and again at the north corner (about 13 × 14 m at (603,-170) and (773,-159)). 5 storeys: the four lower storeys read as one giant order: on each street face **3 glazed vertical strips about 2.6 m wide** from first floor to cornice, between square piers about 1.7 m wide and 0.8 m deep; strips have a stone/green-framed grid: per storey a tall light, a small panel below, a wide centre pane with narrow side panes. A door sits at the foot of each strip: 2.2 × 3.2 m, dark, in a moulded stone frame. Heavy cornice at 18.5 m, then an attic flush with the tower walls: 6 small near-square windows per face, plain top band, to 22.5 m.
- Entrances: 3 doors on the south face and a matching set on the plaza face, 6-7 wide granite steps. Brass plates on the piers (dept. names, black text) and globe wall lamps at about 2.5 m.
- **Mid-side door** (West_wing_…_2.JPG): 8-bay facade, 3 dark doors in the middle ground-floor bays, 5 steps. Position on the building not certain.
- **过街楼 over 清华路** (seen in 東主樓與東配樓, 西主樓與西配樓): beige box one storey high (row of about 7 triple windows, cornice) carried over the road on square piers; one wide middle opening for cars, narrower ones for pedestrians; clear height about 7 m. West bridge x 561-572, y -278..-303; east bridge x 811-825, y -268..-297.
- Links to 中央主楼: 23 × 8.6 m at (623,-217), 19 × 8 m at (757,-212), with two long silver ducts/tanks on the east roof (sat). Facade **assumed** like the bridges.

### 1.3 西阶梯教室 / 东阶梯教室
- East, id 817157929: D-shape, flat side on x=783, round nose to x=807, y -200..-226; light grey flat roof with low parapet (sat). West counterpart: rectangle inside the 西主楼 outline, x 572-595, y -216..-230, dark roof (sat).
- pub: single-storey raked lecture halls, 400 seats east, 300 west. **No photo**; assumed: 7 m high, same beige cladding, few high windows.

### 1.4 西配楼 / 东配楼
- L/U shaped 4-storey blocks south of the road (pub: "次L字形楼", 4 storeys). West: x 501-575, y -302..-341; east: x 811-901, y -293..-325. Same skin, windows and cornice as 西主楼 (seen partly in 西主樓與西配樓 left edge and 東主樓與東配樓 right edge). 西配楼 has rows of skylights on its west block (sat x 503-514). Main doors face the plaza side/road (assumed).
- One more Commons photo not downloaded: `File:清華大學東配樓.jpg`.

## 2. 经济管理学院
### 2.1 New building (建华楼 + 李华楼), id 937482182
Gensler, "知识之桥 / Bridge of Knowledge", ground-breaking 2018-12, opened 2021-04-24, about 66,000 m² planned (pub: gensler.com project page; tsinghua.edu.cn/info/1177/83413.htm). Materials pub: **terracotta tile, glass, metal**. Photos web_sem1..9.jpg.
- **Form (seen)**: a long glass bar floats over terracotta podium blocks.
  - **Glass bar**: x 352-490, y -412..-455 (roof on sat). 3 storeys, storey about 4.5 m, soffit about 13 m above ground, top about 29 m. Curtain wall of clear blue-grey glass `#A9BFD6` in thin dark frames; module about 1.3 m; short full-storey dark grey vertical fins/panels staggered from storey to storey (every 5-6 modules); diagonal trusses visible behind the lowest row; thin dark roof edge and a light flat soffit `#B9B4AA` (warm at night). East end cantilevers over an open passage and rests on one round light-grey concrete column, diameter about 1.6 m.
  - **North-west podium** (id corner x 350-430, y -400..-409 north face): terracotta box about 18 m high, sunlit `#C4532F`, shaded `#8E3A26`, large tiles with fine joints; upper row of **round-arched windows** (3-4, about 4.5 × 7 m), lower row of large rectangular glazing, black frames. On the west side (web_sem5) the glass bar overhangs it by about 6 m.
  - **Teaching/research blocks**: vertical terracotta strips of irregular width alternating with full-height dark-framed glass, 4-5 storeys (web_sem3, web_sem4). The south wing (x 457-491, y -455..-517) has a pale metal roof edge and faces a sunken court with broad dark stairs on its west side.
- Main fronts: west to 学堂路 (web_sem5) and north to the lawn (web_sem1). Small wall lettering at the north side of the terracotta end wall (web_sem7, unreadable).
- **Glass footbridge** east to 舜德楼 at (497,-441), about 14 m long, one storey, at about +11 m (web_sem8; sat).
- Roof: near-white paving in 5 m squares `#E3DED2` with grey ducts, many condensers and two wells; parapet about 1.2 m.

### 2.2 舜德楼 (west part) and 伟伦楼 (east part), id 84653293
Photos: 清華大學舜德樓.jpg, ShundeBuilding.jpg, WeilunBuilding.jpg, School_of_Economics_…JPG.
- **伟伦楼, front east to the axis (seen)**: huge flat cream fascia `#E4DFD0`, about 4 m deep and 45 m long, over an open forecourt; it carries a **triangulated concrete space grid** open to the sky (sat x 643-658, y -446..-487) on tall round light columns (diameter 1.4 m) at the south-east; to the right a windowless grey granite wall `#83888A`; behind, a cream tiled facade with small paired windows, an arched centre window, blue glass strips, a low granite porch and the characters **伟伦楼** (small dark metal, above the arch). A curved low wing with small square windows closes the south. "SCHOOL OF ECONOMICS AND MANAGEMENT" in small dark metal letters on the granite wall.
- **舜德楼 (seen; front most likely north, photo position (525,-437))**: 5-6 storeys, pale ivory mosaic tile `#DEDCD2` with full-height pilasters that have a thin recessed white strip; window bays with dusty-pink tiled spandrels `#C9AFA8`; bay about 4 m. Entrance: 4-storey recess of dark blue glass, two giant grey granite columns with ring joints, and a free-standing **brown marble frame** `#5E4438` with a vertical plaque **舜德楼** in gold; beneath, "SCHOOL OF ECONOMICS AND MANAGEMENT" on a steel band; 8 steps; banner across the frame is temporary.
- **Roof (sat)**: green-and-white painted roof terraces `#8FBFA6` on the east third and south bar; oval concrete roof (25 × 18 m) at (568,-450); curved light-grey hall roof (x 528-545, y -450..-487); open concrete pergola frames at the west; planted court in the middle.

## 3. 法律图书馆 = 廖凯原楼, id 817157928
web_lawlib.jpg (perfect frontal elevation: copy it), web_liao2.jpg. pub: 25,000 m², 7 storeys + 3 basements, started 2016-07, opened 2018-09-09; law library inside since 2019-05 (tsinghua.edu.cn/info/1177/22642.htm; architect not found).
- Size 53 (E-W) × 47.7 m (N-S). **Main front west to 学堂路** (seen + matched: 纳米科技楼 is at the right edge of the photo, i.e. south).
- Facade, scaled to 47.7 m width: total 25.5 m. Zones from the top: two rows of slabs 4.2 m each; continuous ribbon of blue glass 2.2 m high; one row 6.7 m; one row 4.2 m; glazed ground floor behind. **Pale travertine-like stone slabs** `#DDD5C8`, 0.9-2.8 m wide, staggered between rows, separated by full-height window slots 0.7-1.1 m wide with dark frames and blue glass `#2F7FC4` (sky reflection; use `#5C87A8`). South fifth of the facade: separated by a continuous 1.6 m glass strip, its rows are shifted down about 3.3 m.
- Entrance slightly left of centre: dark flat canopy 14 m wide at +4.3 m, dark glass doors, plain light stone walls on both sides, 3 steps.
- Lettering: upper left corner, **廖凯原楼** (metal, about 0.7 m) with "Leo KoGuan Law Building" below, standing off the slots.
- Other sides: same slab pattern (web_liao2 shows two sides); the comb of slab edges shows on the west in sat. Roof: cream with N-S ribs, square dark light well 14 × 14 m at (388,-497), pipes and plant around it.

## 4. 明理楼 (法学院), id 80341983
清華大學明理樓.jpg, 清華大學法學院.jpg, School_of_Law_…JPG. **Front east to the axis.** Year/architect not found.
- pale grey-white small tile `#D3D4D2`. Lower 2.5 storeys: open colonnade of round grey granite columns (diameter 1.3 m, slight taper, ring capital, dark rough granite pedestals 1.8 m high at the stairs), spacing about 8 m; coffered soffit. Behind it: arched-pediment windows, black grid glazing. Entrance: tall glazed bay under a segmental beige stone pediment with panel **明理楼** (engraved, dark, calligraphy with small signature), 9 granite steps.
- Upper 2 storeys: closed tiled wall with groups of 3-4 paired dark windows; above the entrance a 9 × 8 m blue glass field framed by two columns with the round law-school emblem (scales, black/white, about 3 m).
- **Roof landmark (seen/sat)**: free-standing concrete ring, diameter 20 m, centre about (661,-615), carved with ornament on its outside, on a square open frame, about 4 m above the roof. Blue-grey glass roof over the west hall (x 638-645, y -606..-626). North and south square blocks with grey flat roofs.

## 5. 公共管理学院 (伍舜德楼), id 226667976
Photos: 清華大學伍舜德樓.jpg, School_of_Public_…_2.jpg, _3.jpg (entrance only; no full facade).
- Entrance on the **east side**, at the notch about (609,-571) (photo position + sat). 5 granite steps; steel-and-glass vestibule with sliding doors, tilted glass canopy on white steel beams, round red emblem 1 m wide. Left: grey granite wall `#7B7D7C`, panel 1.2 × 0.8 m, with metal letters **公共管理学院 / SCHOOL OF PUBLIC POLICY & MANAGEMENT** and round emblem; black polished granite pier; small silver 伍舜德楼 on it. White tile above; glass bay with white horizontal louvres projecting at first floor.
- Sat: long glazed lean-to strip along the east side (x 603-611, y -524..-565); silver metal roof on the south part (y -571..-592); grey flat roof with plant. Other facades **assumed**: ivory tile, ribbon windows, 5 storeys.

## 6. 微电子所 (集成电路学院), id 85553379
清華大學微電所.jpg (entrance, south-east side by photo position). Beige-pink exposed-aggregate panels `#C9B8A8`, about 2.7 × 1.2 m, wide dark joints; blank wall above; recessed entrance 6 m wide with steel-framed glass doors, 6 white steps, two light plaques. Rest **assumed**: 3 storeys, few windows (clean-room building). Sat: hall 57 × 28 m with a white ridge roof strip (x 492-544, y -561..-573), glass strip and long duct on the north; silencers/tanks at the west (x 480-488).
Neighbours without names and without photo: 85553747 (561,-593) and 1066880985 (502,-611): low grey roofs, 5-7 m, part with blue sheet metal at (521,-606).

## 7. 纳米科技楼 (清华-富士康纳米科技研究中心), id 80916524
清華大學富士康納米科技樓.jpg (from the north-west), web_lawlib.jpg right edge.
- 52 × 50 m, 5 storeys. **Tan sandstone-look cladding** with fine horizontal courses `#B4926C` (sunlit `#CFAA7E`). North face: small square windows in irregular pairs, lower storey set back under a projecting upper body. **West face**: grid of cream metal frames, 4 upper levels, bay about 6 m, filled with glass and brown horizontal louvres, rising above the roof as an open frame. North-west corner stair shaft with louvred openings.
- Roof (sat): open cream concrete/steel frame grid over most of the roof, white terraces beneath, L-shaped glass roof (x 370-379, y -565..-597, then east), round-ended drum with dark roof (diameter 14 m) at (403,-575). Main entrance: west or south, not seen.

## 8. 能科楼 A-D
清華大學能科樓.jpg = **building A, south front** (photo position (392,-709)): grey washed-stone render `#A8A39A`, 3-4 storeys, brown window frames. Entrance bay projects: ochre render `#C49A5E` with a big round-arched window, three white tilted plaques with gold characters **能 科 楼** fanned over the arch, brown glazed doors, 4 steps, red brick paving. 60 × 15 m.
- BC (83785990): **no photo**. Sat: rectangular grey block x 366-393 plus a ring segment (outer radius 16 m) around a blue-tinted glass dome (diameter 9 m) at (403,-647). Assumed 3 storeys, same render.
- D (1060192245): **no photo**; 29 × 13 m, grey flat roof, 2 storeys assumed.
Related Commons title: `File:清華大學曾憲梓樓.jpg` (taken near here; not matched to an OSM outline).

## 9. 9003大楼, id 80320310
**No photo found.** Plan 160 m long, stepped C open to the north with end wings x 466-488 and 602-625. Sat: grey flat roofs; middle third (x 523-570) is higher with a set-back penthouse; roof fans in rows; dense evergreens in front; entrance on the **south** centre with a light paved drive at (541,-668) (sat). From memory only (assumed): home of 精密仪器系. Assumed look: 5 storeys at 4.2 m, light grey/beige render `#C6BFB2`, regular windows 1.8 × 2.0 m on a 3.6 m bay, wide entrance steps.

## 10. 李兆基科技大楼, id 10327870
web_lsk.jpg, 清華大學機械工程學院院樓.jpg (west entrance), 清華大學李兆基科技大樓2.jpg (north-east corner), 清華大學李兆基科技大樓.jpg. pub: about 110,000 m², 4 basements, 6-10 storeys, 2012-12 to 2015-10.
- **Skin (seen)**: cream-white stone `#E8E3D8` in long horizontal slabs 1.2 × 0.6 m; deep window reveals; dark frames; blue-green glass. Pattern by storey: top row narrow windows (1.5 m wide on a 2.5 m rhythm), rows below double windows 2.8 m wide on a 5 m rhythm; storey 4.4 m.
- **West front**: forecourt 40 m wide, 17 m deep (between the arms at y -740 and -780); 5 visible rows plus a set-back glass attic with a sloping steel louvre canopy. In the middle a **steel porch**: 4 pairs of dark grey raking piers, ribbed glass roof, shallow pediment, fascia with bronze **李兆基科技大楼 / Lee Shau Kee Science and Technology Building**; two broad sets of light steps.
- **North-east corner**: 5 storeys; north face has continuous glass bands with dark horizontal louvres over an open ground floor; a big projecting steel louvre pergola on the roof edge; name vertical in dark letters on the east face near the corner, English in 3 lines below.
- Roof: beige paving, many plant groups; big court x 431-497, y -737..-782. South bar assumed taller (8-10 storeys).

## 11. FIT (信息科学技术大楼), id 15536989
FIT樓.jpg (from the south-east stepped corner). Horizontal building: alternating light grey granite bands `#BDB8B0` (about 1.4 m, panels 1.2 m) and full-width window bands with 4-5 dark horizontal louvre blades (about 2.4 m); storey about 3.9 m; 5-6 bands; corner raised on square granite piers over an open ground floor. The stepped look in the photo follows the four 8 m plan steps at the SE corner (658..674, -777..-803). Main entrance assumed west (court opening at (563,-758) with white canopy and oval skylight hall, 28 × 16 m, sat).
Roof (sat): cream south terrace, open pergola frame x 585-625 and dark plant deck; grey bars north and east; planted court.

## 12. 科技服务楼 (清华大学出版社), id 226669002
**No photo found.** 47 × 14 m, long side N-S, at (323,-673). h 9. Assumed 3 storeys, grey-beige render, plain windows.

## 13. 建筑馆 (梁銶琚楼), 建筑馆新馆, 报告厅
- **建筑馆, id 80342017, front west to the axis**. 清華大學建築館整體照.jpg (whole), Architecture_Hall_…JPG (entrance). About 1995 (assumed from "1994 plan", pub tsinghua news). 5 storeys in plain cubic blocks; **white wall tile** `#DAD8D0` with dark joints about 1.0 × 0.35 m; small windows with projecting tiled hoods. Middle recessed with a sloping glass strip at the top (sat: atrium x 742-757). In front of it a free **grey granite portal** `#74756F`, about 24 m wide × 9 m high, 5 m deep, shallow gable in the middle, square piers, raised red-tiled porch with 6 steps; cream plaque with black calligraphy **建筑馆 written right to left**, hexagon emblem below; green glass screens to left and right.
  Roof (sat): several white dishes on the north bar (x 765-790, y -437); blue solar panels at (806,-488); cream paved terrace at the SE (x 818-830).
- **建筑馆新馆, id 743595594** (782,-460): **no photo**; 27 × 26 m box in the courtyard, plain dark-grey flat roof with a small raised box (sat). Assumed 3 storeys, 13 m, glass/metal.
- **报告厅, id 1113711563** (清華大學建築館報告廳.jpg): pinkish beige panels `#B9A491`, 2.4 × 1.8 m, open joints; quarter-circle drum rising above, clad with thin vertical fins; portico on the street side with a triangulated concrete soffit and one square pier; tall narrow dark window slots; dark sign box **建筑馆报告厅**; raised granite terrace 1.3 m with 8 steps. Sat: curved light band, tilted square skylight.

## 14. 技术科学楼 (逸夫技术科学楼), id 81151484
Technology_and_Science_…jpg (mostly behind ginkgo/plane trees). Front west to the axis. Pale grey-beige tile, horizontal parapet, 5 storeys (assumed); **glazed pyramid with exposed cream steel frame** on the roof, about 13 m square, at (750,-613) (seen + sat) over the entrance hall. Roof (sat): grey felt; orange-tan paved terrace at (780,-590); square block with a dark light well (12 × 16 m) at (815,-589); white link roof (806,-622). Not downloaded: `File:清華大學逸夫技術科學樓.jpg`, `File:Technology and Science Building of Tsinghua University 2.JPG`, `… 3.JPG`.

## 15. 环境节能楼 SIEEB, id 158134858
SIEEB_Northwest.JPG, SIEEB_Southwest.JPG, web_sieeb1/2/3/5.jpg. Mario Cucinella Architects + Politecnico di Milano, 2006, 20,000 m², 40 m high (pub: archdaily.com/880371; alustory.international-aluminium.org).
- **U open to the south**; north bar x 864-920, y -595..-611, arms x 864-882 and 904-921 to y -650.
- **North face (seen)**: one flat sheet of **cobalt blue glass panels** `#2F4C9A`, 56 m × 40 m, square grid about 1.3 m; about 10 rows of small dark windows in groups, irregular; ground 3 storeys at the left (east) cut open as a glazed entrance hall with steel trusses. Clear glass base strip.
- **West and east faces**: silvery double skin of horizontal glass louvres `#C3D0CF`, stepping back to the south.
- **South side**: each arm steps down in terraces; every terrace has long **steel cantilevers with PV panels/louvres** sloping out over the glass, plants hanging down. Clear glass, bamboo-brown blinds. Sat: PV rows on the west arm y -620..-645, east arm y -619..-651.
- White steel ring sculpture on the lawn at the NW corner.

## 16. 建筑设计中心 (伍舜德楼, 清华大学建筑设计研究院), id 226667897
清華大學建築設計研究院有限公司.jpg, 清華大學設計中心樓_伍舜德樓.jpg. 4 storeys (rows of openings, est).
- A **free-standing leaning wall** of beige-pink granite slabs `#CBBFB3` (1.0 × 0.8 m, dirty joints), about 11 m high from first floor up, with only 6-7 small square porthole windows in white frames and one white balcony at the right. Entrance below: dark glass canopy on two round light columns, red LED sign with the institute name, rough grey stone garden wall with a small 伍舜德楼 plate. To the left, behind a gap, a glazed corner stair with silver horizontal louvres.
- Photo position is west/south-west of the building and sat shows a detached wall 2 m in front of the west side (x 861-863), so the slab wall is taken as the **west front** (inferred).
- Roof (sat): long light-blue-grey metal roofs running E-W, white strips, sunk terrace at the south (x 876-905, y -532..-540), rounded SE corner. South facade assumed: fully glazed with horizontal louvres.
- Do not mix it up with 公共管理学院, which also carries the name 伍舜德楼.

## 17. 美术学院大楼, id 19719020
Perkins+Will, 2004-05, 62,000 m² (pub: tsinghua.edu.cn xyjg page). web_art.jpg, Thu_School_…jpg, Tsinghua_University_Academy_…jpg.
- **Skin (seen)**: pink-beige granite `#C3A48C` in big slabs about 1.8 × 0.9 m, deep horizontal joints, almost windowless long walls with a gently rising parapet line; slanted glass prisms (dark bronze mullions, clear glass) push out at the corners and beside the entrance.
- **Entrance**: canopy = large tilted **oval steel ring with parallel beams**, on raking V columns; glass wedge tower beside it; gate letter "A". A long, sloping glass facade runs away from the canopy.
- Lettering: **清华大学美术学院** (metal, calligraphic, with round emblem and English line) high on the long stone wall. By the oval and the view, this is the east end/south-east corner facing the ring road (inferred).
- **Roof (sat)**: grey; rows of light boxes and four greenish sawtooth skylights per hall; **metallic blue-grey half-barrel roofs** along the south edge of the west part (x 860-918, y -458..-468) and of the east part (x 938-1022, y -495..-508); four courts; sloping pale-violet metal strip along the east edge (x 1041-1056); curved low glass front bulging north to y -397. Middle roof 25 m, west part about the same.

## 18. 清华大学艺术博物馆 (黄如论馆), id 451335313
Mario Botta + CABR; 2002 competition, built 2012-16, opened 2016-09; 30,000 m², 4 storeys + 1 basement, volume 156,000 m³ (pub: iaa-ngo.com/?p=6014; tsinghua.edu.cn/info/1363/80900.htm). web_tam5.jpg (best), web_tam1.jpg (aerial), web_tam2.jpg, Beijing_Haidian_IMG_5966…jpg (east end), 清華大學藝博館.jpg and singhua_University_…jpg (west/south).
- Rectangle 155 × 58.4 m. **Main front/portico at the east end and the east half of the south side**; pub "north-south symmetric".
- **Skin (seen)**: pink-beige stone in alternating thin courses: light `#CBA99B`, dark `#A87F74`; course about 0.45 m, irregular dark bands. No visible windows in the main walls.
- **Upper box**: overhangs everything, about 12.5 m high (est), soffit about 14-15 m, top 28 m. At the east end it is split into **two prongs** by a slot about 9 m wide (y -198..-207, from x 988 eastwards) with a dark glass link; each prong about 24 m wide.
- **Long recess in the south (and north) wall** of the box, about 105 m long: behind it a dark glass strip; in front hang **15 stone cubes** (seen on the south), each about 5 × 6 m, gaps about 1.5-2 m.
- **Lower part**: solid stone podium in the west half with one large rectangular opening; in the east open hall: **round columns** in the same striped stone, diameter about 1.6 m, on top a thinner dark steel neck about 2 m high carrying the box; 8 along the south edge, 2 per prong at the east end plus inner ones; large stone-clad square cores and dark glazing behind.
- West end: the box corner overhangs a glazed corner room.
- **Lettering (silver metal)**: east face of the south prong: logo "TAM"; east face of the north prong: 清华大学艺术博物馆 + "TSINGHUA UNIVERSITY ART MUSEUM"; also near the top at the west end of the south side: TAM logo + name in 3 lines.
- **Forecourt**: round pool/gravel disc 24 m wide at (993,-242) in a paved square (x 962-1032), polished steel rock sculpture; faceted bronze-coloured steel sculpture 后羿射日 at the east end; rusty frame with mirror panels at the west corner.
- **Roof (sat)**: beige paving `#B8AE9C`; about 100 small skylight boxes in a strict grid (8 rows, step about 8 × 6.5 m) and **8 large square glass skylights 9 × 9 m** in 2 rows (y about -192 and -218; x 916, 948, 980, 1013); 4 cooling units at each west corner.

## 19. Construction site between museum and 美术学院, ids 1371214611, 1371214608, 1371214609
Sat only: fenced site x 925-1062, y -255..-340. Concrete raft with an **oval ring wall 48 × 23 m** centred (973,-297), white western strip with two core boxes (22 × 11 m each at (941,-280) and (942,-318)), tower crane with yellow jib, OSM outline 71 × 41 m at (1024,-287). The satellite predates completion; what was built is **not found**. An art-school new building competition is mentioned by the arts library (2026), not confirmed for this site. Suggested: model as a site with 3 m white-blue hoarding, slabs, one crane; or leave a neutral 4-storey volume (assumed).

## 20. 主校门 (OSM "东南门" (725,-803); popular name 东门)
Main_gate_of_Tsinghua_University.JPG (south), Main_gate_…_from_inner_side.jpg (north). Faces south. 胡绍学, 祁斌, 姚红海, 宋海林; opened 2001-04, gift of Hong Kong alumni; "二校门 turned by 90°", double columns on the north and south sides, 8 columns, all granite (pub: tsinghua.edu.cn/info/2030/78871.htm, /1365/81268.htm).
- **Two separate piers**, no lintel between them. Clear road about 13.5 m (x 704-717.5), pier about 4 (E-W) × 6 m (N-S), centres (701.5,-800) and (720,-800), height 10 m.
- Pier (seen): warm grey granite `#B3A698`; body with deep horizontal grooves about every 0.9 m; on the south and on the north side **two round smooth half-free columns** (diameter 1.0 m, no capital) = 8 in total; on the road side a round-arched niche with three small square holes above and a bracket lamp with 4 globes; top: stepped block cornice in 2 steps, overhang 0.7 m.
- **Side wings**: flat granite beam, 5.3 m to the top, 1.4 m deep, running outwards from each pier (west to x 685, east to x 737) over pedestrian passages; low guard rooms with dark glazing behind (OSM L-shapes).
- **Name wall**: free-standing granite slab, 7 m long (sat, (710,-827)), about 1.7 m high and 0.6 m thick, 6 panels; **清华大学** in black Mao calligraphy on the south side; school motto 自强不息 厚德载物 on the north. It stands in a round bed (diameter 13 m; sat green disc) inside a paved roundabout ring, daylilies, white tulip-pattern cast fence 0.6 m, narrow brick path from the south.
- White tubular crowd barriers, automatic folding gate, blue traffic signs. Red-brown brick pavement with light granite grid lines.

## 21. Missing from campus.json: 液晶大楼, directly NE of the main gate
清華大學液晶大樓.jpg (from the crossing (682,-684)), also Main_gate_…JPG right edge. Not in `buildings`, but it frames the gate and the axis. Sat outline: main mass about x 737-803, y -697..-778, courtyard in the middle, curved forecourt at (755,-790); further unmapped triangular building x 830-910, y -690..-725.
- 5-6 storeys, white square tile `#E2E1DC` with thin pink-beige double stripes at every floor, ribbon windows with black frames, narrow slit windows, a round glazed stair drum with flat cap on the west side, stepped volumes to the south; blue corrugated bicycle shed along the north side (x 735-787, y -688).

## 22. Not found
- No photo: 9003大楼, 能科楼BC and D, 科技服务楼, 建筑馆新馆, 西/东阶梯教室, links beside 中央主楼, the construction project. Only entrances: 公共管理学院, 微电子所. Only a partial view: 西/东配楼, 技术科学楼.
- No published height for the museum, 美术学院, 李兆基, 经管新楼, the main gate. Architects/years for 明理楼, 廖凯原楼, 建筑馆, 技术科学楼, 设计中心, 纳米楼, FIT not found.
- web_tam/web_sem/web_sieeb pictures are professional photos: visual reference only.
- Picture count is above the 45 per agent asked for (45 + 6 from Commons, plus web pictures): the last six Commons files were the only ones found of the gate, 纳米, 微电子, 液晶, 技术科学楼.
