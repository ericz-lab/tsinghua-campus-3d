# Street furniture, signs, monuments, sculptures, gates, fences, bridges

World frame: x east, y north, metres, origin 大礼堂. Pictures are in `ref/street/` unless a folder is given; `mpNNN.jpg` = pictures of https://www.meipian.cn/1vmlt0ae (58 campus sculptures, photographer's own list, Jan 2019).
**Accuracy.** `geo` = photo geotag (phone GPS under trees: ±5-15 m; it is where the photographer stood, so the object is 2-8 m in front). `sat` = read from the satellite crop (±1.5 m). `osm` = OSM point/polygon. Sizes marked *est* are scaled from a person, bicycle, door or satellite; ±15 %.
Overview sheets, open these first: `sheet_lamps_gates_zoom.jpg`, `sheet_old_quarter_lamps.jpg`, `crop_crook_lamp.jpg`, `sheet_sculptures_1/2/3.jpg`, `sat_gates.jpg`.

## 0. Corrections to the current model
1. **Sundial is too big.** `blender/props.py` builds it 2.6 m high. A child of about 1.5 m beside it reaches the cap slab with her hand; total is about **2.0 m (±0.2)**. See 2.1.
2. **Crook-lamp globe is clear, not milky.** It is a clear ribbed (prismatic) glass/acrylic ball with a visible bulb; it hangs from the arm on ONE side of the pole and the straight pole continues above the arm. See 1, type A.
3. **No double-globe lamp was found** in any lawn or old-quarter picture I opened. The multi-globe lamps are type B (five balls, main axis) and the four-ball stone/iron pairs at building doors (type H). Use `twin_lamp` only if its source photo is known.
4. 祖龙广场 has **no dinosaur**: it is a small brick plaza named after a game company. 蒋南翔, 梅贻琦, 叶企孙, 陈岱孙 and most other busts are **indoors**: do not place them outside. No 世纪钟 or 火炬 sculpture was found on campus (the objects are the 清华世纪鼎 tripod and the bell in 闻亭).

## 1. Lamps
| Type | What | Dimensions (est) | Colour | Where | Evidence |
|---|---|---|---|---|---|
| **A crook globe** 单球弯臂灯 | Straight black round pole; thick lower sleeve with a short conical shoulder; near the top two small horizontal brackets hold a separate semicircular crook tube; one ball hangs from its end under a flat black cap. Pole ends plain 0.45 m above the arm | pole 4.0 h; sleeve 1.15 h x 0.16 dia; upper pole 0.10 dia; crook tube 0.03 dia, arc 0.52 wide; ball 0.40 dia, centre 3.3 above ground and 0.72 from pole axis | satin black `#17191a`; ball clear, greyish `#cfd2cc` at 35 % opacity, bright bulb inside | Both long sides of 大礼堂 lawn (standing in the grass just inside the kerb), the lanes of the old quarter, and the brick dormitory courts south of 至善路 | **seen** `crop_crook_lamp.jpg`, `ref/aud07.jpg`, `ref/aud11.jpg`, `ref/bld_student/Dormitory_area_of_Tsinghua_University_5.JPG` |
| **B five-globe** 五球灯 | Thick black pole with wider base, a cross of four short arms each carrying an upright ball, and a fifth ball higher in the centre | 5.0 h (person 1.7 m at the West Main Building door scales it 4.6-5.5); balls 0.40 dia; arm reach 0.55; pole 0.16, base 0.25 x 1.0 h | black `#15161a`; balls cream-yellow `#eadfa4` (day, unlit) | All of the main axis: both sides of the mall from the main gate (710,-790) to the plaza, around the plaza lawns, in front of 西主楼 / 东主楼 | **seen** `ref/bld_axis/清華大學主樓前廣場.jpg`, `Main_building_of_Tsinghua_University_20190709103617_.jpg`, `School_of_Law….JPG`, `清華大學西主樓.jpg`, `Main_gate…from_inner_side.jpg` |
| **C road lamp, single arm** | Plain grey tapered steel mast, short upward arm, flat cobra head | 8 h, arm 1.2-1.5; mast 0.20 to 0.10 | galvanised grey `#8f9496`, head `#b9bcbb` | 清华路 west part, 学堂路, 新民路, 至善路, 紫荆路; one side only | **seen** `View_near_west_gate…JPG`, `Main_Street…JPG`, `East_Main_Street…JPG`, `ref/bld_student/Dormitory_area_of_Tsinghua_University.JPG` |
| **C2** | As C, smaller curved round head on a white-grey mast | 6 h | `#c4c7c6` | 紫荆 C楼 square and sports ground (348,688) | **seen** `ref/bld_student/清華大學C樓.jpg` |
| **D trumpet post** | Black round post ending in an upturned black cone with a flat rim | 4.0 h, cone 0.55 dia x 0.55 h | `#1b1c1d` | Dormitory yards of the 紫荆 area | **seen** `ref/bld_student/Dormitory_of_Tsinghua_University.JPG` |
| **E shepherd's crook with bell shade** | Black pole, full crook, bell-shaped metal shade | 3.8 h, shade 0.40 dia | `#17191a` | Beside the notice boards inside the west gate (-745,-415) | **seen** `View_near_west_gate…JPG` |
| **F lawn bollard lamp** 草坪灯 | Black square post, glazed upper third with a flat overhanging cap | 0.95 h x 0.22 sq | `#1c1d1e`, glass `#d6d2c0` | In the hedges of the mall (690..725,-560..-700) and at the dry fountain | **seen** `View_near_main_building…JPG`, `清華主樓前旱噴泉.jpg` |
| **G lantern towers** | Red-brick square shafts with a faceted black-steel/green-glass lantern on top | 8 h, shaft 1.6 sq, lantern 1.8 h x 2.2 wide | brick `#a5503f`, frame `#22282a`, glass `#7fa39a` | Steps of 新清华学堂, west side (396,-250): a pair | **seen** `ref/bld_center/New_Tsinghua_Auditorium.JPG` |
| **H door lamps** | 老图书馆 west door: pair of blue-grey cast columns with four balls and one above. 新水利馆 door: similar, cream balls, on the stair walls. 科学馆: black wall lanterns | 1.9 h without plinth | `#4c6173`; balls white | At those doors only | **seen** `ref/lib05.jpg`, `ref/bld_west/清華大學新水利館.jpg`, `ref/sci02.jpg` |
| **J in-ground lights** | Two rows of floor lights below the main gate name wall (since April 2019) | flush | - | (706..715,-829) | **published** https://www.tsinghua.edu.cn/info/1660/32815.htm |

**Spacing.** Lawn, type A: seven banner pairs are visible along the 127 m west side in `ref/aud07.jpg`, so about **20 m** (est); the balls hang toward the lane, away from the grass, in `aud07`. East side also has a row, thinner, with white-and-dark banners (`ref/people/web_vest18_sundial_group.jpg`). Mall, type B: about 18-20 m in both rows, opposite each other (est from `清華大學主樓前廣場.jpg`). Roads, type C: 30-35 m (**assumed** from mast height; only one or two masts are ever in frame). On 学堂路 the poplars hide the masts.

**Banners 灯杆道旗** (**seen**): two flags per pole, one each side, held by a white or black bar at top and bottom. Type A poles: 0.55 x 1.1 m, bottom edge 1.75 m above ground. Purple `#4a2378` with white calligraphy 清华, vertical "Tsinghua University" and magenta flowers `#b8307f` (`aud07`); or purple `#5b2a6e` + orange-red `#d8452c` with 自强不息 厚德载物 (`aud11`, `tb02`). Type B poles: 0.6 x 1.7 m, bottom 2.2 m, purple `#7a2e86`, pink `#e79aa6` or white-grey. Type C poles near the west gate: 0.6 x 1.5 m at 3.5 m height, purple and cyan. Use banners on every type A pole on the west side of the lawn, every second type B pole.

## 2. Monuments of the old campus
### 2.1 日晷 sundial (1920)
- Position: **(12.6,-184.9)** `sat`, on its slab tongue inside the south edge of the lawn. Slab geometry is in `research/ground.md` section 1; no bench near it (`research/seats.md`).
- Total height **2.0 m** (est, see 0). Shape from below, square plan, faces turned 4.5° with the lawn axis:
  1. bottom moulded base 1.13 m wide x 0.48 h: plain foot, carved bead band, heavy projecting cornice;
  2. plain plinth block 0.88 w x 0.25 h with a chamfered top;
  3. bell-shaped carved body 0.83 h, 0.86 wide at the foot, swelling into scroll volutes at each corner, 0.46 wide at the top; on each face an oval cartouche with a scrolled mask above;
  4. plain cap slab 0.47 w x 0.11 h;
  5. disc 0.35 dia x 0.07 thick, tilted about 50° from horizontal, growing out of a carved leaf-and-scroll foot; thin pointed steel gnomon through the centre, 0.45 long in total, sticking out on both sides.
- Disc faces north/south: seen from the south you see its lower face, with the hall behind.
- Inscriptions: south face 行勝於言 (two columns, traces of gold `#b09243`), north face FACTA NON VERBA, sides 庚申級立 and CLASS 1920 (**published** https://www.tsinghua.org.cn/info/1760/12858.htm, **seen** south, side).
- Marble: `#b9ae98` in shade, `#d8cfbb` in sun, dark weathering in the carving `#8c8271`, yellow stains.
- **Seen** `ref/seats/official_sundial_view.jpg` (best), `ref/seats/sundial_lawn.jpg`, `ref/people/web_vest18_sundial_child.jpg`, `web_vest18_sundial_group.jpg`, `2021年清華日晷霧景.jpg`, `2021年清華日晷雪景.jpg`, `Sundial_at_THU.jpg`, `web_first_monuments.jpg`.

### 2.2 Portrait statues that really stand outdoors
| Statue | Position | Description and size | Evidence |
|---|---|---|---|
| 闻一多 (1986, sculptor 钱绍武) | foot of the 闻亭 hill, about (-45,-28) **assumed** from "闻亭山下" | Seated, pipe in hand, rough red granite `#a86a63`, 2.3 h x 1.3 w, on a black polished base 2.4 x 1.4 x 0.3. Behind it to the right a dark green-black granite wall 4.2 w x 2.6 h in 5 x 3 tiles `#2f3f3d`, gold running script. Pale granite platform, one step | **seen** `Вэнь_Идо.jpg`; **published** https://www.tsinghua.edu.cn/info/2030/78706.htm |
| 朱自清 (1987) | **(-180,-25)** `geo`, east/north-east bank of 水木清华 pond | Seated on a rock, long gown, white marble `#c9c6bd` with grey weathering, 1.6 h, low base 1.0 x 0.8 with inscription; bare earth and yellow stone around, pond behind | **seen** `清華大學朱自清像.jpg`, `web_statue_zhuziqing_pond.jpg`. A second geotag (2,-207) is wrong |
| 马约翰 | **(-246,101)** `geo`, south of 西大操场 / near 西体育馆 | Seated on a rock with bow tie and shorts, pinkish grained granite `#b98f7c`, 2.4 h; black polished plinth 2.2 x 1.8 x 0.45, gold text; black pebble bed with grey granite kerb, cypress row behind | **seen** `馬約翰像.jpg` |
| 吴晗 | **(-427,-191)** `geo`, on 荒岛 by 晗亭 | Standing, arms crossed, legs merge into the block, brownish-pink stone `#a98c78`, 2.6 h, no plinth, small shrubs at the foot, grey slab ground | **seen** `清華大學吴晗雕像.jpg` |
| 孔子 | **(-327,-211)** `geo`, SE corner of 荒岛 | Standing, hands folded, pale granite `#d2c9b4`, 2.6 h, low black base; inside a round clipped hedge 5 m dia x 0.8 h with stone kerb; slab path around | **seen** `清華大學孔子像.jpg`, `web_statue_confucius.jpg` |
| 国学四大导师 (梁启超 王国维 陈寅恪 赵元任) | **(927,-247)** `sat` (dark slab at x 910..921, y -247 is its wall), lawn on the south side of 艺术博物馆 | Four standing bronze figures 2.1-2.3 h, dark `#4a4f4c`, on a long rough white granite block 5.5 x 1.2 x 0.7; behind them a pale stone wall 10 x 3.4 m `#cfc9b8` with vertical inscriptions; purple plate on a stalk in the grass | **seen** `國學四大導師雕像.jpg` |
| 施滉 | relief on the outside wall of 三教 (342,-103) `geo`, plus an older plaque inside the old library | Bronze head on white marble slabs, about 4 x 2 m | **seen** `web_shihuang_relief.jpg` |
**Indoors, do not place outside** (**published** https://www.edu.cn/html/e/tsinghua/statue, https://www.tsinghua.edu.cn/info/2060/61179.htm, https://www.tsinghua.edu.cn/info/1177/108046.htm): 梅贻琦, 蒋南翔 (校史馆), 叶企孙 (三教 lobby), 梁思成 (建筑馆), the 11 humanities scholars (人文楼 lobby); 陈岱孙, 华罗庚, 张子高, 陶葆楷, 孟昭英, 曹本熹, 刘仙洲, 张维, 冯友兰 are also listed as indoor busts. 李文正 is a library building, no statue found.

### 2.3 Steles, tripods, fountains
| Object | Position | Description and size | Evidence |
|---|---|---|---|
| 王国维纪念碑 (1929, design 梁思成) | north end of 一教, foot of the slope, about (-40,-212) **assumed** from "一教北端后山" | Tall grey stele, body **7 尺, about 2.3 m** (published), 0.85 w x 0.25, on a stepped base 0.6 h; straight slab path 1.8 m wide between two clipped hedges and stone kerbs leads to it from a paved court; low curved retaining wall behind; two big conifers | **seen** `WangGuoweiStele_Front.jpg`; **published** https://www.tsinghua.edu.cn/info/2030/78706.htm |
| 清华英烈碑 | **(-135,14)** `geo`, north slope of 水木清华 | Natural brown rock about **2 m** high (published) on top of a terrace; front wall 9 x 1.2 m of white marble with a long black name panel 7 x 0.8; paved viewing court with a 0.8 m granite wall in front | **seen** `清華大學英烈碑.jpg`; **published** https://www.tsinghua.edu.cn/info/1182/88146.htm |
| 三一八断碑 | **(-85,18)** `geo` | Broken round column remnant inside a curved wall; a grey slanting explanation slab 0.9 x 0.7 lies in front, green lettering. Only the slab is seen; the column shape is **assumed** | **seen** (slab) `三一八斷碑.jpg` |
| 三院遗址 monument (2016) | (-65,75) `geo` 40.00313,116.31748 | low monument on the lawn south of the library | position only; https://www.tsinghua.edu.cn/info/1181/43644.htm has photos |
| 西南联大纪念碑 replica | **(231,168)** `geo`, by 学堂路 next to 校团委广播台 | White square concrete frame 2.2 x 2.2 x 4.0 h, open to the front with stepped reveals, holding the black round-topped stele; black vertical plates 1.7 h on the side; stands on a rust-red round plate 5 m dia; rubble wall behind | **seen** `清華大學複製的西南聯大紀念碑.jpg` |
| 清华世纪鼎 (2000) | **(72,-224)** `geo`, court between 旧水利馆 and 旧土木馆 | Square bronze ding **2.0 h, mouth 1.67 long**, green-black `#3f4a45`; white marble truncated-pyramid base about 1.0 h, 1.9 sq at the foot; in a rectangular lawn **8 x 4 m** (published; it looks nearer 8 x 8 in the photo). Round it a ring of **11 fan-shaped granite slabs, each with a white marble drum 0.40 dia x 0.40 h**, linked by small reddish stones | **seen** `清华世纪鼎.jpg` (drums look nearer 0.5); **published** https://blog.sina.com.cn/s/blog_5922c71e0100qkrl.html |
| 1919 fountain 养源 | **(589,-38)** `geo`, 五四青年广场 in the wood SW of 综合体育馆 | Pentagonal white-marble basin 4 m across x 0.55 h with round urn-shaped bowls on the corners, slim column 2.9 h with a ring top (16 jets, dry). Granite paving, hedge 0.4 h, picnic tables behind | **seen** `1919级喷水塔正面养源.jpg` |
| 1922 fountain | in front of 逸夫馆 main door, water basin, about (-20,125) **assumed** | Dark green-black bronze, two bowls: lower 1.1 dia at 1.3 h, upper 0.6 dia at 2.1 h; total 2.3; rough square block below; in a shallow square basin | **seen** `mp021.jpg`, `web_first_monuments.jpg` |
| 人间天使 (魏小明) | **(147,291)** `geo`, green north of 北院 (情人坡) | Verdigris winged figure `#6fa58f` 1.8 h, on a dark sword with a coiled snake 3.6 h; octagonal grey base 2.4 across x 0.45; total 5.8 | **seen** `清華大學人間天使.jpg`, `mp096`, `mp097` |
| 智者乐水 仁者乐山 (2002) | **(78,-58)** `geo`, lawn before 新水利馆 | Leaning red-brown granite slabs 4.2 h `#a87664` + bundle of five bent stainless pipes from its shoulder to the ground, forming 人 | **seen** `智者樂水仁者樂山雕塑.jpg`, `mp018` |
| 悟 (2001) | **(82,-190)** `geo`, lawn south of 清华学堂 | Cast-steel open book lying tilted, **2.0 x 1.3 m**, 0.5 thick, a face rising from the cover, dark bronze-grey `#6f6a5c`, tiled with small characters | **seen** `mp024`, `mp025`; **published** https://www.tsinghua.edu.cn/info/2030/78804.htm |
| 荷塘月色砚 | SE corner before 老图书馆, about (75,95) **assumed** | Brown-grey carved natural slab 3.2 x 1.4 x 0.8, lying | **seen** `mp032-035` |
| 铜鼓 + 桂韵 stones | **(-560,-448)** `geo`, south of 清华路 just east of the west bridge | Upright bronze drum disc 2.2 dia x 0.3 `#8a5b36`, rust-stained, on two feet and a pale stone base 2.6 x 0.6; grey stone walls behind | **seen** `mp009`, `mp010` |

### 2.4 Inscribed stones (natural boulders, red or green carved characters; all positions `geo`)
| Stone | Position | Size est | Evidence |
|---|---|---|---|
| 清芬挺秀 华夏增辉 (1981) | (-84,-232), across the small bridge south of 工字厅 | 2.0 w x 2.4 h x 0.9; tan-pink granite `#b08f77`, red text | **seen** `清華大學70週年…石.jpg` |
| 清华常青 (1949级) | (301,-325), lawn SW of 学堂路 x 清华路 | 3.4 w x 1.9 h, grey fissured limestone on a second rock, black plate | **seen** `清華常青石.jpg` |
| 三峡石 | (-690,-420), inside the west gate | not opened | position |
| 人文日新 | (-320,-307) | not opened | position |
| 1923级 stele | (-348,-229) | not opened | position |
| 槲树寄深情 | (-236,-372) | not opened | position |
| 1948级 lawn stele | (27,-40), slope left of 大礼堂 door | small | position |
| 五彩奇石 | (501,-31), before 何善衡馆 | not opened | position |
| 清华北大友谊长在 | (211,181) | not opened | position |
| 十年树木百年树人 | (693,-433), mall | small, low | position |
| 擎天柱 灵璧石 (2011) | on the main axis south of 综合体育馆, 灵璧石广场 (osm x 545..719, y -122..-13), about (690,-60) | **12 m high, 110 t** mushroom-cloud shaped grey rock, bed of 马蔺 around it | **published** https://www.tsinghua.edu.cn/info/1177/119415.htm; not seen |
| "两弹一星"精神刻石 (June 2025) | directly south of that rock | **3.6 w x 0.8 d x 0.7 h**, open-book shape, grey-white granite, dark red letters | **published**, same page |
| 紫荆雕塑苑 name rock | (783,623) | 1.4 w x 3.6 h, warm white `#cdbf9f`, red vertical characters | **seen** `紫荊雕塑苑.jpg`, `mp066` |
| 地质之角 | osm x 199..230, y -97..-2, north of 四教 | nearly 300 rocks 0.3-3 m, one 38 t granite; seven upright hexagonal basalt columns set as the Plough | **published** https://m.thepaper.cn/baijiahao_15366558 |
More names and years: https://zh.wikipedia.org/wiki/清华大学校友纪念物.

### 2.5 Pavilions
| Pavilion | Position | Form | Evidence |
|---|---|---|---|
| 闻亭 | **(-51,-15)** `geo`, hill top | Hexagonal, one grey-tile roof with strong upturned corners, ball finial, red columns, green/blue painted beams, red rail; the big bronze bell (dark olive `#5c5f45`, 1.7 h x 1.1 dia, wavy rim) hangs in it. 5 m across, 6 h | **seen** `清華大學聞亭.jpg`, `聞亭古鐘.jpg` |
| 自清亭 | **(-85,-33)** `geo`, pond east bank | Square, green columns, blue/green/red painted beams, black name board, pale stone bench-wall between columns | **seen** (from inside) `清華大學自清亭.jpg` |
| 晗亭 / 临漪榭 | (-432,-237) osm, west shore of 荒岛 | Long red-columned gallery with a square pavilion at each end, tan-grey tile roofs, white stone terrace in the water, 22 m long | **seen** `清華大學晗亭.jpg` (Commons calls it 晗亭; the photo shows the whole waterside group) |
| 荷塘月色亭 | (-331,-164) `geo`, NE of 荒岛 | on the pond edge | position only (picture not fetched: `commons.py get street "File:荷塘月色亭.jpg"`) |
| 零零阁 | (-417,-298) osm, 5.2 h | - | position only |
| 一亭 | (229,-73) `geo`, by 二教/泥沙实验室 | hexagonal, timber | **published** (wiki list) |
| 绿园 pavilion | in 绿园, west of 近春路, north of 清华路, about (-520,-380) **assumed** | Hexagonal, double roof, grey tiles with green edge, red columns, white stone steps; white garden wall with small lattice windows next to it | **seen** `web_lvyuan_pavilion.jpg` |
| 鸣鼓亭 | (-193,-931) osm | - | not seen |

## 3. Modern sculptures (centenary exhibition 2011 and later gifts)
All **seen**; heights est. Each has a small name plate: purple `#5d2d82` sloped slab on a grey stone wedge 0.45 x 0.35 x 0.35 in the grass.
**West and centre**
| Name | Where | Form | h |
|---|---|---|---|
| 华 `mp001` | SE of 气象台, by the canal, about (-425,30) assumed | red stone, inverted stepped pyramid of brackets on a stepped base | 2.8 |
| untitled orbit `mp002-3` | same place | mirror-steel disc with ring, black base | 2.2 |
| 地平线 `mp004` | same place | dark bronze twisted blades on a rust cube | 2.4 |
| 无尽 `mp006-7` | NW corner of 近春路 x 清华路, about (-478,-420) | pale sandstone stack of "paper" + a second low piece | 4.5 |
| 灵动的水 `mp014-15` | west shore of 荷花池 | black granite slab with round hole and ripples | 2.2 |
| 携手 `mp008`, `清華校友紀念物雕塑_攜手_.jpg` | **(-125,-680)** `geo`, south gate of 胜因院 | two pairs of bronze hands on a stone block | 1.8 |
| 月光 `mp019-20` | outside the east gate of 清华附小 | bronze moon-lute with gears | 5 |
| 异质同构 `mp028-29` | lawn east of 数理楼 | steel cube frame on its corner, bronze man inside | 4 |
| 万物之源 `mp026-27` | 日新路, west of the 精仪系 door | steel ring and arch | 3 |
| 记忆的华彩 `mp098` | green north of 北院, near 人间天使 (147,291) | grey stone stele with half fan | 2.6 |
**Main axis and sports halls**
| Name | Where | Form | h |
|---|---|---|---|
| 星光旅行者 `mp011` | plaza lawn, east side, about (735,-320); visible in `ref/bld_axis/East_wing…JPG` | white marble sail of vertical slats | 3 |
| 凝聚的风景 `mp012-13` | plaza lawn, east side | white marble cube with waves | 2.2 |
| 栋梁 `mp016-17` (2001) | green south of 建筑学院 | grove of about 10 stainless columns with basket tops | 5 |
| 毕业时刻 `mp022` / 奋进 `mp023` | 东(综合)体育馆 south door, west / east side | bronze graduates throwing caps / bronze diving goalkeeper on green block | 3 / 3 |
| 行健 (李象群, 1986级) `mp030-31` | before the blue-white west stand of 东大操场, on the axis of the entrance walk; `ref/bld_center/Gymnasium….JPG` | nude bronze runner on a pale 3 m pillar | 2 + 3 |
**艺术博物馆 / 美术学院** (lawns around x 900..1045, y -260..-120)
历史之轮 `mp039` (mirror torus on a rust arc, 4 h); 莲说 `mp041` (steel lotus pod lying in the round pool **(992,-242)** `sat`, 13 m dia x 27 m wide sunken court, 2.8 h); 能量中心 `mp043` (rust steel beams, 6 h, walk-in); 一竿风骨 `mp045` (bamboo-coloured steel fan, 3 h); 后羿射日 `mp047` (green bronze archer on rock, 5 h); 行者 `mp049` (dark bronze rider, 4.5 h); 生之欲 `mp052` (coloured DNA ribbons pink/green/yellow on a glass cube and black base, 6 h; it stood at (-204,77) by an old geotag but the photo shows an open car park, position **not confirmed**); 互动装置 `mp054` (stack of rings, 5 h); 城市屏风 `mp055` (rust frame with 24 turning mirror panels, 4 x 6 m); 磁力 `mp056` (dark horseshoe magnet, 2.2 h, against the pink stone wall); 一二三抓金鸡 `mp057` (rust boy with rooster, 2.2 h); 两面 `mp059` (thin bronze figure, 3 h); red door frames `mp061` (3 h); 黑洞与白洞 `mp037` (white and black stone crescents, 2 h). Individual positions are not published: scatter 10-20 m apart on the lawns south and east of the museum (**assumed**).
**紫荆雕塑苑** (osm polygon x 568..791, y 603..701, wood and lawn north of 东大操场): name rock at (783,623). Satellite shows light objects at (642,658), (680,652), (663,636), (713,625), (736,629) and a paved spot at (731,674); curved path from (628,633) to (655,664). Works: 毕业生, 旅程, 平衡, 惑鱼, 风采 (steel flame), 开放的内在空间, 开放的空间 (red columns, 3.5 h), 人文视窗, 海明威, 无限 (red band ball, 2.4 dia), 幸福之环 (dolphin ring), 接力者, 天空 (stone table on three legs, 3 h), 湛如 (relief wall 4 x 2.5), 飞翔的思想 (stone half-face, 2.2 h), 伫 (green bronze horse, life size), 三轮车 (stone tricycle, 2 h), 世界, 同步: `mp067-mp095`. Which work is on which spot is **unknown**.
东大操场 north green: 时间旅行者 `mp063` (black column with a lens, 3 h).

## 4. Gates
| Gate | Position | What it looks like | Evidence |
|---|---|---|---|
| **主校门 / 东门** (faces south; 2001, 胡绍学 et al.) | axis x 710.5; piers `sat` at x 701..704 and 717..720, y -803.5..-796; clear road 13 m | Beige-grey granite `#b7ab97`. Two tall blocks, each a pair of thick round columns N and S (**eight columns in all, published**) under a heavy cornice, about 3.0 x 7.5 m on plan, **9 m high**. From each an entablature wing (flat, 4.6-5.2 high) runs outward, over a pedestrian opening, to an L-shaped guard house: osm outlines W (687.1,-790.5)(687.8,-804.2)(706.6,-803.3)(706.3,-796.9)(693.6,-797.5)(693.3,-790.2), E mirrored (736.2..718,-789..-803.5) | **seen** `ref/bld_axis/Main_gate_of_Tsinghua_University.JPG`, `Main_gate…from_inner_side.jpg`, `web_gates.jpg`; **published** https://www.tsinghua.edu.cn/info/2030/78871.htm, https://www.tsinghua.edu.cn/info/1365/81268.htm |
| its name wall 卧壁 | centre (710.5,-828) `sat` in a round island: lawn 12.5 dia, paved ring to 16.5 dia, small shrub pots outside | Low granite wall **8.0 m long, 1.0 thick, 1.5 high** `#b9a48c`, black 清华大学 in 毛 script on the south face, 校训 on the north. Older photos: planted beds cut by a brick path with a white 0.4 m lace fence; satellite (newer): plain lawn | same |
| visitor tents there | `sat` (730,-818) 14 x 5 m, and (690,-828) 5.5 x 4.5 m | white gable tents | `sat_gates.jpg` |
| **西门** (1933) | osm (-762,-426); on 清华路, facing west to the city street | One big square-headed portal: pale stone-faced mass `#c6bcab` in large smooth blocks with stepped shoulders falling to both sides, stepped corbels in the opening, vertical fluting next to it, gold 清华大学 in 毛 script, flag on top; two stone lions; round white flower urns with red flowers. Est. 9-10 h, opening 5 w x 6 h, 16 wide, 2.5 deep. Satellite: small roofs at x -772, y -417 and -428, side walls at y -408 and -439, two white tents: portal centre about (-771,-423), **inferred** | **seen** `清華大學西校門.jpg`, `web_gates.jpg`; **published** (stone, lions) 1365/81268 |
| **南门** (成府路 end of 学堂路) | gate beam `sat` x 364..375, y -1009; two white ticket booths 4 x 5 m at (363,-1028) and (382,-1027); osm (379,-1010) | Plain modern: long flat pale lintel on square piers 5.5 h, white vertical name board 0.7 x 3 m with black 清华大学 on the east pier, sliding steel grille gates | **seen** `20030511015336…jpg` (2003), yellow circle in `web_gates.jpg` (2016) |
| **西北门** (cars, at 近春路 x 至善路) | osm (-512,244); booth roof `sat` (-511,255) 13 x 8 | Red-brick pier 0.9 sq x 3 h `#b5533a` with white vertical name board; steel fence. The pink circle in `web_gates.jpg`; assigning it to this gate is by its place on the drawing, **not certain** | **seen** (tiny) |
| **北门** (to 荷清苑) | osm (-164,738); roof `sat` (-168,741) 10 x 5.5, white | light canopy over a lane beside the school sports ground | satellite only |
| **东北门** (紫荆, 双清路 side) | osm (802,622) and (777,606); 无障碍服务亭 hut at (768,601) 15 x 4 | road 11 m with a white boom shelter | satellite only |
| **新东门** (2016+), 清华路 east end | osm vehicle/foot gate (1054,-253) and (1051,-142); at the time of `清零政策…jpg` (2022, (1030,-17)) a white gable tent hall 12 x 6 x 5 with side tents, stainless folding gate 1.1 h across 20 m, 5 km/h signs | **seen** the tent gate only | `清零政策封鎖清華大學.jpg` |
| **西南门** | osm (-277,-1145); booth `sat` (-281,-1140) 6 x 5 | - | satellite only |
| 东南门 | osm names the main gate point (725,-803) 东南门 | same as 主校门 | osm |
| 照澜院 gate, 附中北门, 油库门 (-731,-323), 艺博专用通道 (1064,-201) | osm points | plain service gates **assumed** | - |
| **二校门** | see `ref/gate00-17.jpg`; white urns on feet along the front, white low railing across | own model exists | **seen** |

## 5. Fences, walls, barriers
| Type | Dimensions, colour | Where | Evidence |
|---|---|---|---|
| Road separation fence (the common Beijing one) | White tubular steel, 0.8-1.0 h, modules 3 m, hoop tops or flat rails with vertical bars, dark rubber feet; yellow reflectors on posts | 清华路 centre line at 二校门, main gate lanes, front of 西主楼 | **seen** `Street_in_front_of_former_gate…JPG`, `ref/tb01.jpg`, `ref/bld_axis/清華大學西主樓.jpg` |
| Black-yellow lane cones / posts | 0.7 h, striped, along the yellow centre line every 6-8 m | 清华路 at 二校门 | **seen**, same |
| Red-yellow traffic cones with tape | 0.7 h | west gate bike park | **seen** `View_near_west_gate…JPG` |
| White lace flower-bed fence | 0.4 h | main gate island (older) | **seen** |
| Low grey-white bollards | 0.35 h, round, on the plaza edge; white stone block with a no-entry sign | 主楼前广场 | **seen** `ref/bld_axis/清華大學主樓前廣場.jpg` |
| Clipped hedge + concrete kerb instead of a fence | 0.6-0.8 h | both sides of 学堂路 and 清华路 | **seen** `Streetview….jpg` |
| Pale rendered garden wall with balusters | 1.6 h | south side of 清华路 near 二校门 | **seen** `Street_in_front_of_former_gate…JPG` (right edge) |
| Green steel mesh sports fence | 4 h | courts on 新民路 | **seen** `2019年清華新民路.jpg` |
| Dark steel spear fence behind trees | 2 h | behind 清华常青 stone (301,-325) | **seen** `清華常青石.jpg` |
| Campus outer wall | brick piers with black steel pickets, 2.2 h | boundary | **assumed**; no picture of the street side found |
| Chains | none seen | - | - |

## 6. Bridges and canal railings
Canal walls: vertical stone/concrete, 2.5-3 m from railing to water, covered with creeper, grey concrete coping (`River_…_3.JPG`, `River_…_4.JPG`). South branch by 二校门 was rebuilt in 2022 as a shallow stream with natural banks (**published** https://www.tsinghua.edu.cn/info/1177/22268.htm for the west bridge, https://www.tsinghua.edu.cn/info/2965/104735.htm for the stream), so `Bridge_in_front_of_former_gate…JPG` (2015, rubble walls, deep water) shows the older state; the bridge itself is still useful.
| Bridge | Ends (osm) | Form | Evidence |
|---|---|---|---|
| 二校门前桥 | (2,-325)-(3,-338) | flat concrete slab 13 m, solid low parapet 0.6 h with exposed pebble finish `#a89c8c`, thick coping; security hut on it | **seen** (2015) |
| 清华路 bridge (east) | (142,-303)-(167,-304), sidewalks at y -298 and -307 | Cream stone railing 1.0 h: square posts, two-slot panels `#c8bfa8`; blue round cycle/pedestrian sign and speed signs on a grey post | **seen** `2019年清華路與校河橋秋景.jpg` |
| 西门桥 | (-590,-433)-(-568,-431) | Old deck with rough white granite posts 1.2 h. Since April 2019 a **footbridge on each side**, 3 m wide: brown timber-strip deck `#8a5a4a`, grey steel posts lined up with the stone posts, bars, a bell-shaped cut-out in each post, wide sloping brown wooden handrail `#8f5630` at 1.15 h | **seen** `web_westbridge_deck.jpg`, `_bell`, `_handrail`; **published** 1177/22268 |
| 莲桥 | (-316,-231)-(-309,-245) | White marble railing: square posts 0.22 x 1.25 h with carved cylindrical caps, panels 1.4 long with cloud-shaped openings, red 蓮橋 on two panels; deck pinkish granite slabs; curved ramps | **seen** `清華大學蓮橋.jpg` |
| 望桥 | (-489,-265)-(-470,-274) | kinked, 3 m wide on satellite; railing **assumed** like 莲桥 | satellite |
| (-299,-248)-(-285,-248) | beside 莲桥 | same **assumed** | osm |
| 大礼堂 N lane bridges | (-41,43)-(-40,26); (32,48)-(33,29) | concrete deck; railing not seen | `River_…` geotags are here |
| 学堂路 / 近春路 / 熙春路 / 至善路 road bridges | (-227,2)-(-223,25); (-491,-43)-(-493,-22); (-464,-450)-(-465,-434); (-214,-438)-(-215,-419); (185,269)-(172,268) | flat road slab with stone or concrete railing 1.0 h, use the cream type | type **assumed** |
| concrete footbridge at (177,254) | north branch | low parapet fully hidden by creeper | **seen** `River_…_3.JPG` |

## 7. Signs and boards
| Item | Dimensions, colour | Where / how many | Evidence |
|---|---|---|---|
| **Pedestrian wayfinding slab** 双语导视 | About **2 m high (published)**, 0.65 wide x 0.10 deep; white face `#f1f1f2`, magenta-purple edge strips `#9b1c8a` on both sides; dark grey text, thin rules between lines, square compass tiles with arrows on top. Large version 0.9 wide with a colour map (blue and red building blocks) on one side | **76 slabs at 67 points** in three classes: gate, main road, small path; steel frame, aluminium panels, some with a solar light. Put one at each gate and road crossing | **seen** `web_wayfinding.jpg`; **published** https://www.tsinghua.edu.cn/info/1367/81687.htm |
| **Road name sign** | Rounded rectangle 0.75 x 0.40 in a polished-steel frame 0.03; dark purple `#3b2657`, white 新民路 / XINMIN LU, white arrow plates with 北 / 南 at the ends; round brushed-steel post 0.06 dia, bottom edge 2.0 above ground | every road crossing: 学堂路 清华路 新民路 至善路 日新路 明德路 近春路 熙春路 光华路 紫荆路 | **seen** `2019年清華新民路.jpg` |
| Blue road regulation board | 1.6 x 1.1 on two posts, blue `#1f4fa3`, white text, red no-entry disc | dormitory roads (495,348), (518,-213) | **seen** `Main_Street…JPG`, `East_Main_Street…_2.JPG` |
| Round signs | 0.6 dia: no entry, 20/5 km/h, blue cycle | bridges, gates | **seen** |
| Camera mast | grey square concrete post 6 h with a 2.5 m arm, dome cameras and a no-honking disc | 学堂路 crossing (259,278); slimmer white masts along 清华路 | **seen** `West_Main_Street…JPG` |
| Notice boards 海报栏 | lit glass cases 2.4 h in a row, red LED strip above, blue posters | inside the west gate (-745,-415) | **seen** `View_near_west_gate…JPG` |
| Roofed poster wall | long cases with pink posters under a small roof, 2.2 h, about 20 m | 紫荆 area road | **seen** `ref/bld_student/Dormitory_area_of_Tsinghua_University.JPG` |
| LED screen | 5 x 3 dark screen on two posts, 4.5 h, with a 0.9 x 2 info board before it | same crossing | **seen**, same |
| Building name board | bronze or dark-red plates 0.6 x 0.4 beside doors; loose stone blocks with one character each on the lawn (生命科学馆) | per building | **seen** `ref/bld_axis/清華大學西主樓.jpg`, `ref/bld_west/清華大學生命科學館.jpg` |
| 祖龙广场 wall | red brick wall segment 2.2 x 1.7 with a bronze plate; low brick bench walls; movable triangular planters with timber seats on wheels | osm (300..344,171..190) | **seen** `web_loong_plaza_*.jpg` |
| 治安亭 security booth | white box 2.4 x 2.4 x 2.8 with fascia text 治安亭, blue-grey glazing | (235,640), 学堂路 north end | **seen** `West_Main_Street…_3.JPG` |
| Red-white booth | 1.5 sq x 2.4 | 二校门前桥 | **seen** `Bridge_in_front…JPG` |
| Shuttle bus | purple minibus `#6a2f8f`; no shelter found | 清华路 west | **seen** `View_near_west_gate…JPG` |
| Bins | green or dark twin bins 1.0 h beside the lawn lamps; details in `research/seats.md` | - | **seen** |
| Flagpoles | two, white, in stepped stone bases, left and right before 大礼堂 (red flag on the west one); one on the 二校门 centre; one on 主楼 axis with the national flag before the steps; row of poles each side of the plaza | `ref/aud03.jpg`, `ref/gate02.jpg`, `ref/bld_axis/Main_building….JPG` | **seen** |
| Dry fountain 旱喷泉 | jets behind a black granite basin edge, granite/brick strip walk | (704,-551), mall | **seen** `清華主樓前旱噴泉.jpg` |

## 8. Placement data (positions only, copy into the build)
```json
{"sundial":[12.6,-184.9],"wen_yiduo?":[-45,-28],"zhu_ziqing":[-180,-25],"ma_yuehan":[-246,101],"wu_han":[-427,-191],"confucius":[-327,-211],"four_tutors":[927,-247],
"wang_guowei_stele?":[-40,-212],"heroes_stele":[-135,14],"318_stele":[-85,18],"lianda_stele":[231,168],"century_ding":[72,-224],"fountain1919":[589,-38],"fountain1922?":[-20,125],
"angel":[147,291],"ren_sculpture":[78,-58],"wu_book":[82,-190],"bronze_drum":[-560,-448],"qingfen_stone":[-84,-232],"changqing_stone":[301,-325],"sanxia_stone":[-690,-420],
"zijing_rock":[783,623],"lingbi_12m?":[690,-60],"wen_ting":[-51,-15],"ziqing_ting":[-85,-33],"hetang_ting":[-331,-164],"lingling_ge":[-417,-298],"yi_ting":[229,-73],"xieshou":[-125,-680],
"lotus_pool":[992,-242],"main_gate_axis_x":710.5,"main_gate_piers":[[702.5,-799.8],[718.5,-799.8]],"name_wall":[710.5,-828],"west_gate?":[-771,-423],"south_gate_beam":[369.5,-1009],
"nw_gate":[-512,244],"n_gate":[-164,738],"ne_gate":[802,622],"sw_gate":[-277,-1145],"east_gate":[1054,-253]}
```
Names ending in `?` are inferred, not measured.

## 9. Not found
- Phone booths, hydrants, bus shelters, traffic mirrors, chains: no picture. Do not invent prominent ones.
- Published heights for the statues, both gates and all lamps; lamp plan or spacing document.
- A picture of the outer campus wall, 北门, 东北门, 西南门 and the finished 新东门 (after 2022).
- Exact places of 闻一多像, 王国维碑, 灵璧石 and of single works in the 紫荆雕塑苑 and round the art museum. A street-level visit photo with geotag would settle them.
- 校训石 before 工字厅: named in https://www.tsinghua.edu.cn/info/2060/61175.htm (also stones at 清华学堂 and the east gate), no picture or size.
