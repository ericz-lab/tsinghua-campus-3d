# Stone lions of the west gate (mon_lion_wg_n, mon_lion_wg_s)

Code: `blender/sc_lion_wg.py -- n|s [draft] [head]` (about 45 s each; `head` = head and neck only; `SC_DIR` = other output folder). Pieces: `data/sculpt/mon_lion_wg_{n,s}.npz`, 57896-57898 triangles near, 1497-1498 far, plinth included. Sheets: `out/sc_mon_lion_wg_{n,s}_cmp.jpg`, every photo beside the render from the camera fitted to it.

## Photos (ref/sculpt/, pages and authors in CREDITS.txt; reference only)
| file | used for |
|---|---|
| lionwg_n_left.jpg | north lion from its own left: mane, strap, foreleg curls, thigh and tail hair, upper half of the plinth (slab, cloth, petals) |
| lionwg_n_front34.jpg, _n_34.jpg, _n_backlit.jpg | north lion from its right front: stance, bib, tassel, bell, raised paw |
| lionwg_s_head.jpg, _s_face.jpg | south lion: face, ear, mane, bib, bell |
| lionwg_postcard.jpg | north lion with nearly the whole plinth: cloth down to the waist, lower row of petals |
| lionwg_both_front.jpg, _s_34.jpg, _n_front_2024.jpg, _1930s.jpg, ref/gates/web/w_7284eb0c.jpg | place, facing |

## Cameras (second round)
- North, lionwg_n_left.jpg: solved from the corners of the slab (errors 4-6 px of 1080) and the paw tips (up to 12 px). Constant `CN` in the code.
- South, lionwg_s_head.jpg and lionwg_s_face.jpg: solved together with 11 points of the face (nostrils, eyes, brow ends, mouth corner, bosses, ear tip, jaw, hair line, lip) under the condition that the face is symmetrical and the head turned 13 deg. Face points fit within about 5 px (jaw corner 8); some body points of the south photo miss by up to 32 px, so shoulders and bib are less certain than the face. Constant `CS`.
- lionwg_s_face.jpg: own camera fitted in the third round to 14 face points of the model (most within 5 px of 800, brow middle and jaw front 9-10; these two are hard to place). Used to check the face from the front.
- Curls, strap, foreleg hair, tail hair, whisker scroll and mantle lines are cast through these cameras onto the stone and mirrored to the other side.

## Made after the photos
- Face, third round, built anew from big masses. Every outline was read in lionwg_s_head.jpg and cast through `CS` onto the plan of brow and muzzle:
  - one smooth dome, ending in a thick overhanging brow roll with a straight, sharp underside; strands are shallow scratches in its lower part, slightly waved, tufts curling over at the top;
  - eye ball of 8 cm nearly flush below it, ring and drilled pupil, a round lid; a second lobe (6 cm) with its own lid behind it, a small one before it;
  - muzzle one rounded roll as wide as the brow, 3-4 cm in front of it; nostrils = snail bosses with a drilled hole and arcs running down the lip; two deep folds; S-shaped whisker roll; ribbed band along the lip;
  - lip a thick shell, hollow and black behind, hooked down in the middle, arched, a small lump, then up to the mouth corner; round corner behind the eye; rolled rim running down into the mantle;
  - jaw a ledge in two steps set back about 9 cm from the nose, on the throat; two bosses behind the eye; small leaf ear with its tip down and back, its smooth outside showing.
- Fine lines of the face (`chisel`) are V-shaped strips that take colour and normal of the stone at their edges. Folds, rim and all forms are real geometry.
- Hair: wavy strands between the curls and the cheek bosses added after lionwg_s_head.jpg; curls have 3-5 rings by size.
- Mane: about 70 low curls (up to 28 at places read from the photos, the rest packed between), each with a wavy tail; lower edge lifted at the side as in the north photo. Beehive cones, rods behind the cheek and neck cords are gone.
- Mantle plain, with a scroll border on the hem, parallel lines turning back under the jaw, combed tuft over the bell, strap with round end and three linked scrolls.
- Chest tapering into the belly, flatter shoulder caps, wider hooked leaf, foreleg curls, long flat thigh with a crease, standing full on the slab, tail strands breaking into six curls, knuckled toes with claws, lumpy mass filling the gap under the north paw.
- Plinth as before: only the lower petals and the cloth lines have fewer segments.

## Where the photo differs from the review (out/crit/lion_wg.md)
- 4: the lump at the middle of the upper lip is visible in lionwg_s_head.jpg; made as a small blunt lump, one per side, not as a tooth. The far side is mirrored.
- 7: curls in the north photo are full domes with 5-6 fine rings. They were lowered less than by half; the model has 3-5 depending on size, 3 at the back (triangle budget).

## Still different from the photos
- Hooked middle of the lip is blunter than in lionwg_s_head.jpg; the tufts of the brow are more regular than the worn ones.
- Curls have 3-5 rings instead of 5-6 and slightly angular outlines, plainest at the side of the north lion; bare patches of the mane remain between the curls at the side.
- The jaw ledge is rougher and simpler; the wavy edge of tongue and lower lip is only suggested.
- Ear plainer than in the photo (no rolled rear edge).
- Weathering is lighter and more even than on the stone.
- South view: shoulder and mantle sit a little higher and fuller than in the photo.
- The last change (thigh standing full on the slab, curls of the thigh lifted) was checked by measurement only, not by eye.

## Sizes
Plinth 1.18 m high, slab 1.24 x 1.90 m, lion 1.85 m above it, 3.03 m in all. Taken over from the first version of the file (its own derivation was not written down); here only the proportions were checked against the photos: slab face to petal height, cloth width, curl to body, head to body.

## Inferred
- Lower part of the plinth: only the small postcard shows it; number of petals (12 x 8 below, 9 x 6 above) and the foot slab are estimates.
- What lies under the raised paw. North: the side photo shows a lumpy mass that fills the space under the paw; made as a compact cub, details not legible. South: hidden behind fences on every photo; a ball with ribbons by custom.
- Backs of both lions and the south one below the chest: no photo; mirrored or plain. The right flank of the north one is seen only at a slant from the front. Tail hair is only on the inner thigh, where the photo shows it.
- South lion's body is the mirror image of the north one. The photos show no male/female difference apart from what the paws hold.
- The flowers of the cloth have their petals on the diagonal; on the photo the lattice is worn and could also stand upright.

## Place and facing
(-772.2, -415.45) north and (-772.2, -431.35) south, rot -90: places taken as given (checked on the satellite before, not measured again). Facing: every photo shows both lions looking out to the road (west), heads turned a little to the passage. No correction.

## Working material of the third round
Kept in the scratch folder `n_wg3` (to be archived by the coordinator): `tri.py`, `hit.py`, `h2.py` (landmarks read in the photo and cast to 3D), `fitface.py` (camera of lionwg_s_face.jpg), `lab.py` (head alone), `vw.py`, `fin.sh` (sheets), `e*.py` (edits in order), `orig.py` (state before this round).
