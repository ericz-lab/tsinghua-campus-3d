# mon_angel, mon_graduation, mon_fenjin (23 Dec 2026)
Sheets: out/sc_mon_angel_cmp.jpg, out/sc_mon_graduation_cmp.jpg, out/sc_mon_fenjin_cmp.jpg. Sources and licences of the photos: ref/sculpt/CREDITS.txt (angel_*, graduation_front, fenjin_front). No web search was made for this hand-in.

## 人间天使 · blender/sc_angel.py + sc_agf.py · near 47880, far 1591
- Photos: angel_front2.jpg, angel_front_full.jpg, angel_side.jpg (from her right). Height 7.2 m, from the predecessor's three solved cameras (radius of the black disc .75 m).
- Second round, following out/crit/angel_grad_fenjin.md section 3 (the file appeared only while the work was under way; the first corrections came from my own comparison through the solved cameras and turned out to cover items 1-5). Kept: wings, hands, snake, guard, base shape (wings and hilt a few hundred triangles lighter). The outline of the skirt, listed under "keep", was corrected by 4-7 cm because all three photos ask for it.
- Against the critic: (1) "remove the curls, smooth bob" is not followed: angel_front_full.jpg at full size shows short rough curls behind a clear ear; (6) sword and snake are not darkened to #4C4A3F: the sunlit blade measures about 114,114,97 in the photo, the former model 103,109,91, so only a little green was taken out. The hexagonal foot was darkened as asked.
- Head: was turned about 45 degrees wrong. Refitted to chin, ear, nose and outline in the three photos (most residues under 1 cm, worst 1.4 cm): face half turned up, chin towards her right, left ear a clear ring, cropped curls only behind the ear, neck bare.
- Neck: slim straight column 8-9 cm thick, no ring at the joint.
- Trunk and skirt: was an hourglass with two trouser-like legs. Now one garment built from ellipse sections every 5 cm, fitted to the outlines in all three photos (residue about 1 cm); wrinkles fine under the breasts, coarse at the lap; left knee bare as a knob; hem over the right shin.
- Bare legs and feet: slim, hanging, long parted toes, own closed pieces.
- Sleeves: full from the shoulder on, irregular folds. Hilt shortened, it had pierced her back.
- Colour: pale mint crests, near-black hollows, cyan legs, brown stains. Still a little darker than the photo on breast and crests.
- Far level: the body has its own plain field without folds (the collapse had torn it to shards).
- Inferred: whole back, upper side of the wings, back of the sword, her right ear side, the eyes (hidden from below in every photo).
- Weak: folds rounder than the ragged ones in the photo, face smoother, curls coarse, facets on the breast and shoulders from very near.
- PLACE LOOKS WRONG (props.json not edited): (147,291) is where the PHOTOGRAPHER stood: the GPS in angel_front_full.jpg gives (146.1,291.0), stated error 10 m. The compass in the same file says 19.1 degrees true; in the solved camera the view runs 22.3 degrees clockwise of the asset's +y and the statue is 7.8 m away. That gives the statue at about (148.7,298.4), +-10 m, and rot 22.3-19.1 = about 3, +-10-15 degrees, instead of 303.
  Check: the photo shows the canal with its fence behind her and the round stepped stage to the left; from the photographer's place the satellite picture has that stage at x 130..150, y 310..320, about north, as a view towards 19 degrees needs. With rot 303 the view would run to 79 degrees and the stage would lie in the canal. The statue itself cannot be made out in the satellite picture.

## 毕业时刻 · blender/sc_graduation.py + sc_graduation_cloth.py · near 57563, far 1685 (second round, after the critique)
- Build: `GRAD_PARTS=<scratch> blender -b -P blender/sc_graduation.py -- part=f1` (also f2..f6, caps, base; 5-20 s each), then `-- join` (about 50 s).
- Photo: graduation_front.jpg only, reference only. Camera solved from the corners of the steel plinth: 1.67 m high, 4.2 m in front of it, f 27.5 mm equivalent. Plinth 2.75 x 1.50 x .32 m (scale from the name plate block, assumed .50 m wide, and from the eye height).
- Cloth new: creases and hollows of every gown drawn by hand in photo pixels (sc_graduation_cloth.py), a tight membrane between them. Sleeves inflated from their outlines in the photo, open with thin torn edges. Capes, lapels, collar wings and buttons are separate raised pieces. Nothing is computed from the picture itself.
- Critique worked through: colour; Y-shaped scarves gone; heads rescaled to the photo (1: 1.10, 2: 1.17, 3: 1.18, 4: 1.05, 5: 1.24 of life size) and turned again, 3 sings with an open mouth, 5 looks up and smiles, no goggles on 2; 3's image-left sleeve hides the forearm, his other sleeve has a floppy edge; cap over 5 is an oblique diamond with the hand inside; 2's fingers close round the scroll; straight trousers, laced shoes with soles; slab front without visible triangles; steel nearly black-brown.
- Mean colours, photo / model, same patches: gown 1 #6e5d4e / #6c5544, 2 #443937 / #54473f, 3 #433830 / #544133, 4 #53433a / #625346, 5 #7a6759 / #7d6855; steel front #4a3d2b / #4e3d32. (Measured one round before the last small tint changes to 4 and the steel.)
- Where the photo speaks against the critique: the gowns of 1 and 5 are much lighter in it than #342925, only 2, 3 and 4 are that dark in part, so 1 and 5 stay lighter. The girls wear flat strapped shoes, not bare feet; modelled as shoes.
- Inferred: all backs; the sixth figure behind the left girl (only a dark head and one arm are visible); whose hand holds the cap above the right girl; depth of every fold.
- Weak: small creases under about 3 cm are missing (triangle budget), so the cloth is still calmer than the original, most of all on 4, whose folds hang too evenly. Faces show the right expression and turn but are not portraits; 2 looks too young. Hair is coarser than in the photo. Rust on the steel front is softer than the real streaks.
- Place (643.3,10.9, rot 2): from the first round, not rechecked now.

## 奋进 · blender/sc_fenjin.py (own file now, no import from sc_graduation.py) · near 49635, far 1156
- Second round, after the critic's 4 of 10. Run: `only=body`, `only=head,hl,hr,fl,ball`, then `join` (each about half a minute; parts are cached in the temp folder or SC_OUT); no argument = everything at once.
- Photo: fenjin_front.jpg only. Camera unchanged: 1.62 m high, 8.1 m away, f about 52 mm equivalent. Block 1.30 x 1.60 x .71 m on a black slab, round plate 1.27 m. The low black slab's height (.08) and margin are estimates.
- Head: turn, tilt, size and place fitted to 13 landmarks (eyes, nose, mouth corner, chin, ear, corners of the hairline; mean error about 3 px = 1 cm), then corrected by eye against the photo. High forehead, cropped hair with a straight front line and square temples, lowered lids, full lips turned down, short beard, chin free in front of the chest, standing ear with rim and hollow.
- Body: about 70 folds and 28 swellings and hollows drawn on the photo in pixels and pressed into the dense mesh; hems lie on the lines seen in the photo and cling to the leg; bare deltoid, crumpled cloth hanging under the outstretched arm; stretched kicking foot without heel step; nearly smooth ball; broad planted forefoot with raised heel.
- Differs from the critic: he asks for a hem without any rim on both thighs. The photo does show a thin edge with a knot on the standing thigh (about px 403,490) and a rolled band on the raised one, so a low fold (about 7 mm) stays there. Short beard and moustache are read from the rough darker skin around the mouth; the critic does not mention them.
- Inferred: the whole back, his right cheek and ear, the right arm behind the trunk, all toes. The folds are carried round to the back in a weaker, distorted form.
- Weak: the photo's finest creases and specks (under about 1 cm) are below the triangle size; contrast between brown hollows and pale ridges is lower than in the photo; ridges on the raised shorts are more regular than the real ones; block streaks are softer than the real speckled patina; the small name plate lines are worn marks.
- Place: now (712,12), rot 322.7 in patch_sculpt.py, medium confidence, +-8 m; not rechecked in this round.

Name plates: title set in type, the small lines are worn marks.
