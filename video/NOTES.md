# Campus video: how it is made

- `rig.ts` serves the page of `web/` with a few lines replaced while building (web/ itself stays as it is), opens a headless Chrome on the real GPU and steps the page by exactly 1/60 s per picture. The normal page server on 5188 is never touched.
- `./rigup.sh PORT [ss]` starts one (env `SHOTS=rides` loads only `shots/rides.ts`); needs a restart only after a change of `rig.ts` or `web/`. Shots are read again at every call:
  - `curl 'localhost:PORT/sheet?shot=NAME&n=12&cols=4&w=480&out=/abs.jpg'` contact sheet (also `&from=&to=`; big single pictures with `n=1&w=1600&from=2`)
  - `curl 'localhost:PORT/check?shot=NAME'` what the camera flies through or passes closer than ~1 m
  - `curl 'localhost:PORT/render?shot=NAME&out=/abs.mp4'` 1920x1080, 60 fps
  - `curl -d 'JS expression' localhost:PORT/eval` in the page
- `shots/cap.ts` holds types and helpers (`fly`, `spline`, `beside`, `Ride`). Places are Blender metres: x east, y north, z up; origin = 大礼堂. Named viewpoints: `VIEWS` in `web/main.ts`.
- Seasons: sp mid April (blossom), su mid July, au early November, wi mid January; `snow: true` lets it fall (grey sky). `hour` = clock time; the sun is real (in the afternoon it stands in the west).

## Plan, 120 s, 96 bpm, one bar = 2.5 s, cuts on bars
| s | what |
|---|---|
| 0-42.5 | one flight in summer: whole campus, down, along 学堂路, along 清华路, through 二校门, over 日晷 and the lawn to 大礼堂 |
| 42.5-67.5 | the same circling flight over the old campus in summer, autumn, snow, spring; a snow close-up on the ground |
| 67.5-110 | two threads cut against each other: rides (轮滑 in spring, 自行车 in summer, 滑板 in autumn) and sights in the same season; then the three riders side by side |
| 110-120 | dusk, lamps come on, drawing back over the campus |
