# Tutors, second round: 3 王國維 and 4 陳寅恪

Script `blender/sc_tutors_b.py` (`-- 3`, `-- 4`; about 25 s each) -> `data/sculpt/mon_tutors_t3.npz`, `mon_tutors_t4.npz`, same coordinates and format as before (group frame, plate top z 0.57). Sheet `out/sc_mon_tutors_b_cmp.jpg`. Near 14900 triangles each (head 6200 = 42 %, body 8700), far 442 each. More points than triangles/2 is on purpose: corners at creases over 30 degrees are doubled so that a broken edge stays sharp.

## Method
- Photo `ref/sculpt/mon_tutors3_full.jpg`; camera from the foot points of these two figures: x -0.043, y -7.14, z 1.50 m, pitch +0.94 deg, f 3378 px, no yaw (foot points agree within 3 px). Lines of folds, wrinkles and knots are drawn in photo pixels and shot from this camera onto the model. `mon_tutors_lihe_maquette.jpg`, `mon_tutors_clay.jpg`, `mon_tutors_sdada_*.jpg` used for the other side.
- Heads new from scratch in head millimetres. Read off the photo: 王 mouth 65, chin 114, cap edge 72 from the pupils, turned 11 deg to the left of the photo, rolled 2 deg; 陳 nose base 45, mouth 65, chin 106, hairline 75, tufts to 126, rolled 5 deg (chin to the right of the photo).
- The mesh is enlarged round eyes, nose and mouth before the reduction, so those get finer triangles.

## Critic's points (section B)
- 3 陳: narrower face, cheek bones and hollows, heavy straight brow ledge, folds, crease in the forehead, two swept tufts with a V parting: done.
- 4 王: cap close on the skull with a thin edge and seams, rims about half as thick, thin drooping moustache, slight turn and roll: done. In the photo the cap edge IS a small step with a dark shadow line, so about 4 mm of step was kept.
- 5 eyes open with lids, ball, iris tone: done for both.
- 6 forearm on the right of the photo lies over the other one, hand visible at its end. Knots: the photo shows FOUR (collar and three below); a fifth is not visible, so four were made.
- 8 pats of clay as tilted planes, folds with sharp breaks. 9 shoes low with a sole welt.
- 10 colour measured in the same camera and exposure on the front of the gowns (values below); the light pleat of 王 and the pale chest of 陳 are painted as in the photo.

## Measured colour (mean sRGB of the gown front)
Photo 王 #6A6B62, 陳 #4E524B; render 王 #6B6A65, 陳 #5F5D58 (before: #747269, #6E6C64).

## Inferred
Backs, back of the cap, back of the hair, 陳's hands behind the hips, far side of the collars.

## Still different
- 陳: tufts are smoother and slightly taller than the ragged clay in the photo; the gown is a little lighter.
- Gowns: the fine horizontal clay marks and speckled patina are finer than the triangles (about 2.5 cm on the body) and are missing; lower folds are still somewhat too regular.
- 王: the lens is shown as a thin rim with a plate in the lower part; in the bronze lens and lid are one modelled surface. Fingers more distinct than in the photo.
- Faces: both look a few years younger and smoother than the bronze; the contrast of light and dark is lower than in the photo (standard deviation of the gown front 0.19 against 0.28-0.29).
