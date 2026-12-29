# Missing faces and floating parts (audit of all buildings, LV 1)

Run: `blender -b -P blender/audit_faces.py -- MODULE[,MODULE..]|all [LV] [--top N] [--only text] [--min m2] [--verts]`
- `back eye / top`: area of faces whose back is the first thing seen by a walker (1.6 m) / from above. The page culls back faces, so each one is a hole. `--verts` prints the corners.
- `island`: a part that touches nothing that stands on the ground (contact 3 cm). Mostly bars 3-5 cm before the glass; look at the big ones and at gaps over .08 m.
- `see-through`, `no roof`: open ground floors, courts and yards count too; only a hint, not an error count.
- It reads out/cache (or the folder in the env variable CACHE), so bake first.

## Before / now
The seven modules z_teaching .. z_eaststrip are repaired, and the out/cache levels 2 1 0 -1 were baked with the new context.py on 23 Dec 05:20-05:30.
All other rows: the module as its owner had it (about 05:05-05:15) baked with the new context.py. Only context.py changed for them, so "now" is what is LEFT for the owner. z_sem.py, z_sci_west.py and others were edited afterwards.

| module | back faces before, eye / top m² | islands before (m²) | back faces now, eye / top m² | islands now (m²) |
|---|---|---|---|---|
| z_teaching | 392.2 / 168.7 | 651 (1856) | 2.8 / 2.6 | 0 (0) |
| z_zhulou | 0.4 / 23.7 | 129 (656) | 0.4 / 2.3 | 106 (142) |
| z_arch | 378.6 / 174.6 | 367 (6380) | 9.2 / 6.4 | 4 (9) |
| z_arts | 470.1 / 449.7 | 151 (6978) | 9.7 / 12.5 | 1 (1) |
| z_fit | 542.8 / 11.8 | 170 (688) | 24.5 / 7.3 | 156 (26) |
| z_humanities | 2488.5 / 106.9 | 180 (2482) | 22.2 / 27.4 | 20 (422) |
| z_eaststrip | 358.1 / 77.8 | 1248 (3740) | 9.7 / 9.9 | 20 (9) |
| auditorium | 0.1 / 0.2 | 3 (46) | 0.1 / 0.2 | 3 (46) |
| gate | 0.0 / 0.0 | 0 (0) | 0.0 / 0.0 | 0 (0) |
| science | 0.1 / 0.1 | 2 (0) | 0.1 / 0.1 | 2 (0) |
| xuetang | 1.8 / 1.5 | 0 (0) | 2.4 / 0.9 | 0 (0) |
| library | 4.2 / 40.9 | 0 (0) | 4.2 / 40.9 | 0 (0) |
| teach | 0.4 / 5.8 | 14 (0) | 0.4 / 5.8 | 14 (0) |
| z_dorms | 4141.4 / 1235.3 | 517 (7673) | 4129.4 / 1235.9 | 453 (7437) |
| z_gates | 1158.0 / 803.2 | 2 (0) | 1158.0 / 803.2 | 2 (0) |
| z_gongzi | 321.0 / 61.0 | 846 (81) | 321.1 / 56.0 | 840 (66) |
| z_jinchun | 219.7 / 46.4 | 51 (73) | 218.6 / 56.1 | 32 (31) |
| z_north | not measured | - | 3816.8 / 4704.4 | 4537 (3711) |
| z_old | not measured | - | 625.1 / 247.3 | 1919 (8055) |
| z_sci_north | not measured | - | 204.9 / 44.8 | 344 (249) |
| z_sci_west | not measured | - | 796.0 / 142.4 | 10137 (1341) |
| z_sem | not measured | - | 471.5 / 58.3 | 273 (1363) |
| z_southeast_res | not measured | - | 1402.5 / 1857.4 | 587 (3832) |
| z_southwest | not measured | - | 325.0 / 41.0 | 41 (266) |
| z_sports | not measured | - | 614.0 / 279.9 | 681 (4266) |
| z_zhaolan | not measured | - | 87.5 / 88.7 | 32 (419) |
| z_zijing | not measured | - | 596.5 / 335.7 | 8085 (12201) |

## Shared causes
1. context.py (fixed): open eaves and gable ends, downpipes off the wall, vent caps, roof plant standing above the roof.
2. `b.face(q,m);b.face(q[::-1],m)`: kit.build merges the vertices and me.validate() then throws one of the two away, so only one side stays. Put the two faces 2-3 cm apart. Known case: z_gates.py fence_run (all fences). Same pattern in the source at (not each one checked): a_street.py:1108, z_gates.py:156, z_gates.py:278.
3. Tile planes without underside in own roof functions: z_gongzi (gz_pan, gy_tile), z_old (tile_brown, tile_grey), z_dorms (gables), z_zijing (zj_roofr).
4. Faces wound the wrong way: z_dorms bigroof 'hip' (one long side), z_southeast_res bikeroof (both skins), z_sci_west passage ceiling.
5. Floors made with a clockwise outline (face down, seen from above): z_old 李文正馆 g_granite z .13 (35 m2); z_sci_west 生命科学馆 canopy sw_concw z 4.0 (25 m2); small: z_gongzi g_concrete_smooth 丙所 (-86.8,-291.3,4.35) and 甲所 (-177.9,-295,6.2), z_zijing zj_under z 2.18, 观畴园 sn_frk (-169.3,326.8,.5). No other floor over 2.5 m2 in the audit.
6. A wall simply missing between two bodies: z_dorms 清芬园 (317,260), z_sci_west 郑裕彤 (-531,30), z_southwest 17公寓 (-572,-522), z_sports 北体育馆 passage (688,430).
Turning triangles to their normals at page load cannot repair 2, 3 or 6; there the face does not exist.

## Left, by owner (coordinates in the request files)
- z_old z_gongzi z_gates library auditorium xuetang teach: flows/req_A.md
- z_zijing z_dorms z_north z_sports z_sci_north: flows/req_C.md
- z_sci_west z_jinchun z_southwest z_zhaolan z_southeast_res: flows/req_D.md
- z_sem (baked ~05:13, before its last edits; rerun first):
  - 经济管理学院 b_84653293: wall z_sem_blue x 654.6, y -458.6..-445, z 0..17.5 faces one way only (230 m2, seen from (650,-447)); band z_sem_fascia z 17.5, x 641.6..643, y -488.7..-446 without underside; roof slabs conc z 24.8..25.1 (507..516,-493..-467) (507..516,-457..-440) without underside and .28 m above the roof; slabs z 24.3..24.7 (526..535,-443..-430) (545..554,-443..-430) 1.4-1.6 m above anything: supports missing.
  - 经管新楼 b_937482182: roof edge z_sem_edge z 19.5..20.4 (x 454.5..489.7, y -518.5..-445.6) one-sided all round.
  - 法律图书馆 b_817157928: z_sem_lawroof z 24.15 (359.8..413,-520..-472) seen from below behind the fins; duct (401..410,-513,24.8) .5 m above the roof.
- my modules, not repaired: z_fit 24.5 m2 and z_humanities 22 m2 are many pieces of small reveals; z_humanities "20 islands, 422 m2" are lanterns standing on the plaza, which is its own object (no error); z_zhulou 106 islands are roof parts and bars a few cm from their support.
- 李兆基科技大楼 (10327870, z_fit) is with another agent.
- 六教: the white paired fins before the south front of A are only visible on the satellite, no photo shows a beam or roof holding them: not built.
