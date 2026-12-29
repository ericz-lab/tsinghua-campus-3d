# Shared contract for the web page work (coordinator owns web/main.ts, blender/export_campus.py, webtex.py, make_place.py, export_web.sh)
Project: the root of this repository. Read BUILD.md, then web/main.ts (three.js 0.180, Bun server already running with hot reload at http://localhost:5188, do not start another).
Do NOT edit web/main.ts. Write your own module; the coordinator wires it in. For testing, make a private copy web/main_<you>.ts + web/index_<you>.html and serve it on your own port (copy web/server.ts, port 5191 routes / 5192 movers / 5193 seasons), use an own browser tab, delete the copies and stop your server at the end.
World: metres, x east, y north, z up. three: (x, z, -y). Page exposes window.camera, orbit, scene, tick, csm, renderer.
## web/movers.ts  (agent MOVERS)
export async function movers(o:{scene:THREE.Scene; csm:CSM; sunDir:THREE.Vector3; base:string; small:boolean}): Promise<{ update(dt:number, camera:THREE.Camera): void; setCold(k:number): void; count: number }>
reads /public/c/movers.json + movers.bin (skinned assets) and /public/c/routes.json.
## web/public/c/routes.json  (agent ROUTES, written by blender/routes.py with the venv python)
{ "walk":[R...], "jog":[R...], "ride":[R...], "car":[R...], "bus":[R...] }   R = {"p":[x0,y0,z0,x1,y1,z1,...], "n":agents on it, "v":speed m/s, "k":[asset names allowed] or absent}
closed loops, points every 1.5-2.5 m, corners rounded (walk r>=0.6, ride r>=2, car r>=5), agents move in the order of the points, right-hand traffic. All agents of a route travel the same way.
## web/season.ts  (agent SEASONS)
export type Season = "sp"|"su"|"au"|"wi"
export function seasons(o:{scene; csm; renderer; hook/chain helpers as needed}): { set(s:Season): Promise<void>; ... }  exact shape is up to the agent; it documents at the top of the file which 5-15 lines go where in main.ts.
## web/night.ts  (agent NIGHT, port 5194, copies main_night.ts / index_night.html)
Split with SEASONS: SEASONS computes the sun's position from season + hour and the DAY look (sun elevation above about +4 degrees). NIGHT owns everything as the sun goes down: dusk, blue hour, night, dawn, moon, stars, lamps, windows.
export function night(o:{...}): { update(dt:number, camera:THREE.Camera): void; setSky(sunElevationDeg:number, sunDir:THREE.Vector3): void; k: {value:number} }   k = 0 day .. 1 night, a shared uniform.
main.ts order on every change of season or hour: season module sets sunDir and day values -> night.setSky(elevation, sunDir) blends them towards night. movers read k for head and rear lamps (movers.setNight(k)).
The hour control covers the full 24 h.
