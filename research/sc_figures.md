# Three figure sculptures: 后羿射日, 行健, 行者 (sc_houyi.py, sc_xingjian.py, sc_rider.py)

Method for all three: joints and outline points were picked in the photos and solved together with the cameras (least squares); the renders in the cmp sheets use the solved cameras. The model front is -y.

## mon_houyi 后羿射日 (51,591 triangles; far 1,570) - `out/sc_mon_houyi_cmp.jpg`
- Photos: `ref/street/mp047.jpg` (chest side), `mp048.jpg` (back), `ref/monuments/后羿射日.jpg` (Commons, 葉又嘉, CC BY-SA 4.0; EXIF 2016-11-30 12:24). `mp031.jpg`, named in the task, shows 行健, not this work.
- Matches: pose and outline from both photos, bow curve (triangulated: flat curve, tip at 5.2 m, wound ribs), curly cap of hair, open mouth, fist on the bow, rock of flat facets.
- Second round, after the critic:
  - Skin: gym muscles and breast cleft gone; the trunk is one plain slab. On it: low lumps, overlapping clay pats with one torn lip each, dark holes under the lips, crowded in some places and bare in others. The torn ridge, about 20 dark tears and the groin crease on breast and belly were read off mp047 one by one and projected through the solved camera. The rest of the relief is generated.
  - Bent leg: the old knee was picked on the calf. Triangulated again from both photos it sits 10 cm nearer the rear-foot side; the hips moved about 8 cm towards the knee, the thigh is thicker and the calf shows beside the knee as in mp047.
  - Raised hand: closed thick claw, thumb to the side, nearly black, thick wrist. Neck web cut, round shoulder lump beside the jaw. Face longer, square jaw, heavy brow, wide lips, light eyeballs in dark sockets. Loose block under the bow tip removed, tan blotches replaced by dark speckle.
  - Colour, photo -> model (sRGB, same patch): breast 75,141,134 -> 82,140,135; rear leg 78,128,123 -> 65,128,123; lit thigh 146,191,189 -> 130,167,162; rock in shade 30,61,51 -> 15,48,49.
- Not followed: lumps 1-1.5 cm high all over (tried, it looked like crumpled foil and broke the outline, which is smooth in both photos; they are about 0.3-1 cm). Neck from behind (mp048) is about 80 % of the head width, so it stays thick front to back and is slim only as seen from the front.
- Size: overall 5.2 m, from an assumed eye height of 1.6 m.
- Inferred: facets on the far side of the rock (-x, +y), relief on the back and outer sides, face detail (the head is about 40 px high in mp047).
- Weak: the back is softer than in mp048 (shoulder blade, buttock); between the holes the skin is smoother than the cast at 1-2 cm scale (triangle size); rock patina plainer than in the photo; in the far level the bow is slightly wavy.

## mon_xingjian 行健 (49,883; far 1,402) - `out/sc_mon_xingjian_cmp.jpg`
- Photos: `ref/street/mp031.jpg` (her left side, from below), `mp030.jpg` (front), `ref/sculpt/mon_xingjian_front_official.jpg`, `_salon2013.jpg` (small cast, pose only).
- Second round, after the critic's 5.5. Joints and both cameras solved again together, with the rims of disc and pillar: rms 2.6 px of 800 (mp031) and 1.9 px (mp030). Cameras are in the script (`CAM`); marks on the skin are drawn in photo pixels and cast through them.
- Changed as the critic asked: neck smooth, no cords, about 5 cm shorter (head about 9 cm lower); hair tail thin, from the nape almost level onto the left shoulder; support knee 5 cm lower and further back, so hip to heel is one curve; torn seam from left breast to hip as a sharp ragged edge (the lit flank stands up to 2 cm proud of the belly) and the open slash at the hip crease; navel, abdominals and collarbones gone (only the thin upright slit of the belly that mp031 shows); trunk nearly a column; both hands closed fists; feet narrower with joined toes; upper arms thinner; bronze lighter and yellower with olive and red-brown stains and near-black hollows; disc 11 cm high, 4 cm inside the pillar, grey-green; shaft shaded round, one strong joint and one fine one, level grey and pink-brown veins.
- Where the photo says otherwise than the critic (and the first round): the head is NOT turned away. Ear, chin and outline in both photos fit a face looking straight ahead (yaw about 4 deg), thrown back about 24 deg and leaning about 13 deg to her right. The characters are 12 deg either side of the middle (were 9) and paler than the stone, as in mp030.
- Pillar: diameter 0.96 m, 1.6 m high with the disc, plus a 0.15 m slab. Total 3.9 m. Figure about 2.15 m; scale uncertain by about 10 %.
- Inferred: features of the face (the photos show only its outline and shadows), the back and her right side, course of the veins, slab under the pillar.
- Weak: skin detail finer than about 1.5 cm (streaks, fine cracks) is lost at this triangle budget; the seam is a little more even than the torn metal; the hair crust is softer than in mp031.

## mon_rider 行者 (51,246 triangles; far 1,514) - `out/sc_mon_rider_cmp.jpg`
- Photos: `ref/street/mp049.jpg`, `mp050.jpg`, `mp051.jpg`. The three cameras were solved again from the joints (about 20 points each, mostly 3-10 px); the sheet is rendered from these cameras at the scale of the photos.
- Second round, after the critique (6/10). New from scratch: neck and chest, mane, head, legs, trunk, stem, bird.
  - Neck: a column that flares below into a rolled sheet. Its free edge runs from the jaw to the tip of the breast (triangulated: x 1.31, z 2.45) and back along a blade about 2.5 cm thick; a second rolled lip stands behind the neck. Near side hollow.
  - Mane: 8 flat pointed locks with furrows, ending at jaw height (6 seen from the front, 2 behind); lower half of the neck clear.
  - Head: about 62 cm long, 24 cm wide at the brows, turned by the eyes, nostrils and ears of three photos; balls under heavy lids, large nostrils, mouth line, cheek edge.
  - Legs: outlines measured row by row (17-24 heights per leg) in mp050 and mp049, twisted section, creases above and below the knots, furrows along the bone.
  - Trunk: a flat board, 46 cm wide and about 11 cm deep, facing about 45 deg to the horse's left front (its width in the three photos fixes this). Deep oval hollow under his right collar bone with a ledge and slit below, smaller one left, one wavering breast-bone cord, broken folds.
  - Raised arm smooth, 10-11 cm thick; bird with plump body, raised head, two thin curved wings and a wide gap to the tail; knot 11 x 26 cm at z 4.13.
  - Colour: cool black-grey instead of brown; base dark rust.
- Where the critique was not followed: raised arm 12 cm - mp050 and mp051 give 9.8-10.4 cm (mp049 not measured); head 30 cm wide at the eyes - mp050 gives 24 cm; lower legs a flat 25-30 % thinner - the measured widths were used instead: narrowest 11-13 cm on the front legs and the left hind leg, 13-15 cm on the right hind leg.
- Size: 5.3 m overall, from an assumed eye height of 1.6 m (street.md estimated 4.5 m).
- Inferred: the rider's left shin and foot, the horse's left side, the back of the mane, the rider's back.
- Weak: the photos show wet-looking highlights on dark metal, which matt vertex colours cannot give, so relief looks softer than in the photo; the locks of the mane are rounder and less torn; the rear lip of the neck is less open than in mp050; single points still differ by 3-6 cm.

## Place and facing (props.json not touched)
- **mon_houyi**, now (1013.1,-234.8) rot 78: suggested about **(1042,-217), rot about 40** (+-6 m, +-15 deg). Evidence: (1) the sun is in the Commons picture; its height above the horizon in the solved camera (27-30 deg) agrees with the sun at the EXIF time (28 deg, azimuth 186), which gives rot about 45-48; (2) the corner of the overhanging box in mp047 and in the Commons picture, taken as the museum's NE and SE corners with a soffit at 14.5 m, gives rot 23-54; (3) in mp048 the box is overhead and striped stone fills the background, so the statue is a few metres from the museum's east face; (4) bld_axis.md section 18 also has it at the east end. Which corner is which is my reading.
- **mon_rider**, now (1024.2,-204.0) rot 78: that point is inside the museum outline or its slot. Suggested about **(1050,-183), rot about 40**, weaker (+-10 m, +-20 deg): same tall building behind it as behind the archer (mp050), museum columns behind it in mp051, shadows fall the same way in mp048 and mp051.
- **mon_xingjian** (546.2,219.5) rot 271.2: consistent, she runs away from the stand towards the entrance walk; no correction.
