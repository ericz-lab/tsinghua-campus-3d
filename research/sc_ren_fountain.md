# mon_ren and mon_fountain1919

Code `blender/sc_ren.py` (also holds the hard-geometry helpers), `blender/sc_fountain.py`. Sheets `out/sc_mon_ren_cmp.jpg`, `out/sc_mon_fountain1919_cmp.jpg`. No kit file touched.

## 1. 智者樂水 仁者樂山 (mon_ren) - near 43 497, far 651 triangles
Photos: `ref/sculpt/mon_ren_mp018.jpg` (front, name stone), `ref/sculpt/mon_ren_full.jpg` (back, iPad, GPS and compass in the EXIF). Sources in `ref/sculpt/CREDITS.txt`.

Measured: both cameras and all visible corners solved together (corner error mostly under 20 px of 4032 / 2880). Scale comes from eye height about 1.6 m and the horizon in the back photo; cross-checks: bicycle wheels 0.53-0.60 m, bench 0.99 m high. So the scale is good to about 6 %.
- Top 4.16 m. Three slabs, all about 0.8-0.88 m thick: rough upper slab (six corners, 0 to 0.88), smooth long slab set 0.16 back and 0.09 out at the rear, rough short slab at the foot.
- Five pipes, about 116 mm thick (from their width in the back photo), one common S-curve, in a bundle of two in front and three behind. Curve fitted to both outlines, rms about 10 px.
- Name stone 0.63 x 0.42 m, 0.20 m high at the back, dark stone. Lettering is RED in the photo (the old model had gold).

Inferred: how the pipes sit behind each other (five are counted from the bands in both photos, the foot shows only four); the +x end is seen only obliquely; the depth of the picked surface (mesh cells of 3 cm, the real grain is finer). On the name stone only the heading is lettering, the four small lines are worn marks. The pipes' mirror look is painted by surface direction, because the page has one matte material.

Place: today (78,-58), rot 0. Proposed **(75.0,-60.1), rot 260** (= -100).
- Compass of the back photo 287.2 deg against 187.1 deg in the model gives rot -100; the front with the name stone then looks west.
- GPS of that photo plus the solved camera gives (78.9,-60.0), stated error 10 m. The satellite shows a small bright glint with a shadow at (75,-60.4), read as the pipes.
- With this turn the brick building with the bicycles on the right of the back photo falls on the south end of the building at x 45..66, y > -54. With rot 0 it does not.
- The origin is now the middle of the whole work; before it was near the foot of the stones.

## 2. Fountain of the class of 1919 (mon_fountain1919) - near 44 743, far 749 triangles
Photos (all 2020-08-17, 葉又嘉, CC BY-SA 4.0): `ref/sculpt/mon_f1919_full.jpg` (front; the file was empty, fetched again from Commons), and new `mon_f1919_left_jiwei.jpg`, `_back_iserve.jpg`, `_right_class1919.jpg`, `_right_class1919_near.jpg`.

Measured: cameras of the front and the left photo solved with the five bowls, the column axis and the wall lines (errors up to 27 px of 4032); same scale caveat (eye height).
- Regular pentagon, bowls on a circle of 2.28 m radius, rim 0.37 wide and 0.495 high, corners cut by 0.42 m, separate corner stones. The column stands 0.26 m behind the middle of the pentagon.
- Pedestal is SQUARE: die 0.50, cap 0.655, base 0.635 (front and left photo agree within 15 mm). Column 0.40 to 0.31 m thick, top at 3.36 m. 16 jets, from a spacing of about 21.5 deg over the seven visible.
- Bowls 0.495 m across, on FIVE-sided feet turned like the basin.
- Lettering, cut into the stone: front 養源, its left (+x) 己未級立, back I SERVE, right (-x) CLASS / 1919. The old model had CLASS 1919 turned 72 deg on a square block and no 己未級立.

Changed on purpose: the soil in the basin really lies about 14 cm below the paving. The ground of the page is closed there, so the soil is at +1 cm, and pedestal and column stand 4.5 cm too high (top 3.40 instead of 3.36).
Inferred: chips, lichen spread (dark side between the two right-hand bowls, wet band and drips as in the photos, exact patches free), number of grass blades and mud flakes, soil depth in the bowls.

Place: (589,-38.5) stays. The five GPS tags average to about (589.5,-37.7); the satellite is covered by trees there and shows nothing certain.
Facing: today rot 0, front to the south. Proposed **rot 180**, front to the north. The compass of the photos gives 197, 173, 160 and 154 deg for front, left, back and right (mean 171, scatter about 20; back and right taken as shot square-on, their cameras were not solved), and the photo taken from behind shows the road with parked cars beyond the front, which lies north of the square. The exact angle is not known better than about 15 deg.

## Technical
- Blender crashed now and then (exit 139, in `normals_split_custom_set_from_vertices`, which `sckit.load` calls) on an early version of the fountain: 94 triangles with a repeated index and 8 pairs on the same three points. `publish()` in `sc_ren.py` now removes them; afterwards 36 loads of the final files without a crash. Worth the same check for other npz files if a bake dies without a message.
- `scview.py`: `--cam -.9,...` is taken for an option, write `-0.9`.

## Second round, after the critic (out/crit/drum_lotus_fountain_ren.md, 3 and 4)
Fountain
- Coping: the smears came from long splinters left by the boolean cuts, with stains painted at their far corners. `remesh()` in `sc_ren.py` cuts every plane face into an even net (4-5 cm on the coping, 9-11 cm on the walls); planes keep one flat normal, stains are colour only.
- Tones: walls cooler and darker (sheet: photo 158,158,152; model 152,152,146), shaft lighter, side between the two right-hand bowls (己未級立 view) nearly black over most of its top, dark growth on the neighbouring tops, wet band at the foot of the inner walls.
- Black ring: an open gap of 12 mm between shaft and capital. Closed, now a soft grey-brown joint.
- Bowls and feet 4 cm higher (visible foot .20 m = .40 of the bowl's width, .41 in the front photo). Bowl surface lightly pecked (1 mm, normals lean with it).
- Jets project 3 mm (were 7), dark opening, rust rim and rust runs; drips and a darker upper edge on the capital.
智者乐水
- Granite rose-grey, darker, even speckle: every net point differs from its neighbours (`grain()`), no blotches. Net 2.8 cm.
- Pipes: mirror bands fixed to the angle round the pipe (`BAND`), unbroken from stone to ground: near-white line beside a near-black one, soft greys, sky on the faces that look up.
- Upper ends of the polished slab and of the foot slab carry the sky colour.
- Feet: the critic is right for three of the five pipes. The pipe outlines were laid over the front photo (camera solved again from the stone corners and the pipes): the first foot was already right within 5 cm, the second needed about 15-20 cm, the two at the rear 20-25 cm more. The fifth (hidden behind the first) keeps the common curve. `CTR` (last three points) and `EXT`. The back photo hides the feet behind the bushes, so there is no second check.

## Still different
- Real pitting of the granite is 1-2 cm, the net allows about 3 cm; fine mottling of the marble (1-3 cm) is likewise only hinted at.
- Pipe bands are painted: they do not move when one walks round.
- Exact lichen patches are free. The page itself was not looked at.
