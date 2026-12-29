# The two stone lions before 工字厅: mon_lion_gz_w, mon_lion_gz_e

Script `blender/sc_lion_gz.py` (`-- w` or `-- e`, about 60-115 s each). Sheets `out/sc_mon_lion_gz_w_cmp.jpg`, `out/sc_mon_lion_gz_e_cmp.jpg`.
Near 59 460 / 59 460 triangles, far 1 392 / 1 391, plinths included. Front = -y, ground z = 0.

## Photos
- `ref/bld_west/off_gongziting.jpg` (enlarged in `ref/sculpt/gongzi_lions_crop.jpg`): BOTH lions in one picture. West from the south-west, east nearly in profile.
- `ref/sculpt/mon_lion_gz_w_east_side.jpg`, `_w_front.jpg`, `_e_west_side.jpg`, `_e_front.jpg`, `_gate_near.jpg`, `_gate_far.jpg`, from two Sina blogs:
  https://blog.sina.com.cn/s/blog_bdbef0ce0102y85d.html and https://blog.sina.com.cn/s/blog_67e994ec01012550.html (credits in `ref/sculpt/CREDITS.txt`)
- `ref/gongzi/w7.jpg` (night, frontal) looked at only.
- No photo shows either lion from behind. The outer side of the west lion is seen only obliquely (shared photo), that of the east lion not at all.

## Sizes and how measured
- Plinth body 1.00 x 1.86 x 0.50 m, foot +0.024 m, total height 2.35 m (unchanged; from things of known size in the photos: bicycle, person, door; +-0.15 m).
- Second round: the four near cameras were fitted again, to the straight edges of the plinth (arrises, fields, joint, ledge) and to upright lines of the walls. Origin = centre of the plinth on the ground, metres; f in pixels of the 1211 x 908 photos, image centre 605.5, 454; yaw from +y toward +x, pitch, roll in radians.

| photo | f | x | y | z | yaw | pitch | roll |
|---|---|---|---|---|---|---|---|
| w1 | 905.434 | 2.301 | -2.711 | 1.561 | -0.876 | -0.088 | -0.017 |
| wf | 1483.807 | 1.749 | -4.706 | 1.079 | -0.392 | 0.085 | 0.034 |
| e1 | 842.242 | -1.853 | -2.427 | 1.085 | 0.638 | 0.033 | -0.135 |
| ef | 862.738 | -1.733 | -2.652 | 1.046 | 0.486 | 0.186 | -0.041 |

  w1 = `_w_east_side`, wf = `_w_front`, e1 = `_e_west_side`, ef = `_e_front`. Residuals mostly 1-5 px, single edges up to 13. The two east cameras stand nearly in one direction, so depths on the east lion's far (standing) side are weak: that leg follows the west one, moved about 11 cm forward by eye.
- Edges of the legs, overhang, thigh, toes, cub and cloths were picked in these photos and turned into 3D points (two views, or one view and a plane).

## Body and plinth, third round (critic list `out/crit/lion_gz2.md`, items 7, 8, 9, 12, 13, 15 body, 16, 17)
Compared at the four plinth cameras, plus the shared photo and the night photo `ref/gongzi/w7.jpg`.
- Trunk, shoulders, thighs, legs: large smooth fields, small dents polished out (`skin()`), normals of the light mesh evened there (`soft()`).
- Raised oval pads, about 1.4 cm proud, with an incised outline: west 14 x 23 cm. East 16 x 23 cm, a leaning drop with its narrow end down and back, about 1 cm proud (critic: 15 x 21).
- East: coil rosette (8-9 cm) above the pad; one collar line from it to the lower half of the mask (fourth round, below). The rosette sits about 5 cm further forward than in the photo, clear of the mane locks.
- Shoulder: level lower edge over the foreleg only; behind the elbow it runs into the flank. The west breast bottom is raised so that it no longer sags.
- Raised foreleg: rear ridge fused with the leg, tufts at the elbow (2 west, 3 east). The west wrist is 1-2 cm deeper than before.
- Paws: square toes that touch, two knuckles each, no claws; the east paw caps the ball and its outer toes reach down round it.
- Flank: one wall from shoulder to plinth between foreleg and thigh, sloping inward at the foot, no undercut. Haunch with flat face and upright front edge; thick hind foot.
- Cub: sloping brow under the paw, one deep break beside it, limbs at the sides and behind, two rows of square knobs round the foot.
- Plinth: worn petals, west front and gate side almost flat (1-2 cm); medallions 15 cm wide with three worn rings; east front coin 5.5 cm; foot scallops half as deep and uneven. Pose, size, cloth triangles, ball unchanged.
- Colour: greyer stone; breast about a quarter darker (linear) than the brow; brown streaks below the mask.

## Weathering and collar line, fourth round
- `age()` in `sc_lion_gz.py`, vertex colour only, last step on animal, masonry and petals: grey-brown in hollows of 1-5 cm, on undersides and on the plinth's lower band; lighter ridges; clouds of 8-40 cm; faint upright streaks; browner clouds. Shares per lion in `TONE`.
- Measured with the four plinth cameras (Cycles, sun as on the sheets; linear light, mean over parts of the figure, model divided by photo; `cls.py`):

| part | w side | w front | e side | e front |
|---|---|---|---|---|
| whole figure | .95 | .94 | 1.03 | .96 |
| brow | 1.05 | 1.26 | 1.06 | .86 |
| breast | 1.09 | 1.09 | .86 | 1.08 |
| mask | .88 | 1.48 | .86 | .91 |
| paws | .90 | .90 | 1.02 | 1.04 |
| plinth fields | .88 | .91 | .88 | 1.00 |

  Taken before the last change of the east jaw, which touched no colour. Head and mask values suffer from the plinth cameras' misfit at the head (some background is counted). Belly and undersides are 25-30 % too dark in three views, the shadow side of the west front view too light. The photos differ among themselves in light and white balance, so 10 % is the limit of what can be said.
- Against the third round the whole figure is 13 % (west) and 18-20 % (east) darker on screen, in linear light. The west plinth was kept light, as in its photos.
- East collar line: one groove, 2.3 cm wide and about 1 cm deep, from rosette to mask; the wedge cut that ended in a ragged crack is gone (the photo does show a small wedge there). Finer triangles along it.

## Does the east upper body lean? Checked, NOT moved
Place of the gate-side eye, photo against model, at the depth of the head, sideways in the picture:

| view | sight line (yaw) | photo is ... of the model |
|---|---|---|
| `_e_west_side` (2.4 m away) | 0.80 | 19 cm right |
| `_e_front` (2.5 m away) | 0.58 | 19 cm right |
| shared photo (15 m away) | 1.13 | 16 cm LEFT |
| night photo w7 (11 m away) | 0.51 | 0 cm |

The two that agree look almost the same way from very near. The night photo looks the same way as `_e_front` from 11 m and shows no shift; the shared photo shows the opposite one. A lean cannot do that, a camera error in the near fits can. The cameras of the far views were fitted to the east plinth (rms 3-4 px).
Open: a free fit of all four views together prefers an east plinth clearly shorter against its width than 1.86 : 1.00 (about 1.35-1.6 : 1, hand-picked points, uncertain). That would explain the near cameras. Size not touched; worth a tape measure or a photo square to the long side.

- Heads, manes, throats, masks: `sc_lion_gz_head.py`, notes in `sc_lion_gz_head.md`; installed by `heads()` in `sc_lion_gz.py`.

## Weak
- In the near east photos the whole east upper body stands further right than in the render, see the check above.
- The stone's fine pitting is hardly there; surfaces look smoother than in the photos. The west breast still hangs a little fuller over the foreleg than in the photo.
- The cub's knob rows and break follow the photo, its limbs are a reading of a worn block; the ribbon before the ball is simplified.
- The fret on the cloth borders is generic, not traced. The volutes on the foot are plainer than the real scrolls. Critic item 14 asked for corners up to 8 cm; the largest here is 6.6 cm.
- The scale or line ornament on the east back is not modelled (only a pair of lines along the spine).

## Inferred
- Pads, elbow tufts and rosette on the sides away from the gate copy the gate side; the wall of the flank there too.
- Whole back and tail, spine lines, rib lines, the east lion's outer side and most of the west one's, the back of the west plinth (copied from its front), the coin on that back.
- The rolled ribbon ends on the long cloths and before the ball are simplified from what is visible on the east plinth.

## Place and facing
Compound frame of `z_gongzi.py` (GC, GA = 3.9 deg; gate axis x = 0.7; column line y = -77.0).
- The shared photo with the west camera gives the east plinth 11.7 m from the west one, on one line across the axis (within about 0.4 m), and turned 6.2 deg relative to it, toward the axis: about 3 deg each. The fit needed the east ground 0.19 m higher than the west one, so the camera is not exact.
- Hence centres +-5.85 m from the axis (old +-6.75).
- Distance before the columns: single photos put the lion's centre 3.6-5 m out (the level frontal photo: 4.7 m, plinth front 5.6 m); 4.4 m chosen (old 3.6). This is the weakest number, about +-0.8 m.
- Satellite: trees and shadow hide the lions, no check possible there.

| asset | x | y | z | rot (CCW deg) |
|---|---|---|---|---|
| mon_lion_gz_w | -119.50 | -159.16 | 0 | 6.9 |
| mon_lion_gz_e | -107.83 | -158.37 | 0 | 0.9 |

Old places by the same formula: west (-120.45, -158.42) rot 7.9, east (-106.99, -157.51) rot -0.1.

## Kit notes
- The mane field of the head script ran on downward over the standing foreleg; `surf()` now ends every head field in the shoulders.
- `save()` finds colours and normals by nearest point, so separate planes that share an edge get each other's normals. `Seq` in this script works around it.
- The far reduction tears loose planes; the far level therefore has its own plain plinth (`plinth_far`).
- The masonry is planar patches given to `Mesh` rather than `Hard`, to have weathering colours per vertex; same true planes; `Block` keeps the given normals so that the worn edges are round and the planes flat.

## Working material, fourth round
Scratch folder n_gz4 (kept on request, to be archived): `ed1.py` ... `ed17.py` (edits in order; the last one, moving the east jaw 3 cm forward, was made directly), `orig/` (state before), `carve.py` + `look.py` (head only, 25 s, photo beside software render and true profiles), `probe.py` (which point of the head lies under a photo pixel), `cls.py` + `cyc.sh` (colour by parts), `run2.py`, `cam.py`, `sheets.sh`, `bodies.sh` (sheets), all test pictures.

## Working material, third round
Scratch folder n_gzbody3 (kept on request, to be archived): `cam.py` (Cycles render through a photo camera, photo beside it), `rend.py` (quick software render, no GPU), `ov.py` (model outline over a photo), `solve2.py`, `two.py`, `sfm.py`, `scan.py`, `chk.py` (camera fits and the lean check, with the picked points), `ed1.py` ... `ed14.py` (the edits in order, applied by `ed.sh` to `orig/`), `orig/` (state before this round).
