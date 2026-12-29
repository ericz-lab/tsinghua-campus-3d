# 工字厅 西厅 (reception room). Verdict: GOOD
Photos: ref/in_gongzi_west/ (12). [C] counted, [P] measured in a photo against people/chairs (+-10 %), [M] from the outside model, [E] estimate.
All (c) Tsinghua University News, reference only. Every page except 02 and 03 says the meeting was "在工字厅西厅"; 02 and 03 say only 工字厅 but show the same wall hanging.

## Photos (https://www.tsinghua.edu.cn/info/...)
- 05 1178/122385 (5 Nov 2025, 曹文鹏): axis, standing at the lattice wall, whole painting end, ceiling, carpet. BEST
- 04 1178/118611 (28 Apr 2025): same axis from higher and further back; both side walls, whole carpet
- 06 1178/106046 (summer 2023): same axis, blinds up: window lattice left and right readable
- 07 1178/99667 (3 Nov 2022): painting end square on, side windows, door ajar
- 08 1178/107591 (Oct 2023): painting end, small door at the right open
- 12 1178/108797 (14 Dec 2023): from the left corner to the painting end, right windows and column
- 09 1178/106895 (25 Sep 2023): OPPOSITE direction, the full lattice wall, clock, small door, right window. KEY
- 10 1178/123280 (late 2025): opposite direction, lattice wall
- 11 1178/112811 (June 2024): lattice doors close, folding screen, signing desk
- 01 1178/124082 (15 Jan 2026): signing in front of screen and lattice
- 02 1178/113851, 03 1178/113812 (Sep 2024): two armchairs before the hanging

## Where it is [inferred, strong]
- 西厅 and 东厅 are mirror images: round columns and the small end door are on the right in 西厅, on the left in 东厅. This fits the west and the east three bays of the front hall of the "工" (26.2 x 9.8 m, 7 bays, builder ys=-7.9 in blender/z_gongzi.py), with the middle bay as entrance hall between them
- So: painting wall = WEST gable; lattice wall = EAST side, towards the middle bay; column aisle = NORTH; plain window row = SOUTH, to the court (red veranda columns are seen through these windows in 06)
- The guests are photographed afterwards at the door under 為人民服務, the south door of that hall
- Way in: outside door about (-118.0,-93.1), looking out bearing 176 deg; then the middle bay (no photo), then the small lattice door at the north end of the lattice wall

## Size
- Length (E-W) about 10.6 m = 3 bays of 3.6 [M]; agrees with 6 armchairs a side [P]
- Width (N-S) 6.9 m between the window walls [P 07, 09]; aisle behind the columns about 1.6 m of it
- Height: 3.6 m to the underside of the outer ceiling [P], tray about 0.6 higher [E]. Floor +0.6 above the court [M]

## Ceiling (05, 04)
- Outer strip all round: white panels between dark red-brown beams (about 0.09 wide, 0.45 apart), small round recessed downlights, one every 2nd to 3rd panel; over the aisle wider panels
- Then a cove of curved S-profile brown brackets standing side by side (about 12 on the short side [C], 0.25 apart) up to the raised tray, quarter-round corners
- Tray: grid of heavy brown beams with luminous white glass panels, 3 across the width [C], at least 3 along; in one an AC grille shows. Light neutral white; edge downlights warm white

## West wall (painting), left to right
- White panel with double brown key frame (outer + inner rectangle), about 0.85 wide x 2.0
- Hanging 3.7 x 2.0 m [P], sill 0.95: woven grass-like relief in sand, ochre and grey; wavy horizontal clouds, below the horizon (at 1/4 height) dark green-grey waves in low relief; left of centre a three-sail junk before a pale sun disc; red seal at the lower right
- Second white panel like the first; then the column line; then a dark brown door 0.8 x 2.0 with cracked-ice lattice, small gold plate "请止步"-like sign (not readable), panelled wood above
- Below everything a red-brown panelled dado 0.9 high; above a dark frieze with 7 white lattice panels [C] (rectangle with cross bars)

## East wall (lattice), 09
- 10 tall leaves [C], each about 0.42 wide: upper 2/3 hexagon/octagon cracked-ice lattice before frosted grey glass, below two raised wood panels, nearly black-brown (#3A211B); frieze above with 5 wide lattice panels in the same pattern
- Square white wall clock in a dark frame in the middle of the frieze (numerals 12 3 6 9, purple university seal)
- Left of it (north) the round column, then the aisle end with the small lattice door and two lattice panels above it

## Long walls
- South: 3 bays; per bay 3 tall inward casements [C 06], honey-brown wood, green-blue tinted glass behind black-brown lattice (step pattern with small carved flower blocks), square posts between bays; white roller blinds from the top, usually down; panelled band under the sill at 0.9
- North: same windows; below the sill white painted wall with white radiators
- North columns: round, honey-brown, turned capital ring, diameter about 0.42 [P]; 2 free-standing in the room [C 04], the others in the end walls

## Floor
Wall-to-wall look, one big wool carpet to about 0.5 m from the walls: golden yellow (#D9B878) with red-brown vines, cream leaves, yellow blossoms and dark brown rosettes on the centre line about 1.5 m apart; darker patterned border. Edge strip: pale grey-beige stone tiles about 0.6 m

## Furniture
- 2 armchairs before the hanging with a dark red-brown tea table 0.95 x 0.55 x 0.6 between them; potted pothos on both sides 1.7 m high in blue-white porcelain pots on dark stands
- Along each long side a row of 6 armchairs [C 04, partly cut], low tables after every second one
- Armchair: 0.95 wide, cream fabric, dark red-brown wood frame, flower-pattern lace covers on back and arms (cream with brown leaves)
- White lidded tea cups with the purple seal
- Lattice end: folding screen, 6 leaves, 1.9 high, old gold with faint ink landscape, black edges, red seal at right; signing desk 1.9 x 0.6 x 0.8 with 3 drawers with round dark openwork fittings; plant stand with fern at the south end; coat stand at the column

## Not visible
The middle bay itself; door leaves of the lattice wall opened; exact number of light panels in the tray along the room; bearing of the room (inferred only)

## Built (blender/in_gongzi_west.py), corrected after a joint camera fit of photos 04, 05, 06, 07, 12 (rms 1.5 px)
Module frame: y = 0 lattice wall (east), +y towards the hanging (west), +x = north. Sizes below replace the [P] values above.
- Room 10.6 long, 6.95 wide (x -3.02 to 3.93), ceiling 3.54, tray 3.95; windows in 3.6 m bays (the scale comes from the 3.6 m bay of the outside model, checked against people in 09)
- Free round columns diameter 0.52, axis 2.78 north of the room axis, at y 3.4 and 7.0; north aisle behind them
- Tray 3 x 5 panels: 3 across and the first rows seen, 5 rows inferred from the length. Cove ribs: 15 on the short side counted, 23 on the long side inferred from the same pitch
- Rows of 6 chairs per long side with tables between (C T CC T CC T C), 2 chairs and a table before the hanging
Inferred: that the room is the west three bays of the front hall and which way it looks; 5 tray rows; ceiling strip over the screen; radiator form; what is outside the windows (lawn north, red veranda posts south). Blinds are shown up as in 06, 07, 09, 12 (04, 05, 08 have them down in the south).
Not built: the middle bay and what lies behind both doors (closed). Not readable, left blank: gold plate on the west door, cup and clock seals.
Outside point: on the ground 1.5 m before the lowest of the three steps, campus (-117.97, -93.5), looking out 176 degrees; checked with rays against the outside model: free ground, the middle door 4.9 m straight ahead at (-118.31, -88.65) on the 0.6 m platform. The real way in is this middle door, then left into the room.

### Second pass (checked against 02, 04, 05, 06, 09, 12 from refitted standpoints, rms 2-3 px at 1400 px)
- Carpet redrawn from the floor rectified out of 04, 05, 06 and 12: brown flowers longer than wide with gold-lined petals, yellow blossoms with pale rims, small double hooks on the vines, golden ground. Positions of the large motifs agree between the photos; the small leaves and hooks between them are filled in by rule, not one to one. The outer rows of brown flowers, hidden by chairs in most photos, are partly inferred
- Hanging redrawn: sails, sun and hull from photo 02 enlarged, finite cloud banks (dark grey above, tan below), sea. Single clouds and waves are free. The seal has three characters that cannot be read: strokes only
- Armchair: boucle cloth, back narrowing upwards, lace with curling leaves and a plain net edge. The leaf pattern is simplified; frame legs are a little heavier than in 02
- Window casements and lattice middle brown instead of honey, cove dark behind the brackets, floor stone darker, light slightly cooler (carpet was salmon)
- Desk open below, as in 09. In 09 its front shows no drawers, in 01 and 11 it has three with openwork rosettes: probably the two sides of one desk; the drawer side is shown
- Weak: view outside the windows is only a blurred sheet; both plants are the same model; the room looks more evenly lit than the flash photo 09; the lattice wall is a little lighter there
