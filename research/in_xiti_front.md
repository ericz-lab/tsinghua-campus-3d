# 西体育馆 前馆 (gym with the running gallery, 1916-19, Murphy). Verdict: GOOD
Photos: ref/in_xiti_front/ (19: 12 photos and an old plan, 6 drawings). [D] read from the drawings, [C] counted, [E] estimate.

## Photos (reference only; no free licence)
- 02 https://www.tsinghua.edu.cn/info/1177/125417.htm (Apr 2026, Tsinghua News): standing at floor near the N end on the axis, looking SOUTH; roof, gallery, end wall. NEWEST, BEST
- 03 https://mp.weixin.qq.com/s/QIPDB7htnxB8ewPHCWu0jw (2026): same direction
- 04 https://www.sohu.com/a/363210947_397252 (2019, b/w): EMPTY hall looking NORTH; floor, lower walls, spiral stair in the NW corner. KEY for the opposite end
- 07, 13 https://www.tsinghua.edu.cn/info/2195/93153.htm (2021-22); 08 https://www.tsinghua.edu.cn/info/1177/83171.htm (Xinhua, Apr 2021): towards a long side with windows
- 09, 10, 11, 12 https://www.tsinghua.edu.cn/info/1660/32319.htm (27 Apr 2019): 09 game, towards the NW corner stair; 10-12 dance, cheer, group
- 05 sohu page: volleyball about 1950-60, history only
- 01 sohu page: old 1/200 plan, ground and upper floor
- 20 plan, 21 section, 22 axonometric, 23-26 renderings: student project https://dantelong-neo.github.io/Dante-s-Website/HTML/en/design/5/projectPage.html (no licence stated). 20 and 21 show the measured existing building (checked: court comes out 28.3 x 15.1 m). The RENDERINGS are proposals: wood panelling, translucent balustrade, glass openings, green covers, white blinds do NOT exist

## Plan [D]
- Clear 30.6 m (N-S) x 18.47 m (E-W), walls 0.45; floor +-0.00, portico -0.18, street -0.53
- Court 28 x 15 m along N-S. West corners rounded inside
- Portico EAST, honour room WEST, lobby wing SOUTH, second wing NORTH
- Doors: E wall: centre double door to the portico. W wall: centre double door to the honour room. S and N wall each three: west one single, middle double, east one (S single, N double)
- 4 iron spiral stairs, one in each corner (01 [D]; NW one seen in 04 and 09)

## Heights [D]
gallery underside +3.0, inner lip +3.5, track rises to +4.2 at the wall, rail top +4.5 to 4.75; window sill +5.9, crown +9.0; wall top +10.9; truss lower arc from +6.2 at the wall to +9.3 in the middle; inside ridge about +12.7

## Running gallery (all round)
- Oval opening 25.8 x 13.9 m with half-round ends; gallery about 2.3 m wide at the sides, large areas in the corners. Track dished towards the wall. Known as the "80 yard" track
- Smooth white lip about 0.5 high; underside white-grey on cantilever brackets, dark below
- Railing: black iron, about 1.0 m, 2-3 thin round rails, posts every 2 m fixed outside the lip with a pointed drop end
- 4 glass backboards with green padded lower edge and orange rings, on the gallery lip, one in the middle of each side

## Roof
- 6 riveted steel arched trusses, cream white, in 3 pairs beside the windows; king-post fans, lattice struts
- White sloping ceiling with purlins; cross gable over each side window
- Skylight along both sides of the ridge, about 25 m long, 3 m wide each side, milky glass with thin dark bars: main daylight
- Grid of long thin white pipes with one cross pipe under the trusses
- Lamps: grey bell-shaped hanging lamps, white light, 6 rows across of about 7, 0.45 m, at +7.0; at least 20 in one picture [C]

## Walls
- Bare brick, grey-brown with lighter joints; below the gallery darker red-brown
- Long sides: 3 half-round windows each [C], about 5 m wide, 9.4 m apart, small panes, brick arch, brown-red frame; heavy dark red velvet curtains with scalloped pelmet; white radiators below, on gallery level
- South and north end: red-brown steel uprights and beams, X bracing in two bays; middle: brown double door at gallery level, above it a small balcony with black rail and a second door at about +7.4; red hydrant cabinet and small dark door at the west side
- White round clock on the EAST wall near the south window
- Below the gallery: green exit signs; N end [04]: door by the spiral stair, middle double door, wide double door at the east, padded panels between
## Floor
Yellow oak strips laid as herringbone, glossy varnish, white lines of the basketball court

## Furniture
Low benches at the walls; board on the wall about teams hiring the whole hall (only partly readable: leave the text out). Red carpet, chairs, purple backdrop, loudspeakers, panels in 02/03 belong to the meeting: leave out

## Way in
- Middle door behind the portico on the EAST front: about (-238.1,147.9), looking out bearing 85.5 deg. (Corrected below: stand at (-229.9,148.6).) Use the door of the outside model; the map outline is up to 6 m wrong here
- Daily entrance: south wing, 24.9 m south of the axis on the east front, then lobby
- Lobby (13.6 x 7.6 m, square tiles [D]): only a rendering (25), NO photo, verdict NONE

## Not visible
Inner side of the portico door, east and west lower walls in full, top of the track, the three other spiral stairs, lamps along the whole length

## Model: blender/in_xiti_front.py (textures and signs: run the same file with a plain python)
Frame: x = north, y = west, door to the portico in the middle of the east wall at the origin. Hall 30.6 x 18.47 m.
- Solved from the photos. 02: camera 4.9 m from the N wall, on the axis (0.2 m east), 1.6 m high, lens 865 px of 1267, tilted up 3.5 deg. 04: 2.7 m from the S wall, 0.33 m west of the axis, 1.53 m high, lens 1148 px of 1080, up 5.2 deg. Both overlay the render within a few px.
- From that: uprights 2.62 / 4.75 / 7.0 m from the axis; beams +6.45 and +9.32; gallery doors to +6.43, balcony +7.2, small door and red cabinet on the west side of both ends; lip +2.8 to +3.52; rails +3.94 and +4.50, 28 posts 2.41 m apart; trusses at x = 3.4, 6.45, 13.15 each way; windows 9.8 m apart, inside 5.4 m wide, sill +5.78, crown +8.55 (this corrects "+9.0" above); 7 lamps on each truss, 2.3 m apart, lower edge +6.85, south rows 6.1 to 6.7 in 2026, one missing: 41; parquet bands 0.20 m (period 0.40 m); 6.75 m line and trapezoid key.
- Photo 07: E wall: dark panelled door, sign and emergency light above it, no radiator but a small vent under the middle window, footrest bars between two posts. Photo 09: the board by the stair reads 教授队租用全場 / 請勿上楼免干扰 / 請相互尊(rest hidden, left out).
- Inferred: SW stair (its rail is seen in 02, not the stair); no stairs in the east corners (plan 20 has none, old plan 01 has four); lower S wall (behind the backdrop in 02: doors from plan 20, pads as at the N end); lower W wall and the door to the trophy hall; colour and surface of the track; benches; undersides of the brackets; second short cross pipe.
- Weak: skylight bars, purlins and rafters of the cross gables counted from oblique views only; radiators at 8.1 and 11.25 m seen at the N end, mirrored to the S; night light.
- Left out: exit through the lobby (no photo), everything of the 2026 meeting, dark things in the NE corner of 04 (not recognisable), low exit sign and niche in 10 (place unknown).

### Check by a second modeller (compared with 02, 04, 07, 08, 09 from their own standpoints)
- Corrected. Trusses: no upper chord is visible in 02, the posts and diagonals end in the ceiling (now a painted rafter band); lower chord slimmer and lower at the wall (about +6.0) and higher in the middle (+9.43), riveted plates, weathered paint. Purlins sit on the truss posts. Ceiling grey-white with faint board seams. Skylight: 76 fields a side with pale bars, one dark bar along each side, grey-green ridge. E windows: few big panes (uprights 0.52 and 1.55 m either side of the middle, cross bars +6.24, +7.0 thin, +7.72; from 04, 07, 08), not a fine grid. Lamps: short bowl under a cylinder. Brick darker and browner, floor yellower, steel, doors and red parts darker. S end: small door to +5.52, red cabinet to +5.81 (0.2 m lower than at the N end), cabinets 0.76 m wide. Invented iron posts above the rail at the backboards removed.
- Cabinet lettering 消火栓 / 灭火器箱: only partly sharp in 02 and 04 (the characters 火 and 火器箱 can be made out), completed from the standard wording; the small lines are plain bars.
- Outside door: the point under the portico lies inside the solid outline of the building in web/public/c/place.json, where the visitor cannot move. Use (-229.9, 148.6), heading 85.5: in front of the portico steps, on the axis of the middle door, 6.3 m from it.
- Weak: the side backboards hang about 0.2 m lower in 02 and a little higher in 07 and 08 than the regulation 3.05 m used here. Truss feet are up to 0.25 m nearer to the walls than in 02. Count of skylight bars, colour of the ridge and ceiling seams come from one oblique view. Daylight is flatter than in 02 and 04, the space below the gallery brighter. Undersides of the gallery look yellower than in 09. Rivets are a texture on the plates only.
