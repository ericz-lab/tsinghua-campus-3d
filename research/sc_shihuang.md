# mon_shihuang, portrait pass (blender/sc_shihuang.py), 46334 / 1397 triangles

Replaces the shihuang part of `sc_memorial.py` (do not run that part again, it writes the same npz). Run: `blender -b -P blender/sc_shihuang.py`, 15 s. Quick look without Blender: `python3 blender/sc_shihuang.py OUT.jpg 6`. Sheet: `out/sc_mon_shihuang_cmp.jpg` (photo and render from the solved camera, close-up, view from the left).

- **Photos**: `ref/street/web_shihuang_relief.jpg` (main source, oblique, 482 px), `ref/sculpt/mon_shihuang_portrait.jpg` (the man, check only), `ref/sculpt/mon_shihuang_xsg_panel.jpg`.
- **Method**: camera of the main photo solved from 22 slab corners and joints (mean error about 0.5 px). The relief is a height above the marble drawn in photo pixels, so every contour lies where the photo has it from that viewpoint. Depth is set by hand. Side walls show on the right and below, as in the photo.
- **Panel changed**: columns 0.693 / 0.961 / 0.692 / 0.961 / 0.693 m, rows 0.703 / 0.806 / 0.703 m (narrow and wide alternate). Panel is now **4.00 x 2.21 m** (was 3.22 x 2.0), bottom edge 1.6 m, top 3.81 m. The proportions are measured; the absolute size is not: it follows from keeping the head at about 1.46 m (model 1.50 m) and agrees with the "about 4 x 2 m" in `street.md`. The old column joints missed the photo by up to 16 px.
- **The two panel photos disagree**: in `xsg_panel` the inner joints are equally spaced and the head is larger against the slabs. The outdoor photo was followed.
- **Portrait**: jaw, mouth, nose, brow, eyes, glasses, quiff and collar redrawn from the photo. Rims 13.6 mm thick, resting on brow and cheek; the far rim stands free and its temple bar shows through the lens.
- **Text**: only 施滉 is lettered. The other lines are rows of six generic blocks of short dents in the photo's layout; no text is written down in the code or here.
- **Inferred**: relief depth (0.27 m at the nose), left and upper side walls, small glasses bridge (not visible in the photo), exact stain shapes.
- **Weak**: hair is tidier than the bronze; the upper lids read a little heavier than in the photo; the bronze is smoother and less streaked; stains around the text are paler; faint waviness on the mouth line and lower rim very close up.
- **Place**: not changed (342.23, -103.0, rot 270). The panel is 0.78 m wider and 0.2 m higher than before: not checked against the windows and joints of the 三教 wall in the scene.
