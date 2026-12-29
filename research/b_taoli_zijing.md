# 桃李园餐厅 (OSM 79696971) and 紫荆园餐厅 (79696970)

Module: `blender/b_taoli_zijing.py` (one builder for both), entries in `blender/z_zijing.py`; ground, trees, props, solids: `blender/patch_taoli_zijing.py`, `blender/patch_zijingyuan.py`.
Photos and licences: `ref/taoli_zijing/CREDITS.txt`. Present state: 桃李园 March 2026, 紫荆园 August 2025.

## Published
https://www.tsinghua.edu.cn/ysfwzx/info/1004/1007.htm: 桃李园 9696 m2, 4 floors with 1 below ground, open since 6 Aug 2004. 紫荆园 11671 m2, 5 floors with 1 below ground, 3500 seats.
So 3 floors above ground at 桃李园 and 4 at 紫荆园: that is the one difference in the round front (one ribbon storey more).

## How it was measured
Frame: origin = centre of the round front, x right seen from the front, y into the house, z from the entrance terrace (terrace .7 m above the road). World: 桃李园 C (139.6, 806.0) turned 51.2 deg; 紫荆园 C (360.3, 900.8) turned 1.9 deg.
Cameras solved from the tile joints of the towers: 桃李园 2020 (3.3 px of 4032), 紫荆园 2020 (6.2 px of 4032), 桃李园 oblique 2021 (1.5 px of 1080), 紫荆园 2025 (4 px of 900). The 2026 photo of 桃李园 is resampled by the phone and only fits to
about 18 px of 900: used for what is there, not for lengths. The scale rests on a floor of 5.0 m (two window rows of 2.5 m), eye height and the radius of the roof ring on the satellite (29.2 m); these fit together without contradiction.

## Both houses
- Frontispiece 16.2 m wide, front 30.6 m before the centre, about 9.8 m deep: two towers of 4.45 m, opening of 7.3 m. Square tile of about 100 mm (22 tiles in a 2.5 m row, counted on the 2026 and 2025 close photos); dark joint every 2.5 m; one window of 1.8 x 1.82 m per row, .35 m under the joint, at the outer side.
- Crown of the towers in darker tile, 2.6 m high; its front leans forward 1.1 to 1.2 m, the sides stay plumb (aerial, oblique). Hollow behind a parapet. White lintel between the towers.
- Drum of radius 29.2 m in facets of 4.4 deg (2.24 m; joints of the ledges, thick mullions and posts all sit on them). From below: white plinth (top .87) and glass (transom 2.45) running straight from column to column, directly behind square white columns (18.9 deg apart at 桃李园, 15.6 at 紫荆园; outer face at radius 27.6); white band; ribbon of two window tiers with thin projecting ledges
  under, between and over them; band with an underside flared outwards; open storey with seven thin white curved blades (about .2 deep, .07 thick, the middle one .5 deep) before dark posts; ring beam with a parapet, sky visible under it.
- Behind the blades the top storey steps back in right-angled corners, leaving open terraces; white beams run from it to the ring (satellite, terrace photos 2021).
- Two wings at the back, same tile, one window column to the front and two to the side; the top leans outwards (oblique photo, aerial).
- Entrance: dark metal and glass box across the whole opening, four wide and two narrow panes over a flat hood, doors under it, small purple plates. No tent any more (tents only 2020 to 2022).
- Forecourt: five risers of 14 cm, 8.8 m wide, up to a terrace; lawns at that level left and right behind a low wall of black polished stone, clipped hedge, round concrete vent shafts (one tall and one low on either side), lamps, bicycles along the wall.

- Before each forecourt a kerbed traffic island with two tall ginkgos about 7 m apart, grass with bare earth round the trunks, bicycles on its house side; asphalt all round, yellow line and white hatching on the road side
  (August 2015 and 2018 photos; camera fixed by the phone's focal length 2943 px, the steps and an eye height of 1.65 m; the west end of the 紫荆园 one also on the satellite). Far edge 23 m (桃李园) and 26 m (紫荆园) before the towers. Asphalt dark neutral grey.
- Letters of both signs drawn as outlines after the photographs (`b_taoli_zijing_glyph.py`), not a system font.

## 桃李园
Levels: soffit 4.32, band to 5.87, ribbon 6.02 to 9.30 with the middle ledge at 7.58, band to 10.83, open storey 10.98 to 14.25, parapet 15.9. Towers: 7 rows, joints 2.4 ... 17.4, crown to 20.0. Lintel 17.4 to 18.75.
Between the towers: ring, centre z 13.87, outer radius 3.65, bar .40; Y of three bars; bars at 12.62, 9.74, 8.13, 6.47, 4.85; side posts at x 1.92. Blue curtain wall behind the upper half, deep recess with grey soffit below 12.75.
2026: white panel between the two lowest bars with solid gold letters 桃李园 (rounded modern sans, about .75 m); crimson winter curtains before the doors. Window: one wide fixed pane at the outer side, narrow pane towards the opening, split at half height.
Ribbon: three lights per facet, side ones with a small upper light. Tile neutral grey with pale, partly worn joints; dark joints in the two rows next to the ground; crown darker, weathered. Many casements of the ribbon carry grey-brown insect screens. Steel frames with mesh before the ground-floor bays next to the towers. Two white heads show above the ring at x -14.0 and 13.1, top 18.4 (two cameras).
Roof (satellite): three rows of solar collectors, ducts and units at the back.

## 紫荆园
Levels: soffit 4.43, band to 6.02, ribbon 6.17 to 9.13, band to 10.86, ribbon 11.02 to 14.04, band to 15.64, open storey 15.87 to 19.04, parapet 20.54. Towers: 9 rows of 2.52 m, joints to 22.6, crown to 25.2. Lintel 22.63 to 23.77.
Between the towers: one centre post, disc of 2.5 m at z 20.38 on a cross bar, eight more bars at 17.99, 16.36, 14.70, 13.07, 11.43, 9.80, 8.18, 6.53. Glass near the front only above 17.95, below it a recess of 3.1 m; pale floor edges at 10 and 15.
Gold letters 紫荆园 stand on the roof of the entrance box, about 1.1 m high, 4.1 m wide over all. Window: two top-hung casements above one fixed pane, blue-violet glass (mauve against a bright sky), about one pair in five standing open. Upper glass wall: three lights to each half, cross bars staggered. Two black lantern posts beside the terrace since 2020. Ribbon: one pane per facet above, pane and narrow casement below. Tile paler, dark joints.
Grey box at the right side of the right crown, aerial on the roof (2010, 2020). Roof: two wide fields of solar collectors, white hut behind the crown, four big ducts at the back centre.
Ground: the satellite and the panorama show the road in front directly at the steps and the road to the west about 6 m west of its OSM line; both corrected in the patch.

## What the former model had wrong
Window rows of 2.95 m instead of 2.5 (towers far too tall), frontispiece 18.1 m wide instead of 16.2, crown flaring to the sides; open storey closed by a wall, flat roof without terraces; guessed bars and mullions; no entrance box, thin lettering on the
glass; flat grey tile for both; tents of 2020; no shafts, no raised lawns; wings and rear free.

## Inferred
Rear walls (plain white, regular windows), rear and inner sides of the wings and the number of their windows, depth of the recess (from parallax), rooms behind glass, height of the vent shafts at the far ends, exact species of the shrubs.
Left out: patches of fallen tile on 紫荆园 (2025), banners, notice stands, red lanterns; all of them come and go.

## Second look (23 Dec 2026)
Ten things one knows the houses by: two grey tiled towers with crowns leaning forward; ring with Y (桃李园), post with disc and ladder of white bars (紫荆园); round white body with window ribbons and thin ledges; louvred open top storey with sky behind; window
column at the outer side of each tower, violet at 紫荆园; blue glass wall; dark entrance box with gold letters; crimson door curtains (桃李园, winter); round concrete vent shafts; wide steps between raised lawns, with two big ginkgos on the island in front.
Corrected then: tile twice too large; islands and ginkgos missing; louvres four times too thick; ground floor set far back as a round wall; signs in a system font; brown asphalt; random colours in the tower windows; division and colour of the blue glass; flat lawn colour; hard edges under the bands; lamps of 紫荆园.
Inferred there: kerb line of the islands at the ends the photos cut off, exact course of the hatching.
