# sc_ding: 清华世纪鼎, `blender/sc_ding.py` -> `mon_ding`
Near 59,298 triangles, far 1,400. Sheet `out/sc_ding_cmp.jpg`. Built as it stands since the rebuilding of April 2021 (white marble base, new drums, grey crushed stone instead of grass).

**Photos used.** `ref/sculpt/mon_ding_2021new.jpg` (https://www.tsinghua.edu.cn/info/1181/83391.htm; S and E sides, main source), `ref/street/清华世纪鼎.jpg` (2020; E side), `ref/sculpt/ding_blog1.jpg` (2008; side with the name), `ref/sculpt/mon_ding_alumni.jpg` (2000, https://www.tsinghua.org.cn/info/1760/12834.htm). The full-size Commons original could not be fetched (queue).

**Sizes.** Published (alumni page): 131 long, 107 wide, 167 cm high. The camera of the 2021 photo was fitted on them (rms 0.7 px over the levels of vessel and base): body .426/.533 half at the foot to .505/.612 under the rim, legs .20 blocks over .197 round, base top 1.31 x 1.09, foot 1.52 x 1.30, plinth 1.82 x 1.65, base .93 high. The width set is confirmed by the fit; the 2.0 m height on other pages is not. Drums: 0.40 x 0.40 published, .43 high fits better. Ring: drums at radius 2.95 (circle through the ten visible ones 2.87), slabs 1.92-3.62, 11 fields of 32.7 degrees, one drum due north. Square bed 7.9 m.

**Matches (seen, checked from the fitted camera, `--cam 3.737,-7.64,1.648 --look 2.4208,-4.9502,1.4653 --lens 36.53`, rms 4 px of 1269).** Rim, ears with a scroll band on the outer face, bosses (3 x 3 each side, 3 rows of 17; short side 13), base with recessed band, joints of the slabs, dark stones between them. Lettering seen: S 自强不息厚德载物, N 清华世纪鼎 (both right to left, seal script); drums 無線電電子學系 (front left) and 自動控制系 (front right).

**Second round (critic's list).** Everything is now laid on its own feature lines (`blender/sc_crisp.py`: ribbons with chosen cross-sections, crease-angle normals), nothing is reduced from a dense field.
1. Gravel: level bed, one colour per point, 4,400 flat uneven chips of 4-8 cm in the same blue-greys, 130 pebbles of 3-6 cm. The photo shows a closed carpet of broken stone; from 6 m it reads so, from 2 m the bed between the chips shows (budget).
2. Corner flanges: one strip in the body colour, 7 mm grooves, six fields on the vessel, three on the leg blocks. The photo shows each field about 2 mm proud at its upper end: kept.
3. Leg masks: framed panel, squared meander open to the corner, eye, two horn curls above, hooks below; mirrored left and right as in the photo (enlarged crops of the SE and SW legs).
4. Frieze: dragon redrawn from the enlarged photo (body 3.6 cm wide with two grooves, curled tail, mane, foot, hooks by the medallion); medallion 12.7 cm, scalloped rim. Its inner flower cannot be made out: a plain eight-lobed rosette.
5. Bosses: ten sides, smooth. 6. Bronze near black with a slight green cast, ground and relief close in tone. 7. Marble with faint grey veins, text orange-tan, small stones dark grey-brown.

**Inferred or weak.**
- Long text on the S base (twelve columns of eight, two small columns at the left) and the two lines on each short side: worn chisel marks, not transcribed. The other nine drums: worn marks. Inner sides of the drums: plain now (no photo shows them).
- Seal characters are drawn by hand from the photos and usual seal forms: right words, simplified strokes.
- W side and the inside: as E, plain. N, E, W base faces: plain (E seen plain). Kerbs on the N, E and W edges: thin, assumed.

**Place and facing.** Position (72, -224) agrees: from the fitted camera the gable of 科学馆 stands 6.6 degrees left of the axis and its SE corner 7.3 degrees further left; campus.json gives 7.2. **Rotation should be about +4.3, not 0**: the gable at about (-31, -97) lies 38.5 degrees west of north from the camera, the fit says 33.6 in the vessel's own frame, so the vessel is turned 4.9 degrees counter-clockwise (+-2), the same turn as the lawn, 科学馆 and the sundial (4.0-4.5). The motto and base text look south: right.
