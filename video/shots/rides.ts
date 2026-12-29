/** The follow-cam rides: skates in spring, bicycle in summer, skateboard in autumn, and three strips for the split screen. */
import { SHOTS, spline, type Cam, type Ride, type Rider, type Shot } from "./cap.ts";
const w = window as any;
// cap.ts hooks itself into the player only once per page, but it is loaded anew at every call: the second call would see a rider that never moves.  The player's own update is kept and given back, so that each load hooks in again
if (!w.__skateSet) { w.__skateSet = true; let k: any = w.skate; Object.defineProperty(w, "skate", { configurable: true, get: () => k, set: (v) => { k = v; w.__skateUp = v.update; } }); } else if (w.skate) { w.skate.update = w.__skateUp; w.skate.__own = false; }

// its clock starts at 0 again at every load too, and the page then gets steps of negative length for the first half second: a clock that only goes on
{ const go = (w.__tick0 ??= w.tick); w.__clk ??= 1000; let was = NaN; w.tick = (c: number) => { const d = c - was; was = c; go((w.__clk += d > 0 && d < 200 ? d : 1000 / 60)); }; }

/** camera beside the rider, keys of [t, az, d, h, up, lead, fov]: `az` degrees round the way of travel (0 = behind, 90 = at his right, 180 = in front, -90 = at his left), `d` metres off, `h` its height,
 *  `up` the height it looks at, `lead` metres looked ahead of him.  `way` compass degrees of the road where it is straight (else the rider's own, evened out).  A little sway of the operator's hand is in it. */
function follow(keys: [number, number, number, number, number, number, number][], way?: number) {
  const f = spline(keys.map(([t, ...q]) => [t, q])); let z = NaN, last = -1;
  return (t: number, r: Rider): Cam => {
    const [az, d, h, up, lead, fov] = f(t) as [number, number, number, number, number, number]; if (t < last || !(z === z)) z = r.z; else z += (r.z - z) * (1 - Math.exp(-(t - last) * 6)); last = t;
    const W = way === undefined ? r.way : (way * Math.PI) / 180, a = W + Math.PI - (az * Math.PI) / 180, s = (p: number, k: number) => Math.sin(t * p + k);
    return { p: [r.x + Math.sin(a) * d + 0.03 * s(2.1, 1), r.y + Math.cos(a) * d + 0.03 * s(1.7, 4), z + h + 0.025 * s(2.7, 2)], l: [r.x + Math.sin(W) * (lead + 0.05 * s(1.3, 0)), r.y + Math.cos(W) * (lead + 0.05 * s(1.3, 0)), z + up + 0.03 * s(1.9, 3)], fov, roll: 0.35 * s(1.1, 1) };
  };
}
/** before the first frame: whoever is on foot or on wheels within `R` metres of the way is moved on along his own route */
function clear(ride: Ride, R = 9) {
  const P = ride.path, near = (x: number, y: number) => P.slice(1).some(([bx, by], i) => { const [ax, ay] = P[i]!, L = (bx - ax) ** 2 + (by - ay) ** 2, u = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L)); return Math.hypot(ax + (bx - ax) * u - x, ay + (by - ay) * u - y) < R; });
  for (const g of w.mv.agents) { const r = g.r; let n = 0; const at = () => { let i = 0; while (i < r.n - 1 && r.c[i + 1] < g.s) i++; const k = (g.s - r.c[i]) / (r.c[i + 1] - r.c[i] || 1); return [r.x[i] + (r.x[i + 1] - r.x[i]) * k, r.y[i] + (r.y[i + 1] - r.y[i]) * k] as const; }; while (near(...at()) && n++ < 200) g.s = (g.s + 6) % r.len; if (n) g.i = 0; }
}
const shot = (n: string, ride: Ride, cam: Shot["cam"], o: Partial<Shot> & { room?: number } = {}) => { const { room, ...q } = o; SHOTS[n] = { len: 6, ride, cam, start: () => { clear(ride, room); for (let i = 0; i < 40; i++) w.tick(NaN); }, ...q }; };

// ---------- 轮滑, spring ----------
// down the road east of the lawn, away from 大礼堂
shot("skate_a", { mode: "skates", path: [[10, -47.5], [28, -47.5], [35.3, -53], [37.8, -64], [40.2, -100], [42.5, -140]], v: 5.8, fast: true, runup: 8, keys: [[0.8, "5"], [2.6, "5"], [3.9, "g"]] },
  follow([[0, -157, 4.1, 0.9, 1.0, 0.2, 45], [3, -147, 3.9, 0.8, 1.05, 0.2, 45], [6, -132, 4.1, 0.9, 1.0, 0.4, 45]], 176), { season: "sp", hour: 12.5 });
// round the corner of 清华学堂 on to the place with the sundial: the camera stays in the south
shot("skate_b", { mode: "skates", who: "f", path: [[42, -146], [42.7, -168], [42.5, -178.5], [38.5, -185.5], [30, -189.2], [8, -189.8]], v: 5.6, fast: true, runup: 6.7, keys: [[1.2, "7"], [3.0, "7"], [3.7, "q"]] },
  follow([[0, 24, 4.2, 0.9, 1.0, 0, 46], [3, 4, 4.0, 0.85, 1.0, 0, 46], [6, -12, 4.1, 0.95, 1.0, 0, 46]], 0), { season: "sp", hour: 14 });
// across the paved place before 大礼堂
shot("tri_skates", { mode: "skates", path: [[-24, -50.6], [30, -50]], v: 5, fast: true, runup: 5.3, keys: [[2.7, "g"]] },
  follow([[0, 76, 4.2, 0.9, 1.05, 0, 45], [6, 114, 4.2, 0.9, 1.05, 0, 45]], 89), { season: "sp", hour: 13.5 });

// ---------- 自行车, summer ----------
// down 学堂路, towards the south, under the poplars
shot("bike_a", { mode: "bike", path: [[285, -70], [288.5, -100], [291.5, -140], [295.5, -200], [298, -240]], v: 7, fast: true, runup: 5, keys: [[1, "3"], [3.2, "3"], [3.9, "g"]] },
  follow([[0, -168, 4.8, 1.1, 1.05, 0, 45], [3, -156, 4.4, 1.0, 1.05, 0.1, 45], [6, -138, 4.4, 1.0, 1.05, 0.3, 45]], 176), { season: "su", hour: 12.5, room: 22 });
// along 清华路 past 二校门
shot("bike_b", { mode: "bike", who: "f", path: [[-38, -328.8], [-27, -322.5], [-12, -316.5], [-3, -315], [10, -314], [40, -311.8]], v: 6.4, fast: true, runup: 8.15, keys: [[1.4, "1"], [3.4, "1"], [3.6, "6"]] },
  follow([[0, 112, 3.9, 1.0, 1.1, 0.3, 50], [3, 128, 4.0, 0.9, 1.2, 0.2, 50], [6, 148, 4.3, 1.0, 1.1, 0.2, 48]], 86), { season: "su", hour: 14 });
shot("tri_bike", { mode: "bike", path: [[329, -232], [326.5, -284]], v: 6.2, runup: 3.6, keys: [[2.7, "g"]] },
  follow([[0, 74, 4.5, 0.9, 1.05, 0, 45], [6, 106, 4.5, 0.9, 1.05, 0, 45]], 183), { season: "su", hour: 14.5 });

// ---------- 滑板, autumn ----------
// before 主楼
shot("board_a", { mode: "board", path: [[655, -291], [735, -291]], v: 5, fast: true, runup: 5, keys: [[0.9, "1"], [2.6, "4"], [3.9, "5"]] },
  follow([[0, 134, 4.0, 0.55, 1.15, 0.2, 48], [6, 76, 4.0, 0.6, 1.2, 0.4, 48]], 90), { season: "au", hour: 13 });
// under the ginkgo trees, 主楼 at the end of the way
shot("board_b", { mode: "board", who: "f", path: [[678.5, -428], [679.6, -470], [681, -520]], v: 5, fast: true, runup: 5, keys: [[1, "7"], [2.8, "7"], [3.7, "g"]] },
  follow([[0, 182, 4.4, 0.7, 1.05, 0, 45], [3, 169, 3.8, 0.65, 1.0, 0, 45], [6, 152, 3.9, 0.8, 1.05, 0.1, 45]], 178), { season: "au", hour: 10 });
// before the old library
shot("tri_board", { mode: "board", path: [[28, 111.2], [36, 107.3], [62, 90]], v: 4.7, fast: true, runup: 3.2, keys: [[2.7, "1"]] },
  follow([[0, 74, 4.2, 0.8, 1.05, 0, 45], [6, 106, 4.2, 0.8, 1.05, 0, 45]], 123), { season: "au", hour: 13.5 });
