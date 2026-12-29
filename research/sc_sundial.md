# sc_sundial: 日晷 (class of 1920), `blender/sc_sundial.py` -> `mon_sundial`
Near 59,841 triangles, far 1,052. Sheet `out/sc_sundial_cmp.jpg`.

**Photos used.** `ref/seats/official_sundial_view.jpg` (S face, low camera), `ref/ground/2021年清華日晷霧景.jpg` = `ref/sculpt/mon_sundial_fog.jpg` full size (S and E faces, dial from the south), `ref/sculpt/mon_sundial_a.jpg` (Commons "Sundial at THU.jpg"), `ref/sculpt/mon_sundial_alumni.jpg` (https://www.tsinghua.org.cn/info/1760/12858.htm), `ref/people/web_vest18_sundial_child.jpg` (scale).

Added in the second round: `ref/ground/2021年清華日晷的雪景.jpg`, `ref/ground/2021年清華日晷雪景2.jpg` (dial and foot from S and SW).

**Matches (seen).** Camera of the fog photo: `--cam 3.509,-2.602,1.572 --look 1.1114,-0.8299,1.2383 --lens 61.59` (rms 13 px of 5866 over nine corners of cap, slab and foot). Moulded base with two lotus petal rows, plinth with cut corners, bell with wide corner consoles and side volutes, wreath, ruyi head, beads and fringe, cap, tilted dial, tan repairs, cracks. Gilded S 行勝於言 and E CLASS 1920 as in the photo.

**Main correction to the old model.** The dial has its own carved foot (lotus petals, two scrolls) and a long steel gnomon through both faces (2011, 2018 and 2021 photos). The old model had a plain disc in mortar with a stump: the official photo shows the gnomon broken.

**Second round (critic's list).** Rebuilt on true planes and feature lines (`blender/sc_crisp.py`); the four faces carry the same ornament, traced from the full-size fog photo.
1. Courses, block and cap are hard planes with 2-4 mm chamfers and single chips; flat slopes under the bell between two arrises; corner stones 4.5 mm proud with open joints; bed of light mortar with a ragged edge.
2. Lower band: 14 upright petals, double outline, two-lobed tip; upper band: 14 low overlapping scallops; both run to the corner.
3. Volutes: flat band, two even turns, crisp groove; S-scroll and side leaf with three ribs; ground a third shallower.
4. Looping ribbon of 6.5 loops under three separate pearls. 5. Mended places ochre with hard uneven outlines, only where the photos show them; none on N and W.
6. Dial: lathe disc, cut rings, bevelled south rim; foot with free lotus leaves (N), flat pointed petals (S), rolled scrolls. Rod: the critic gave 25-27 cm clear on the north side; the side view in snow gives 23, the fog photo 21, `mon_sundial_a.jpg` 26: 24 cm used, 17 cm on the south.
7. Bell closed by a bed joint under the cap. 8. Letters darker worn gold, stone grey-white (daylight photos; the fog photo is a wet night exposure and shows it darker).

**Sizes** (m above the platform; half widths): foot .506 (0-.057); die .455 (.217-.304); slab .486 (.380-.466); plinth .43 (.466-.70); bell .70-1.49; cap .206 (1.50-1.585); dial radius .166, .055 thick; total about 2.0 with the .08 platform. Proportions come from the camera fit. Absolute scale is +-8 %: a woman taken as 1.6 m gives .80, the satellite slab gives .93, .87 is used. Gnomon slope measured 39.3 degrees, Beijing's latitude is 40.

**Inferred.** N and W faces: same ornament as E, no photo found (one more search). FACTA / NON / VERBA and 庚申級立: short headings published by the university (Latin on the back, 庚申级立 on the side opposite CLASS 1920); not seen in a photo, so their layout is assumed. Back of the dial foot. Tile pattern of the platform's hidden part.

**Place and facing.** Satellite (`crop.py 2 -195 23 -175`): white spot at (12.6, -184.8) with its shadow to the NNW, props.json says (12.6, -184.9): right. In the official photo 行勝於言 faces the camera with 大礼堂 behind it, so it looks south: right. Rot 4.3 follows the lawn's edges. No correction.
