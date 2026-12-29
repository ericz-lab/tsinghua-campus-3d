# 桃李园 1F 风味小吃 Food & Snacks. Verdict: GOOD
Photos: ref/in_taoli_f1/ (8), 2012 to Oct 2024. Structure, floor, columns, tables, counters stay the same over the years; only the lamps changed. **Build the state of Dec 2023 / Oct 2024.**
Marks: [P] published, [X] outside model, [C] counted, [E] estimated, [G] inferred.

## Photos
- 01 https://blog.sina.com.cn/s/blog_6cbe19b10102dwq3.html (此时此刻100, 2012-06-01): empty hall, long axial view looking W: escalator left (S), counters right (N), windows at the end. BEST for the plan (lamps out of date)
- 02 https://finance.sina.com.cn/jjxw/2023-12-01/doc-imzwnuqw8885205.shtml (Dec 2023, caption 夜宵): across the tables to the counter line, looking N. BEST for today's look
- 03 http://baijiahao.baidu.com/s?id=1641315237691680094 (2019): looking S to the escalator, stair door in a black wall, teal sign
- 04 http://www.dianping.com/shop/1918093 (undated, LED bars, so after 2019 or 2F): counter line in a slant view
- 05 https://m.thepaper.cn/newsDetail_forward_29121869 (Oct 2024): counters 煎饼手抓饼烤冷面 and 老北京炸鸡 close
- 06 dianping, same shop (249 px, undated): pale-green column, LED bars, windows behind
- 07, 08 bilibili BV1p44y137xe (2022), preview frames 480x270: 07 entrance under the glass front with door curtains; 08 counter front and floor bands
- All rights with the authors; reference only

## Plan and size [X]
- House frame: origin = centre of the round front, x right seen from the front, y into the house. World C (139.6, 806.0), turned 51.2 deg. "N/S/E/W" here are frame directions: N = back (y+), S = front
- Round front: outer radius 29.2, columns every 18.9 deg, back wall y about 16.6; hall inside radius about 27, so about 54 m long; counters straight along the back; wings at x +-20..32, y 5..16 hold stairs and kitchens [G]
- Floor at z 0, next floor about 5.0; soffit outside 4.32
- Square columns about 0.7-0.8 m, about 8 m apart along the hall [E]; in 01 one row of 6 or more columns at the left and one at the right of the main field [C]

## Ceiling (02, 01)
- Exposed: slab, crossing beams, square ducts, pipes all painted dark grey #3A3C3E; one large duct along the hall, branches across, light grey air grilles below
- Dropped white plasterboard field at the escalator side with downlights (01, 02 left)
- Today: suspended white LED bars, rounded ends, about 1.2-1.5 x 0.15 m, on two cables, in rows parallel to the counters, about 3 m apart, about 3.2 m above the floor; cool white. (2012-2019: aluminium bell lamps about 0.4 m, single, on rods)
- White cone detectors, white dome cameras

## Walls and columns
- Columns clad to the ceiling in glossy glass panels, pale green #BFD6CB and white, thin joints, with posters and purple no-smoking plates; hanging baskets with ivy at some
- S side: glass front and curved windows; black wall with door to the stair and teal sign (white letters, unread) (03); escalator open in the hall, stainless sides, black handrail, going up to the left in 03, planted foot
- W end: windows over the full width, dark frames, about 10 lights (01)

## Counters (N, whole length) (02, 04, 05, 08)
- From bottom: front in stainless with 3-4 horizontal pipes as tray rail and pale-green glass panel, black stone top at about 1.0 m; stainless framed glass windows; above them a row of red (2023-24) vertical menu slips with white text, one next to the other; green letters on the glass with the name; then a stainless band with **back-lit colour photographs of the campus** (each about 1.2 x 0.6, purple, green, orange tones: 二校门, bridges, lotus pond), white soffit strip with lamps on top
- Stainless piers about every 2.5-3 m divide the windows
- White tiles (about 0.2 x 0.3) and stainless hoods in the kitchen behind; warm food lamps
- Names read: 老北京炸鸡, 煎饼手抓饼烤冷面, 烧鸟丼 (2022). Others not legible
- 2012: a small shop kiosk stood in the hall (same blog)

## Floor
- Polished beige tiles #CDBB9A, about 0.6 x 0.6 [E], crossed by blue-grey bands #7E8790, one half tile (0.3) wide, running diagonally across the hall in long parallel lines (01, 02, 08)

## Furniture
- Fixed units of 4: black square steel frame with X-shaped legs, oblong top about 1.2 x 0.6 with black edge, printed (white, blue, red: slogans, adverts; in 2023 mostly white); four fixed seats: round white disc 0.35 on black post, black tube back in the shape of a fan / tulip (3-4 loops), back top about 0.9 m
- Arrangement (01): long rows along the hall, tables end to end with a gap of 0.4 m, main aisle about 2.5 m in the middle with diagonal bands visible, 2-3 rows on each side; tables turned across the hall [C, E]

## Way in
- Outside door: dark metal/glass entrance box between the two towers of the frontispiece, up five steps; panel with gold letters 桃李园 behind the glass; in winter crimson curtains, in 2022 clear plastic strips and a red mat (07). It leads into the front centre of this hall, near the escalator [E]
- Door plate "桃李园餐厅" with opening hours

## Not visible in any photo
Entrance zone from inside, E end wall, the whole S window wall, names over most counters, tray return, toilets, stairs in the wings

## Model (blender/in_taoli_f1.py)
House frame of b_taoli_zijing.py (origin = centre of the round front, x right, y inwards); room frame = house + (0, 31.0), door at y 0.
- 01, 02, 03 solved together (a few px left over): cam 01 (26.70,-0.80,1.44) -> (16.73,-0.09,1.35) fov 50.4; cam 02 (19.78,-10.28,1.15) -> (16.40,-0.87,1.98) fov 43.3; cam 03 (20.14,9.20,1.38) -> (12.84,2.36,0.12) fov 49.2 (vertical). The W window transom comes out at 2.34-2.6, outside model 2.45 = scale is right
- Column grid 8.4 m: x ±4.2, ±12.6, ±21; y -3.6 and 4.8; 0.80 square, clad to 3.6, joints at 1.02 and 2.43, E and W faces pale green, N and S faces white
- Counter front y 12.0, 12 bays of 4.2 m, 2 stalls and 3 back-lit photographs (1.17 x 0.68) a bay; ledge 1.07, slips 1.80-2.09, photographs 2.20-2.87, cornice 3.31
- Slab 4.87, beams 4.2 and 4.4, trunk duct x 16.55-17.4, z 3.46-4.08; light bars 1.2 m, 2.8 m apart along the hall, rows about 2.25 m apart, z 2.95 (not 3.2)
- Escalators: two, crossing, 5.0 m rise at 35 degrees, y -7.72..-6.2 rising W (foot x 8.2) and y -6.03..-4.7 rising E (foot x -0.8); white box over them x -5..13.4, y -11.6..-2.73, bottom 3.35
- Floor: two rows of 0.6 tiles, then one band 0.4 wide, period 1.6, at 45 degrees (not 0.3)
- Correction to the sheet above: the long side of the tables lies ALONG the hall (01, 02), seats on the N and S sides; units 1.68 apart, aisle 2.64
- Black wall with the teal sign = back wall of the E tower (y -20.4), stair door x 5.55-7.1, board x 7.8-9.75 (03)
- E half of the counters as in 05 (lit food case, steel front), W half as in 01, 04, 08 (green glass panel between pipes); where the change really lies is not known
- Inferred: foyer between the towers (plain white walls, ceiling 4.05, light), W tower wall and door, E end wall with door to the wing, SW quarter with its rows of tables, W half of the ducts, shaft over the escalators above z 5 (closed with white walls, 2F not shown), kitchen beyond the first 2.6 m, view outside the windows (drawn trees and houses), steps of the tower stair
- The other 21 stall names, teal sign, posters and most menu slips cannot be read: blurred strokes and colour blocks. The campus photographs are painted afresh after their colours and main shapes in 02 and 05
- Not built: columns S of y -3.6 (none seen), kiosk of 2012, bell lamps of 2012-2019, tray return, toilets, people
- Plan numbers: 218 units = 872 seats, not counted in any photo

### Check by a second modeller
- Corrected: the diagonals of the table units ran down through the floor; they rise from the seat rail on one side to the table on the other and cross (01, 03). Tubes of the backs 29 mm, glossy black (02)
- Corrected: food cases have a slanting glass front, closed ends, bulbs, yellow light and woven baskets (05); ledge there steel, black stone only in the W half; photograph band, slips and lamp strip in the order of 05
- Slips read in 05: 小酥肉, 脆皮五花肉, 老北京炸鸡排 (partly under glare, completed from the stall name), 里脊, 肉串, 豆腐串, 鱿鱼, 薯塔, 培根; 小酥肉 and 脆皮五花肉 are less certain than the others. "Coca-Cola" heads as in 05, used for all stalls (seen only at two). Table print 欢迎新.. from 03, the rest hidden there. In 02 one more name ends in 饭 (not used)
- Light made neutral white (6400 K) after 04, 05, 06; 02 is warmer because of the phone
- Side of the tower stair closed (one saw through under each step)
- Still inferred: what stands on the benches and ledges (pots, trays, sauce bottles, pans, bowls), the same baskets in every case of the E half, hands of the clocks, number of printed tables (01 and 03 show many, 02 nearly none: about one in four or five here)
- Weak: food pieces simple and paler than in 05; steel without brushed grain; poster pictures schematic; foyer bare; escalators end at a closed white landing
- Door: the outline in data/campus.json reaches 34.8 m before the centre, the modelled towers only 30.6; a point 1 m before the doors lies inside that outline. Point moved to 35.8 m: (167.5, 783.6), heading 128.8, on the terrace, 4.7 m before the doors
