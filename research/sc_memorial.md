# mon_shihuang, mon_heroes (blender/sc_memorial.py)

Run: `blender -b -P blender/sc_memorial.py -- shihuang` (or `heroes`), about 35 s each. Sheets: `out/sc_mon_shihuang_cmp.jpg`, `out/sc_mon_heroes_cmp.jpg`.

**Inscriptions.** Only the short headings are lettered: 施滉; 祖國兒女 / 清華英烈. The biography on the 施滉 panel, its dates, donor and artist lines, and every name and text on the black panel are rows of shallow generic chisel marks (two short dents per character) in the layout and colour of the photos. They are neither real nor invented characters. No long text or name list is written down in the code or here.

## mon_shihuang, 44991 / 1069 triangles
- Photos: `ref/street/web_shihuang_relief.jpg` (oblique, main source; face enlarged x6), `ref/sculpt/mon_shihuang_xsg_panel.jpg` (frontal, x5), `ref/sculpt/mon_shihuang_portrait.jpg` (portrait photograph of the man, only as a check).
- Method: `sckit.head()` turned 30 deg to the viewer's right, warped in the picture plane so that 31 landmarks (eyes, nose, mouth, chin, jaw, ear, cheek and skull outline) fall on those of the photo, depth squeezed to 0.44, straight side walls down to the marble. Broader nose and fuller lips added; quiff, cropped side, brows, lids, ear, collar with its fold drawn from the photo. Glasses are free rims that touch brow and cheek; the far rim stands clear of the face, as in the photo.
- Panel: 5 x 3 slabs, joints at the positions of the frontal photo (columns 187:220:230:231:153, rows 205:207:223). Height 2.0 m is the earlier estimate (`research/street.md`), width then follows as **3.22 m**, not 4 m. Relief 1.5 m high, 0.28 m deep (depth estimated). Bottom edge 1.6 m above ground, back at y=0.
- Inferred: absolute size, relief depth, exact shape of the stains.
- Weak: upper lip and hair strands are simpler than the bronze; the photos are only 482 and 208 px wide.
- Place: not changed (342.23, -103.0, rot 270, geotag). No new evidence for the exact wall bay.

## mon_heroes, second pass, 43699 / 1250 triangles
- Photos: `ref/street/清華大學英烈碑.jpg` and its 4032 px original from Commons (rock crop saved as `ref/sculpt/mon_heroes_rock.jpg`: main source for the rock now), `ref/sculpt/mon_heroes_xsg1.jpg` (rock 1989, foot of the outline), `_xsg3.jpg` (panel from below), `_xsg6.jpg` (rock and bed from the side). Published: rock about 2 m, eight brass characters cast at the university works (tsinghua.org.cn Centennial PDF, see `research/guide.md`).
- Sizes: camera of the whole view estimated from the paving rows (eye 1.55 m, f 995 px at 1280 px width, horizon row about 545), scale tied to the 2 m rock. Court level 0.53, marble front 8.60 x 0.93 in 13 slabs, panel block 7.36 wide, black panel 5.40 x 0.85, coping top 2.77, rock about 2.2 x 1.3 x 0.65 (foot at 3.16, top 5.4). Expect 5-10 % error.
- Rock: broad dome leaning back on the left with the grooves running over it, shallow notch, lower round right shoulder, soft bulge low on the right; 2.5 cm step left of 清華英烈; broken red-brown left side (xsg6). Colours placed from the original: grey-brown with dark upright streaks, ochre strip behind 清華英烈, pale band behind and below 祖國兒女, dark patch right of it, lichen spots.
- Letters: xsg1 (thickness, cast shadow) and the source say cast brass standing ON the stone, so they stay raised. Yellow gold, partly worn. Typeface Xingkai, not a copy of the original handwriting.
- Side stones: left bedded grey slabs piled in steps; right a brown bank with one upright boulder about 0.6 m. The dark brick wings run forward from the ends of the marble and then turn outwards at a corner (seen in the original; the first version had them splayed).
- Stone: hard geometry, one even tint per block, no noise. Albedos are set darker than the photo values because scview's sun lights them up. Drip stains on the front step are a separate skin 1.6 mm before the blocks. The panel is almost black (#060607); scview still shows it dark grey because the common matte material reflects sky.
- Planting: thin arching juniper sprays, no solid bodies; they are given one common soft normal so that they do not speckle.
- Inferred: rear of the rock and the steep bank behind it, outer ends of the brick wings, block sizes of the side walls. Wreaths and flowers left out as temporary; the posts of xsg3 are gone in the later photo.
- Place: (-135.01, 13.5) rot 0 kept; trees hide the monument on the satellite picture. Footprint x +-5.56, y -3.07..+3.54, so the willow at (-139.2, 17.5) stands behind the bank, not in it.
