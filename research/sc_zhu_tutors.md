# mon_zhuziqing and mon_tutors

## mon_zhuziqing (朱自清像, 水木清華; 王克慶 1987, white marble)
Script `blender/sc_zhuziqing.py`, sheet `out/sc_mon_zhuziqing_cmp.jpg`. Near 58754 triangles, far 1225.
- Photos: `ref/sculpt/mon_zhu1_full.jpg` (front, full size, the one everything is compared with), `mon_zhu2_full.jpg` and `mon_zhu_hdszb.jpg` (from across the pond, small), `web_statue_zhuziqing_pond.jpg` (from his left). `mon_zhu3_full.jpg` is an empty file (0 bytes, failed download).
- The camera of the front photo is solved in the model frame, so the render is taken from the photographer's own viewpoint.
- Round 2 (after `out/crit/zhu_tutors.md`, section A). The head is new from scratch: about 45 landmarks of the photo were cast back through the solved camera into the head frame (1 head mm = 1.62 mm on the statue) and the sections, brow, eyes, nose, mouth, chin, ears and hairline built on those numbers. Read off the photo: lens rims 21 to 22 head mm outer radius, bridge just under the lens centres, wings of the nose 35 (57 mm on the statue), mouth 46 (75 mm), mouth to chin 40, hairline 96 above the pupils, ears from +20 to -43, neck 16 cm wide.
- Matches: pose, outline, head tilt; one high smooth forehead with thin combed hair and a parting over his left eye; brow edge above both rims; open eyes with lids; closed full lips; thin glasses; standing collar with narrow V, button and two loops (a fine mesh of its own); joint line; left hand (thumb on the rock top, fingers over its right edge, cuff close round the wrist); left shoe under the hem; hem without the deep spiral; plinth, lettering, height 2.2 m (text source: 2.3 m).
- Colour measured photo / render from the same view: chest D6D5D6 / D8D5D0, dark part of the lap 8E8E90 / ABA6A0, lower lap 99999A / 9B9690, rock 808287 / 9C9A98, plinth front 9A9996 / CEC9C1. The grey on the lap is real lichen. The photo is shaded, the render sunlit.
- Rock and plinth: broken faces shaded flat (class `Broken`), dark pick marks.
- Where the photo says otherwise than the critic: mouth is 75 mm wide, not 82; only the thumb lies on the rock, the index goes over the edge with the others.
- Inferred: back of the gown, of the head and of the rock, and the depth of the face in profile (one frontal photo only).
- Weak: lichen is coarser than in the photo (colours sit on vertices 1 to 2 cm apart); cloth folds softer than carved, the long folds at the lower right and the flipped hem corner only hinted at; chisel marks on the rock shallower and fewer; plinth front lighter than in the photo; hair strands on the front edge simpler.
- Place: photo GPS gives the camera at (-178,-22), the statue stands at (-180.3,-24.3): agrees within the GPS error (10 m). Facing 28 deg (SSE) kept: compass of the photo says about 54, the shoreline in the satellite picture about 15, `b_shuimu.md` says SSE. No correction.

## mon_tutors (國學院四大導師; 李鶴, bronze), second round after the critic (out/crit/zhu_tutors.md B)
Scripts: `blender/sc_tutors_a.py -- 1|2` (梁啟超, 趙元任), `blender/sc_tutors_b.py` (王國維, 陳寅恪, other agent), `blender/sc_tutors.py -- merge` (takes data/sculpt/mon_tutors_t1..t4.npz as they are, adds block, plate, wall, writes mon_tutors.npz; about 10 s, run it again whenever a part changes). Sheet `out/sc_mon_tutors_cmp.jpg`: photo left, render right, same crop and scale, solved camera.
- Triangles: 梁 14000 (head 6000, collar 1000), 趙 13998 (head 6000, shirt collar and tie 1020, glasses 678), 王 and 陳 14900 each, block 5249, plate, wall and marks 6426; whole 69.5 k, far 1361.
- Photos: `ref/sculpt/mon_tutors3_full.jpg` (2022-05-01, measured), `mon_tutors_lihe_site.jpg`, `mon_tutors_lihe_maquette.jpg`, `mon_tutors_clay.jpg`, `mon_tutors_sdada_front/side.jpg` (second cast; its front view shows 趙's glasses and 梁's moustache best). `mon_tutors1_full.jpg` is an empty file.
- Order from the left: 梁啟超, 趙元任, 王國維, 陳寅恪 (attributes, and the signatures of the texts behind).
- Camera of the sheet: x -1.40, y -7.10, z 1.553, principal column u 68, f 3358 px. It follows from the four foot points at today's places. The convergence of the wall's foot line rather asks for x about -0.7; the foot points then miss by 10-17 u (2.5-4.5 cm). Places were left alone.
- Heads of 梁 and 趙: modelled in mm on landmarks read off the photo, third pass. Relative to the pupils: 梁 nose -55, moustache -63 to -84, mouth -86 (the earlier -73 was misread), chin -125, crown +122; 趙 mouth -73, chin -118, crown +122, wire frames 45 x 41 mm, wire 1.9 mm, laid on brow, cheek and temple by rays. Eyes narrow, lids 7 to 8 mm apart; the faint pupil incision is an assumption.
- Clothes: flat slabs of clay with broken edges as real planes; normals split at the breaks instead of being smoothed.
- Colour: measured under the same light and with wall brightness matched, gown 474B4B against 474945 in the photo. Plate top 97988F, edge dark.
- Third pass: collars, shirt and tie are own soft parts (`collar1`, `collar2`). Block: dense stone in `block()`, then an even net of 4 cm cells (`skin()`), open under the plate; front leans out to the foot, ends moved to the photo (x -2.0 to 1.8). Sun of the sheet 257/37 deg, from the time stamp of the photo (15:42).
- Sizes: figures about 2.0 m, block 4.0 x 1.5 x 0.5 m, plate 2.9 m, wall 10.7 x 3.95 m, 3.1 m behind the block front.
- Wall: the satellite picture shows a rectangle 10.6 x 3.9 m with a light edge and a dark middle, read as an open shaft whose south side carries the texts. Sides and back inferred.
- Texts: columns of generic marks in the places and lengths of the photo, no real characters, not transcribed.
- Left out: the old grey name plate (in no photo).
- Inferred: backs of all figures (梁's hands behind the back, 趙's coat back), profiles of the heads, depth of the block, thickness of the wall.
- Still different: 梁's look is sterner and his cheeks leaner than in the photo, his second collar knot hardly shows; 趙's rims are still readable as wire close up, his forehead wrinkles are soft; jacket and gown keep broad facets, without the fine dabs of the clay; the block has facets of about 4 cm and is paler, the finer grain and the dark specks of the photo are missing; the plate stands about 10 cm further right than in the photo (seen in this pass, left alone).

### Place correction
Now in props.json: (927.0, -247.0), rot 0. Should be about **(915.3, -252.3), rot 0 to 2**, within about 1 m.
1. Satellite (crop 907 -267 947 -227): the wall rectangle spans x 910.4..921.1, y -245.1..-248.9; south of it a light block 3 to 4 m wide centred at (915.1, -252.4). At (927,-247) there is only a tree.
2. The photo has a big cedar close on the right of the wall: in the satellite picture the tree stands directly east of the block.
3. GPS of the photo in the satellite frame (`research/sat.py`): camera (916.5, -266), looking 353 deg, so it stands south of the group; expected camera from the new place (915.3, -259.6), from the old one (927, -254.3).
The front faces south (camera looks north): facing is right. The wall leaning in the satellite picture makes y less certain than x.
