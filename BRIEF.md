# Tsinghua old campus, realistic 3D model: shared brief

Goal: the old-campus part around 二校门 must be **true to reality and look very good, with lots of fine detail**. An existing web model of the campus was rejected as too crude. Final use: Blender/Cycles stills, then a walkable three.js page.

## Rules
- Project: the root of this repository. Write ONLY the files your task names. Do not edit `blender/kit.py`, `preview.py`, `textures.py`, `plan.py`, `BRIEF.md` (put extra helpers in your own module; tell the lead if kit has a bug). Do not commit. Do not touch other projects.
- No downloads, no web services. Everything you need is local. Photos in `ref/` are references to look at, not textures (exception: where a task says to trace an inscription).
- Python runs inside Blender 5.2 (`blender -b -P ...`). Several agents share this Mac: renders are serialised by a lock in preview.py, so ALWAYS render through `preview.py`, keep previews ≤1100 px wide and ≤48 spp, 1–4 cameras per run, and use no other GPU work. A preview takes seconds; no command should need more than ~1–2 minutes.
- **Work loop: look at the photos with the Read tool, build, render from the same viewpoint as a photo, view the render next to the photo, list the differences, fix, repeat.** Do at least 4 rounds. Judge like a demanding architect: proportions, mouldings, shadow lines, window bars, brick patterns, joints between parts, gaps, z-fighting, flipped faces.
- Report honestly: what matches the photos, what is inferred because no photo shows it (backs, hidden sides), what is still weak.

## Frames
World: metres, x east, y north, z up, ground z=0, origin = centroid of the auditorium footprint. `data/plan.json` has every footprint/road/water in world metres (`buildings[].outer/inner/name/h`, `ways[].tags/pts`). `out/sat19.png` is a satellite picture: pixel = ((x+4.2+190)*4.3714, (240-y)*4.3714) for world x,y (the +4.2 corrects the picture's offset; roofs also lean slightly).
Each module defines `PLACE=(x,y,rot_deg)` (world position and CCW rotation of its own frame) and `build()` which creates objects in its own frame near the origin, **main front facing -y**, and returns the list of objects.

## Kit (`from kit import *`), read kit.py first
`B(name)` builder → `face, box, prism, fill(with holes), xz (extruded front outline with holes), lathe (flutes), cyl, ball, tube, sweep (mitred mouldings along a path; 'out' = right of travel, so CCW closed path → outwards), at(x,y,z,rot)` as context manager, `.build()`. Free functions: `arch, rect` (opening outlines), `wall(...ops)` with reveals, `window(...)` with real bars, `hip(...)` roofs.
Materials by name: textured `redbrick orangebrick greybrick marble stucco granite grass paving sidewalk asphalt soil bark copper tile_orange tile_red tile_brown tile_grey`; plain: see `PLAIN` in kit.py. You may register extra plain materials with `PLAIN['name']=((r,g,b),rough,metal)` in your module (linear colours). UVs are automatic (metres).
Budget: up to ~400k faces per building; put detail where people look (fronts, ground floor, cornices). Real geometry for mouldings, dentils, brackets, window bars, sills, steps. Everything must be watertight enough to have no see-through gaps, and faces must point outwards (the web build is single-sided).
Preview: `blender -b -P blender/preview.py -- MODULE out/NAME.jpg --cam x,y,z --look x,y,z [--cam … --look …] [--lens 35] [--res 1100x800] [--spp 48] [--sun az,el]` (repeat --cam/--look for several views → NAME_0.jpg, NAME_1.jpg …). Coordinates are in the module's own frame. Pipe through `| grep -E "FACES|RENDERED|Error|line"`.
