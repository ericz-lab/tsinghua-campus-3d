# sc_drum / sc_lotus: 百年誌慶 drum (`mon_drum`) and 莲说 (`mon_lotus`)

## mon_drum (`blender/sc_drum.py`, near 54.6k, far 628) - sheet `out/sc_mon_drum_cmp.jpg`
**Photos.** `ref/sculpt/mon_drum_mp009.jpg` (weathered state, modelled), `ref/street/mp010.jpg` (same drum when new, golden, shows the tiled step). Page https://www.meipian.cn/1vmlt0ae. One web search: no published size, sculptor or donor found.

**Matches (seen).** Disc with plain margin, outer band of single S strands between two rings, two twisted cords, eight radial cords, five-pointed faceted star. Positions of all characters measured in a polar unwrapping of the photo. Two frog-shaped legs (snout outward, ball eyes, fine cross grooves, fluted legs in front and behind), flared fluted support in the middle, moulded plinth, lower step with 14 tiles a row (pink, the middle four and the lower row grey). Orange lacquer flaked to grey-brown metal, cream at the edges of the flakes.

**Second round (critic `out/crit/drum_lotus_fountain_ren.md`).** Flakes: labels on a 3.3 mm raster, their borders simplified to torn polylines and triangulated, so every flake has a hard edge; specks .5-2 cm. The shares of lacquer / metal / primer were measured in mp009 for 16 sectors x 5 rings (table `SH_O`, `SH_C`) and steer the noise; single flakes are still generated. Mean colour of the disc 121,92,78 in the render, 132,99,84 in the photo. Animal and legs are one casting now, side view traced from mp009 (mean of left and right); snout tip 1.17 m from the axis instead of 1.33 (overhang .36). Lettering 15 % fatter with rounded edges, relief 17-22 mm; 自 leans 9 degrees, 厚 -13. Plinth cooler with separate grains on the front, gold yellower. Back and rim carry the same flakes, coarser.

**Errors of the old model.** 清華百年誌慶 reads from RIGHT to left (old: left to right). Inner ring: 自強不息 clockwise down the right half, 厚德載物 down the left half from the top (old: one clockwise circle). The base reads 九州大同 明德以鼓 (old: 明德以教). The old one had no step tiles and no animals.

**Sizes.** Both cameras fitted together (rms about 4 px of 2000, worst about 13). Scale: step 3.5 m wide = 14 tiles of .25; the bright patch on the satellite is about 3.5 m long. Disc diameter 2.43, middle 2.38 above ground, plinth slab 2.45 x 1.16, top at .98, step 3.5 x 1.26 x .50, total 3.60 (old 3.06). Scale +-8 %. The distance of the disc's face is weakly fixed by the two photos: the diameter could be 2.2-2.5.

**Inferred.** Thickness .60 (no side view; symmetric over the legs). Back plain with one raised ring. Step height .50 (its foot is cut off in the photo), rear supports and rear of the step like the front. Letters are system fonts (Weibei, Arial, Xingkai) in the measured boxes, not the real hands. Flakes are generated: right zones and scale, not single spots. The rear side of the legs mirrors the front.

**Place and facing: correction proposed, medium confidence.** props.json (-560,-448) rot 180.
- `crop.py -600 -475 -535 -425`: OSM way 1378009833 is a round paved place, middle (-567.2,-447.2), r 9.8. Inside it one bright oblong, middle **(-572.2,-446.5)**, about 3.5 x 2.2 m (blurred), long axis 15 degrees off north-south. That is the size of the step; nothing like it lies at (-560,-448). I read it as the drum, no photo proves it.
- Its long axis means the face looks about east or west. In mp010 the sun stands behind the viewer on his left and lights the face fully: that rules out north, and west is unlikely. So facing east, **rot about 105**.
- props.json has a `car_sedan_silver` at (-572.8,-445.7), on this very spot.
- Not identified: the stone building with a shingle roof behind the drum in mp009.

## mon_lotus (`blender/sc_lotus.py`, near 48.8k, far 1040) - sheet `out/sc_mon_lotus_cmp.jpg`
**Photos.** `ref/sculpt/mon_lotus_mp040.jpg` (main view), `mon_lotus_mp041.jpg` (from further left, pool dry, 400 px only). One web search: nothing on artist or size.

**Matches (seen).** Outlines of the three broken plates, the gaps, stem with its curled end, and all 19 balls visible in mp040 (6 + 6 + 7) are drawn in the photo's pixels and carried into space through an estimated camera, so the silhouette agrees from there. Crumpled steel, dark sockets, brown inner walls, round stone disc with polished top.

**Second round.** The sheet is a sum of folded (triangle) waves, 4-30 cm: flat facets with sharp creases that run on. The mesh is collapsed on the full relief so its edges lie on the creases, then flattened to 20 % (stem 26 %) with smooth normals; the creases live in the colour (what the tilted facet would mirror, dark line in the valleys, brown in hollows and under edges). 77 % of the skin's triangles face the front. Stem: the same waves drawn out 9:1. Its curled end is a separate smooth dark brown drop. The gap between upper and right plate has a continuous brown wall .4-.7 m behind the plates. Back in the front's mid tone.

**Sizes.** Camera from the ellipse of the disc and an assumed phone lens (26 mm). Length 5.4 with the stem, top 3.06, disc 3.0 x .30. Check: the satellite patch with its dark surroundings is about 4.9 m wide. Scale +-12 %.

**Inferred.** Depth of the plates (mp041 agrees roughly by eye: right plate turned about 30 degrees to the right; not fitted). Back: closed rough cup, no photo. Hidden foot under the middle. Disc height. The page's matte material cannot mirror: chrome is painted on (sky, dark horizon, ground).

**Weak.** Creases about 2-5 cm, the real foil 1-2 cm (triangle budget); no true glitter, so in sun it looks more like matt foil than chrome; stem fibres coarser than in the photo. The wall's depth is estimated from one picture.

**Water.** In mp040 (pool filled) only the polished top shows, the 30 cm white wall only when dry (mp041). So where the page has water, it should stand at most 3 cm below the disc's top (z .27 or higher in the asset). Not checked here.

**Place and facing.** `crop.py 978 -254 1012 -226`: bright patch at (987.9,-237.1), on the west side of the round court (middle about (994.7,-237.5), r about 13.7). props.json has (992,-242). **Proposed: (987.6,-237.5)**, rot 0 right: in both photos the museum's columns stand behind it and the stem points to the near pool rim, that is west. z -.4 not checked.

## Kit
`Soup.finish()` in sc_crisp.py welds corners and can leave triangles with a repeated corner, twins, and edges used more than twice (first mon_drum: 25; saved files: mon_ding 48, mon_sundial 1). Blender 5.2.3 then sometimes crashes in `normals_split_custom_set_from_vertices` when loading: uncleaned mon_drum loaded once, then failed seven times in a row (trace read once); after cleaning every load worked. `clean()` in both files repairs the npz; mon_ding and mon_sundial are untouched.
