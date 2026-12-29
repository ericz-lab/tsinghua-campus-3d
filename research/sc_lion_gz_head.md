# Heads of the two lions before 工字厅 (blender/sc_lion_gz_head.py), fourth round

`install(L)` replaces in `sc_lion_gz`: `setup`, `maskpos`, `headall` (skull, face, ears, mane, hollows), `ornaments` (throat, beard strip, mask, bell), and wraps `lion` (pupils, grooves, drop, colour, triangle density). `sc_lion_gz.py` calls it by itself (`heads()`).
Test: `LGTAG=H_draft blender -b -P blender/sc_lion_gz.py -- w` (or `e`) = whole asset at its final budget under a draft name (59 460 near, 1 392 / 1 391 far).
Sheet `out/sc_lion_gz_heads.jpg`: west above, east below (photo / model through the same solved camera, side pair and front pair); last row straight in front and from the far side, west then east.
If `lion()` changes its last step (the bend), change `BEND` in the head file too: the head is carved in the finished frame.

## heads
How measured
- New cameras for all four photos (`mon_lion_gz_{w_east_side,w_front,e_west_side,e_front}.jpg`), solved together with about 12 landmarks per head marked in both pictures, face symmetrical, focal length about 1000 px, eye height about 1.6 m. Remaining error mostly 1-2.5 px, at worst 4.4 px (1 px = 2.6-3 mm). One mark is off by 14 px: the far corner of the west mouth, probably its outline and not the corner. The cameras stand in the script (`CAM`, seen from the head frame).
- With these cameras the edge of the lip, the rear edge of the mouth, the jaw, the hollow, the mask and the bell were drawn as lines in both photos and turned into 3D (residual up to 2.4 px). Depth along the view is the weak direction (3-5 cm).
- The solving and drawing scripts, landmark lists and grids are in the scratch folder `n_gzhead3` (kept).

Sizes, origin = middle between the eyeballs, in cm (west / east)
| | west | east |
|---|---|---|
| eyeballs, half distance; width x height | 10.4; 9.8 x 8.4 | 11.5; 12 x 10 |
| lower edge of the upper lip, middle / corner | -17 / -7 | -18.6 / -8 |
| half width of the muzzle | 20 | 22 |
| lower jaw: top, bottom, half width | -23, -31, 14 | -22.6, -32, 14 |
| lower jaw beside the plane of the face | 5.5 | 7 |
| mask, width x height | 24 x 20 | 19 x 19 |
| bell, width x height | 14 x 12.5 | 13 x 13 |

Critic's list (out/crit/lion_gz2.md)
1. Lip: thin rim on a high muzzle, corner curling up into the cheek. 2. Mouth gap about 6 cm in the middle, closing to a point at the corners; the jaw stands 5.5 / 7 cm beside the plane of the face, which is what the photos show and what made the old mouth a square cave. 3. East nose is one broad mass with two wings, cheek ball apart. 4. Eyes free of the brow, with lid roll, iris ring and pupil. 5. West smile rolled round the corner into the strap. 6. Mane: knobs of unequal size on one base surface, sunk about a third, cut off where they meet. 10. Mask is a framed block with a worn face on the bell, bell without slit, beard strip behind both. 11. East: narrow upright drop behind the jaw. 14. Shallow moat between ear and forehead. 15. Mask, bell, strip and hollow toned darker; the shares were set by eye, not measured.

Departures from the critic (the photo wins)
- West eye: the visible ball measures about 8 x 7 cm in the photos, 10 cm with its lid ring, not 10-12. East 10.5 x 8.5.
- East: eye centre to lip edge is about 18 cm, not 25.
- Bells: 14.5 x 12 cm west, 12 x 12 east in the photos, not 15 x 16.
- West hollow: moved about 5-8 cm forward and in; the old place did not fit the new cameras in either photo, although the critic had passed it.
- East mane: 4-6 cm narrower in its lower half, seen in both photos. The critic's remark that it ends too low at the back was not checked.

Fourth round (muzzle, ears, masks)
- Why the old muzzle was a duck's bill: the lower jaw had been placed 7 cm aside and 17-24 cm behind the lip. In the near photos a jaw moved toward the middle AND forward along the line of sight covers almost the same pixels, so depth and sideways place cannot be told apart there. It now has its own frame (`JLOW`, `lowj`), stands nearly under the face and comes forward.
- Lip to jaw, front points measured on the final meshes: east 18 -> 4.7 cm, west 24 -> 12.7 cm. West was not brought further forward, because the jaw's left end in `_w_east_side` would then leave the photo.
- `WALL`, `cheek`: flesh from the corner of the mouth down and forward to the jaw; `MOUTH` follows it. From the side the mouth is a wedge. The bone of the jaw runs back into the neck.
- East upper lip: thicker, 1 cm shorter, nose broader and lower, whisker grooves half as deep. Its lower edge fits both photos after the corner was raised again by 2 cm.
- Ears: root blended 3-4.5 cm wide into brow, cheek and curls, east tip 2 cm lower, moat only beside the tip.
- Masks: one low swelling with heavy brow, two round eyes, broad nose, small ring; no mouth. The breast stands back 1.5 cm round the block (`pocket`), else one half of the mask was buried. Places unchanged.
- The table above gives the third round's jaw; valid now is `JAW` in the script.

Weak
- East jaw is fuller than in the photos and ends 1-2 cm (4-5 px) further out. West lip still overhangs the jaw more than an animal's would.
- Everything is smoother than the pitted originals; knobs are rounder and more even than the real ones, most of all on the east side.
- East: nose wings smaller than in the photo, ear narrower and plainer, the engraved spot on the cheek is left out. The drop sits about 5 cm too near the jaw in the side photo; dirt beside the jaw is patchy.
- West: small dark gaps remain under the inner ends of the brow.
- The masks' features are a reading of about 60 blurred pixels; only block, forehead, eyes, nose and the ring below are really visible.

Inferred: the depth of both lower jaws (see above), the outer side of both heads (mirrored, with the shifted jaw), back of the mane, inside of the mouths, locks inside the west hollow.
