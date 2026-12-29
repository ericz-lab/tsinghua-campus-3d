# 校园雕塑和石雕重做（2026-12-23）

31 件雕塑、10 种老建筑雕花。每件的参考照片在 `ref/sculpt/`（作者和许可见 `CREDITS.txt`，只作参考，不作贴图），详细尺寸、相机解算和推定部分在各自的 `research/sc_*.md`。位置表是 `blender/patch_sculpt.py`，清单是 `data/sculpt/accepted.txt`。对照图、评审意见和过程草稿在 `archive/sculpt/`，不要删。

每件两个精度：近处 2.5 万到 7 万个三角面，远处 600 到 2000 个。只用顶点颜色，没有贴图；页面只有一种不反光的材质，所以不锈钢和铜都没有金属光泽。长篇碑文一律不抄录，只做示意的凿痕。

| 件 | 模型 `mon_` | 说明文件 | 对上的地方 | 推定或还差的 |
|---|---|---|---|---|
| 工字厅西狮、东狮 | lion_gz_w / _e | sc_lion_gz, sc_lion_gz_head | 坐姿、鼓额、瞪眼、半埋的鬃毛疙瘩、胸前兽面和铃、肩头椭圆垫、西狮踩幼狮、东狮踩绣球、旧石色 | 外侧、后背、口腔、下巴的前后深浅推定；上唇仍略外伸；东狮石座的长度存疑；离柱子的距离误差约 0.8 m |
| 西门北狮、南狮 | lion_wg_n / _s | sc_lion_wg | 卧姿、螺旋卷毛、披肩、额头整块压眉、大鼻、张口 | 后背、南狮的球、石座下部推定；北狮的脸只有一张模糊的正面照，细节取自南狮；卷毛圈数偏少 |
| 日晷 | sundial | sc_sundial | 晷盘、石座四面的层次和字 | 北面和西面推定 |
| 闻一多 | wenyiduo | sc_wen_ma | 高耸的头发、皱眉、胡子、烟斗、黑色后墙 | 石面细凿痕偏弱；背面推定 |
| 朱自清 | zhuziqing | sc_zhu_tutors | 坐姿、圆眼镜、立领盘扣、膝上衣纹 | 可用的只有一张正面照，侧脸和背面推定；石座偏亮 |
| 吴晗 | wuhan | sc_confucius_wuhan | 抱臂倚石、宽脸、眼镜、石缝和刻字 | 后背和后脑推定；石面比花岗岩光滑 |
| 马约翰 | mayuehan | sc_wen_ma | 坐姿、石座 | 背面和被挡住的右手推定 |
| 孔子 | confucius | sc_confucius_wuhan | 发髻、长须、拱手、前后衣纹 | 凿痕偏弱，鼻翼偏窄 |
| 四大导师 | tutors | sc_zhu_tutors, sc_tutors_b | 四人站位、长衫和西装、石座和后墙 | 只有正面照片；墙上的字是示意笔画；石座颜色偏浅 |
| 王国维纪念碑 | wangguowei | sc_stele | 碑形、碑额、石座 | 碑的厚度推定；碑文是示意 |
| 联大纪念碑 | lianda | sc_stele | 碑形、碑额、台座 | 右侧推定；碑文是示意 |
| 三一八断碑 | 318 | sc_stele | 断柱、石座、短标题 | 柱脚线脚和字的深浅推定 |
| 英烈纪念碑 | heroes | sc_memorial | 山石和标题 | 背后的土坡推定 |
| 施滉浮雕 | shihuang | sc_shihuang | 肖像和标题 | 具体在哪一段墙上是推定的 |
| 世纪鼎 | ding | sc_ding | 鼎身、足、耳、纹带 | 磨损的名字只做痕迹；西面推定 |
| 校庆鼓 | drum | sc_drum_lotus | 鼓面、绳纹、蛙形足、掉漆 | 斑块位置是生成的；背面推定；位置中等把握 |
| 莲说 | lotus | sc_drum_lotus | 轮廓、19 颗亮球、茎、裂口 | 哑光，像锡纸；背面推定；实物立在水池里，页面没有水池 |
| 智者乐水 | ren | sc_ren_fountain | 斜立的石头、五根钢管 | 钢管的反光是画上去的 |
| 1919 级喷泉 | fountain1919 | sc_ren_fountain | 石柱、池壁、石盆 | 苔斑的具体位置是编排的 |
| 悟 | wu | sc_others | 脸的形状从两张照片量出，亮铜和绿锈 | 左脸颊、背面推定；书页上的字是仿写笔画 |
| 携手 | xieshou | sc_others | 两只手、石座 | 背面推定 |
| 荷香砚韵 | inkstone | sc_others | 砚池、荷叶、石边 | 右端推定，大小误差约 15%；在树下，卫星图无法核对位置 |
| 荷塘月色 | moonlight | sc_others | 月琴、齿轮、琴弦 | 背面推定；位置误差约 6 m |
| 后羿射日 | houyi | sc_figures | 弓、人、岩石 | 脸、岩石另一侧、背面推定；位置误差约 6 m |
| 行健 | xingjian | sc_figures | 姿态 | 脸、背面、右侧推定 |
| 行者（骑手） | rider | sc_figures | 马的鬃毛和细腿、骑手和鸟 | 背面和左侧推定；位置把握小，误差约 10 m |
| 人间天使 | angel | sc_angel_grad | 翅膀、长颈、衣褶、缠剑的蛇 | 背面和眼睛推定；位置误差约 10 m |
| 毕业时刻 | graduation | sc_angel_grad | 六人姿态、袍子、帽子、钢座 | 不是逐人肖像；背面和第六人推定；帽子下移 5 到 9 cm，让它落在指尖上 |
| 奋进（踢球） | fenjin | sc_angel_grad | 后仰的身姿、衣褶、寸头 | 只有一张照片；胡茬不确定；位置误差约 8 m |

老建筑雕花（`orn_*`，说明在 `sc_orn.md`）：清华学堂的门头涡卷、门楣、圆环、托座；二校门的涡卷；大礼堂的四个柱头；工字厅的雀替。旧的简化件已从 `xuetang.py`、`gate.py`、`auditorium.py`、`z_gongzi.py` 和 `b_gates.py` 去掉。

## 位置和朝向改动

- 施滉浮雕原来埋在墙里 1.8 m，看不见；现在在墙面上。
- 人间天使原来放在拍照人站的地方，朝向偏了约 60 度；1919 喷泉前后反了；鼓、智者乐水、荷塘月色、后羿、骑手、四大导师、踢球像、马约翰都挪了位置或转了向。证据在各自的说明里。
- 为让出正面，挪开了 8 棵树和竹子，去掉 1 棵雪松；鼓和踢球像旁各去掉一辆停着的车；毕业群像去掉一块重复的牌子。

## 怎么重新生成

1. `blender -b -P blender/sc_<名>.py`，写 `data/sculpt/mon_<名>.npz`。
2. `blender -b -P blender/sc_publish.py -- props`，写 `out/sc_pub/props.glb`（只含清单里的件；钢和深色铜的明暗微调在 `blender/sc_tone.py`）。
3. `python3 blender/patch_sculpt.py web/public/c/place.json <新文件>`，再把两个文件一起换到 `web/public/c/`。

`lay_props.py` 和 `lay_trees.py` 都会读这张位置表，重新铺物件和树时改动不会丢（铺树这一步加了代码，还没跑过）。

## 上线

2026-12-23 晚换到 `web/public/c/`。换之前的文件在 `archive/sculpt/live_before/`（`data_props.json` 是旧的 `data/props.json`），拷回去就能还原。

## 没做的

- 工字厅梁上的彩画还是平涂色块，那是彩画，不是雕刻。
