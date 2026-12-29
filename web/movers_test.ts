/** Do people, bikes and cars keep out of the player's way?  No browser: runs movers.update() at 60 Hz with a scripted player in the crowd and counts what goes wrong.
 *  bun web/movers_test.ts [other movers.ts] [--only name] [--out folder for the tracks (json)] [--secs 90] [--hz 60] [--log 1] [--pairs 1]
 *  trembles: sideways speed, turning or pace that change direction twice within 0.7 s (pace: above 0.1 m/s).  "ghost": the player walks on regardless; "polite": he does not step into anybody (as web/play.ts does). */
import * as THREE from "three";
import type { Body } from "./movers.ts";

const arg = (n: string) => { const i = process.argv.indexOf("--" + n); return i > 0 ? process.argv[i + 1] : undefined; }, file = process.argv[2] && !process.argv[2].startsWith("--") ? process.argv[2] : "./movers.ts";
const DATA = import.meta.dir + "/public/c/"; globalThis.fetch = (async (u: string) => { const f = Bun.file(DATA + String(u).split("/").pop()); return new Response(f, { status: (await f.exists()) ? 200 : 404 }); }) as unknown as typeof fetch;
const { movers } = (await import(file.startsWith("/") || file.startsWith("./") ? file : process.cwd() + "/" + file)) as typeof import("./movers.ts");
const make = () => movers({ scene: new THREE.Scene(), csm: { setupMaterial() {}, lights: [] } as never, sunDir: new THREE.Vector3(0.5, 0.7, 0.2), base: "/public/c/", small: false });
type G = Awaited<ReturnType<typeof make>>["agents"][number];
const HZ = Number(arg("hz") ?? 60), DT = 1 / HZ, SECS = Number(arg("secs") ?? 90), deg = 180 / Math.PI, clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));

/** distance between two capsule axes; how deep an agent is in the player */
const gap = (ax: number, ay: number, ux: number, uy: number, ha: number, bx: number, by: number, vx: number, vy: number, hb: number) => {
  const pt = (x: number, y: number, cx: number, cy: number, wx: number, wy: number, h: number) => { const t = clamp((x - cx) * wx + (y - cy) * wy, -h, h); return Math.hypot(x - cx - wx * t, y - cy - wy * t); };
  const d = ux * vy - uy * vx; if (ha && hb && Math.abs(d) > 1e-6) { const ex = bx - ax, ey = by - ay, s = (ex * vy - ey * vx) / d, t = (ex * uy - ey * ux) / d; if (Math.abs(s) <= ha && Math.abs(t) <= hb) return 0; }
  return Math.min(pt(ax + ux * ha, ay + uy * ha, bx, by, vx, vy, hb), pt(ax - ux * ha, ay - uy * ha, bx, by, vx, vy, hb), pt(bx + vx * hb, by + vy * hb, ax, ay, ux, uy, ha), pt(bx - vx * hb, by - vy * hb, ax, ay, ux, uy, ha));
};
const depth = (g: G, b: Body) => {
  if (Math.abs(g.z - b.z) > 1.2) return -9; if (!g.heavy) return 0.28 + b.r - gap(g.x, g.y, g.dx, g.dy, g.ride ? 0.6 : 0, b.x, b.y, b.dx, b.dy, b.hl);
  let m = 1e9; for (let i = -4; i <= 4; i++) { const ex = b.x + (b.dx * b.hl * i) / 4 - g.x, ey = b.y + (b.dy * b.hl * i) / 4 - g.y, u = Math.abs(ex * g.dx + ey * g.dy) - g.hl, w = Math.abs(ey * g.dx - ex * g.dy) - g.hw; m = Math.min(m, u > 0 && w > 0 ? Math.hypot(u, w) : Math.max(u, w)); } return b.r - m;
};
const between = (a: G, b: G): number => a.heavy && b.heavy ? Math.min(a.hw + b.hw - Math.abs((b.x - a.x) * -a.dy + (b.y - a.y) * a.dx), a.hl + b.hl - Math.abs((b.x - a.x) * a.dx + (b.y - a.y) * a.dy)) : a.heavy ? depth(a, { x: b.x, y: b.y, z: b.z, dx: b.dx, dy: b.dy, hl: b.ride ? 0.6 : 0, r: 0.28, v: 0 }) : b.heavy ? between(b, a) : 0.56 - gap(a.x, a.y, a.dx, a.dy, a.ride ? 0.6 : 0, b.x, b.y, b.dx, b.dy, b.ride ? 0.6 : 0);

// ---------- places: the busiest point of the routes near each of them ----------
type R = { p: number[]; n: number; v: number }; const plan = (await Bun.file(DATA + "routes.json").json()) as Record<string, R[]>;
const legs: { x: number; y: number; dx: number; dy: number; w: number; k: string }[] = []; for (const k of ["walk", "jog", "ride", "car"]) for (const q of plan[k] ?? []) { const n = q.p.length / 3, l = n * 1.9; for (let i = 0; i < n; i++) { const j = (i + 1) % n, dx = q.p[j * 3]! - q.p[i * 3]!, dy = q.p[j * 3 + 1]! - q.p[i * 3 + 1]!, d = Math.hypot(dx, dy) || 1; legs.push({ x: q.p[i * 3]!, y: q.p[i * 3 + 1]!, dx: dx / d, dy: dy / d, w: (q.n * q.v) / l, k }); } }
function busy(x: number, y: number, R: number, kinds: string[], ry = R) {
  const L = legs.filter((l) => Math.abs(l.x - x) < R && Math.abs(l.y - y) < ry), M = L.filter((l) => kinds.includes(l.k)); let best = M[0]!, top = -1;
  for (const l of M) { let s = 0; for (const q of M) if (Math.abs((q.x - l.x) * l.dx + (q.y - l.y) * l.dy) < 1.25 && Math.abs((q.y - l.y) * l.dx - (q.x - l.x) * l.dy) < 0.9) s += q.w; if (s > top) { top = s; best = l; } } return { ...best, flow: top };
}
const road = busy(300, 200, 25, ["walk"], 500), gate = busy(0.5, -304, 30, ["walk", "jog"]), lawn = busy(5, -100, 60, ["walk"]), zijing = busy(400, 850, 70, ["walk"]), bikes = busy(300, 200, 25, ["ride"], 500), cars = busy(300, 200, 25, ["car"], 500), dense = busy(0, 0, 1200, ["walk"]);

// ---------- the player's scripts ----------
type S = { name: string; foot?: boolean; secs?: number; at: (t: number, b: Body, A: readonly G[], mem: Record<string, number>) => void };
const foot = { hl: 0, r: 0.26 }, bike = { hl: 0.6, r: 0.27 }, fwd = (b: Body) => { b.x += b.dx * b.v * DT; b.y += b.dy * b.v * DT; };
const stand = (name: string, q: { x: number; y: number; dx: number; dy: number }, o: Partial<Body> = {}): S => ({ name, at: (_t, b) => Object.assign(b, { x: q.x, y: q.y, dx: -q.dx, dy: -q.dy, ...foot, v: 0 }, o) });
/** up and down a line of `len` metres through q, against the stream first */
const line = (name: string, q: { x: number; y: number; dx: number; dy: number }, v: number, len: number, across = false, o = foot): S => ({ name, at: (t, b, _A, m) => {
  const ux = across ? -q.dy : -q.dx, uy = across ? q.dx : -q.dy; if (t === 0) { Object.assign(b, { x: q.x - ux * len / 2, y: q.y - uy * len / 2, dx: ux, dy: uy, ...o, v }); m.way = 1; }
  const s = (b.x - q.x) * ux + (b.y - q.y) * uy; if (s * m.way! > len / 2) { m.way = -m.way!; b.dx = ux * m.way; b.dy = uy * m.way; } b.v += (v - b.v) * 0.05; fwd(b); } });
/** every ten seconds he turns up on somebody else's way, to meet him 3.5 seconds later at `deg` to it (180 head-on), up to half a metre beside the middle */
const meet = (name: string, who: (g: G) => boolean, v: number, angle: number, o = foot): S => ({ name, at: (t, b, A, m) => {
  if (t === 0 || t % 10 < DT / 2 || t % 10 > 10 - DT / 2) {
    const L = A.filter((g) => who(g) && !g.mate), g = L[((m.n = (m.n ?? 0) + 41) * 13) % L.length]!, r = g.r, T = 3.5; let s = (g.s + g.v * T) % r.len, i = 0; while (r.c[i + 1]! < s) i++; s = (s - r.c[i]!) / (r.c[i + 1]! - r.c[i]!);
    const tx = (r.x[i + 1]! - r.x[i]!) / (r.c[i + 1]! - r.c[i]!), ty = (r.y[i + 1]! - r.y[i]!) / (r.c[i + 1]! - r.c[i]!), l = g.lat0 + ((m.n * 0.37) % 1) - 0.5, a = (m.n % 2 ? 1 : -1) * angle / deg, dx = tx * Math.cos(a) - ty * Math.sin(a), dy = ty * Math.cos(a) + tx * Math.sin(a), px = r.x[i]! + (r.x[i + 1]! - r.x[i]!) * s - ty * l, py = r.y[i]! + (r.y[i + 1]! - r.y[i]!) * s + tx * l;
    Object.assign(b, { dx, dy, ...o, v, x: px - dx * v * T, y: py - dy * v * T, z: g.z }); }
  else { b.v += (v - b.v) * 0.05; fwd(b); } } });
const SCRIPTS: S[] = [
  stand("stand 学堂路", road), stand("stand 二校门", gate), stand("stand 大礼堂", lawn), stand("stand 紫荆", zijing), stand("stand densest", dense), stand("stand bike lane", bikes), stand("stand car lane", cars),
  stand("bike across 学堂路", road, { dx: -road.dy, dy: road.dx, ...bike }), stand("bike across densest", dense, { dx: -dense.dy, dy: dense.dx, ...bike }), stand("bike across bike lane", bikes, { dx: -bikes.dy, dy: bikes.dx, ...bike }),
  line("against 学堂路", road, 1.4, 60), line("against densest", dense, 1.4, 40), line("cross 学堂路", road, 1.4, 14, true), line("cross 紫荆", zijing, 1.4, 14, true), line("cross 二校门", gate, 1.4, 14, true),
  line("ride 6 学堂路", road, 6, 160, false, bike), line("ride 11 学堂路", road, 11, 240, false, bike), line("ride 6 bike lane", bikes, 6, 160, false, bike), line("ride 11 densest", dense, 11, 60, false, bike),
  meet("meet walkers 1.4", (g) => g.r.kind === "walk", 1.4, 180), meet("meet joggers 1.4", (g) => g.r.kind === "jog", 1.4, 180), meet("meet cyclists 1.4", (g) => g.ride, 1.4, 180), meet("meet cyclists 6", (g) => g.ride, 6, 180, bike), meet("ride 6 at walkers", (g) => g.r.kind === "walk", 6, 180, bike), meet("ride 11 at walkers", (g) => g.r.kind === "walk", 11, 180, bike), meet("ride 6 from behind", (g) => g.r.kind === "walk", 6, 0, bike),
  meet("cut across walkers", (g) => g.r.kind === "walk", 1.4, 90), meet("cut across cyclists", (g) => g.ride, 1.4, 90), meet("cut across cars", (g) => g.heavy, 1.4, 90), meet("slant at walkers", (g) => g.r.kind === "walk", 1.4, 135), meet("stand before cyclists", (g) => g.ride, 0, 180), meet("bike across cyclists", (g) => g.ride, 0, 90, bike), meet("bike across walkers", (g) => g.r.kind === "walk", 0, 90, bike), meet("stand before cars", (g) => g.heavy, 0, 90),
  // half a minute each at points all over the ways: does anybody get stuck?
  ...([["stand anywhere", 0, foot], ["bike across anywhere", 1, bike]] as const).map(([name, across, o]): S => ({ name, at: (t, b, _A, m) => { if (t % 30 < DT / 2 || t === 0) { const W = legs.filter((l) => l.k !== "car"), l = W[((m.n = (m.n ?? 0) + 1) * 7919) % W.length]!; Object.assign(b, { x: l.x, y: l.y, dx: across ? -l.dy : -l.dx, dy: across ? l.dx : -l.dy, ...o, v: 0 }); } } })),
  // three or two abreast: the player stands in the middle of their way, five metres ahead
  { name: "in front of groups", at: (t, b, A, m) => { if (t % 12 < DT / 2 || t === 0) { const L = A.filter((g, i) => g.r.kind === "walk" && i + 1 < A.length && A[i + 1]!.r === g.r && Math.abs(A[i + 1]!.s - g.s) < 0.6 && Math.abs(A[i + 1]!.lat0 - g.lat0) < 0.8), g = L[((m.n = (m.n ?? 0) + 37) * 7) % L.length]!, q = A[A.indexOf(g) + 1]!, x = (g.x + q.x) / 2, y = (g.y + q.y) / 2; Object.assign(b, { x: x + g.dx * 5, y: y + g.dy * 5, z: g.z, dx: -g.dx, dy: -g.dy, ...foot, v: 0 }); } } },
  { name: "put inside", at: (t, b, A, m) => { if (t % 6 < DT / 2 || t === 0) { const L = A.filter((g) => !g.heavy), g = L[((m.n = (m.n ?? 0) + 37) * 7) % L.length]!; Object.assign(b, { x: g.x + 0.05, y: g.y + 0.03, z: g.z, dx: g.dx, dy: g.dy, ...foot, v: 0 }); } } },
];

// ---------- run ----------
type Row = Record<string, number | string>; const rows: Row[] = [], only = arg("only"), out = arg("out"), pc = (a: number[], p: number) => a.length ? a.sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(a.length * p))]! : 0;
for (const S of SCRIPTS) for (const polite of [false, true]) {
  if ((only && !S.name.includes(only)) || (polite && !/^(against|cross|ride|meet|cut|slant)/.test(S.name))) continue;
  const mv = await make(), A = mv.agents, cam = new THREE.PerspectiveCamera(55, 1.6, 0.1, 3000), who = new THREE.Vector3(), b: Body = { x: 0, y: 0, z: 0, dx: 1, dy: 0, ...foot, v: 0 }, mem: Record<string, number> = {}, secs = S.secs ?? SECS;
  const last = A.map(() => ({ lat: 0, vl: 0, h: 0, x: 0, y: 0, ph: 0, sg: 0, sh: 0, sp: 0, ts: 0, th: 0, tp: 0, v: 0, near: false, still: 0 })), pairs = new Map<number, number>(), acc: number[] = [], track: number[][] = [];
  const put = new Set<number>(); let landed = -9, within = 0, over = 0, deep = 0, longest = 0, run = new Map<number, number>(), jumps = 0, seen = 0, flips = 0, turns = 0, paces = 0, turnMax = 0, stuck = 0, carStill = 0, met = 0, metS = 0, ms = 0, n = 0, slide = 0, way = 0, jog = 0, crowd = 0;
  for (let f = 0; f < secs * HZ; f++) {
    const t = f * DT, ox = b.x, oy = b.y, before = polite ? A.map((g) => (g.x - b.x) ** 2 + (g.y - b.y) ** 2 < 100 ? depth(g, b) : -9) : []; S.at(f ? t : 0, b, A, mem);
    if (polite && f && Math.hypot(b.x - ox, b.y - oy) < 1) { const now = (x: number, y: number) => A.some((g, i) => { if ((g.x - x) ** 2 + (g.y - y) ** 2 > 60) return false; const d = depth(g, { ...b, x, y }); return d > 0 && d > before[i]! - 1e-4; }); if (now(b.x, b.y)) { b.x = ox; b.y = oy; b.v = 0; } }
    who.set(b.x, b.z, -b.y); cam.position.set(b.x - b.dx * 6, b.z + 5, -b.y + b.dy * 6); cam.lookAt(b.x, b.z + 1.5, -b.y); cam.updateMatrixWorld(); if (arg("agent")) (globalThis as { DBG?: object }).DBG = { i: Number(arg("agent")), t: f }; const t0 = performance.now(); (mv.update as (...a: unknown[]) => void)(DT, cam, who, { ...b }); if (f > 60) { ms += performance.now() - t0; n++; }
    if (Math.hypot(b.x - ox, b.y - oy) > 1) landed = t; const zone: number[] = [];
    A.forEach((g, i) => {
      const q = last[i]!, d2 = (g.x - b.x) ** 2 + (g.y - b.y) ** 2, near = d2 < 144, h = Math.atan2(g.dy, g.dx), vl = (g.lat - q.lat) / DT, turn = (((h - q.h + 9.42477796) % 6.28318531) - 3.14159265) * deg; if (d2 < 1600) zone.push(i);
      if (near && q.near && f > 2) {
        seen += DT; const d = depth(g, b); if (d > 0.01 && (t - landed < 0.05 || put.has(i))) { put.add(i); within += DT; } else if (d > 0.01) { over++; deep = Math.max(deep, d); const r = (run.get(i) ?? 0) + DT; run.set(i, r); if (arg("log") && r < 1.5 * DT) console.log("IN", t.toFixed(2), i, g.r.kind, "deep", d.toFixed(3), "cur", g.cur.toFixed(2), "player", b.v.toFixed(1)); longest = Math.max(longest, r); } else { run.delete(i); put.delete(i); }
        const v = Math.hypot(g.x - q.x, g.y - q.y) / DT; jumps = Math.max(jumps, v - g.v); if (!g.heavy) { const sg = vl > 0.04 ? 1 : vl < -0.04 ? -1 : 0; if (sg && sg !== q.sg) { if (q.sg && t - q.ts < 0.7) { flips++; if (arg("log")) console.log("SIDE", t.toFixed(2), i, g.r.kind, "lat", g.lat.toFixed(2), "d", (-d).toFixed(2), "cur", g.cur.toFixed(2)); } q.ts = t; q.sg = sg; } const w = turn / DT, sh = w > 12 ? 1 : w < -12 ? -1 : 0; if (sh && sh !== q.sh) { if (q.sh && t - q.th < 0.7) turns++; q.th = t; q.sh = sh; } const pv = (g.cur - q.v) / DT, sp = pv > 0.3 ? 1 : pv < -0.3 ? -1 : 0; if (sp && sp !== q.sp) { if (q.sp && t - q.tp < 0.7 && Math.max(g.cur, q.v) > 0.1) { paces++; if (arg("log")) console.log("PACE", t.toFixed(2), i, g.r.kind, "cur", q.v.toFixed(2), g.cur.toFixed(2), "d", (-d).toFixed(3), "player", b.v.toFixed(2)); } q.tp = t; q.sp = sp; } turnMax = Math.max(turnMax, Math.abs(turn)); if (arg("log") && (Math.abs(turn) > 3.4 || Math.abs(vl - q.vl) / DT > 6 || (sh && t - q.th < 0.7 && sh === q.sh && t === q.th))) console.log(t.toFixed(2), i, g.r.kind, "turn", turn.toFixed(1), "lat", g.lat.toFixed(2), "vl", q.vl.toFixed(2), vl.toFixed(2), "cur", g.cur.toFixed(2), "yaw", (g as { yaw?: number }).yaw?.toFixed(2), "aim", (g as { aim?: number }).aim?.toFixed(2), "d", (-d).toFixed(3), "v", b.v.toFixed(1)); acc.push(Math.abs(vl - q.vl) / DT); }
        if (!g.heavy && !g.ride) { let dp = g.ph - q.ph; if (dp < -0.5) dp += 1; if (dp > 0.5) dp -= 1; slide += Math.abs(Math.abs(dp) * g.mpc - v * DT); way += v * DT; }
        q.still = v < 0.12 ? q.still + DT : 0; if (arg("log") && q.still > 8 && q.still <= 8 + DT) console.log("STILL", t.toFixed(1), i, g.r.kind, "lat", g.lat.toFixed(2), "d", (-d).toFixed(3), "player lat", ((b.y - g.y) * g.dx - (b.x - g.x) * g.dy).toFixed(2), "ahead", ((b.x - g.x) * g.dx + (b.y - g.y) * g.dy).toFixed(2)); if (g.heavy) carStill = Math.max(carStill, q.still); else stuck = Math.max(stuck, q.still);
        if (out && f % Math.ceil(HZ / 10) === 0) track.push([t, i, g.x, g.y, g.dx, g.dy, g.ride ? 1 : g.heavy ? 2 : 0, g.hl, g.hw]);
      } else { q.sg = q.sh = q.sp = 0; q.still = 0; run.delete(i); }
      q.near = near; q.lat = g.lat; q.vl = vl; q.h = h; q.v = g.cur; q.x = g.x; q.y = g.y; q.ph = g.ph;
    });
    if (out && f % Math.ceil(HZ / 10) === 0) track.push([t, -1, b.x, b.y, b.dx, b.dy, b.hl, b.r, 0]);
    crowd += zone.length; if (f % Math.ceil(HZ / 10) === 0 && t > 2) for (let i = 0; i < zone.length; i++) for (let j = i + 1; j < zone.length; j++) { const p = A[zone[i]!]!, q = A[zone[j]!]!, key = zone[i]! * 4096 + zone[j]!; if (p.mate === q || q.mate === p || (p.x - q.x) ** 2 + (p.y - q.y) ** 2 > 60 || Math.abs(p.z - q.z) > 1) continue; if (between(p, q) > 0.08) { if (!pairs.has(key)) { if (arg("pairs")) console.log(t.toFixed(1), p.r.kind, q.r.kind, p.r === q.r ? "same" : "", "dot", (p.dx * q.dx + p.dy * q.dy).toFixed(2), "cur", p.cur.toFixed(2), q.cur.toFixed(2), "free", p.free > 0, q.free > 0, "at", p.x.toFixed(1), p.y.toFixed(1), zone[i], zone[j]); met++; if (p.r === q.r) jog++; } pairs.set(key, t); metS += 0.1; } else if (t - (pairs.get(key) ?? t) > 1) pairs.delete(key); }
  }
  const min = secs / 60, r: Row = { name: S.name + (polite ? " (polite)" : ""), "in player s": +(over * DT).toFixed(2), "deepest m": +deep.toFixed(3), "longest s": +longest.toFixed(2), "landed in s": +within.toFixed(2), "side trembles/min": +(60 * flips / seen).toFixed(2), "turn trembles/min": +(60 * turns / seen).toFixed(2), "pace trembles/min": +(60 * paces / seen).toFixed(2), "turn °/frame max": +turnMax.toFixed(2), "side acc p99.9": +pc(acc, 0.999).toFixed(2), "acc max": +pc(acc, 1).toFixed(1), "still s max": +stuck.toFixed(1), "car still s": +carStill.toFixed(1), "over speed m/s": +jumps.toFixed(2), "slide %": +((100 * slide) / (way || 1)).toFixed(1), "pairs/min": +(met / min).toFixed(1), "same route": +(jog / min).toFixed(1), "pair s/min": +(metS / min).toFixed(1), "in 40 m": +(crowd / secs / HZ).toFixed(0), ms: +(ms / n).toFixed(3) };
  rows.push(r); console.log(JSON.stringify(r)); if (out) await Bun.write(`${out}/${S.name.replace(/ /g, "_")}${polite ? "_polite" : ""}.json`, JSON.stringify(track));
}
const sum = (k: string) => rows.reduce((a, r) => a + (r[k] as number), 0), top = (k: string) => Math.max(...rows.map((r) => r[k] as number));
console.log("ALL", JSON.stringify({ "in player s": +sum("in player s").toFixed(1), "deepest m": top("deepest m"), "side trembles/min": +(sum("side trembles/min") / rows.length).toFixed(2), "turn trembles/min": +(sum("turn trembles/min") / rows.length).toFixed(2), "pace trembles/min": +(sum("pace trembles/min") / rows.length).toFixed(2), "turn max": top("turn °/frame max"), "acc max": top("acc max"), "still max": top("still s max"), "slide %": +(sum("slide %") / rows.length).toFixed(1), "pairs/min": +(sum("pairs/min") / rows.length).toFixed(1), "pair s/min": +(sum("pair s/min") / rows.length).toFixed(1), ms: +(sum("ms") / rows.length).toFixed(3) }));
if (out) await Bun.write(`${out}/rows.json`, JSON.stringify(rows, null, 1));
