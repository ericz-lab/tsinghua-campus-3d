# Seats, tables, bins (座椅、桌凳、垃圾桶)

All pictures: `ref/seats/…jpg` (sources in `ref/seats/CREDITS.txt`). World frame metres, origin 大礼堂. Dimensions are **estimated** from the photo (known plate 300x100 mm, paving bricks, people) unless marked published. Accuracy of coordinates read from the alumni maps: about ±4 m.

## 0. Corrections to our model (do first)
1. **Delete every bench around the 大礼堂 lawn and at the sundial 日晷.** None is seen in any photo:
   - S edge / sundial: `official_sundial_view`, `sundial_lawn` (2006), `lawn_south_plaza` (2015). The sundial stands alone on its granite slab, lawn behind, paving in front. **seen: no bench**
   - W and E edges, full length: `official_lawn_view` (high view from the south, official photo, date not checked): only trees, black lamp posts, some bicycles. Also `ref/aud07`, `aud11`, `aud21`. **seen: no bench**
   - Hall front / steps: `ref/aud13`, `aud24`, `official_lawn_view`: steps, two lamp plinths, grass, no bench. People sit on the steps or on the grass. **seen**
   - The complete 2016 map of the 80 gift benches (`gift2016_map_all`) and the 2019 map of 101 more (`gift2019_map`) have **no bench at the lawn**. **published**
2. Tsinghua's own bench is not a generic park bench. It is cast iron + 5 thick red-brown slats, always with a **bronze plate 300x100 mm**, in a small paved recess beside the walk (type A/B). Newer areas use granite + timber built-in seats (types D–M).

## 1. Places where NO seat is seen (leave empty)
| place | evidence |
|---|---|
| 大礼堂 lawn S / W / E edges, sundial, hall front | above |
| 二校门 both sides | `ref/gate00…gate17`: flower urns/tubs, white low railings only |
| 清华学堂, 科学馆, 一教 fronts | `ref/sci*`, `lawn_south_plaza` |
| 主楼前广场 (693,-307) | `main_square_2021` (granite paving, lamps, conifers); `main_mall_lawn*`: hedge + bollards, no bench distinguishable (distance; benches under the side trees cannot be excluded) |
| 新清华学堂 W plaza (330..396,-275..-225) | `xinqinghua_plaza`: open granite plaza, steps, lamp pillars |
| 五四青年广场 (594,-38) | `may4_plaza`: stone steps and low rubble wall, no bench in the frame |
| C楼 W front | Commons `清華大學C樓` (2022): bicycles, hedges, no outdoor tables in frame |

## 2. The 2016 alumni benches (80 pieces; seen + published)
Announced 2015-09-25, installed before the April 2016 anniversary; numbers 2016A241…2016A320. "清华路南侧、西操场东侧及附近". Sources: tsinghua.org.cn/info/3251/23998.htm, /24010.htm.

### Type A: bench WITH back  (`gift2016_bench_back`)
- 5 back slats + 5 seat slats, straight, running along the length; each about 90 x 35 mm, 15–20 mm gaps, edges rounded, small round bolts. Back leans about 15–20°, slightly curved frame line; slat ends project about 0.12 m past the frames.
- Two cast-iron side frames, black: arched feet spreading outward, a second arch under the seat joined to the lower arch by a short vertical web, one bolt in the centre; frame tips stick out as small round knobs above the top slat. Flat feet bolted to paving. **No armrests.**
- L about 1.5 m, seat depth 0.45, seat height 0.43, total height 0.85.
- Colours: slats red-brown stained `#7A3B26` (lit `#A5705C`, weathered patches `#5B4A48`); iron `#17171A`.
### Type B: bench WITHOUT back  (`gift2016_bench_backless`)
- 4 slats, 90 x 40 mm, about 0.42 m wide, H 0.43. **Three** cast-iron X/arch frames visible, so L about 1.8–2.0 m. Slats `#6B4A33`, sunlit `#9A7450`; square metal bolt plates on the slats.
### Plate (both types) (`gift2016_plate`, `gift2015_plate_100x300mm`)
- **100 x 300 mm published.** Bronze, `#6B4630` ground, raised letters and border `#B98A5C`; aged `#554049`. Set **flush in the paving** in front of a front corner of the bench (seen in both photos), not on the backrest.
- Layout: left third = round university seal; thin vertical line; right = 「座椅捐赠 Bench Donation」 small, name large, department + year, a one-line quotation, same in English; serial top right. Real donors' names are on the photos: **use a neutral text or illegible relief, do not copy names.**
### Setting (seen in the two photos; plan drawing `gift2015_type_*`)
- Paved bay about 2.2 x 1.2 m cut into the lawn/hedge, same grey concrete brick as the walk (herringbone / stretcher, 200x100), long axis parallel to the walk.
- Low dark-green steel rail left and right of the bay and along the lawn: square posts with ball caps, two horizontal bars, H about 0.40, `#1F4A3A`. Drawing for the east part shows a low light-grey granite kerb round the bay instead.
- Designed: east 清华路 = type A (back to the lawn, facing the road, north); west 清华路 = type B; 西操 = slats between two granite end blocks (see type I). **Which type stands at which number is only known from the design drawing**, the two photographed benches carry no number.
### Coordinates (read from `gift2016_map_*`, checked against the satellite; machine-readable: `ref/seats/benches_2016_world_xy.json`)
- 清华路 E part, S side, y -304…-310: x = 192, 213, 232, 244, 248, 265, 283, 287 | (学堂路) | 349, 353, 371, 384, 388, 404, 414, 418, 434, 438, 456, 465, 469. (pairs 4 m apart are two neighbouring benches) → type A
- 清华路 W part, S side between road and canal, y -422 (E) … -441 (W): x = -234, -248, -260, -282, -312, -328, -348, -369, -390, -412, -432, -455, | -487, -501, -522, -538 → type B
- Along the canal towards 二校门: (-69,-361) (-132,-403) (-155,-415) (-162,-419), parallel to the road
- N side at the corner by 近春园: (-236,-398) (-223,-394). (The 续园 garden was built here in 2018–19; they may have moved.)
- 西操 E side, W of the library, facing the track: (-121,186) (-120,168) (-118,143) (-117,119) (-116,102) (-115,86)
- 西操 W side N of 西体育馆: x -239, y 221, 216, 210, 204, 199
- Round 西体育馆: (-285,168) (-277,162) (-267,164) (-255,174) (-284,181) (-280,181); S of it (-254,110) (-254,104) (-252,95) (-251,90) (-245,90) (-241,90)
- 图书馆老馆 SW corner lawn path: (68,68) (68,63) (60,75) (60,69) (60,63), two facing rows
- Lawn S of 古月堂/工字厅: 7 pieces in a loose group round (-174,-222) (±10 m)
- N shore of 荷塘 by 工会俱乐部: (-327,-116) (-323,-116)

### Older benches (before 2016)
Half-log bench: a split trunk about 1.6 m long, 0.3 m wide, on two log stumps, grey-brown `#6E5F50`; seen as "existing state" on 清华路 S side E part and 西操 E side (insets in `gift2015_type_east_road`, `gift2015_type_xicao_east`). Replaced 2016. Do not use in a present-day model.
A 2010 scheme (「百年校庆 千椅流芳」, `adopt2010_render_benches`) is only a rendering of a catalogue bench with a plate on the back; no photo shows it was built. Do not use.

## 3. The 2019 alumni seats (101; seen + published)
Source tsinghua.org.cn/info/3251/24083.htm (2019-06-25), counts are published. Yellow map pins in the photos are the plate positions, not part of the seat. Plate `g19_plate`, `gift2019_plate_closeup`: bronze-brown metal, about 0.25–0.30 x 0.09, four corner screws, ON the timber or granite.
Zone positions from `gift2019_map` + building names.

| type | where, number | picture | build |
|---|---|---|---|
| D curved granite seat, timber top WITH back | W楼 = 紫荆公寓14–17号楼 courtyards (x 229..559, y 947..1024), 8 | `g19_Wlou_curved_back` | planter wall of light granite, H 0.42; seat of **cross** slats 60x50 mm set radially, about 1.8 m long, 0.45 deep; back = 2 long horizontal boards on 2 grey flat steel posts, top 0.85. Wood `#A9693F`/`#8A6B55` |
| E same without back | W楼, 7 | `g19_Wlou_curved_flat` | cross slats flush on the curved granite wall |
| F ring round a tree | 校河二期 (about 40,750), 2 | `g19_river2_tree_ring` | open granite ring about 4 m dia, H 0.42, W 0.4; two arcs with radial timber slats `#C06A2E` |
| G brick planter seat | 至善路 W part, N/S pavement zone pin near x -360, y 236; 至善路 W part spans x -510..172, y 217..268; exact spots not published, 14 | `g19_zhishan_planter_seat`, `news19_zhishan_road` | 2 red-brick planters 1.2 x 1.0 x 0.85 with vertical ribs and granite cap; between them a 2.7 m seat: openwork brick front, cross-slat timber seat, low back about 0.7 |
| H brick block seat | 至善路, 8 | `g19_zhishan_brick_block` | brick box 1.5 x 0.55 x 0.45, chequer openings in the long sides, timber lid of 6 long slats in a frame. Brick `#B5532E`, weathered timber `#8A7768` |
| C granite table + 4 stools | courtyard of 1–4号楼 (x -36..88, y 269..445), 8 sets | `g19_dorm1-4_table_stools`, `news19_dorm_table` | see below |
| K long curved seat / L-shaped | same courtyard, 4 curved + 4 long | `g19_dorm1-4_curved`, `g19_dorm1-4_long_L` | solid light-granite wall H 0.42, W 0.45, timber slats on top; long ones 6–8 m |
| J plain granite bench | 青桐林广场 (between the dorms and 校河, N of 至善路; about x 95..190, y 275..440), 10 | `g19_qingtong_granite`, plan `news19_qingtong_plan` | slab about 2.4 x 0.42 x 0.12 on 3 granite blocks, H 0.42; polished top, flamed sides `#A6A6AA`. Plan item 11, in rows along the W path; planter seats at the S entrance; two sunken round theatres with granite step seats `news19_qingtong_theatre` |
| I slats between granite end blocks | 绿园 (x -579..-471, y -425..-217), 7 | `g19_lvyuan_granite_ends` | two granite end blocks 0.45 x 0.45 x 0.45 with one rounded outer top edge and a square key-pattern relief; 5 long slats 1.5 m, `#775B43`. Same idea as the 2015 西操 drawing |
| L L-seat round a tree pit | 绿园 by the white cottage, 2 | `g19_lvyuan_L` | granite wall, brown slats, ramped end |
| M timber lid on a granite block | 绿园 in front of the double-eave pavilion, 8 | `g19_lvyuan_wood_on_granite`, `pavilion_granite_seats` | granite block about 3 x 0.45 x 0.42, half its length covered with 5 slats |
| N round timber drum | 主楼西侧 garden (W of 西主楼, x about 520..556, y -280..-160), 6 | `g19_mainW_round`, `news19_mainW_drums` | dia about 1.2, H 0.42, sides taper inward to the base, vertical slats, top of parallel slats. On grey gravel. The news text calls the seats here 可旋转木座椅 (rotating) |
| O timber cube + grey blocks + deck | 主楼西侧, 1 + 2 long | `g19_mainW_wood_block`, `g19_mainW_deck_long`, `news19_mainW_blocks` | timber deck, blue-grey stone blocks 0.45 high alternating with slatted boxes |
| P curved two-step seat | 主楼西侧, 2 | `g19_mainW_curved` | vertical-slat face, H 0.42 and 0.75 |
| Q red-brown wave seat; seat ring round a tree | 主楼东侧 garden (E of 东主楼 / between main wing and E wing, about x 750..850, y -260..-150), 2 + 2 | `g19_mainE_wave`, `news19_mainE_wave`, `g19_mainE_ring_tree` | dark red timber `#5A2A1A`/`#46281E`, vertical slats, H 0.45, wave about 10 m; ring = open C, inner dia about 3 m, thick rounded ends |

### Type C in detail: the campus table set (most useful repeated object)
- Two generations of the same design:
  - 2015 / 2021 (`rest_area_tables_bin`, `tables_stools_snow`): square top with **chamfered corners**, about 1.0 x 1.0 x 0.05, polished light granite/terrazzo; 4 legs, each a cluster of thin black steel posts, frame under the top; 4 stools with 4–6 short slats, two double-post legs on small base plates.
  - 2018–19 (`g19_dorm1-4_table_stools`): square top 1.0 x 1.0 x 0.08, flamed light grey granite `#C9C7C6` with an incised border line; 4 black square steel legs 50 mm, lattice rail under the top; H 0.75. Stools 0.50 x 0.36 x 0.42: 3 slats 110 x 45 mm `#BD8A57`, 4 black legs joined at the ground by a flat bar.
- **Seen at:** 情人坡憩园 (OSM polygon x 146..173, y 208..243): grey-brown brick square under a grid of trees, **at least 8 sets**, about 6 m apart, globe lamps, one bright-green bin, pergola on the edge. The photo's geotag (235,233) is about 70 m east of that polygon; the scene matches the polygon. Also 1–4号楼 courtyard. The snow photo has no location.

## 4. Other seats seen
- **情人坡 pergola** (145,248), `qingrenpo_pergola_benches`, Feb 2021; also visible in `rest_area_tables_bin` background: piers of thin dark-grey brick about 0.6–0.7 m square on pinkish granite plinths about 0.55 m high, dark timber beams and rafters, thick twisted climber stems (wisteria assumed). Between the piers **backless slat benches**: 5 long slats, about 1.5 x 0.40 x 0.43, `#9A6B3F`/`#4A3A30`, two legs each of paired black steel posts on base plates, standing on a granite kerb. June: roof fully leafed.
- **紫荆雕塑苑** (783,623), `zijing_sculpture_park_bench`: small backless slat bench, same steel legs, about 1.2 m, beside the brick path.
- **世纪林** N side (about 704..795, 487..598), `news19_shijilin_bench`: black steel frame bench with orange-brown slats beside the crazy-paved slate path; low grey brick walls with stone caps also serve as seats.
- **观荷台, class of 1937** (-318,-224), E shore of 荷塘, `guanhetai_stone_seats`: two corner sets: a grey-green marble cube about 0.6 m, engraved in green 「一九三七级校友立」, with two granite slab benches (about 1.1 x 0.32 x 0.42, slab 0.12 thick, two square legs) at right angles; between them a **round stone table** (dia about 0.8, H 0.75, turned waisted pedestal) and **drum stools 石鼓凳** (dia 0.32, H 0.42, carved), pale grey `#C9C9C4`. Sandstone/granite slab floor.
- **一亭** (229,-73), `yiting_pavilion_benches`: natural-brown log pavilion; benches between the columns: dark timber, seat of short cross slats, low back rail 0.15 above the seat, H 0.45.
- **荷塘月色亭** (-331,-164), `hetangyuese_pavilion`: red hexagonal pavilion with red balustrade-benches (panels of green lattice) between columns. Same kind at 闻亭 (-51,-15), `wenting`: red lattice rail about 0.5 high. 绿园 pavilion: low red bench rails (`pavilion_granite_seats`).
- 自清亭 (-82,-30), `ziqingting`: open pavilion, stone kerb only in the frame.
- 理科楼 courtyard: curved granite-edged grass amphitheatre steps, `ref/bld_*` aerial photo (official campus photo); seats = the steps.

## 5. Litter bins
| type | where / date | description | picture |
|---|---|---|---|
| twin sorting bin | W楼 courtyard, 2018–19, **seen** | two square boxes side by side, each about 0.42 x 0.42 x 1.0, dark grey-brown top half with opening; left lower half grey 其他垃圾, right lower half blue `#1E9CC8` 可回收物; white pictogram panels; coloured poster on the side | `news19_Wlou_bins` |
| green plastic bin | 情人坡憩园 2015, **seen** | bright green `#1F9B3E` box about 0.5 x 0.45 x 0.95, pitched lid | `rest_area_tables_bin` |
| wooden-slat bin | 绿园 pavilion, 2019, **seen** | single brown slatted box about 0.45 x 0.45 x 0.9, dark flat cap, `#6A3F2A` | `pavilion_granite_seats` |
| dark-green cabinet with arched pale outline and small roof | W lawn road, near (-20,-128), 2015, seen but **probably** a double litter bin | H about 1.1, `#16302A` with cream line | `lawn_sw_bin` (left edge) |
| 240 l wheelie bins, 4 colours | behind buildings, since May 2020, **seen** | blue 可回收, green 厨余, red 有害, dark grey/black 其他; standard about 0.58 x 0.73 x 1.07 (assumed) | `bins_wheelie_4colour`, `bins_wheelie_green` |
| purple collection kiosk | staff housing area, 2019, **seen** | purple steel frame and roof, green/blue/grey doors, about 5 x 1.2 x 2.4 | `bins_kiosk_community` |
| clear twin tubes with steel rings | **indoor**, library only | do not place outdoors | `bins_library_indoor` |

Rule for placement (**assumed**, no plan found): one twin bin at road junctions and dormitory courtyards, one wheelie group behind a building; none on the lawn or in front of the sundial.

## 6. Modelling priority
1. Remove lawn benches. 2. Type A + B + plate + green rail at the coordinates in section 2 (use the json). 3. Table set C at 情人坡憩园 and 1–4号楼. 4. Pergola with benches at 情人坡. 5. 观荷台 stone set. 6. Types D–Q in their gardens. 7. Twin bins.

## 7. Not found / open
- No photo of a purple outdoor seat (紫色座椅), seats at a bus stop, C楼 outdoor tables, 六教 outdoor seats, 学堂路 benches, post boxes or outdoor drinking fountains. Do not model them as fact. The 2016/2019 lists place none on 学堂路.
- All dimensions except the plate are estimates. No maker's drawing found.
- Coverage: of about 640 outdoor photos in photos.json, 32 were opened for this topic at 1280 px, plus the ~120 pictures the other topics had already downloaded and ~150 from tsinghua.edu.cn / tsinghua.org.cn. The shared Commons queue was too slow (about 25 s per picture) for all of them, so "no seat" is proven only for the places in section 1.
- The number of 2016 benches still standing today is unknown; donations run 10 years for the 2019 set (published), for 2016 not stated.
