# 大礼堂 (Grand Auditorium, 1921): main hall with stage and balcony. Verdict: GOOD
Photos: ref/in_auditorium/. Other rooms: in_auditorium_foyer.md, in_auditorium_backstage.md.
**Build the state of 2021 to now** (purple seats with orange wood shells, light plank floor, bare brown stage). Newest dated photo: 20 Nov 2025.

## Frame used below (same as blender/auditorium.py)
Origin = dome centre; x east, y north, z=0 = foyer/portico floor (= FL, 2.1 m above ground). Main front faces -y. PLACE rotates it 3.1 deg.
Marks: [S] printed or scaled from the 2013 survey section (06, scale 0.0944 m/px, checked against its printed 19520/4670/7265/565/43955); [P] scaled from the plan (07, 37.5 px/m at 4x, checked against the campus.json footprint); [E] estimated from photos, about +-10 %.

## Photos
Tsinghua arts centre pages: https://www.arts.tsinghua.edu.cn/en/info/1124/1623.htm (A), https://www.hall.tsinghua.edu.cn/column/cdzl_dlt and /cgjs_dlt (H). No licence is stated on any web photo: reference only.
- 01 A, 1252x835: from the stage front, looking S: whole hall, balcony, south window. New seats. BEST
- 02 A, 1252x704: from the rear stalls, centre aisle, looking N: stage, both side arms. BEST (stage still has its grey-green carpet)
- 03 H, file dated 2024-09-13: technical data sheet with two photos. 04 = crop, from the balcony front looking N, higher (stalls, glass floor, side galleries, bare stage). BEST. 05 = crop, wide view S
- 06 survey section 1-1, 清华大学建筑学院, July 2013, looking E. In Y. Liu, "Building Guastavino dome in China", Frontiers of Architectural Research 2014, https://www.scipedia.com/public/Liu_2014c
- 07 ground + balcony plans (levels, seat blocks, door swings), http://changditong.com/product_detail_97.html, uploaded Aug 2013. OLD seat layout (26 rows) and OLD stage outline
- 08, 09 isometric section and structure, 10 Murphy's 1916 section (not built as drawn): same paper as 06
- 11 A: plaque, spot bar, lantern, brick bond, from the balcony looking up at the S wall
- 12 tsinghua.edu.cn/info/1177/84308.htm, 19 May 2021: from under the S balcony looking NW->N: white coffered soffit, blinds down, W side wall. New seats: earliest dated photo
- 13, 14 tsinghua.edu.cn/info/1660/122836.htm, 20 Nov 2025: stalls and rear wall from the stage; stage with cinema screen (scaled down to 2400 px)
- 15 .../1177/84766.htm (photo 李派), June 2021: stage front, steps, screen. 16 .../1177/84308.htm, May 2021: screen and side curtains. 17 .../1181/87786.htm, Oct 2021: from the rear, red LED lettering, stage bare wood
- 18, 19, 20 .../1660/102126.htm, 11 Mar 2023: stage with curtain; S view with house lights off; stage front
- 21, 22, 23 qxcm.tsjc.tsinghua.edu.cn (清新时报, 1 Apr 2024): steps and white brick close up; S view; LED side wings
- 24 thepaper.cn/newsDetail_forward_9491921 (Oct 2020): stage, OLD dark seats, red aisle carpet
- OLD STATE 2011-c.2020: 25 H, file dated Apr 2014, S view, dark red curtains; 26, 27, 28, 29, 32 changditong 2013: grey-mauve seats with fold-down tables, grey-green floor, stage tower, stage E side. 30 thepaper, 1920s: scalloped balcony drape
- 31 beijingcitylab.org/tsinghuafinder/place-songhe-shanfang.html, 2010 dig photo of the basement (苗日新, 熙春园·清华园考)

## History of the inside
1921: cork floor, 1200 or 1487 seats (sources differ). 2009-2011 repair led by 朱文一: acoustics, steel stage rig, ruin of 松鹤山房 found 5 Jan 2010. Between the photos of 24 (published 2020) and May 2021: today's seats and plank floor. Walls, arches, vaults, windows and balcony fronts look the same in all photos since 2013.

## Plan
Greek cross. Structural axes y: D -9.76, E +9.76 (square 19.52), C -14.43, F +14.43 (arms 4.67) [S]. Same in x by symmetry. Clear hall 28.45 m E-W [P], 28.86 m N-S [S].
- Four corner piers; clear span between them 18.24 m; pier/arch band 1.25 m deep (9.12 to 10.37) [S]
- Corner blocks between the arms (each about 4.0 x 4.6 m inside [P]): SW, SE = 过厅 (stairs down along their outer wall), open to the hall; NW, NE = 门厅 with the side entrances
- Stage in the N arm; a 11.07 x 4.3 m recess lies behind it (backstage sheet)

## Floor levels
- Rear cross aisle z=0 from y -14.43 to about -11.9; then slopes down to z -2.09 at y +1.7 (about 1:6.8); level from there to the stage [S]. Plan prints -2.200 for this floor
- Light oak-coloured planks (sRGB of sunlit part about 191,160,135), boards run E-W [E]. Side aisles step at each row with yellow edge tape (12); centre aisle: grey-green carpet, 1.5 m [P], sloping
- **Glass floor** over the 松鹤山房 ruin: NE corner, between stage wing, E planter and the NE door, about x 8.6..12.7, y 4.9..8.5 [E]; dark green glass in a grid of large panes, steel joints (04 right)

## Ceiling
- Four semicircular arches: intrados r 9.12, centre z 4.58, crown 13.675; outer edge r 10.27-10.37, crown about 14.9 [S]. Grey-brown brick/stone, mottled, no mouldings
- Centre: one smooth plaster surface, grey-green (117,125,105 looks right in daylight; photo samples are darker), no coffers, no ribs, no lamp. Pendentives come to a point at each pier top (z about 4.6-5). Fit [S]: pendentive sphere R 13.7 about (0,0,4.58) up to z 14.9, then a flatter dome R 11.1 about (0,0,8.5), apex z 19.6 (printed in the paper). Drawing coordinates r->z: 9.1->15.0, 8.2->16.0, 7.1->17.0, 5.9->17.8, 3.7->19.1, 0->19.65. Photos show no crease: blend it
- Each arm: barrel vault, cream-tan plaster (about 200,175,135), crown z 13.93, from the arch band to the end wall [S]. Two round-headed niches per arm at gallery level cut into its haunches: outer width 3.0, inner 2.4, foot z 5.1, crown 9.7 [S]; tan reveal, grey brick inside
- Hanging lanterns: one per arm on a long rod in the arm's centre (seen in S, E, W): hexagonal tapering dark iron lantern, pale glass, white camera/antenna boxes on top (11). About z 9.5 [E]. Not lit in any photo
- Two small round warm lamps on the S piers just above the balcony, two more on the N piers

## Walls
Grey-buff brick with thin joints, laid partly in diagonal/herringbone panels between straight-bonded piers (11, 21 background, 13); reads grey-brown by daylight, golden under warm light.
- **E and W walls**, symmetric: 5 bays centred y +4.4, +2.2, 0, -2.2, -4.4. Upper window: overall 10.5 m wide under a segmental head r 7.7 (crown z 12.3); five lights 1.70 wide, brick mullions 0.5; lower tier z 6.2-9.0, transom band 9.0-9.5, upper tier 9.5 to the arc [S]; dark steel glazing bars, 4 panes across. Dusty-pink pleated drape follows the arch and hangs over its head, second pleated pelmet across the transom band
- Ground windows: five, 1.70 wide, z 1.2-3.05+ (head hidden behind the gallery), dark steel, 4 panes across; orange-brown pelmet above; brown pleated roller blinds when dark (12). Below bays 1, 3, 5 a dark louvred panel 1.65 x 1.32, z -0.3..1.03 [S]
- Planter ledge along both walls: faced with white long bricks, brown wood cap, white pots with green plants; top steps up to the south: z -1.09, -0.83 (y<0), -0.54, -0.30, 0.0 [S, step positions in 06]; about 0.4 m deep [E]
- Doors from the arms into the NW/NE vestibules: dark double doors in a stone frame, green exit sign above; foot z -2.09; palm in a white pot beside each. Upper doors of the N niches lead to 音响室 (W) and 灯光室 (E)
- **S wall below the balcony** (y -14.43): three door openings 1.9 wide at x -3.8, 0, +3.8, round heads with fan transoms (bright in 25, covered in 01), dark purple-brown double doors with one oval window per leaf and long vertical handles; two arched recesses at x +-7.5, 1.75 wide, closed by tan pleated curtains; one black loudspeaker on each pier between
- **S wall above the balcony**: window of five lights, z 9.5-12.3 [S], pink drape round the arch. Black spot bar under it, about z 8.9 (8-14 fixtures). Plaque "人文日新", to be read right to left, gold characters, deep blue ground, fret border, dark edge, about 2.2 x 0.76, centre z 7.9 [E]. Below it three square projection windows 0.8 m at x -2.1, 0, +2.1, z 6.8. Dark double doors at x +-7.1, 1.4 wide. Four black loudspeakers
- **N wall above the stage**: blank brick, round school emblem 清华校徽 (pale gold relief, star in the middle, ring lettering 清华大学 ... not readable), diameter about 2.2, centre z about 12.6 [E]

## Balcony (U: E, S, W; none on the N)
- Front between the piers on axis D and at x +-9.76: 18.24 long, z 3.05 to 4.45, grey-green painted mouldings (119,137,125), 9 white recessed panels in groups 3+3+3, separated by 2 bracket posts at about 1/3 and 2/3 (panels of the middle group longer); on top a low grey-green metal rail with sloping plates, rail about z 4.6-4.9
- Side galleries 4.4 deep [P], 4 rows parallel to the wall; three seat blocks per side with two gangways. South: floor from z 3.87 at the front, 5 steps to 4.925 at the back [S]; 4 rows in 3 blocks of 10 seats (plan 07; not countable in photos); sound/light desk of light wood in the centre (01)
- Soffit: white/cream flat coffers between deep beams with recessed round warm downlights (12, 28); S soffit slopes up to the rear
- Access: stairs from the foyer to the doors at x +-7.1; doors at the N ends

## Stage
- Data sheet: opening 14 x 6 m, depth 7.5 m; 12 bars; screen 8 x 4.5 (lifting) + fixed metal cinema screen; yellow back curtain 14 x 6; LED strip 15 x 1.9
- Floor z -1.13 [S], red-brown polished planks; main front at y +6.0, about 15.3 wide; side wings set back about 1 m, total about 18 wide [E]. Front: white-grey long bricks in stretcher bond (about 8 courses), brown wood nosing 0.15 high; four small dark grilles (two each side)
- Steps in the centre: 5 red-brown wood treads, 1.4 wide [E], flanked by white brick
- Yellow curtain at y about +13, z -1.1 to 5; opens to the white screen with black mask, curtain then hangs as two bundles
- Black steel truss towers left and right, about 1.8 wide, 6.6 high, x +-(6.5 to 8.3), y about 8-9, with spotlights; black truss above, z 6 to 8.2, carrying the dark LED strip z 5.95-7.85 at y about 6.7 (red text at events, e.g. 17, 18), loudspeakers on top; 15 white rectangular panel lights in 3 rows of 5 below the rig

## Seats
- Official count: 882 (H) or 976 (arts centre, 2021 page). Stalls: 4 blocks, 3 aisles + wall aisles. Centre blocks 10 seats per row, width 5.55 (0.555 per seat) [P]; side blocks 9 in the front row, then about 10, shortened at the corner piers
- 17-18 rows, pitch 0.94 m, first row y +3.7, last y -12.3 [S, seats counted in 06; 16-17 countable in 01]. Do NOT copy the 26 rows of plan 07
- Side block front row is level with the centre one (04). Aisles: centre 1.5, side 1.4, wall 1.5 [P]
- Chair: tip-up, purple fabric (about 110,60,100 lit), orange-brown bent-plywood back and perforated seat shell, wide wood armrests with purple side panel, black round pedestal foot, small round number disc. Balcony chairs the same

## Entrance
Hall doors x -3.8, 0, +3.8 at y -14.43 lead to the foyer, whose three bronze doors under the portico (same x, y about -21.7) are the outside doors to use. Side entrances (辅助入口) are in the outer walls of the NW and NE corner blocks, W and E faces, y about +12, level -2.2.

## NOT visible in any photo
Dome apex and the centre of the ceiling (only its lower half; shape from the section); E and W walls seen only obliquely; inside of the four corner blocks; rear rows of the S balcony; side gallery rows by the window wall in the S half; window drapes fully closed; emblem lettering; lit lanterns; exact row lengths beside the SW/SE piers.
Not used: the hall site links a 360 view (https://www.hall.tsinghua.edu.cn/sites/360/c.html), a 120 KB Flash program; it was not downloaded.

## Model (blender/in_auditorium.py)
- Hall, foyer, both corner blocks and both balcony stairs, in the frame above shifted by +21.7 m in y (middle bronze door = y 0). Cameras of photos 01 and 02 were fitted by least squares; views 回望大厅 and 望舞台 use them.
- Corrections found by the fit: the pendentives end at z 9.2 (not 4.6-5); 17 rows of stalls, first row y +2.74; the drapes over the E and W windows hang about 1.1 m in front of the wall; E/W lantern bodies at about z 8.5; stage front y 6.0, x +-8.0, wings to +-9.1 at y 7; curtain about 13.4 wide; steps end at y 4.6.
- Stairs: only the run is known (plan 07). 29 risers of 17 cm, quarter landing, half landing, 4.925 m. Plaster, terrazzo treads and hand rails are inferred.
- Inferred as well: herringbone panel positions, ceiling and blinds of the upper corner rooms, foyer end walls below the cornice, number of globes (3), side gallery seat blocks (8+10+8 by 4), a soft fill light for the evening.
- Closed: vestibules NW/NE, sound and light rooms, 饮水, 值班, projection room, basement stairs, space behind the stage curtain.

### Second check (photos 01, 02, 04, 05 measured again; replaces the values above where they differ)
- Photo 02 stands at y about -11.5, not -13: from -13 the balcony front would hide the arch, which the photo shows. Photo 04 fits a camera at the middle of the S balcony front.
- Stalls: centre aisle about 1.1 m clear (carpet 1.1), pitch 0.575, centre blocks x 0.60-6.35, side blocks from x 7.45, side aisles about 1.0. Chair about 0.91 m high. The plan's 1.5 m aisle belongs to the old seats.
- Balcony chairs are another, lower type (about 0.86 m, pitch about 0.52): from the hall one sees the orange plywood of the tipped-up seat with a purple rim above it (04). That they face the hall centre is a reading of this photo; gangways of the side galleries at y +-3.2 to +-4.1.
- Balcony front z 3.11-4.36, top rail 4.68. Planter tops step at y +1.1, -1.1, -3.3, -5.45. Glass floor starts at y 4.1 or further S. Equipment under black sheets at the N ends of both side galleries, an instrument under a red cover on the W stage wing (04, 2024).
- Fanlights of the three S doors are dark today (01, 05), bright only in the 2014 photo.
- Still inferred: stairs and their finish, corner rooms, foyer end walls, number of globes, depth of the glass floor under its panes (plain dark glass, the ruin is not shown), row count 17, exact size of the balcony chairs, both fill lights (side galleries, dome) for the evening.
- Weak: chairs total 904 (official 882 or 976); drapes are stiffer than the real ones; carved wood and relief of the foyer follow the character of the photo, not its pattern; stage without the grey-green carpet of 01 and 02 (bare in 04 and since 2021).
- The stage edge and the sides of the top step carry lines without area (guard()): they show nothing, but keep the walk map from letting the visitor step off the stage over the chairs.
