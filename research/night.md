# Night on the campus: what the pictures show (for web/night.ts)
Pictures are visual reference only, none is used as a texture. Commons files are in `ref/night/` with `CREDITS.txt`; the others were only looked at on the page.

| Place | What is seen | Used as | Source |
|---|---|---|---|
| 二校门 | White, slightly bluish floodlight on the whole front, dark sky behind, one orange road lamp on the right (2008). Floodlit neutral white in 2015 too | two cool white floodlights on the ground in front | Commons `清华大学二校门夜景.JPG`; https://www.tsinghua.edu.cn/en/info/1245/4866.htm (first picture) |
| 大礼堂 lawn | A row of very bright **cool white** balls on both sides (2021 fog picture, and the album picture "Sundial and Auditorium on a starry night"); the grass near them is bright green; the hall itself is **not** floodlit | crook globe lamps cool white, hall lit by its two door lamps only | Commons `2021年清華夜晚雾景.jpg`; album p. 13 https://gmba.sem.tsinghua.edu.cn/images/Tsinghua_University_Campus_Life_Photo_Album.pdf |
| 水木清华 | Hall over the pond lit **warm** under the eaves and behind the lattice, white lamps among the willows, both mirrored in the water | three warm lamps under the eaves, lamps mirrored in the water | album p. 44 |
| 工字厅 gate | Porch lit warm from above, street in front dark blue | three warm lamps in the porch | album p. 41; tsinghua.edu.cn page above (last but one) |
| 紫荆 flats | Most windows lit in **cool white**, few warm; roads round them **orange** (sodium); ground floor and shops bright | window colours of the flats, sodium road lamps | Commons `2018年清華中秋夜紫操上的星火点点.jpg`; album p. 36 |
| Main square | Five-ball lamps **warm yellow** at dusk (2016), sky red to blue | five-globe lamps warm | Commons `清華主稜前晚霞.jpg` |
| Campus from above | Orange roads between dark trees, greenish white spots inside, city lights to the horizon under a brown to violet glow (2015) | aerial view, lights of the city round the campus | tsinghua.edu.cn page above (7th picture) |
| Garden yard | Tall globe lamps **off**, one white wall floodlight (2021) | not used | Commons `2021年清華秋夜景.jpg` |

**No night picture found:** 主楼, 新清华学堂, 六教, 清华学堂, the libraries, 艺术博物馆. Nothing there is floodlit in the model; only windows and lamps glow. The glazed tops of the pillars before 新清华学堂 are lit because they are lanterns (assumed). LED replacements of the orange road lamps after 2018 are possible, not checked.

**Assumed:** all hours at which rooms go on and off (student flats drop at 23:00 as asked for, a rest stays on), share of curtains, power and reach of every lamp, colour of the 紫荆 yard lamps (neutral white), bell and lawn lamps (warm), the lights of the city outside the campus (random points along a grid), the moon (nearly full every night, follows the sun by 160 degrees).

Data: `python3 blender/night_data.py` writes `web/public/c/night.json`: use of every building (from names and kinds in campus.json) and the 50 door lamps in `data/night_lamps.json`, read off the near tiles on 2026-12-23. Run again when buildings change; the lamp list has to be read off anew if door lamps move.

Windows are found by material name (glass, glaz) and, for panes that are plain colours in the merged meshes, by the list `PANES` in web/night.ts (六教, science, sports and other new buildings). A new pane colour without "glass" in its name must be added there or it stays dark.
